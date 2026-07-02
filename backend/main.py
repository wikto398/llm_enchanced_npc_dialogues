import os
from contextlib import asynccontextmanager

import agent.Tool.tools as tools
from agent.agent import Agent
from api import dialogue, debug
from db.session import Base, engine
from service.embedding import EmbeddingService
from fastapi import FastAPI

MODEL = os.getenv("LLM_MODEL", "local-model")
BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:8080/v1")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.dialogue = Agent(
        name=MODEL,
        temperature=0.7,
        base_url=BASE_URL,
        max_tokens=150,
        reasoning=False,
    )
    app.state.memory_decision = Agent(
        name=MODEL,
        temperature=0.0,
        base_url=BASE_URL,
        max_tokens=80,
        reasoning=False,
    )
    app.state.task_extractor = Agent(
        name=MODEL,
        temperature=0.0,
        base_url=BASE_URL,
        max_tokens=120,
        reasoning=False,
    )
    app.state.embedding_service = EmbeddingService()
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="NPC Agent Backend", lifespan=lifespan)

app.include_router(dialogue.router, prefix="/dialogue", tags=["Dialogue"])
app.include_router(debug.router, prefix="/debug", tags=["Debug"])
