"""
Fort PriceCompare backend package.

This module exposes application factory helpers to ensure import side-effects
remain minimal. Individual modules should avoid executing blocking IO on import
to maintain compatibility with the FastAPI auto-reload and Celery worker.
"""

from .main import create_app

__all__ = ["create_app"]

