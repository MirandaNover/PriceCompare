"""Part catalogue lookup endpoints."""

from dataclasses import asdict
from typing import List

from fastapi import APIRouter, HTTPException, Query

from ..schemas import CompareRow
from ..services.pricing import compare_offers
from ..vendors import get_vendor_registry

router = APIRouter(prefix="/parts", tags=["parts"])


@router.get("/search")
async def search_parts(mpn: str = Query(..., description="Manufacturer part number")) -> List[dict]:
    """Fan-out MPN search to all catalog vendors."""

    registry = get_vendor_registry()
    results = await registry.fanout_search(mpn)
    return [_camelize(asdict(result)) for result in results]


@router.get("/{mpn}/offers", response_model=CompareRow)
async def part_offers(mpn: str, quantity: int = Query(1, ge=1)) -> CompareRow:
    """Return a normalized offer comparison for a specific part."""

    registry = get_vendor_registry()
    offers = await registry.fanout_offer(mpn, quantity)
    if not offers:
        raise HTTPException(status_code=404, detail="No offers found")
    return compare_offers(mpn, quantity, offers)


def _camelize(value):
    if isinstance(value, list):
        return [_camelize(item) for item in value]
    if isinstance(value, dict):
        converted = {}
        for key, val in value.items():
            parts = key.split("_")
            camel = parts[0] + "".join(part.capitalize() for part in parts[1:])
            converted[camel] = _camelize(val)
        return converted
    return value
