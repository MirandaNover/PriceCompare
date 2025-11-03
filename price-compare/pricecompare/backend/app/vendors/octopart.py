"""Octopart vendor integration (mock implementation)."""

from __future__ import annotations

import asyncio
from random import randint, uniform
from typing import List

from .base import OfferResult, SearchResult, VendorAdapter


class OctopartAdapter:
    """Lightweight mock of Octopart's aggregated catalog."""

    name = "Octopart"
    supports_cad = False

    async def search(self, mpn: str) -> List[SearchResult]:
        await asyncio.sleep(0.05)
        return [
            SearchResult(
                mpn=mpn,
                manufacturer="Generic Manufacturer",
                description=f"Mock description for {mpn}",
                offer=OfferResult(
                    vendor=self.name,
                    sku=f"OCTO-{mpn}",
                    unit_price=round(uniform(0.5, 5.0), 2),
                    stock=randint(10, 1000),
                    moq=1,
                ),
            )
        ]

    async def offer(self, mpn: str, quantity: int) -> OfferResult:
        await asyncio.sleep(0.05)
        base_price = uniform(0.3, 2.5)
        unit_price = max(base_price * (0.95 if quantity > 50 else 1), 0.05)
        return OfferResult(
            vendor=self.name,
            sku=f"OCTO-{mpn}",
            unit_price=round(unit_price, 2),
            stock=randint(50, 5000),
            moq=1,
            multiples=1,
            lead_time_days=randint(2, 7),
        )

    async def quote(self, file_path: str, material: str, process: str, quantity: int) -> dict:
        raise NotImplementedError("Octopart does not support CAD quoting.")


Adapter: VendorAdapter = OctopartAdapter()

