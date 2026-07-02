from api.dependencies import get_dialogue_agent, get_db
from db.models import AgentRun, AgentStep
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends

router = APIRouter()


@router.get("/runs")
def list_runs(db: Session = Depends(get_db)):
    return db.query(AgentRun).order_by(AgentRun.id.desc()).limit(50).all()


@router.get("/runs/{run_id}/steps")
def get_run_steps(run_id: int, db: Session = Depends(get_db)):
    return (
        db.query(AgentStep)
        .filter(AgentStep.run_id == run_id)
        .order_by(AgentStep.step_index, AgentStep.id)
        .all()
    )
