from pydantic import BaseModel, Field

from agent.Tool.Tool import Tool, ToolContext
from db.models import NPCMemory


class RetrieveNPCMemoriesArgs(BaseModel):
    request: str = Field(description="The request for the NPC's memories.")


class RetrieveNPCMemoriesTool(Tool):
    name = "retrieve_npc_memories"
    description = "Retrieve memories of an NPC."
    args_schema = RetrieveNPCMemoriesArgs

    def execute(
        self, context: ToolContext, args: RetrieveNPCMemoriesArgs
    ) -> dict[str, str]:
        memories: list[str] = (
            context.db.query(NPCMemory.fact)
            .filter(NPCMemory.npc_id == context.npc_id)
            .all()
        )
        print(f"Retrieved memories for NPC {context.npc_id}: {memories}")
        memories = [m.fact for m in memories]
        return {
            "npc_id": context.npc_id,
            "memories": "\n".join(memories),
        }
