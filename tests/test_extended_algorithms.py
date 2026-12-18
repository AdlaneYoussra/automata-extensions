"""Tests des parcours, transformations, conversions et extensions AFN."""

from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.grammar import (
    ContextFreeGrammar,
    ContextSensitiveGrammar,
    RegularGrammar,
    UnrestrictedGrammar,
)
from automata_extensions.language import Language
from automata_extensions.regex import RegexAST


def make_dfa():
    return ExtendedDFA(
        states={"s", "a", "f", "dead"},
        input_symbols={"0", "1"},
        transitions={
            "s": {"0": "a", "1": "dead"},
            "a": {"0": "a", "1": "f"},
            "f": {"0": "f", "1": "f"},
            "dead": {"0": "dead", "1": "dead"},
        },
        initial_state="s",
        final_states={"f"},
    )


def test_dfs_bfs_and_accessibility():
    dfa = make_dfa()
    assert dfa.dfs_iterative() == dfa.dfs_recursive() == frozenset(dfa.states)
    assert dfa.bfs()[0] == "s"
    assert dfa.is_accessible("f")
    assert not dfa.is_accessible("unknown")
    assert dfa.reachable_from("a") == frozenset({"a", "f"})


def test_run_is_shared_by_dfa_and_nfa():
    dfa = ExtendedDFA.from_regex("a*b", {"a", "b"})
    nfa = ExtendedNFA.from_regex("a*b", {"a", "b"})
    assert dfa.run("aaab")
    assert not dfa.run("aba")
    assert nfa.run("aaab")
    assert not nfa.run("aba")


def test_trim_preserves_language_and_original():
    dfa = make_dfa()
    trimmed = dfa.trim()
    assert trimmed.states == frozenset({"s", "a", "f"})
    assert "dead" in dfa.states
    assert dfa.is_language_equivalent(trimmed)


def test_complete_complement_and_language_checks():
    partial = ExtendedDFA(
        states={"s"}, input_symbols={"a", "b"}, transitions={"s": {}},
        initial_state="s", final_states=set(), allow_partial=True,
    )
    assert not partial.is_complete()
    completed = partial.complete()
    assert completed.is_complete()
    assert completed.is_empty()
    assert completed.complement().is_universal()
    assert partial.is_language_subset(completed)


def test_products_compare_different_alphabets():
    only_a = ExtendedDFA.from_regex("a", {"a"})
    same_language = ExtendedDFA.from_regex("a", {"a", "b"})
    assert only_a.is_language_equivalent(same_language)
    assert only_a.is_language_subset(same_language)
    assert only_a.union(same_language).is_language_equivalent(only_a)
    assert only_a.difference(same_language).is_empty()


def test_cycles_finiteness_and_scc():
    dfa = make_dfa()
    assert dfa.has_cycle()
    assert dfa.has_cycle_from("a")
    assert dfa.strongly_connected_components()
    assert dfa.is_infinite()
    finite = ExtendedDFA(
        states={"s", "f"}, input_symbols={"a"},
        transitions={"s": {"a": "f"}, "f": {}}, initial_state="s", final_states={"f"},
        allow_partial=True,
    )
    assert finite.is_finite()


def test_product_relations_minimization_and_trace():
    dfa = make_dfa()
    same = dfa.copy()
    assert dfa.is_language_equivalent(same)
    assert dfa.is_language_disjoint(dfa.complement())
    product = dfa.intersection(same)
    assert product.is_language_equivalent(dfa)
    assert dfa.trace("001") == ("s", "a", "a", "f")
    minimal = dfa.minimize()
    assert minimal.is_minimal()
    assert dfa.is_language_equivalent(minimal)


def test_nfa_epsilon_determinization_reverse_and_regex():
    nfa = ExtendedNFA(
        states={"s", "m", "f"}, input_symbols={"a", "b"},
        transitions={"s": {"": {"m"}}, "m": {"a": {"m", "f"}}, "f": {"b": {"f"}}},
        initial_state="s", final_states={"f"},
    )
    assert nfa.epsilon_closure("s") == frozenset({"s", "m"})
    assert nfa.accepts_word("a")
    deterministic = nfa.determinize()
    assert deterministic.accepts_input("a")
    assert deterministic.is_complete()
    assert nfa.remove_epsilon().accepts_input("a")
    assert nfa.reverse().accepts_word("a")
    regex_nfa = ExtendedNFA.from_regex("a|b", input_symbols={"a", "b"})
    assert regex_nfa.accepts_word("a") and regex_nfa.accepts_word("b")
    assert not regex_nfa.accepts_word("ab")
    assert regex_nfa.union(regex_nfa).accepts_word("b")
    assert regex_nfa.concatenate(regex_nfa).accepts_word("ab")
    assert regex_nfa.kleene_star().accepts_word("")
    assert regex_nfa.shuffle(regex_nfa).accepts_word("ab")


