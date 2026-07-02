from agent.agent import Agent
from agent.Tool.tools.ScheduleNPCTaskTool import (
    ScheduleNpcTaskArgs,
    ScheduleNpcTaskTool,
)

if __name__ == "__main__":
    ScheduleNpcTaskToolInstance = ScheduleNpcTaskTool(
        db=None
    )  # Replace 'db' with your actual database instance
    tools = [ScheduleNpcTaskToolInstance]
    agent = Agent(tools=tools, name="nemotron", temperature=0.7)
    print(
        agent.run_agent(
            player_id="player1",
            message="Schedule a patrol task for NPC with ID 'npc123' at location 'village_square' at time '14:00' for the reason 'routine patrol'.",
            npc_id="npc123",
        )
    )
