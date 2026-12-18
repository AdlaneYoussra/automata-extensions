"""
Classe de base ExtendedFA.

Combine les mixins d'extension avec la classe FA de automata-lib
pour fournir une version enrichie des automates finis.

Aucune modification n'est apportee a automata-lib : tout passe
par l'heredite multiple.
"""

from __future__ import annotations

from automata.fa.fa import FA

from .mixins.analyse import AnalyseMixin
from .mixins.conversions import ConversionMixin
from .mixins.visualisation import VisualisationMixin


class ExtendedFA(AnalyseMixin, ConversionMixin, VisualisationMixin, FA):
    """
    Automate fini etendu.

    Herite de :
        - AnalyseMixin : algorithmes d'analyse structurelle
        - FA : classe de base de automata-lib
    """

    pass
