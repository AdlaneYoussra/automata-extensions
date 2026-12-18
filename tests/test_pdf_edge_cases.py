"""Cas limites explicites issus des consignes detaillees du projet."""

import importlib.util
import shutil

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.grammar import ContextFreeGrammar


def test_empty_language_automaton_and_empty_alphabet():
    empty = ExtendedDFA(
        states={"q"}, input_symbols={"a"}, transitions={"q": {}},
        initial_state="q", final_states=set(), allow_partial=True,
    )
    assert empty.is_empty()
    assert empty.is_finite()
    assert empty.complete().is_complete()
    assert empty.complement().is_universal()
    assert empty.minimize().is_language_equivalent(empty)

    epsilon_only = ExtendedDFA(
        states={"q"}, input_symbols=set(), transitions={"q": {}},
        initial_state="q", final_states={"q"},
    )
    assert epsilon_only.run("")
    assert epsilon_only.is_universal()
    assert epsilon_only.is_finite()
    assert epsilon_only.is_minimal()


def test_single_accepting_sink_is_universal_prefix_closed_and_infinite():
    automaton = ExtendedDFA(
        states={"q"}, input_symbols={"a", "b"},
        transitions={"q": {"a": "q", "b": "q"}},
        initial_state="q", final_states={"q"},
    )
    assert automaton.is_universal()
    assert automaton.is_prefix_closed()
    assert automaton.is_infinite()
    assert automaton.is_minimal()


def test_inaccessible_component_does_not_change_language_finiteness():
    automaton = ExtendedDFA(
        states={"start", "final", "island"}, input_symbols={"a"},
        transitions={"start": {"a": "final"}, "final": {}, "island": {"a": "island"}},
        initial_state="start", final_states={"final"}, allow_partial=True,
    )
    assert automaton.accessible_states() == frozenset({"start", "final"})
    assert automaton.strongly_connected_components()
    assert not automaton.has_cycle_from("start")
    assert automaton.has_cycle_from("island")
    assert automaton.has_cycle()
    assert automaton.is_finite()
    assert automaton.trim().states == frozenset({"start", "final"})


def test_empty_and_singleton_graph_traversals_and_predecessors():
    automaton = ExtendedDFA(
        states={"q"}, input_symbols={"a"}, transitions={"q": {"a": "q"}},
        initial_state="q", final_states={"q"},
    )
    assert automaton.dfs_iterative() == frozenset({"q"})
    assert automaton.dfs_recursive() == frozenset({"q"})
    assert automaton.bfs() == ("q",)
    assert automaton.predecessors("q") == frozenset({"q"})
    assert automaton.reachable_from("q") == frozenset({"q"})
    with pytest.raises(ValueError):
        automaton.bfs("unknown")


def test_sink_completion_keeps_original_and_uses_fresh_sink():
    automaton = ExtendedDFA(
        states={"q", "__sink__"}, input_symbols={"a", "b"},
        transitions={"q": {"a": "q"}, "__sink__": {"a": "__sink__", "b": "__sink__"}},
        initial_state="q", final_states={"q"}, allow_partial=True,
    )
    complete = automaton.complete()
    assert complete.is_complete()
    assert complete.states > automaton.states
    assert automaton.transitions["q"] == {"a": "q"}
    assert automaton.is_language_equivalent(complete)


def test_quotients_handle_epsilon_and_out_of_alphabet_symbols():
    language = ExtendedDFA.from_regex("a*b", {"a", "b"})
    assert language.left_quotient("").is_language_equivalent(language)
    assert language.left_quotient("aa").accepts_input("b")
    assert language.right_quotient("").is_language_equivalent(language)
    assert language.right_quotient("b").accepts_input("")
    assert language.left_quotient("x").is_empty()
    assert language.right_quotient("x").is_empty()


def test_nfa_epsilon_cycles_and_empty_closure():
    nfa = ExtendedNFA(
        states={"s", "e", "f"}, input_symbols={"a"},
        transitions={"s": {"": {"e"}}, "e": {"": {"s"}, "a": {"f"}}},
        initial_state="s", final_states={"f"},
    )
    assert nfa.epsilon_closure(set()) == frozenset()
    assert nfa.remove_epsilon().accepts_word("a")
    assert nfa.reverse().accepts_word("a")
    assert nfa.determinize().accepts_input("a")
    assert nfa.is_finite()


