"""Vendor registry for Fort PriceCompare."""

from functools import lru_cache
from typing import List

from .base import Registry, VendorAdapter
from .digikey import Adapter as DigiKeyAdapter
from .mouser import Adapter as MouserAdapter
from .octopart import Adapter as OctopartAdapter
from .fictiv import Adapter as FictivAdapter
from .hubs import Adapter as HubsAdapter
from .protolabs import Adapter as ProtolabsAdapter
from .sendcutsend import Adapter as SendCutSendAdapter
from .xometry import Adapter as XometryAdapter


@lru_cache(maxsize=1)
def get_vendor_registry() -> Registry:
    """Return a singleton registry with all vendor integrations."""

    return Registry(
        adapters=[
            OctopartAdapter,
            MouserAdapter,
            DigiKeyAdapter,
            SendCutSendAdapter,
            XometryAdapter,
            ProtolabsAdapter,
            FictivAdapter,
            HubsAdapter,
        ]
    )


def list_cad_vendors() -> List[VendorAdapter]:
    """Return vendors that support CAD quoting."""

    return [adapter for adapter in get_vendor_registry().all() if adapter.supports_cad]


__all__ = ["get_vendor_registry", "list_cad_vendors"]
