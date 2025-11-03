"""Digi-Key vendor adapter (mock)."""

from __future__ import annotations

import asyncio
from random import randint, uniform
from typing import List

from .base import OfferResult, SearchResult, VendorAdapter


class DigiKeyAdapter:
    name = "Digi-Key"
    supports_cad = False

    async def search(self, mpn: str) -> List[SearchResult]:
        await asyncio.sleep(0.05)
        return [
            SearchResult(
                mpn=mpn,
                manufacturer="Digi-Key Inc.",
                description=f"DK listing for {mpn}",
                offer=OfferResult(
                    vendor=self.name,
                    sku=f"DK-{mpn}",
                    unit_price=round(uniform(0.1, 3.0), 2),
                    stock=randint(100, 10000),
                    moq=1,
                ),
            )
        ]

    async def offer(self, mpn: str, quantity: int) -> OfferResult:
        await asyncio.sleep(0.05)
        discount = 0.9 if quantity > 100 else 1.0
        base_price = uniform(0.05, 1.5)
        return OfferResult(
            vendor=self.name,
            sku=f"DK-{mpn}",
            unit_price=round(base_price * discount, 2),
            stock=randint(500, 20000),
            moq=1,
            multiples=1,
            lead_time_days=randint(2, 14),
            shipping_cost=15.0 if quantity < 50 else 0.0,
        )

    async def quote(self, file_path: str, material: str, process: str, quantity: int) -> dict:
        raise NotImplementedError("Digi-Key does not provide CAD quoting APIs.")


Adapter: VendorAdapter = DigiKeyAdapter()

