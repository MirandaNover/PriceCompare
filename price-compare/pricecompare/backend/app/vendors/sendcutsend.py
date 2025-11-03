"""SendCutSend vendor adapter (mock)."""

from __future__ import annotations

import asyncio
from random import randint, uniform
from typing import List

from .base import OfferResult, SearchResult, VendorAdapter


class SendCutSendAdapter:
    name = "SendCutSend"
    supports_cad = True

    async def search(self, mpn: str) -> List[SearchResult]:
        # SendCutSend is primarily a fabrication partner; return empty search.
        await asyncio.sleep(0.01)
        return []

    async def offer(self, mpn: str, quantity: int) -> OfferResult:
        # Fabrication vendor rarely offers catalog parts. Return placeholder offer.
        await asyncio.sleep(0.01)
        return OfferResult(
            vendor=self.name,
            sku=f"SCS-{mpn}",
            unit_price=round(uniform(5.0, 15.0), 2),
            moq=1,
            multiples=1,
            stock=None,
            lead_time_days=randint(5, 12),
            shipping_cost=9.99,
        )

    async def quote(self, file_path: str, material: str, process: str, quantity: int) -> dict:
        await asyncio.sleep(0.1)
        total = round(25.0 + uniform(5.0, 50.0) * max(quantity, 1), 2)
        return {
            "vendor": self.name,
            "quote_id": "mock-scs-123",
            "quote_url": "https://app.sendcutsend.com/quotes/mock-scs-123",
            "total_price": total,
            "currency": "USD",
            "lead_time_days": randint(3, 8),
        }


Adapter: VendorAdapter = SendCutSendAdapter()

