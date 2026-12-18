"""Algorithmes pedagogiques d'analyse et de transformation des automates finis."""

from __future__ import annotations

from collections import deque
from typing import Any, FrozenSet, Iterable, Set


class AnalyseMixin:
    """Methodes communes aux automates finis de ``automata-lib``.

    Les parcours acceptent les transitions DFA (une cible) et NFA (plusieurs
    cibles). Les transformations construisent un nouvel automate.
    """

    def _targets(self, value: Any) -> tuple:
        if value is None:
            return ()
        is_nfa = any(base.__name__ == "NFA" for base in type(self).__mro__)
        if is_nfa and isinstance(value, (set, frozenset, list, tuple)):
            return tuple(value)
        return (value,)

    def _successors(self, state: Any) -> Set:
        result = set()
        for targets in self.transitions.get(state, {}).values():
            result.update(self._targets(targets))
        return result

    def _new_automaton(self, states, transitions, initial_state=None,
                       final_states=None, input_symbols=None):
        """Construit une instance de la meme classe sans modifier ``self``."""
        parameters = dict(
            states=set(states),
            input_symbols=set(self.input_symbols if input_symbols is None else input_symbols),
            transitions={q: dict(row) for q, row in transitions.items()},
            initial_state=self.initial_state if initial_state is None else initial_state,
            final_states=set(self.final_states if final_states is None else final_states),
        )
        try:
            return type(self)(**parameters, allow_partial=True)
        except TypeError:
            return type(self)(**parameters)

    def dfs_iterative(self, start_state=None) -> FrozenSet:
        """Parcourt en profondeur avec une pile. Complexite : O(|Q| + |E|)."""
        start = self.initial_state if start_state is None else start_state
        if start not in self.states:
            raise ValueError(f"Etat inconnu : {start!r}")
        seen, stack = set(), [start]
        while stack:
            state = stack.pop()
            if state in seen:
                continue
            seen.add(state)
            stack.extend(self._successors(state) - seen)
        return frozenset(seen)

    def dfs_recursive(self, start_state=None) -> FrozenSet:
        """Parcourt en profondeur par recursion. Complexite : O(|Q| + |E|)."""
        start = self.initial_state if start_state is None else start_state
        if start not in self.states:
            raise ValueError(f"Etat inconnu : {start!r}")
        seen = set()

        def visit(state):
            if state in seen:
                return
            seen.add(state)
            for target in self._successors(state):
                visit(target)

        visit(start)
        return frozenset(seen)

    def bfs(self, start_state=None) -> tuple:
        """Retourne l'ordre de visite en largeur. Complexite : O(|Q| + |E|)."""
        start = self.initial_state if start_state is None else start_state
        if start not in self.states:
            raise ValueError(f"Etat inconnu : {start!r}")
        seen, queue, order = {start}, deque([start]), []
        while queue:
            state = queue.popleft()
            order.append(state)
            for target in self._successors(state):
                if target not in seen:
                    seen.add(target)
                    queue.append(target)
        return tuple(order)

    def accessible_states(self) -> FrozenSet:
        """Calcule les etats accessibles depuis l'etat initial (DFS). O(|Q|+|E|)."""
        return self.dfs_iterative()

    def is_accessible(self, state) -> bool:
        """Indique si ``state`` est accessible. Complexite : O(|Q| + |E|)."""
        return state in self.accessible_states()

    def coaccessible_states(self) -> FrozenSet:
        """Calcule les etats pouvant atteindre un etat final. O(|Q| + |E|)."""
        reverse = {q: set() for q in self.states}
        for source, row in self.transitions.items():
            for value in row.values():
                for target in self._targets(value):
                    reverse.setdefault(target, set()).add(source)
        seen, stack = set(), list(self.final_states)
        while stack:
            state = stack.pop()
            if state in seen:
                continue
            seen.add(state)
            stack.extend(reverse.get(state, ()) - seen)
        return frozenset(seen)

    def is_coaccessible(self, state) -> bool:
        """Indique si ``state`` peut mener a un etat final. O(|Q| + |E|)."""
        return state in self.coaccessible_states()

    def useful_states(self) -> FrozenSet:
        """Renvoie les etats accessibles et coaccessibles. O(|Q| + |E|)."""
        return self.accessible_states() & self.coaccessible_states()

    def trim(self):
        """Retourne l'automate emonde, sans etats inutiles. O(|Q| + |E|).

        Pour un langage vide, conserve l'etat initial seul afin de respecter
        l'invariant de automata-lib (un automate doit avoir un etat initial).
        """
        useful = set(self.useful_states())
        if not useful:
            useful = {self.initial_state}
        transitions = {}
        for source in useful:
            row = {}
            for symbol, value in self.transitions.get(source, {}).items():
                targets = tuple(t for t in self._targets(value) if t in useful)
                if not targets:
                    continue
                row[symbol] = targets[0] if not isinstance(value, (set, frozenset, list, tuple)) else frozenset(targets)
            transitions[source] = row
        return self._new_automaton(useful, transitions, final_states=set(self.final_states) & useful)

    def is_trim(self) -> bool:
        """Teste si chaque etat est utile. O(|Q| + |E|)."""
        return self.useful_states() == frozenset(self.states)

    def has_cycle_from(self, start_state=None) -> bool:
        """Teste la presence d'un cycle atteignable depuis un etat. O(|Q|+|E|)."""
        start = self.initial_state if start_state is None else start_state
        if start not in self.states:
            raise ValueError(f"Etat inconnu : {start!r}")
        visiting, done = set(), set()

        def visit(state):
            if state in visiting:
                return True
            if state in done:
                return False
            visiting.add(state)
            if any(visit(t) for t in self._successors(state)):
                return True
            visiting.remove(state)
            done.add(state)
            return False

        return visit(start)

    def is_empty(self) -> bool:
        """Teste si aucun mot n'est accepte. Complexite : O(|Q| + |E|)."""
        return not bool(self.accessible_states() & frozenset(self.final_states))

    def is_finite(self) -> bool:
        """Teste si le langage accepte est fini, epsilon-cycles compris. O(|Q|+|E|)."""
        useful = set(self.useful_states())
        if not useful:
            return True
        components = self.strongly_connected_components()
        component_of = {state: index for index, component in enumerate(components)
                        for state in component}
        is_nfa = any(base.__name__ == "NFA" for base in type(self).__mro__)
        epsilon = getattr(self, "epsilon", "") if is_nfa else None
        # Un cycle epsilon-only ne produit qu'un nombre fini de mots. Le langage
        # est infini si un cycle utile contient au moins une transition lisant
        # un symbole; une transition consommatrice appartient alors a un SCC.
        for source in useful:
            for symbol, value in self.transitions.get(source, {}).items():
                if symbol == epsilon:
                    continue
                for target in self._targets(value):
                    if target in useful and component_of[source] == component_of[target]:
                        return False
        return True

    def run(self, word) -> bool:
        """Simule un DFA sur ``word``. Complexite : O(|word|)."""
        if any(base.__name__ == "NFA" for base in type(self).__mro__):
            return self.accepts_word(word)
        state = self.initial_state
        for symbol in word:
            value = self.transitions.get(state, {}).get(symbol)
            targets = self._targets(value)
            if not targets:
                return False
            state = targets[0]
        return state in self.final_states

    def trace(self, word) -> tuple:
        """Renvoie la suite d'etats visitee lors de la lecture d'un mot. O(|word|)."""
        if any(base.__name__ == "NFA" for base in type(self).__mro__):
            current = set(self.epsilon_closure(self.initial_state))
            path = [frozenset(current)]
            for symbol in word:
                targets = set()
                for state in current:
                    targets.update(self.transitions.get(state, {}).get(symbol, ()))
                current = set(self.epsilon_closure(targets))
                path.append(frozenset(current))
            return tuple(path)
        state, path = self.initial_state, [self.initial_state]
        for symbol in word:
            targets = self._targets(self.transitions.get(state, {}).get(symbol))
            if not targets:
                break
            state = targets[0]
            path.append(state)
        return tuple(path)

    def reachable_from(self, start_state) -> FrozenSet:
        """Calcule les etats atteignables depuis ``start_state``. O(|Q|+|E|)."""
        return self.dfs_iterative(start_state)

    def predecessors(self, state) -> FrozenSet:
        """Calcule les predecesseurs directs d'un etat. O(|E|)."""
        if state not in self.states:
            raise ValueError(f"Etat inconnu : {state!r}")
        return frozenset(source for source, row in self.transitions.items()
                         if any(state in self._targets(v) for v in row.values()))

    def induced_subautomaton(self, states: Iterable):
        """Extrait l'automate induit par un ensemble contenant l'etat initial."""
        selected = set(states)
        if self.initial_state not in selected or not selected <= set(self.states):
            raise ValueError("Le sous-ensemble doit inclure l'etat initial et n'utiliser que des etats connus")
        transitions = {}
        for q in selected:
            row = {}
            for symbol, value in self.transitions.get(q, {}).items():
                targets = tuple(t for t in self._targets(value) if t in selected)
                if targets:
                    row[symbol] = targets[0] if not isinstance(value, (set, frozenset, list, tuple)) else frozenset(targets)
            transitions[q] = row
        return self._new_automaton(selected, transitions, final_states=set(self.final_states) & selected)

    def is_complete(self) -> bool:
        """Teste si chaque etat a une transition par symbole. O(|Q|.|Sigma|)."""
        return all(set(self.input_symbols) <= set(self.transitions.get(q, {})) for q in self.states)

    def complete(self, sink_state="__sink__"):
        """Complete un DFA avec un etat puits si necessaire. O(|Q|.|Sigma|)."""
        self._require_dfa()
        states, transitions = set(self.states), {q: dict(row) for q, row in self.transitions.items()}
        missing = [(q, a) for q in states for a in self.input_symbols if a not in transitions.get(q, {})]
        if not missing:
            return self.copy()
        sink = sink_state
        suffix = 0
        while sink in states:
            suffix += 1
            sink = f"{sink_state}_{suffix}"
        states.add(sink)
        transitions.setdefault(sink, {})
        for symbol in self.input_symbols:
            transitions[sink][symbol] = sink
        for state, symbol in missing:
            transitions.setdefault(state, {})[symbol] = sink
        return self._new_automaton(states, transitions)

    def complement(self):
        """Construit le complement du langage (completion puis inversion des finaux)."""
        self._require_dfa()
        complete = self.complete()
        return complete._new_automaton(complete.states, complete.transitions,
                                       final_states=set(complete.states) - set(complete.final_states))

    def is_deterministic(self) -> bool:
        """Teste l'unicite des cibles par symbole. O(|E|)."""
        if any(base.__name__ == "NFA" for base in type(self).__mro__):
            return (all("" not in row for row in self.transitions.values()) and
                    all(len(v) <= 1 for row in self.transitions.values() for v in row.values()))
        return any(base.__name__ == "DFA" for base in type(self).__mro__)

    def strongly_connected_components(self) -> tuple:
        """Calcule les composantes fortement connexes par Tarjan. O(|Q| + |E|)."""
        index, stack, on_stack, indices, low, components = 0, [], set(), {}, {}, []

        def visit(state):
            nonlocal index
            indices[state] = low[state] = index
            index += 1
            stack.append(state)
            on_stack.add(state)
            for target in self._successors(state):
                if target not in indices:
                    visit(target)
                    low[state] = min(low[state], low[target])
                elif target in on_stack:
                    low[state] = min(low[state], indices[target])
            if low[state] == indices[state]:
                component = set()
                while True:
                    item = stack.pop()
                    on_stack.remove(item)
                    component.add(item)
                    if item == state:
                        break
                components.append(frozenset(component))

        for state in self.states:
            if state not in indices:
                visit(state)
        return tuple(components)

    def has_cycle(self) -> bool:
        """Teste l'existence d'un cycle par les composantes connexes. O(|Q|+|E|)."""
        return any(len(component) > 1 or
                   any(q in self._successors(q) for q in component)
                   for component in self.strongly_connected_components())

    def is_prefix_closed(self) -> bool:
        """Teste si chaque prefixe de chaque mot accepte est accepte. O(|Q|+|E|)."""
        self._require_dfa()
        useful = self.useful_states()
        return all(q in self.final_states for q in useful)

    def largest_prefix_closed_sublanguage(self):
        """Construit le plus grand sous-langage prefixe-clos de L. O(|Q|+|E|)."""
        self._require_dfa()
        keep = set(self.accessible_states()) & set(self.final_states)
        if self.initial_state not in keep:
            keep = {self.initial_state}
        transitions = {}
        for q in keep:
            transitions[q] = {
                a: t for a, value in self.transitions.get(q, {}).items()
                for t in self._targets(value) if t in keep
            }
        return self._new_automaton(keep, transitions, final_states=keep & set(self.final_states))

    def _require_dfa(self):
        if not self._is_dfa_instance(self) or not self.is_deterministic():
            raise TypeError("Cette operation necessite un DFA deterministe")

    @staticmethod
    def _is_dfa_instance(automaton):
        return any(base.__name__ == "DFA" for base in type(automaton).__mro__)

    def product(self, other, final_condition="and"):
        """Construit paresseusement le produit accessible de deux DFA. O(|Q1||Q2||Sigma|)."""
        self._require_dfa()
        if not self._is_dfa_instance(other):
            raise TypeError("Le second automate doit etre deterministe")
        if final_condition not in {"and", "or", "left", "xor"}:
            raise ValueError("final_condition doit etre 'and', 'or', 'left' ou 'xor'")
        alphabet = set(self.input_symbols) | set(other.input_symbols)

        def complete_over_common_alphabet(automaton):
            states = set(automaton.states)
            transitions = {state: dict(automaton.transitions.get(state, {})) for state in states}
            missing = [(state, symbol) for state in states for symbol in alphabet
                       if symbol not in transitions[state]]
            if missing:
                sink = ("__automata_extensions_sink__", id(automaton))
                while sink in states:
                    sink = (sink,)
                states.add(sink)
                transitions[sink] = {symbol: sink for symbol in alphabet}
                for state, symbol in missing:
                    transitions[state][symbol] = sink
            from automata_extensions.fa import ExtendedDFA
            return ExtendedDFA(states=states, input_symbols=alphabet, transitions=transitions,
                               initial_state=automaton.initial_state,
                               final_states=set(automaton.final_states))

        left = complete_over_common_alphabet(self)
        right = complete_over_common_alphabet(other)
        start = (left.initial_state, right.initial_state)
        states, transitions, queue = {start}, {}, deque([start])
        while queue:
            pair = queue.popleft()
            transitions[pair] = {}
            for symbol in alphabet:
                target = (left.transitions[pair[0]][symbol], right.transitions[pair[1]][symbol])
                transitions[pair][symbol] = target
                if target not in states:
                    states.add(target)
                    queue.append(target)
        def accepted(pair):
            a, b = pair[0] in left.final_states, pair[1] in right.final_states
            return {"and": a and b, "or": a or b, "left": a and not b,
                    "xor": a != b}[final_condition]
        finals = {q for q in states if accepted(q)}
        return self._new_automaton(states, transitions, initial_state=start, final_states=finals,
                                   input_symbols=alphabet)

    def is_language_subset(self, other) -> bool:
        """Teste L(self) inclus dans L(other) par produit. O(|Q1||Q2||Sigma|)."""
        return self.product(other, "left").is_empty()

    def is_language_equivalent(self, other) -> bool:
        """Teste l'egalite des langages par deux inclusions. O(|Q1||Q2||Sigma|)."""
        return self.product(other, "xor").is_empty()

    def is_language_disjoint(self, other) -> bool:
        """Teste si l'intersection des langages est vide. O(|Q1||Q2||Sigma|)."""
        return self.product(other, "and").is_empty()

    def is_isomorphic(self, other) -> bool:
        """Teste l'isomorphisme de DFA, y compris leurs etats inaccessibles."""
        self._require_dfa()
        if not self._is_dfa_instance(other) or set(self.input_symbols) != set(other.input_symbols):
            return False
        a, b = self, other
        if len(a.states) != len(b.states):
            return False
        alphabet = tuple(a.input_symbols)

        def propagate(pairs, mapping, reverse):
            queue = deque(pairs)
            while queue:
                x, y = queue.popleft()
                if (x in a.final_states) != (y in b.final_states):
                    return False
                if x in mapping:
                    if mapping[x] != y:
                        return False
                    continue
                if y in reverse:
                    return False
                mapping[x], reverse[y] = y, x
                for symbol in alphabet:
                    tx = a.transitions.get(x, {}).get(symbol)
                    ty = b.transitions.get(y, {}).get(symbol)
                    if (tx is None) != (ty is None):
                        return False
                    if tx is not None:
                        queue.append((tx, ty))
            return True

        def search(mapping, reverse):
            if len(mapping) == len(a.states):
                return True
            x = next(q for q in a.states if q not in mapping)
            def signature(automaton, state):
                return (state in automaton.final_states,
                        tuple(symbol in automaton.transitions.get(state, {}) for symbol in alphabet))
            for y in b.states:
                if y in reverse or signature(a, x) != signature(b, y):
                    continue
                new_mapping, new_reverse = dict(mapping), dict(reverse)
                if propagate([(x, y)], new_mapping, new_reverse) and search(new_mapping, new_reverse):
                    return True
            return False

        initial_mapping, initial_reverse = {}, {}
        return (propagate([(a.initial_state, b.initial_state)], initial_mapping, initial_reverse)
                and search(initial_mapping, initial_reverse))

    def distinguishable_pairs(self) -> FrozenSet:
        """Calcule les paires d'etats distinguees par un suffixe. O(|Q|^2|Sigma|)."""
        self._require_dfa()
        dfa = self.complete()
        states = list(dfa.states)
        marked = {frozenset((a, b)) for i, a in enumerate(states) for b in states[i + 1:]
                  if (a in dfa.final_states) != (b in dfa.final_states)}
        changed = True
        while changed:
            changed = False
            for i, a in enumerate(states):
                for b in states[i + 1:]:
                    pair = frozenset((a, b))
                    if pair in marked:
                        continue
                    if any(frozenset((dfa.transitions[a][s], dfa.transitions[b][s])) in marked
                           for s in dfa.input_symbols):
                        marked.add(pair)
                        changed = True
        return frozenset(marked)

    def equivalence_classes(self) -> tuple:
        """Renvoie les classes d'equivalence de Myhill-Nerode des etats. O(|Q|^2|Sigma|)."""
        self._require_dfa()
        dfa = self.complete()
        states, distinguishable = set(dfa.states), self.distinguishable_pairs()
        classes = []
        while states:
            state = states.pop()
            group = {state} | {other for other in states
                               if frozenset((state, other)) not in distinguishable}
            states.difference_update(group)
            classes.append(frozenset(group))
        return tuple(classes)

    def is_minimal(self) -> bool:
        """Teste si le DFA est minimal (accessible et sans etats equivalents)."""
        return self.accessible_states() == frozenset(self.states) and all(
            len(group) == 1 for group in self.equivalence_classes())

    def minimize(self):
        """Minimise un DFA par raffinement des classes. O(|Q|^2|Sigma|)."""
        self._require_dfa()
        dfa = self.induced_subautomaton(self.accessible_states()).complete()
        classes = [set(group) for group in dfa.equivalence_classes()]
        block_of = {q: i for i, group in enumerate(classes) for q in group}
        start_block = block_of[dfa.initial_state]
        states, transitions, finals = set(range(len(classes))), {}, set()
        for i, group in enumerate(classes):
            representative = next(iter(group))
            if representative in dfa.final_states:
                finals.add(i)
            transitions[i] = {symbol: block_of[dfa.transitions[representative][symbol]]
                              for symbol in dfa.input_symbols}
        minimized = self._new_automaton(states, transitions, initial_state=start_block,
                                        final_states=finals)
        return minimized

    def is_universal(self) -> bool:
        """Teste si le langage est Sigma etoile. O(|Q| + |E|)."""
        return self.complement().is_empty()

    def is_infinite(self) -> bool:
        """Teste si le langage accepte est infini. O(|Q| + |E|)."""
        return not self.is_finite()

    def intersection(self, other):
        """Retourne un DFA reconnaissant l'intersection. O(|Q1||Q2||Sigma|)."""
        return self.product(other, "and")

    def union(self, other):
        """Retourne un DFA reconnaissant l'union. O(|Q1||Q2||Sigma|)."""
        return self.product(other, "or")

    def difference(self, other):
        """Retourne un DFA reconnaissant la difference L(self)\\L(other)."""
        return self.product(other, "left")

    def left_quotient(self, word):
        """Construit le quotient gauche word\\L, O(|word| + |Q| + |E|)."""
        self._require_dfa()
        state = self.initial_state
        for symbol in word:
            if symbol not in self.input_symbols or symbol not in self.transitions.get(state, {}):
                return self._new_automaton({self.initial_state}, {self.initial_state: {}}, final_states=set())
            state = self.transitions[state][symbol]
        return self._new_automaton(self.states, self.transitions, initial_state=state)

    def right_quotient(self, word):
        """Construit le quotient droit L/word, O(|word| * |Q|)."""
        self._require_dfa()
        finals = set()
        for state in self.states:
            current = state
            for symbol in word:
                target = self.transitions.get(current, {}).get(symbol)
                if target is None:
                    current = None
                    break
                current = target
            if current in self.final_states:
                finals.add(state)
        return self._new_automaton(self.states, self.transitions, final_states=finals)

    def to_brzozowski_minimal(self):
        """Minimise par double renversement, determinisation et minimisation."""
        self._require_dfa()
        from automata_extensions.fa import ExtendedNFA
        nfa = ExtendedNFA.from_dfa(self)
        return nfa.reverse().determinize().reverse().determinize().minimize()