def test_deterministic_shaped_nfa_is_not_used_as_a_dfa_by_product_apis():
    nfa = ExtendedNFA(
        states={"s"}, input_symbols={"a"}, transitions={"s": {"a": {"s"}}},
        initial_state="s", final_states={"s"},
    )
    assert nfa.is_deterministic()
    with pytest.raises(TypeError):
        nfa.product(nfa)


def test_morphism_rejects_a_mapping_that_breaks_transitions():
    automaton = ExtendedDFA(
        states={"s", "f"}, input_symbols={"a", "b"},
        transitions={"s": {"a": "f", "b": "s"}, "f": {"a": "f", "b": "f"}},
        initial_state="s", final_states={"f"},
    )
    with pytest.raises(ValueError):
        automaton.morphism({"s": "x", "f": "x"})
    with pytest.raises(ValueError):
        automaton.morphism({"s": "x"})


def test_context_free_parse_handles_epsilon_and_left_recursion():
    balanced = ContextFreeGrammar("S", {"S": [("a", "S", "b"), ()]})
    assert balanced.parse("")
    assert balanced.parse_tree("").production == ()

    left_recursive = ContextFreeGrammar("S", {"S": [("S", "a"), ("b",)]})
    assert left_recursive.parse("baaa")
    assert left_recursive.leftmost_derivation("baaa")[-1] == tuple("baaa")


def test_visual_exports_and_special_character_escaping():
    automaton = ExtendedDFA(
        states={"q_0", "q%1"}, input_symbols={"a&"},
        transitions={"q_0": {"a&": "q%1"}, "q%1": {"a&": "q%1"}},
        initial_state="q_0", final_states={"q%1"},
    )
    assert automaton.dot() == automaton.to_dot()
    assert r"q\_0" in automaton.tikz()
    assert r"q\%1" in automaton.tikz()

    if importlib.util.find_spec("graphviz") is None:
        with pytest.raises(RuntimeError, match="extra visuel"):
            automaton.graph()
    else:
        assert automaton.graph().source.startswith("digraph Automaton")

    if shutil.which("dot") or __import__("pathlib").Path(
        r"C:\Program Files\Graphviz\bin\dot.exe"
    ).is_file():
        assert automaton.svg().startswith(b"<?xml")
        assert automaton.pdf().startswith(b"%PDF")
        assert automaton.png().startswith(b"\x89PNG")


