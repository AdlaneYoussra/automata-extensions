"""
Classe ExtendedDFA.

Version etendue de DFA (automata-lib) integrant les mixins
d'extension.
"""

from __future__ import annotations

from automata.fa.dfa import DFA

from .base import ExtendedFA


class ExtendedDFA(ExtendedFA, DFA):
    """
    DFA etendu.

    Combine ExtendedFA (analyse, conversions, ...) et DFA
    (implementation de automata-lib).

    Exemple
    -------
    >>> from automata_extensions.fa import ExtendedDFA
    >>> dfa = ExtendedDFA(
    ...     states={'q0', 'q1', 'q2'},
    ...     input_symbols={'a', 'b'},
    ...     transitions={
    ...         'q0': {'a': 'q1'},
    ...         'q1': {'b': 'q2'},
    ...         'q2': {'a': 'q2'},
    ...     },
    ...     initial_state='q0',
    ...     final_states={'q2'},
    ... )
    >>> dfa.accessible_states() == frozenset({'q0', 'q1', 'q2'})
    True
    """

    pass