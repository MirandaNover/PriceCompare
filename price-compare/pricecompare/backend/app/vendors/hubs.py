"""Hubs vendor adapter (mock)."""

from __future__ import annotations

import asyncio
from random import randint, uniform
from typing import List

from .base import OfferResult, SearchResult, VendorAdapter


class HubsAdapter:
    name = "Hubs"
    supports_cad = True

    async def search(self, mpn: str) -> List[SearchResult]:
        await asyncio.sleep(0.01)
        return []

    async def offer(self, mpn: str, quantity: int) -> OfferResult:
        await asyncio.sleep(0.02)
        return OfferResult(
            vendor=self.name,
            sku=f"HUBS-{mpn}",
            unit_price=round(uniform(5.0, 14.0), 2),
            moq=1,
            multiples=1,
            lead_time_days=randint(4, 11),
            shipping_cost=18.0,
        )

    async def quote(self, file_path: str, material: str, process: str, quantity: int) -> dict:
        await asyncio.sleep(0.1)
        return {
            "vendor": self.name,
            "quote_id": "mock-hubs",
            "quote_url": "https://www.hubs.com/quotes/mock-hubs",
            "total_price": round(90.0 * max(quantity, 1), 2),
            "currency": "USD",
            "lead_time_days": randint(3, 8),
        }


Adapter: VendorAdapter = HubsAdapter()

