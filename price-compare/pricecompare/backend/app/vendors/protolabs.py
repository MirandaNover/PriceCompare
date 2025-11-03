"""Protolabs vendor adapter (mock)."""

from __future__ import annotations

import asyncio
from random import randint, uniform
from typing import List

from .base import OfferResult, SearchResult, VendorAdapter


class ProtolabsAdapter:
    name = "Protolabs"
    supports_cad = True

    async def search(self, mpn: str) -> List[SearchResult]:
        await asyncio.sleep(0.01)
        return []

    async def offer(self, mpn: str, quantity: int) -> OfferResult:
        await asyncio.sleep(0.02)
        return OfferResult(
            vendor=self.name,
            sku=f"PROTO-{mpn}",
            unit_price=round(uniform(6.0, 18.0), 2),
            moq=1,
            multiples=1,
            lead_time_days=randint(5, 12),
            shipping_cost=19.0,
        )

    async def quote(self, file_path: str, material: str, process: str, quantity: int) -> dict:
        await asyncio.sleep(0.15)
        base = uniform(80.0, 140.0)
        return {
            "vendor": self.name,
            "quote_id": "mock-protolabs",
            "quote_url": "https://protolabs.com/quotes/mock-protolabs",
            "total_price": round(base * max(quantity, 1), 2),
            "currency": "USD",
            "lead_time_days": randint(3, 10),
        }


Adapter: VendorAdapter = ProtolabsAdapter()