def test_finiteness_ignores_epsilon_only_cycles():
    finite = ExtendedNFA(
        states={"s", "e", "f"}, input_symbols={"a"},
        transitions={"s": {"": {"e"}}, "e": {"": {"s"}, "a": {"f"}}},
        initial_state="s", final_states={"f"},
    )
    assert finite.is_finite()
    infinite = ExtendedNFA(
        states={"s", "e"}, input_symbols={"a"},
        transitions={"s": {"": {"e"}}, "e": {"a": {"s"}}},
        initial_state="s", final_states={"e"},
    )
    assert infinite.is_infinite()


def test_additional_numbered_pdf_algorithms():
    dfa = make_dfa()
    assert dfa.is_coaccessible("s")
    assert dfa.predecessors("f") == frozenset({"a", "f"})
    induced = dfa.induced_subautomaton({"s", "a"})
    assert induced.states == frozenset({"s", "a"})
    assert dfa.is_deterministic()
    assert not dfa.is_empty()
    assert not dfa.is_prefix_closed()
    assert dfa.largest_prefix_closed_sublanguage().is_empty()
    assert dfa.distinguishable_pairs()
    assert dfa.equivalence_classes()
    assert dfa.to_brzozowski_minimal().is_minimal()
    assert dfa.is_language_equivalent(dfa.to_brzozowski_minimal())

    left = dfa.left_quotient("0")
    right = dfa.right_quotient("1")
    assert left.accepts_input("1") and not left.accepts_input("")
    assert right.accepts_input("0") and not right.accepts_input("")

    prefix = ExtendedDFA(
        states={"s", "f", "dead"}, input_symbols={"a"},
        transitions={"s": {"a": "f"}, "f": {"a": "dead"}, "dead": {"a": "dead"}},
        initial_state="s", final_states={"s", "f"},
    )
    assert prefix.is_prefix_closed()
    assert prefix.largest_prefix_closed_sublanguage().is_prefix_closed()

    merged = ExtendedDFA(
        states={"s", "t"}, input_symbols={"a"},
        transitions={"s": {"a": "t"}, "t": {"a": "t"}},
        initial_state="s", final_states={"s", "t"},
    ).morphism({"s": "x", "t": "x"})
    assert merged.states == frozenset({"x"})
    one_state = ExtendedDFA(
        states={"q"}, input_symbols={"a"}, transitions={"q": {"a": "q"}},
        initial_state="q", final_states={"q"},
    )
    assert one_state.transition_monoid() == frozenset({("q",)})
    assert one_state.syntactic_monoid() == frozenset({(0,)})
    assert one_state.to_residual_automaton().is_language_equivalent(one_state)


def test_products_of_languages_and_exports():
    dfa = make_dfa()
    assert dfa.to_dot().startswith("digraph Automaton")
    assert "tikzpicture" in dfa.tikz()
    assert dfa.to_regex()
    assert dfa.to_right_grammar()["start"] == "s"
    assert dfa.reverse().accepts_word("100") == dfa.accepts_input("001")


def test_isomorphism_includes_unreachable_states():
    left = ExtendedDFA(
        states={"s", "f", "u"}, input_symbols={"a"},
        transitions={"s": {"a": "f"}, "f": {"a": "f"}, "u": {"a": "u"}},
        initial_state="s", final_states={"f"},
    )
    right = ExtendedDFA(
        states={1, 2, 3}, input_symbols={"a"},
        transitions={1: {"a": 2}, 2: {"a": 2}, 3: {"a": 3}},
        initial_state=1, final_states={2},
    )
    assert left.is_isomorphic(right)


