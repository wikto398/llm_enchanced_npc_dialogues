from datetime import datetime

from db.session import Base
from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, String, Text, BigInteger, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func


class DialogueHistory(Base):
    __tablename__ = "dialogue_history"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    npc_id: Mapped[str] = mapped_column(String(100), index=True)
    player_id: Mapped[str] = mapped_column(String(100), index=True)
    speaker: Mapped[str] = mapped_column(String(20))  # "player" / "npc"
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )


class NPCMemory(Base):
    __tablename__ = "npc_memories"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    npc_id: Mapped[str] = mapped_column(String(100), index=True)
    fact: Mapped[str] = mapped_column(Text, nullable=False)
    importance: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    embedding: Mapped[list[float] | None] = mapped_column(Vector(384))


class AgentRun(Base):
    __tablename__ = "agent_runs"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    npc_id: Mapped[str | None] = mapped_column(Text)
    player_id: Mapped[str | None] = mapped_column(Text)
    user_message: Mapped[str] = mapped_column(Text)
    final_response: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, default="running")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class AgentStep(Base):
    __tablename__ = "agent_steps"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("agent_runs.id"))
    step_index: Mapped[int] = mapped_column(Integer)
    kind: Mapped[str] = mapped_column(Text)
    payload: Mapped[dict] = mapped_column(JSONB)
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class NPC(Base):
    __tablename__ = "npcs"

    id: Mapped[str] = mapped_column(
        Text,
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    personality: Mapped[str | None] = mapped_column(
        Text,
    )

    location: Mapped[str | None] = mapped_column(
        Text,
    )

    current_goal: Mapped[str | None] = mapped_column(
        Text,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )


class NPCTask(Base):
    __tablename__ = "npc_tasks"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
    )

    npc_id: Mapped[str] = mapped_column(
        Text,
        ForeignKey("npcs.id"),
        nullable=False,
        index=True,
    )

    task_type: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    target_id: Mapped[str | None] = mapped_column(
        Text,
    )

    location: Mapped[str | None] = mapped_column(
        Text,
    )

    scheduled_at: Mapped[str | None] = mapped_column(
        Text,
    )

    status: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="pending",
    )

    reason: Mapped[str | None] = mapped_column(
        Text,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
