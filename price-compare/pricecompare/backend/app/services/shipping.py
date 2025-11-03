"""Shipping heuristics for landed cost calculations."""

from __future__ import annotations

from typing import Literal


def estimate_shipping_cost(vendor: str, speed: Literal["standard", "express"] = "standard") -> float:
    """
    Return a naive shipping cost estimator.

    TODO: Replace with real carrier rating integrations.
    """

    speed_multiplier = 1.5 if speed == "express" else 1.0
    base = {
        "Mouser": 12.0,
        "Digi-Key": 15.0,
        "Octopart": 10.0,
        "SendCutSend": 9.99,
        "Xometry": 25.0,
    }.get(vendor, 20.0)
    return round(base * speed_multiplier, 2)

