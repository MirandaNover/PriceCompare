"""Xometry vendor adapter (mock)."""

from __future__ import annotations

import asyncio
from random import randint, uniform
from typing import List

from .base import OfferResult, SearchResult, VendorAdapter


class XometryAdapter:
    name = "Xometry"
    supports_cad = True

    async def search(self, mpn: str) -> List[SearchResult]:
        # Xometry is a fabrication marketplace; no catalog parts.
        await asyncio.sleep(0.01)
        return []

    async def offer(self, mpn: str, quantity: int) -> OfferResult:
        await asyncio.sleep(0.02)
        return OfferResult(
            vendor=self.name,
            sku=f"XOM-{mpn}",
            unit_price=round(uniform(4.0, 12.0), 2),
            moq=1,
            multiples=1,
            stock=None,
            lead_time_days=randint(7, 21),
            shipping_cost=25.0,
        )

    async def quote(self, file_path: str, material: str, process: str, quantity: int) -> dict:
        await asyncio.sleep(0.2)
        return {
            "vendor": self.name,
            "quote_id": "mock-xyz",
            "quote_url": "https://xometry.com/quotes/mock-xyz",
            "total_price": round(95.5 * max(quantity, 1), 2),
            "currency": "USD",
            "lead_time_days": randint(5, 14),
        }


Adapter: VendorAdapter = XometryAdapter()

