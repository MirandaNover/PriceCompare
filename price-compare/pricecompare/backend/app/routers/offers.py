"""Endpoints centered around one-off offer comparisons."""

from typing import Iterable, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..schemas import CompareRow
from ..services.pricing import compare_offers
from ..vendors import get_vendor_registry
from ..vendors.base import VendorAdapter, OfferResult

router = APIRouter(prefix="/offers", tags=["offers"])


class OfferCompareRequest(BaseModel):
    mpn: str = Field(..., description="Manufacturer part number")
    quantity: int = Field(default=1, ge=1)
    vendors: Optional[List[str]] = Field(
        default=None, description="Optional subset of vendor names to query"
    )


@router.post("/compare", response_model=CompareRow)
async def compare_single_offer(payload: OfferCompareRequest) -> CompareRow:
    """Return the best offer across configured vendors for the requested part."""

    registry = get_vendor_registry()
    offers = (
        await _fanout_subset(
            [registry.get(name) for name in payload.vendors], payload.mpn, payload.quantity
        )
        if payload.vendors
        else await registry.fanout_offer(payload.mpn, payload.quantity)
    )

    if not offers:
        raise HTTPException(status_code=404, detail="No offers returned by vendors")
    return compare_offers(payload.mpn, payload.quantity, offers)


async def _fanout_subset(
    adapters: Iterable[VendorAdapter], mpn: str, quantity: int
) -> List[OfferResult]:
    """Run offer collection for a specific subset of adapters."""

    results: List[OfferResult] = []
    for adapter in adapters:
        try:
            results.append(await adapter.offer(mpn, quantity))
        except Exception as exc:  # noqa: BLE001
            print(f"Vendor {getattr(adapter, 'name', 'unknown')} failed: {exc}")
    return results
