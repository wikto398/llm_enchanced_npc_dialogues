from db.models import NPC, NPCTask, NPCMemory, DialogueHistory


def get_npc_context(db, embedding_service, npc_id: str, query: str):
    npc = db.get(NPC, npc_id)
    if npc is None:
        raise ValueError(f"NPC '{npc_id}' not found")

    tasks = (
        db.query(NPCTask)
        .filter(NPCTask.npc_id == npc_id)
        .order_by(NPCTask.created_at.desc())
        .limit(5)
        .all()
    )

    query_embedding = embedding_service.embed(query)

    memories = (
        db.query(NPCMemory)
        .filter(NPCMemory.npc_id == npc_id)
        .filter(NPCMemory.embedding.isnot(None))
        .order_by(NPCMemory.embedding.cosine_distance(query_embedding))
        .limit(5)
        .all()
    )

    memories_str = "\n".join(
        f"- {memory.fact} (importance: {memory.importance})" for memory in memories
    )

    dialogue_history = (
        db.query(DialogueHistory)
        .filter(DialogueHistory.npc_id == npc_id)
        .order_by(DialogueHistory.created_at.desc())
        .limit(10)
        .all()
    )

    dialogue_history.reverse()
    dialogue_history_str = "\n".join(
        f"{entry.speaker.capitalize()}: {entry.message}" for entry in dialogue_history
    )

    return npc, tasks, memories_str, dialogue_history_str
