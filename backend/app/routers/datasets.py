from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_session
from ..errors import ApiFailure
from ..models import Dataset
from ..seed_data import load_sample_dataset, sample_payload, summarize_dataset
from ..services.importer import parse_itc_xml, persist_parsed_dataset


router = APIRouter(prefix="/api/datasets", tags=["datasets"])


@router.get("/sample")
def describe_sample():
    payload = sample_payload()
    return {"name": payload["name"], "description": "A realistic KL University demo dataset with linked course, room, faculty, and student data."}


@router.post("/sample/load", status_code=201)
def load_sample(session: Session = Depends(get_session)):
    dataset = load_sample_dataset(session)
    session.commit()
    return summarize_dataset(dataset)


@router.get("/active")
def active_dataset(session: Session = Depends(get_session)):
    dataset = session.scalar(select(Dataset).where(Dataset.active.is_(True)).order_by(Dataset.id.desc()))
    if not dataset:
        raise ApiFailure("NOT_FOUND", "No active dataset is loaded", 404)
    return summarize_dataset(dataset)


@router.post("/import", status_code=201)
async def import_dataset(file: UploadFile = File(...), session: Session = Depends(get_session)):
    payload = await file.read()
    parsed = parse_itc_xml(payload)
    try:
        dataset = persist_parsed_dataset(session, parsed)
        session.commit()
    except Exception:
        session.rollback()
        raise
    return summarize_dataset(dataset)

