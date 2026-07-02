from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

from agent.Tool.Tool import Tool, ToolContext


class Task(str, Enum):
    PATROL = "patrol"
    GATHER = "gather"
    DEFEND = "defend"
    ATTACK = "attack"
    IDLE = "idle"


class ScheduleNpcTaskArgs(BaseModel):
    npc_id: str = Field(description="ID of the NPC.")
    task: Task = Field(description="The task to be scheduled for the NPC.")
    location: str = Field(description="Where the task should happen.")
    time: str = Field(description="In-game time for the task.")
    reason: str = Field(description="Why this task is being scheduled.")


class ScheduleNpcTaskTool(Tool):
    name = "schedule_npc_task"
    description = "Schedule a future task for an NPC."
    args_schema = ScheduleNpcTaskArgs

    def execute(
        self, context: ToolContext, args: ScheduleNpcTaskArgs
    ) -> dict[str, Any]:
        return {
            "status": "scheduled",
            "npc_id": args.npc_id,
            "task": args.task,
            "location": args.location,
            "time": args.time,
        }
