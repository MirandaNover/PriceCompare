"""Mouser vendor adapter (mock)."""

from __future__ import annotations

import asyncio
from random import randint, uniform
from typing import List

from .base import OfferResult, SearchResult, VendorAdapter


class MouserAdapter:
    name = "Mouser"
    supports_cad = False

    async def search(self, mpn: str) -> List[SearchResult]:
        await asyncio.sleep(0.05)
        return [
            SearchResult(
                mpn=mpn,
                manufacturer="Mouser Components",
                description=f"Mouser stocked component {mpn}",
                offer=OfferResult(
                    vendor=self.name,
                    sku=f"M-{mpn}",
                    unit_price=round(uniform(0.2, 4.0), 2),
                    stock=randint(5, 500),
                    moq=5,
                    multiples=5,
                ),
            )
        ]

    async def offer(self, mpn: str, quantity: int) -> OfferResult:
        await asyncio.sleep(0.05)
        unit_price = round(uniform(0.2, 1.5), 2)
        moq = 5
        multiples = 5
        if quantity < moq:
            quantity = moq
        return OfferResult(
            vendor=self.name,
            sku=f"M-{mpn}",
            unit_price=unit_price,
            moq=moq,
            multiples=multiples,
            stock=randint(10, 1000),
            lead_time_days=randint(1, 10),
            shipping_cost=12.0,
        )

    async def quote(self, file_path: str, material: str, process: str, quantity: int) -> dict:
        raise NotImplementedError("Mouser does not support CAD quoting.")


Adapter: VendorAdapter = MouserAdapter()

