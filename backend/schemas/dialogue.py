from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class Speaker(str, Enum):
    PLAYER = "player"
    NPC = "npc"
    SYSTEM = "system"
    TOOL = "tool"


class DialogueRequest(BaseModel):
    npc_id: str = Field(description="NPC the player is talking to.")
    player_id: str = Field(description="Player sending the message.")
    message: str = Field(min_length=1, description="Player message.")


class DialogueResponse(BaseModel):
    npc_id: str
    player_id: str
    message: str
    conversation_id: str | None = None


class DialogueEntry(BaseModel):
    id: str
    npc_id: str
    player_id: str
    speaker: Speaker
    message: str
    created_at: datetime
