from collections.abc import Generator

from agent.agent import Agent
from db.session import SessionLocal
from fastapi import Request
from sqlalchemy.orm import Session


def get_dialogue_agent(request: Request) -> Agent:
    return request.app.state.dialogue


def get_memory_decision_agent(request: Request) -> Agent:
    return request.app.state.memory_decision


def get_task_extractor_agent(request: Request) -> Agent:
    return request.app.state.task_extractor


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_embedding_service(request: Request):
    return request.app.state.embedding_service
