"""
Package automata_extensions.fa.

Fournit les classes etendues pour les automates finis.
"""

from .base import ExtendedFA
from .dfa import ExtendedDFA
from .nfa import ExtendedNFA
from .gnfa import ExtendedGNFA

__all__ = ["ExtendedFA", "ExtendedDFA", "ExtendedNFA", "ExtendedGNFA"]
