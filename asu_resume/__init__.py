"""Render a TOML resume as an editable Word document."""

from .config import load
from .render import render

__all__ = ["load", "render"]
