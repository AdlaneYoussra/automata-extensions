"""Surcouche typee du GNFA natif, utilisee pour les conversions en regex."""

from automata.fa.gnfa import GNFA


class ExtendedGNFA(GNFA):
    """GNFA de conversion dont la classe concrete reste dans l'extension."""
