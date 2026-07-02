from pydantic import BaseModel, Field

from agent.Tool.Tool import Tool, ToolContext
from db.models import NPCMemory
from service.embedding import EmbeddingService


class SaveNPCMemoryArgs(BaseModel):
    fact: str = Field(description="The memory to save for the NPC.")
    importance: int = Field(description="The importance of the memory.")


class SaveNPCMemoryTool(Tool):
    name = "save_npc_memory"
    description = """
        Store a permanent memory for this NPC.

        Call this tool whenever:
        - the player reveals personal information
        - the NPC makes a promise
        - the NPC learns a new important fact
        - a significant event happens

        Examples:

        Player: "My brother's name is Erik."
        → call save_npc_memory

        Player: "I lost my wife in the war."
        → call save_npc_memory

        Player: "Hello."
        → do not call
    """
    args_schema = SaveNPCMemoryArgs

    def execute(self, context: ToolContext, args: SaveNPCMemoryArgs) -> dict[str, str]:
        print(
            f"Saving memory for NPC {context.npc_id}: {args.fact} (importance: {args.importance})"
        )
        embedding_service = context.embedding_service
        if not embedding_service:
            print("Error: Embedding service not available in context")
            raise ValueError("Embedding service not available in context")
        print(f"Generating embedding for memory: {args.fact}")
        embedding = embedding_service.embed(args.fact)
        new_memory = NPCMemory(
            npc_id=context.npc_id,
            fact=args.fact,
            importance=args.importance,
            embedding=embedding,
        )
        context.db.add(new_memory)
        context.db.commit()

        return {"npc_id": context.npc_id, "message": "Memory saved successfully."}
