"""Shared Pydantic schemas for API payloads."""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


def to_camel(string: str) -> str:
    parts = string.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class ORMBase(BaseModel):
    """Enable orm_mode like behaviour under Pydantic v2."""

    model_config = ConfigDict(
        from_attributes=True,
        alias_generator=to_camel,
        populate_by_name=True,
    )


class PartBase(ORMBase):
    mpn: str
    description: Optional[str] = None
    manufacturer: Optional[str] = None


class PartRead(PartBase):
    id: UUID


class OfferBase(ORMBase):
    vendor: str
    sku: Optional[str] = None
    unit_price: float
    currency: str = "USD"
    moq: int = Field(default=1, description="Minimum order quantity")
    multiples: int = Field(default=1, description="Order quantity step size")
    lead_time_days: Optional[int] = None
    stock: Optional[int] = None
    landed_cost: Optional[float] = None
    shipping_cost: Optional[float] = None
    expires_at: Optional[datetime] = None


class OfferRead(OfferBase):
    id: UUID
    part_id: UUID


class BomLine(ORMBase):
    line_no: int
    mpn: str
    quantity: int
    reference: Optional[str] = None


class BomUploadResponse(ORMBase):
    bom_id: UUID
    lines: List[BomLine]


class CompareRow(ORMBase):
    mpn: str
    quantity: int
    best_vendor: Optional[str] = None
    best_total_cost: Optional[float] = None
    offers: List[OfferBase] = Field(default_factory=list)


class CompareResult(ORMBase):
    generated_at: datetime
    rows: List[CompareRow]


class JobStatus(ORMBase):
    job_id: UUID
    status: str
    detail: Optional[str] = None
    result: Optional[dict] = None


class AgentCommandRequest(ORMBase):
    instruction: str


class AgentCommandResponse(ORMBase):
    action: str
    parameters: dict


class AgentSkill(ORMBase):
    name: str
    description: str
    args: dict


class AgentEvent(ORMBase):
    id: UUID
    type: str
    payload: dict
    created_at: datetime


class CadJobBase(ORMBase):
    filename: str
    vendor: str
    material: str
    process: str
    quantity: int
    status: str
    quote_id: Optional[str] = None
    quote_url: Optional[str] = None
    total_price: Optional[float] = None
    currency: Optional[str] = None
    lead_time_days: Optional[int] = None


class CadJobRead(CadJobBase):
    id: UUID
    created_at: datetime
    updated_at: datetime


class CadJobCreateRequest(ORMBase):
    vendor: str
    material: str
    process: str
    quantity: int = Field(ge=1)


class CadJobUploadResponse(ORMBase):
    job_id: UUID
    status: str
