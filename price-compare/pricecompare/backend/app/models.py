"""SQLAlchemy ORM models."""

from __future__ import annotations

from sqlalchemy import (
    JSON,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func, text

from .db import Base


class Part(Base):
    __tablename__ = "parts"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    mpn = Column(String(255), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    manufacturer = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Vendor(Base):
    __tablename__ = "vendors"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    name = Column(String(255), nullable=False, unique=True)
    api_key = Column(String(255), nullable=True)
    metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class PartVendorMap(Base):
    __tablename__ = "part_vendor_map"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    part_id = Column(UUID(as_uuid=True), ForeignKey("parts.id", ondelete="CASCADE"), nullable=False)
    vendor_id = Column(UUID(as_uuid=True), ForeignKey("vendors.id", ondelete="CASCADE"), nullable=False)
    vendor_sku = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (UniqueConstraint("part_id", "vendor_id", name="uq_part_vendor"),)


class Offer(Base):
    __tablename__ = "offers"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    part_id = Column(UUID(as_uuid=True), ForeignKey("parts.id", ondelete="CASCADE"), nullable=False)
    vendor_id = Column(UUID(as_uuid=True), ForeignKey("vendors.id", ondelete="CASCADE"), nullable=False)
    sku = Column(String(255), nullable=True)
    currency = Column(String(8), nullable=False, default="USD")
    unit_price = Column(Numeric(10, 4), nullable=False)
    moq = Column(Integer, nullable=False, default=1)
    multiples = Column(Integer, nullable=False, default=1)
    stock = Column(Integer, nullable=True)
    lead_time_days = Column(Integer, nullable=True)
    shipping_cost = Column(Numeric(10, 2), nullable=True)
    landed_cost = Column(Numeric(12, 2), nullable=True)
    quote_url = Column(Text, nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Bom(Base):
    __tablename__ = "boms"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    filename = Column(Text, nullable=False)
    original_name = Column(Text, nullable=True)
    uploaded_by = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class BomLine(Base):
    __tablename__ = "bom_lines"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    bom_id = Column(UUID(as_uuid=True), ForeignKey("boms.id", ondelete="CASCADE"), nullable=False)
    line_no = Column(Integer, nullable=False)
    mpn = Column(String(255), nullable=False)
    quantity = Column(Integer, nullable=False)
    reference = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Comparison(Base):
    __tablename__ = "comparisons"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    bom_id = Column(UUID(as_uuid=True), ForeignKey("boms.id", ondelete="CASCADE"), nullable=True)
    summary = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AgentSkill(Base):
    __tablename__ = "agent_skills"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    name = Column(String(255), nullable=False, unique=True)
    description = Column(Text, nullable=False)
    args = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AgentEvent(Base):
    __tablename__ = "agent_events"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    type = Column(String(255), nullable=False)
    payload = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AsyncJob(Base):
    __tablename__ = "jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    status = Column(String(32), nullable=False, default="pending")
    detail = Column(Text, nullable=True)
    result = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class CadJob(Base):
    __tablename__ = "cad_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    filename = Column(Text, nullable=False)
    vendor = Column(String(255), nullable=False)
    material = Column(String(255), nullable=False)
    process = Column(String(255), nullable=False)
    thickness = Column(Numeric(6, 3), nullable=True)
    quantity = Column(Integer, nullable=False)
    status = Column(String(32), nullable=False, default="pending")
    quote_id = Column(String(255), nullable=True)
    quote_url = Column(Text, nullable=True)
    total_price = Column(Numeric(12, 2), nullable=True)
    currency = Column(String(8), nullable=True)
    lead_time_days = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    last_error = Column(Text, nullable=True)
    delete_after = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_cad_jobs_quantity_positive"),
    )
