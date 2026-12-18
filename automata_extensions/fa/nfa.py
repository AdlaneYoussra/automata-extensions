"""Classe etendue pour les automates finis non deterministes."""

from automata.fa.nfa import NFA

from .base import ExtendedFA
from .mixins.nfa import NFAMixin


class ExtendedNFA(NFAMixin, ExtendedFA, NFA):
    """AFN etendu, compatible avec les algorithmes communs d'analyse."""

