"""Fictiv vendor adapter (mock)."""

from __future__ import annotations

import asyncio
from random import randint, uniform
from typing import List

from .base import OfferResult, SearchResult, VendorAdapter


class FictivAdapter:
    name = "Fictiv"
    supports_cad = True

    async def search(self, mpn: str) -> List[SearchResult]:
        await asyncio.sleep(0.01)
        return []

    async def offer(self, mpn: str, quantity: int) -> OfferResult:
        await asyncio.sleep(0.02)
        return OfferResult(
            vendor=self.name,
            sku=f"FICT-{mpn}",
            unit_price=round(uniform(7.0, 16.0), 2),
            moq=1,
            multiples=1,
            lead_time_days=randint(6, 14),
            shipping_cost=22.0,
        )

    async def quote(self, file_path: str, material: str, process: str, quantity: int) -> dict:
        await asyncio.sleep(0.12)
        return {
            "vendor": self.name,
            "quote_id": "mock-fictiv",
            "quote_url": "https://fictiv.com/quotes/mock-fictiv",
            "total_price": round(110.0 * max(quantity, 1), 2),
            "currency": "USD",
            "lead_time_days": randint(4, 9),
        }


Adapter: VendorAdapter = FictivAdapter()

