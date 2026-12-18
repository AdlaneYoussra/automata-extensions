"""
Tests des algorithmes d'analyse sur ExtendedDFA.
"""

import pytest

from automata_extensions.fa import ExtendedDFA


def make_simple_dfa():
    """DFA classique a 3 etats, tous utiles."""
    return ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a', 'b'},
        transitions={
            'q0': {'a': 'q1', 'b': 'q0'},
            'q1': {'a': 'q1', 'b': 'q2'},
            'q2': {'a': 'q2', 'b': 'q2'},
        },
        initial_state='q0',
        final_states={'q2'},
    )


def test_accessible_states_nominal():
    dfa = make_simple_dfa()
    assert dfa.accessible_states() == frozenset({'q0', 'q1', 'q2'})


def test_coaccessible_states_nominal():
    dfa = make_simple_dfa()
    assert dfa.coaccessible_states() == frozenset({'q0', 'q1', 'q2'})


def test_useful_states_nominal():
    dfa = make_simple_dfa()
    assert dfa.useful_states() == frozenset({'q0', 'q1', 'q2'})


def test_is_trim_true():
    dfa = make_simple_dfa()
    assert dfa.is_trim() is True


def test_accessible_states_with_unreachable():
    """DFA avec un etat inaccessible."""
    dfa = ExtendedDFA(
        states={'q0', 'q1', 'q2'},
        input_symbols={'a'},
        transitions={
            'q0': {'a': 'q1'},
            'q1': {'a': 'q1'},
            'q2': {'a': 'q2'},
        },
        initial_state='q0',
        final_states={'q1'},
    )
    assert dfa.accessible_states() == frozenset({'q0', 'q1'})
    assert dfa.is_trim() is False


def test_single_state_dfa():
    """DFA reduit a un seul etat."""
    dfa = ExtendedDFA(
        states={'q0'},
        input_symbols={'a'},
        transitions={'q0': {'a': 'q0'}},
        initial_state='q0',
        final_states={'q0'},
    )
    assert dfa.accessible_states() == frozenset({'q0'})
    assert dfa.coaccessible_states() == frozenset({'q0'})
    assert dfa.is_trim() is True