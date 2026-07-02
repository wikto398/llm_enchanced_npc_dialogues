import json
import time
from datetime import datetime, timezone
from typing import Any

from agent.Tool.Tool import Tool, ToolContext
from db.models import AgentRun, AgentStep
from service.embedding import EmbeddingService
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageToolCall


class Agent:
    def __init__(
        self,
        tools: list[Tool] | None = None,
        name: str = "Agent",
        temperature: float = 0.7,
        base_url: str = "http://localhost:8080/v1",
        api_key: str = "sk-no-key-required",
        max_tokens: int | None = None,
        reasoning: bool = True,
    ):
        self.model = OpenAI(
            base_url=base_url,
            api_key=api_key,
        )

        self.tools: dict[str, Tool] = {}
        self.tools_openai: list[dict[str, Any]] = []
        self.name = name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.reasoning = reasoning

        if tools:
            for tool in tools:
                self.register_tool(tool)

    def register_tool(self, tool: Tool) -> None:
        self.tools[tool.name] = tool
        self.tools_openai.append(tool.to_openai_tool())

    def run_agent(
        self,
        player_id: str,
        message: str,
        npc_id: str | None = None,
        max_iterations: int = 5,
        system_prompt: str = "You are a helpful assistant.",
        db: Any = None,
        embedding_service: EmbeddingService | None = None,
    ) -> str | None:
        run = None

        if db is not None:
            run = AgentRun(
                npc_id=npc_id,
                player_id=player_id,
                user_message=message,
                status="running",
            )
            db.add(run)
            db.commit()
            db.refresh(run)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": message},
        ]

        try:
            for step_index in range(max_iterations):
                if run is not None:
                    self.log_step(
                        db=db,
                        run_id=run.id,
                        step_index=step_index,
                        kind="llm_input",
                        payload={
                            "messages": self._json_safe_messages(messages),
                            "tools": [
                                tool["function"]["name"] for tool in self.tools_openai
                            ],
                        },
                    )

                start = time.perf_counter()

                response = self.model.chat.completions.create(
                    model=self.name,
                    messages=messages,
                    tools=self.tools_openai,
                    tool_choice="auto",
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                    extra_body={
                        "chat_template_kwargs": {
                            "enable_thinking": self.reasoning,
                        }
                    },
                )

                latency_ms = int((time.perf_counter() - start) * 1000)
                choice = response.choices[0]
                assistant_msg = choice.message

                if run is not None:
                    self.log_step(
                        db=db,
                        run_id=run.id,
                        step_index=step_index,
                        kind="llm_output",
                        payload={
                            "content": assistant_msg.content,
                            "finish_reason": choice.finish_reason,
                            "tool_calls": [
                                {
                                    "id": call.id,
                                    "name": call.function.name,
                                    "arguments": call.function.arguments,
                                }
                                for call in assistant_msg.tool_calls or []
                            ],
                            "usage": (
                                response.usage.model_dump()
                                if response.usage is not None
                                else None
                            ),
                        },
                        latency_ms=latency_ms,
                    )

                messages.append(assistant_msg)

                if not assistant_msg.tool_calls:
                    final_text = assistant_msg.content

                    if run is not None:
                        run.status = "completed"
                        run.final_response = final_text
                        run.finished_at = datetime.now(timezone.utc)
                        db.commit()

                    return final_text

                for tool_call in assistant_msg.tool_calls:
                    tool_name, call_result = self._tool_call(
                        tool_call,
                        db=db,
                        npc_id=npc_id,
                        player_id=player_id,
                        embedding_service=embedding_service,
                    )

                    if run is not None:
                        self.log_step(
                            db=db,
                            run_id=run.id,
                            step_index=step_index,
                            kind="tool_result",
                            payload={
                                "tool_call_id": tool_call.id,
                                "tool_name": tool_name,
                                "arguments": tool_call.function.arguments,
                                "result": call_result,
                            },
                        )

                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(call_result, ensure_ascii=False),
                        }
                    )

            if run is not None:
                run.status = "max_iterations_reached"
                run.finished_at = datetime.now(timezone.utc)
                db.commit()

            return None

        except Exception as exc:
            if run is not None:
                self.log_step(
                    db=db,
                    run_id=run.id,
                    step_index=-1,
                    kind="error",
                    payload={
                        "error_type": type(exc).__name__,
                        "error": str(exc),
                    },
                )
                run.status = "error"
                run.finished_at = datetime.now(timezone.utc)
                db.commit()

            raise

    def _tool_call(
        self,
        tool_call: ChatCompletionMessageToolCall,
        db: Any = None,
        npc_id: str | None = None,
        player_id: str | None = None,
        embedding_service: EmbeddingService | None = None,
    ) -> tuple[str, dict[str, Any]]:
        tool_name = tool_call.function.name
        tool = self.tools.get(tool_name)

        try:
            tool_args = json.loads(tool_call.function.arguments or "{}")
        except json.JSONDecodeError as exc:
            return tool_name, {
                "error": "Invalid JSON arguments",
                "details": str(exc),
                "raw_arguments": tool_call.function.arguments,
            }

        if not tool:
            return tool_name, {
                "error": f"Tool '{tool_name}' not found.",
            }

        ctx = ToolContext(
            db=db,
            npc_id=npc_id,
            player_id=player_id,
            embedding_service=embedding_service,
        )

        try:
            return tool_name, tool(context=ctx, **tool_args)
        except Exception as exc:
            return tool_name, {
                "error": str(exc),
                "error_type": type(exc).__name__,
            }

    def log_step(
        self,
        db: Any,
        run_id: int,
        step_index: int,
        kind: str,
        payload: dict,
        latency_ms: int | None = None,
    ) -> None:
        db.add(
            AgentStep(
                run_id=run_id,
                step_index=step_index,
                kind=kind,
                payload=payload,
                latency_ms=latency_ms,
            )
        )
        db.commit()

    def _json_safe_messages(self, messages: list[Any]) -> list[Any]:
        safe = []

        for msg in messages:
            if hasattr(msg, "model_dump"):
                safe.append(msg.model_dump())
            else:
                safe.append(msg)

        return safe
