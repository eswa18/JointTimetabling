from pydantic import BaseModel, Field


class GenerationRequest(BaseModel):
    dataset_id: int
    seed: int = 42
    weights: dict[str, int] = Field(default_factory=dict)


class WhatIfRequest(BaseModel):
    class_id: int
    timeslot_id: int
    room_id: int


class RepairRequest(BaseModel):
    conflict_id: str
    limit: int = Field(default=3, ge=1, le=3)