def test_grammar_equations_morphism_and_monoids():
    dfa = ExtendedDFA(
        states={"s", "f"}, input_symbols={"a"},
        transitions={"s": {"a": "f"}, "f": {"a": "f"}},
        initial_state="s", final_states={"f"},
    )
    right = dfa.to_right_grammar()
    from_right = ExtendedNFA.from_right_grammar(right)
    left = dfa.to_left_grammar()
    from_left = ExtendedNFA.from_left_grammar(left)
    assert from_right.accepts_word("a") and from_right.accepts_word("aa")
    assert from_left.accepts_word("a") and from_left.accepts_word("aa")
    assert dfa.derivation_tree("aaa")["nonterminal"] == "s"
    assert dfa.to_regex_arden()
    assert ExtendedDFA.from_regex(dfa.to_regex_arden(), input_symbols={"a"}).is_language_equivalent(dfa)
    derivative = ExtendedDFA.derivative("ab*", "a", {"a", "b"})
    assert ExtendedDFA.from_regex(derivative, input_symbols={"a", "b"}).is_language_equivalent(
        ExtendedDFA.from_regex("b*", input_symbols={"a", "b"})
    )
    assert ExtendedDFA.solve_arden_equation("a", "b") == "a*b"
    equations = {
        "X": {"coefficients": {"Y": "a"}, "constant": "b"},
        "Y": {"coefficients": {"X": "c"}, "constant": "d"},
    }
    solved = ExtendedDFA.solve_language_equations(equations, "X")
    assert ExtendedDFA.from_regex(solved, {"a", "b", "c", "d"}).is_language_equivalent(
        ExtendedDFA.from_regex("(ac)*(b|ad)", {"a", "b", "c", "d"})
    )
    assert dfa.is_language_equivalent(dfa.morphism({"s": "s", "f": "f"}))
    assert dfa.transition_monoid()
    assert dfa.syntactic_monoid()


def test_level_2_and_3_regressions_found_during_audit():
    # Les resultats AFN des concatenations doivent pouvoir etre compares a un DFA.
    concatenated = ExtendedDFA.from_regex("a", {"a", "b"}).concatenate(
        ExtendedDFA.from_regex("b", {"a", "b"})
    )
    assert concatenated.is_language_equivalent(ExtendedDFA.from_regex("ab", {"a", "b"}))

    # L'etoile doit englober toute une concatenation (ac)*, pas seulement c*.
    from automata_extensions.fa.equations import solve_system
    equations = {
        "X": {"coefficients": {"Y": "a"}, "constant": "b"},
        "Y": {"coefficients": {"X": "c"}, "constant": "d"},
    }
    solution = solve_system(equations, "X")
    actual = ExtendedNFA.from_regex(solution, {"a", "b", "c", "d"})
    expected = ExtendedNFA.from_regex("(ac)*(b|ad)", {"a", "b", "c", "d"})
    assert actual.is_language_equivalent(expected)


def test_regex_ast_positions_and_direct_derivative_dfa():
    ast = RegexAST("(a|b)*abb", {"a", "b"})
    direct = ast.to_dfa()
    library = ExtendedDFA.from_regex("(a|b)*abb", {"a", "b"})
    assert direct.is_language_equivalent(library)
    assert ExtendedDFA.from_regex_ast("(a|b)*abb", {"a", "b"}).is_language_equivalent(library)
    assert direct.accepts_input("abb") and not direct.accepts_input("aba")
    assert RegexAST("a*").nullable()
    sequence = RegexAST("ab")
    assert sequence.firstpos() == frozenset({1})
    assert sequence.followpos()[1] == frozenset({2})


def test_regular_and_context_free_grammar_support():
    dfa = ExtendedDFA.from_regex("a*b", {"a", "b"})
    regular = RegularGrammar.from_automaton(dfa)
    assert regular.to_nfa().is_language_equivalent(dfa.to_nfa())

    grammar = ContextFreeGrammar("S", {"S": [("a", "S", "b"), ()]})
    assert grammar.parse("aabb")
    assert not grammar.parse("aab")
    assert grammar.leftmost_derivation("aabb")[-1] == tuple("aabb")
    assert grammar.rightmost_derivation("aabb")[-1] == tuple("aabb")
    assert grammar.parse_tree("aabb").to_dot().startswith("digraph ParseTree")
    pda = grammar.to_npda()
    assert pda.accepts_input("aabb")
    assert not pda.accepts_input("aab")

    contextual = ContextSensitiveGrammar("S", {"S": [("a", "S", "b"), ("a", "b")]})
    assert contextual.parse("aabb")
    assert not contextual.parse("aab")
    unrestricted = UnrestrictedGrammar("S", {"S": [("a", "S"), ("b",)]})
    assert {"b", "ab", "aab"} <= unrestricted.generate(max_steps=3)


def test_html_animation_is_self_contained():
    html = make_dfa().animate_html("001")
    assert "type=\"range\"" in html
    assert "etats actifs" in html
    assert 'this.textContent="Lire l\'animation"' in html
    assert "<script" in html


def test_regular_language_facade():
    a = Language.from_regex("a*")
    b = Language.from_regex("b")
    assert a.enumerate(2) == frozenset({"", "a", "aa"})
    assert a.concatenate(b).accepts("aab")
    assert a.union(b).accepts("b")
    assert a.star().accepts("aaa")
    assert a.reverse().is_equivalent_to(a)
    assert a.intersection(b).is_empty()
    assert a.to_cfg().parse("aa")
