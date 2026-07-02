from abc import ABC, abstractmethod
from typing import Any, ClassVar, Type

from pydantic import BaseModel, Field
from dataclasses import dataclass
from sqlalchemy.orm import Session
from service.embedding import EmbeddingService


@dataclass
class ToolContext:
    db: Session
    npc_id: str | None = None
    player_id: str | None = None
    embedding_service: EmbeddingService | None = None


class Tool(ABC):
    name: ClassVar[str]
    description: ClassVar[str]
    args_schema: ClassVar[Type[BaseModel]]

    @abstractmethod
    def execute(self, context: ToolContext, args: Any) -> dict[str, Any]:
        pass

    def to_openai_tool(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.args_schema.model_json_schema(),
            },
        }

    def __call__(self, context: ToolContext, **kwargs):
        args = self.args_schema(**kwargs)
        return self.execute(context, args)
