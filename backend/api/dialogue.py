from api.dependencies import get_dialogue_agent, get_db, get_embedding_service, get_memory_decision_agent, get_task_extractor_agent
from db.models import DialogueHistory
from service.context import get_npc_context
from fastapi import APIRouter, Depends
from schemas.dialogue import DialogueRequest, DialogueResponse

router = APIRouter()


@router.post("/", response_model=DialogueResponse)
def dialogue(
    req: DialogueRequest,
    dialogue_agent=Depends(get_dialogue_agent),
    memory_decision_agent=Depends(get_memory_decision_agent),
    task_extractor_agent=Depends(get_task_extractor_agent),
    db=Depends(get_db),
    embedding_service=Depends(get_embedding_service),
):
    db.add(
        DialogueHistory(
            npc_id=req.npc_id,
            player_id=req.player_id,
            speaker="player",
            message=req.message,
        )
    )
    db.commit()

    npc, tasks, memories, dialogue_history = get_npc_context(
        db, embedding_service, req.npc_id, req.message
    )

    response = dialogue_agent.run_agent(
        player_id=req.player_id,
        message=req.message,
        npc_id=req.npc_id,
        system_prompt=f"""
            You are {npc.name}.

            Personality:
            {npc.personality}

            Current tasks:
            {tasks}

            Relevant memories:
            {memories}

            Dialogue history:
            {dialogue_history}

            When new important information is learned,
            you MUST call save_npc_memory.

            Rules:
            - Stay in character.
            - Keep responses under 3 sentences.
            - Do not invent unknown facts.
        """,
        db=db,
        embedding_service=embedding_service,
    )

    db.add(
        DialogueHistory(
            npc_id=req.npc_id,
            player_id=req.player_id,
            speaker="npc",
            message=response or "",
        )
    )
    db.commit()

    memory_decision = memory_decision_agent.run_agent(
        player_id=req.player_id,
        message=req.message,
        npc_id=req.npc_id,
        system_prompt=f"""
            You are a tool that decides whether a new memory should be saved for the NPC based on the latest player message and the NPC's existing memories.
        """,
    )

    task_decision = task_extractor_agent.run_agent(
        player_id=req.player_id,
        message=req.message,
        npc_id=req.npc_id,
        system_prompt=f"""
            You are a tool that extracts potential new tasks for the NPC based on the latest player message and the NPC's current tasks.
        """,
    )

    print(f"Memory decision: {memory_decision}")
    print(f"Task decision: {task_decision}")

    return DialogueResponse(
        npc_id=req.npc_id,
        player_id=req.player_id,
        message=response,
    )
