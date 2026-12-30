"""PhalloPy — a parody-physics toy model of volume and elevation over time.

Not a medical device, not medical advice, not peer-reviewed medicine.
See README.md and docs/research.md for the real literature behind the toy.
"""
from .model import Params, simulate, summary

__all__ = ["Params", "simulate", "summary"]
__version__ = "0.1.0"
