"""Abstract vendor integration interfaces."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Protocol


class VendorError(RuntimeError):
    """Raised when a vendor adapter cannot satisfy a request."""


@dataclass
class OfferResult:
    """Normalized representation of a vendor offer."""

    vendor: str
    sku: Optional[str]
    unit_price: float
    currency: str = "USD"
    moq: int = 1
    multiples: int = 1
    stock: Optional[int] = None
    lead_time_days: Optional[int] = None
    shipping_cost: float = 0.0
    landed_cost: Optional[float] = None
    metadata: Dict[str, Any] | None = None


@dataclass
class SearchResult:
    """Normalized representation of a search result."""

    mpn: str
    manufacturer: Optional[str]
    description: Optional[str]
    offer: Optional[OfferResult] = None
    metadata: Dict[str, Any] | None = None


class VendorAdapter(Protocol):
    """Interface for vendor integrations."""

    name: str
    supports_cad: bool = False

    async def search(self, mpn: str) -> List[SearchResult]:
        """Search a part number across vendor catalogue."""

    async def offer(self, mpn: str, quantity: int) -> OfferResult:
        """Return a priced offer for the requested part."""

    async def quote(
        self, file_path: str, material: str, process: str, quantity: int
    ) -> Dict[str, Any]:
        """Return a CAD quote response. Default implementation is unsupported."""


class Registry:
    """Container for adapters, enabling fan-out requests."""

    def __init__(self, adapters: List[VendorAdapter]) -> None:
        self._adapters = {adapter.name: adapter for adapter in adapters}

    def get(self, name: str) -> VendorAdapter:
        if name not in self._adapters:
            raise VendorError(f"Vendor '{name}' is not configured")
        return self._adapters[name]

    def all(self) -> List[VendorAdapter]:
        return list(self._adapters.values())

    async def fanout_offer(self, mpn: str, quantity: int) -> List[OfferResult]:
        """Query all vendors concurrently for offers."""

        tasks = [
            asyncio.create_task(adapter.offer(mpn, quantity)) for adapter in self._adapters.values()
        ]
        results: List[OfferResult] = []
        for task in tasks:
            try:
                results.append(await task)
            except Exception as exc:  # noqa: BLE001 - capture per vendor errors
                # TODO: surface vendor specific errors via monitoring
                print(f"Vendor offer failed: {exc}")
        return results

    async def fanout_search(self, mpn: str) -> List[SearchResult]:
        """Perform concurrent part search across vendors."""

        tasks = [
            asyncio.create_task(adapter.search(mpn)) for adapter in self._adapters.values()
        ]
        results: List[SearchResult] = []
        for task in tasks:
            try:
                results.extend(await task)
            except Exception as exc:  # noqa: BLE001
                print(f"Vendor search failed: {exc}")
        return results