def test_common_dfa_algorithms_on_empty_single_sink_and_disconnected_cases():
    cases = [
        ExtendedDFA(
            states={"s", "f", "dead"}, input_symbols={"a", "b"},
            transitions={"s": {"a": "f", "b": "dead"},
                         "f": {"a": "f", "b": "dead"},
                         "dead": {"a": "dead", "b": "dead"}},
            initial_state="s", final_states={"f"},
        ),
        ExtendedDFA(
            states={"q"}, input_symbols={"a"}, transitions={"q": {}},
            initial_state="q", final_states=set(), allow_partial=True,
        ),
        ExtendedDFA(
            states={"q"}, input_symbols=set(), transitions={"q": {}},
            initial_state="q", final_states={"q"},
        ),
        ExtendedDFA(
            states={"s", "f", "island"}, input_symbols={"a", "b"},
            transitions={"s": {"a": "f"}, "f": {"a": "f"},
                         "island": {"b": "island"}},
            initial_state="s", final_states={"f"}, allow_partial=True,
        ),
    ]
    for dfa in cases:
        assert dfa.dfs_iterative() == dfa.dfs_recursive()
        assert dfa.bfs()[0] == dfa.initial_state
        assert dfa.is_accessible(dfa.initial_state)
        assert dfa.is_coaccessible(dfa.initial_state) == (
            dfa.initial_state in dfa.coaccessible_states()
        )
        assert dfa.useful_states() == dfa.accessible_states() & dfa.coaccessible_states()
        assert dfa.is_trim() == (dfa.useful_states() == frozenset(dfa.states))
        assert dfa.is_empty() == (not bool(dfa.accessible_states() & dfa.final_states))
        assert dfa.is_finite() == (not dfa.is_infinite())
        assert dfa.run("") == (dfa.initial_state in dfa.final_states)
        assert dfa.trace("") == (dfa.initial_state,)
        assert dfa.reachable_from(dfa.initial_state) == dfa.accessible_states()
        assert dfa.predecessors(dfa.initial_state) <= dfa.states
        assert dfa.induced_subautomaton({dfa.initial_state}).initial_state == dfa.initial_state
        assert dfa.is_deterministic()
        assert dfa.is_isomorphic(dfa.copy())
        assert dfa.product(dfa.copy()).is_language_equivalent(dfa)
        assert dfa.is_language_subset(dfa.copy())
        assert dfa.is_language_equivalent(dfa.copy())
        assert dfa.is_language_disjoint(dfa.complement())
        assert dfa.intersection(dfa).is_language_equivalent(dfa)
        assert dfa.union(dfa).is_language_equivalent(dfa)
        assert dfa.difference(dfa).is_empty()
        assert dfa.complete().is_complete()
        assert dfa.complement().complement().is_language_equivalent(dfa)
        assert dfa.minimize().is_language_equivalent(dfa)
        assert dfa.to_brzozowski_minimal().is_language_equivalent(dfa)
        assert dfa.to_residual_automaton().is_language_equivalent(dfa)
        assert dfa.equivalence_classes()
        assert isinstance(dfa.distinguishable_pairs(), frozenset)
        assert dfa.is_prefix_closed() in {True, False}
        assert dfa.largest_prefix_closed_sublanguage().is_prefix_closed()
        assert dfa.to_regex() is None or isinstance(dfa.to_regex(), str)
        assert dfa.to_regex_arden() is None or isinstance(dfa.to_regex_arden(), str)
        assert dfa.to_dot() == dfa.dot()
        assert "tikzpicture" in dfa.tikz()
        assert dfa.transition_monoid()
        assert dfa.syntactic_monoid()


def test_nfa_algorithms_on_empty_singleton_and_epsilon_variants():
    cases = [
        ExtendedNFA(
            states={"q"}, input_symbols={"a"}, transitions={"q": {"a": {"q"}}},
            initial_state="q", final_states={"q"},
        ),
        ExtendedNFA(
            states={"q"}, input_symbols={"a"}, transitions={"q": {}},
            initial_state="q", final_states=set(),
        ),
        ExtendedNFA(
            states={"s", "e", "f"}, input_symbols={"a"},
            transitions={"s": {"": {"e"}}, "e": {"": {"s"}, "a": {"f"}}},
            initial_state="s", final_states={"f"},
        ),
    ]
    for nfa in cases:
        assert nfa.accepts_word("") == (bool(nfa.epsilon_closure(nfa.initial_state) & nfa.final_states))
        assert nfa.epsilon_closure(nfa.initial_state)
        assert nfa.remove_epsilon().is_language_equivalent(nfa)
        assert nfa.is_language_equivalent(nfa.determinize())
        assert nfa.reverse().reverse().is_language_equivalent(nfa)
        assert nfa.complement().complement().is_language_equivalent(nfa.determinize())
        assert nfa.is_language_equivalent(nfa.copy())
        assert nfa.is_language_subset(nfa.copy())
        assert nfa.is_language_disjoint(nfa.complement())
        assert nfa.is_language_equivalent(nfa.intersection(nfa))
        assert nfa.difference(nfa).is_empty()
        assert nfa.union(nfa).is_language_equivalent(nfa)
        assert nfa.concatenate(nfa).accepts_word("") == nfa.accepts_word("")
        assert nfa.kleene_star().accepts_word("")
        shuffled = nfa.shuffle(nfa)
        assert shuffled.is_empty() == nfa.is_empty()
        assert nfa.is_universal() == nfa.determinize().is_universal()
