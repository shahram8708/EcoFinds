"""
EcoFinds package initialisation.

This package exposes the ``create_app`` factory so that the
application can be created by external code or WSGI servers.
"""

from .app import create_app  # noqa: F401