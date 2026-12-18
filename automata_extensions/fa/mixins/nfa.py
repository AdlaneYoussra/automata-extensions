"""Algorithmes de construction propres aux automates non deterministes."""

from __future__ import annotations

from collections import deque


class NFAMixin:
    """Operations pedagogiques sur les AFN et les transitions epsilon."""

    epsilon = ""

    @staticmethod
    def _is_nfa(automaton):
        return any(base.__name__ == "NFA" for base in type(automaton).__mro__)

    @classmethod
    def _as_extended_nfa(cls, automaton):
        from automata_extensions.fa import ExtendedNFA
        if cls._is_nfa(automaton):
            return ExtendedNFA(states=set(automaton.states), input_symbols=set(automaton.input_symbols),
                               transitions=automaton.transitions, initial_state=automaton.initial_state,
                               final_states=set(automaton.final_states))
        base = ExtendedNFA.from_dfa(automaton)
        return ExtendedNFA(states=set(base.states), input_symbols=set(base.input_symbols),
                           transitions=base.transitions, initial_state=base.initial_state,
                           final_states=set(base.final_states))

    @classmethod
    def _as_dfa(cls, automaton):
        if cls._is_nfa(automaton):
            if hasattr(automaton, "determinize"):
                return automaton.determinize()
            from automata.fa.dfa import DFA
            return DFA.from_nfa(automaton)
        return automaton

    @classmethod
    def from_regex(cls, regex, input_symbols=None):
        """Construit un AFN de Thompson depuis une expression reguliere."""
        from automata.fa.nfa import NFA
        base = NFA.from_regex(regex, input_symbols=input_symbols)
        return cls(states=set(base.states), input_symbols=set(base.input_symbols),
                   transitions={q: {a: set(ts) for a, ts in row.items()}
                                for q, row in base.transitions.items()},
                   initial_state=base.initial_state, final_states=set(base.final_states))

    def concatenate(self, other):
        """Construit la concatenation de deux langages regulars. O(|Q| + |E|)."""
        from automata_extensions.fa import ExtendedNFA
        other = self._as_extended_nfa(other)
        left = {q: ("L", q) for q in self.states}
        right = {q: ("R", q) for q in other.states}
        start = ("start", 0)
        states = set(left.values()) | set(right.values()) | {start}
        transitions = {q: {} for q in states}
        for mapping, automaton in ((left, self), (right, other)):
            for source, row in automaton.transitions.items():
                for symbol, targets in row.items():
                    transitions[mapping[source]].setdefault(symbol, set()).update(mapping[t] for t in targets)
        transitions[start][self.epsilon] = {left[self.initial_state]}
        for final in self.final_states:
            transitions[left[final]].setdefault(self.epsilon, set()).add(right[other.initial_state])
        alphabet = (set(self.input_symbols) | set(other.input_symbols)) - {self.epsilon}
        return ExtendedNFA(states=states, input_symbols=alphabet, transitions=transitions,
                           initial_state=start, final_states={right[q] for q in other.final_states})

    def kleene_star(self):
        """Construit l'etoile de Kleene du langage. O(|Q| + |E|)."""
        from automata_extensions.fa import ExtendedNFA
        mapping = {q: ("Q", q) for q in self.states}
        start = ("star", 0)
        states = set(mapping.values()) | {start}
        transitions = {q: {} for q in states}
        for source, row in self.transitions.items():
            for symbol, targets in row.items():
                transitions[mapping[source]][symbol] = {mapping[t] for t in targets}
        transitions[start][self.epsilon] = {mapping[self.initial_state]}
        for final in self.final_states:
            transitions[mapping[final]].setdefault(self.epsilon, set()).update({start, mapping[self.initial_state]})
        return ExtendedNFA(states=states, input_symbols=set(self.input_symbols) - {self.epsilon},
                           transitions=transitions, initial_state=start,
                           final_states={start} | {mapping[q] for q in self.final_states})

    def union_nfa(self, other):
        """Construit l'union de deux AFN par un nouvel etat initial."""
        from automata_extensions.fa import ExtendedNFA
        other = self._as_extended_nfa(other)
        left, right = {q: ("L", q) for q in self.states}, {q: ("R", q) for q in other.states}
        start = ("union", 0)
        states = set(left.values()) | set(right.values()) | {start}
        transitions = {q: {} for q in states}
        for mapping, automaton in ((left, self), (right, other)):
            for source, row in automaton.transitions.items():
                for symbol, targets in row.items():
                    transitions[mapping[source]][symbol] = {mapping[t] for t in targets}
        transitions[start][self.epsilon] = {left[self.initial_state], right[other.initial_state]}
        return ExtendedNFA(states=states, input_symbols=set(self.input_symbols) | set(other.input_symbols),
                           transitions=transitions, initial_state=start,
                           final_states={left[q] for q in self.final_states} | {right[q] for q in other.final_states})

    def union(self, other):
        """Alias de l'union de deux AFN."""
        return self.union_nfa(other)

    def shuffle(self, other):
        """Wrapper vers le produit shuffle natif de automata-lib."""
        from automata_extensions.fa import ExtendedNFA
        base = self.shuffle_product(self._as_extended_nfa(other))
        return ExtendedNFA(states=set(base.states), input_symbols=set(base.input_symbols),
                           transitions=base.transitions, initial_state=base.initial_state,
                           final_states=set(base.final_states))

    def intersection(self, other):
        """Construit l'intersection en determinisant les deux AFN."""
        return self.determinize().intersection(self._as_dfa(other))

    def difference(self, other):
        """Construit la difference en determinisant les deux AFN."""
        return self.determinize().difference(self._as_dfa(other))

    def is_language_equivalent(self, other):
        """Teste l'equivalence des langages de deux AFN."""
        return self.determinize().is_language_equivalent(self._as_dfa(other))

    def is_language_subset(self, other):
        """Teste l'inclusion de langages en determinisant les AFN."""
        return self.determinize().is_language_subset(self._as_dfa(other))

    def is_language_disjoint(self, other):
        """Teste si deux langages d'AFN sont disjoints."""
        return self.determinize().is_language_disjoint(self._as_dfa(other))

    def complement(self):
        """Construit le complement via la determinisation."""
        return self.determinize().complement()

    def is_universal(self):
        """Teste l'universalite via la determinisation."""
        return self.determinize().is_universal()

    def epsilon_closure(self, states):
        """Calcule la fermeture epsilon d'un etat ou d'un ensemble. O(|Q|+|E|)."""
        try:
            single_state = states in self.states
        except TypeError:
            single_state = False
        seeds = {states} if single_state else set(states)
        closure, stack = set(seeds), list(seeds)
        while stack:
            state = stack.pop()
            for target in self.transitions.get(state, {}).get(self.epsilon, ()):
                if target not in closure:
                    closure.add(target)
                    stack.append(target)
        return frozenset(closure)

    def remove_epsilon(self):
        """Elimine les transitions epsilon sans changer le langage. O(|Q|^2|Sigma|)."""
        closures = {q: self.epsilon_closure(q) for q in self.states}
        transitions, finals = {}, set()
        for state in self.states:
            row = {}
            if closures[state] & set(self.final_states):
                finals.add(state)
            for symbol in self.input_symbols - {self.epsilon}:
                targets = set()
                for q in closures[state]:
                    for target in self.transitions.get(q, {}).get(symbol, ()):
                        targets.update(closures[target])
                if targets:
                    row[symbol] = frozenset(targets)
            transitions[state] = row
        from automata_extensions.fa import ExtendedNFA
        return ExtendedNFA(states=set(self.states), input_symbols=set(self.input_symbols) - {self.epsilon},
                           transitions=transitions, initial_state=self.initial_state, final_states=finals)

    def determinize(self):
        """Construit le DFA des sous-ensembles accessibles. O(2^|Q|.|Sigma|)."""
        from automata_extensions.fa import ExtendedDFA
        start_subset = self.epsilon_closure(self.initial_state)
        subsets, ids, transitions, queue = {start_subset}, {start_subset: 0}, {}, deque([start_subset])
        while queue:
            subset = queue.popleft()
            source_id = ids[subset]
            transitions[source_id] = {}
            for symbol in self.input_symbols - {self.epsilon}:
                targets = set()
                for state in subset:
                    targets.update(self.transitions.get(state, {}).get(symbol, ()))
                target_subset = self.epsilon_closure(targets)
                if target_subset not in ids:
                    ids[target_subset] = len(ids)
                    subsets.add(target_subset)
                    queue.append(target_subset)
                transitions[source_id][symbol] = ids[target_subset]
        finals = {ids[s] for s in subsets if s & set(self.final_states)}
        return ExtendedDFA(states=set(ids.values()), input_symbols=set(self.input_symbols) - {self.epsilon},
                           transitions=transitions, initial_state=ids[start_subset], final_states=finals,
                           allow_partial=True)

    def reverse(self):
        """Construit un AFN reconnaissant le langage miroir. O(|Q| + |E|)."""
        from automata_extensions.fa import ExtendedNFA
        start = "__reverse_start__"
        while start in self.states:
            start += "_"
        states = set(self.states) | {start}
        transitions = {q: {} for q in states}
        for source, row in self.transitions.items():
            for symbol, targets in row.items():
                for target in targets:
                    transitions[target].setdefault(symbol, set()).add(source)
        if self.final_states:
            transitions[start][self.epsilon] = set(self.final_states)
        return ExtendedNFA(states=states, input_symbols=set(self.input_symbols),
                           transitions=transitions, initial_state=start,
                           final_states={self.initial_state})

    def accepts_word(self, word) -> bool:
        """Simule un AFN, en gerant les fermetures epsilon. O(|word|.|Q|^2)."""
        current = set(self.epsilon_closure(self.initial_state))
        for symbol in word:
            targets = set()
            for state in current:
                targets.update(self.transitions.get(state, {}).get(symbol, ()))
            current = set(self.epsilon_closure(targets))
        return bool(current & set(self.final_states))

