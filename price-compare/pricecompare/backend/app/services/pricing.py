"""Pricing utilities for offer comparison."""

from __future__ import annotations

import math
from datetime import datetime
from typing import Iterable, List

from ..schemas import CompareResult, CompareRow, OfferBase
from ..vendors.base import OfferResult


def _normalize_offer(offer: OfferResult, quantity: int) -> OfferBase:
    """Convert adapter offer into API schema while calculating landed cost."""

    order_qty = max(offer.moq, math.ceil(quantity / max(offer.multiples, 1)) * offer.multiples)
    total_cost = order_qty * offer.unit_price + (offer.shipping_cost or 0.0)
    landed_unit = total_cost / max(quantity, 1)
    return OfferBase(
        vendor=offer.vendor,
        sku=offer.sku,
        unit_price=round(offer.unit_price, 4),
        currency=offer.currency,
        moq=offer.moq,
        multiples=offer.multiples,
        lead_time_days=offer.lead_time_days,
        stock=offer.stock,
        shipping_cost=offer.shipping_cost,
        landed_cost=round(total_cost, 2),
    )


def compare_offers(mpn: str, quantity: int, offers: Iterable[OfferResult]) -> CompareRow:
    """Aggregate vendor offers into a sortable comparison row."""

    normalized = [_normalize_offer(offer, quantity) for offer in offers]
    best_vendor = None
    best_cost = None
    for offer in normalized:
        if best_cost is None or (offer.landed_cost is not None and offer.landed_cost < best_cost):
            best_cost = offer.landed_cost
            best_vendor = offer.vendor
    return CompareRow(
        mpn=mpn,
        quantity=quantity,
        best_vendor=best_vendor,
        best_total_cost=best_cost,
        offers=normalized,
    )


def build_compare_result(rows: List[CompareRow]) -> CompareResult:
    """Wrap compare rows with metadata for API responses."""

    return CompareResult(generated_at=datetime.utcnow(), rows=rows)

