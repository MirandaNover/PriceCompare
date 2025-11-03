"""Agent control plane endpoints."""

import re
from typing import List, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import settings
from ..db import get_session
from ..models import AgentEvent, AgentSkill
from ..schemas import AgentCommandRequest, AgentCommandResponse

router = APIRouter(prefix="/agent", tags=["agent"])


async def require_api_key(x_api_key: Optional[str] = Header(default=None, alias="X-API-Key")) -> None:
    """
    Lightweight API key enforcement.

    When ``settings.api_key_header`` is unset the dependency becomes a no-op,
    enabling local development without credentials.
    """

    if settings.api_key_header and x_api_key != settings.api_key_header:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


def _default_skills() -> List[dict]:
    """Fallback skills registry used when the database is empty."""

    return [
        {
            "name": "compare_offers",
            "description": "Compare live pricing across vendors for a single MPN.",
            "args": {"mpn": "string", "quantity": "integer"},
        },
        {
            "name": "refresh_bom",
            "description": "Recalculate offers for an existing BOM upload.",
            "args": {"bomId": "uuid"},
        },
        {
            "name": "quote_3d_model",
            "description": "Uploads a 3D model and requests quotes from fabrication vendors.",
            "args": {
                "file_path": "string",
                "vendor": "string",
                "material": "string",
                "process": "string",
                "quantity": "integer",
            },
        },
    ]


@router.post("/command", dependencies=[Depends(require_api_key)], response_model=AgentCommandResponse)
async def parse_agent_command(payload: AgentCommandRequest) -> AgentCommandResponse:
    """Translate natural language instructions into structured agent actions."""

    instruction = payload.instruction.lower()
    if "quote" in instruction and ("stl" in instruction or "step" in instruction):
        return AgentCommandResponse(
            action="quote_3d_model",
            parameters={
                "vendor": "Xometry" if "xometry" in instruction else "SendCutSend",
                "quantity": 1,
            },
        )
    if re.search(r"\bcompare\b.*\bmpn\b", instruction):
        matches = re.findall(r"mpn\s+([a-z0-9\-]+)", instruction)
        mpn = matches[0] if matches else "UNKNOWN"
        qty_match = re.search(r"(?:qty|quantity)\s*(\d+)", instruction)
        quantity = int(qty_match.group(1)) if qty_match else 1
        return AgentCommandResponse(
            action="compare_offers",
            parameters={
                "mpn": mpn,
                "quantity": quantity,
            },
        )
    if "refresh" in instruction and "bom" in instruction:
        return AgentCommandResponse(action="refresh_bom", parameters={})
    return AgentCommandResponse(action="unknown", parameters={"raw": payload.instruction})


@router.get("/skills", dependencies=[Depends(require_api_key)])
async def list_agent_skills(session: AsyncSession = Depends(get_session)) -> List[dict]:
    """Return registered skills as JSON."""

    result = await session.execute(select(AgentSkill))
    skills = result.scalars().all()
    if not skills:
        return _default_skills()
    return [
        {
            "name": skill.name,
            "description": skill.description,
            "args": skill.args or {},
        }
        for skill in skills
    ]


@router.get("/events", dependencies=[Depends(require_api_key)])
async def list_agent_events(
    session: AsyncSession = Depends(get_session), limit: int = Query(default=20, ge=1, le=100)
) -> List[dict]:
    """Return recent agent events."""

    result = await session.execute(select(AgentEvent).order_by(desc(AgentEvent.created_at)).limit(limit))
    events = result.scalars().all()
    return [
        {
            "id": str(event.id),
            "type": event.type,
            "payload": event.payload,
            "createdAt": event.created_at.isoformat() if event.created_at else None,
        }
        for event in events
    ]
