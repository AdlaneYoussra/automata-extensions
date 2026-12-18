"""Facade conceptuelle pour les langages reguliers."""

from __future__ import annotations


class RegularLanguage:
    """Enveloppe immuable autour d'un DFA etendu, une representation de langage."""

    def __init__(self, automaton):
        from automata_extensions.fa import ExtendedDFA
        is_nfa = any(base.__name__ == "NFA" for base in type(automaton).__mro__)
        dfa = automaton.determinize() if is_nfa else automaton
        self._dfa = ExtendedDFA(states=set(dfa.states), input_symbols=set(dfa.input_symbols),
                                transitions=dfa.transitions, initial_state=dfa.initial_state,
                                final_states=set(dfa.final_states), allow_partial=True)

    @classmethod
    def from_regex(cls, expression, input_symbols=None):
        """Construit un langage regulier depuis une expression reguliere."""
        from automata_extensions.fa import ExtendedDFA
        return cls(ExtendedDFA.from_regex(expression, input_symbols=input_symbols))

    @property
    def alphabet(self):
        """Alphabet du langage, sous forme de ``frozenset``. O(1)."""
        return self._dfa.input_symbols

    def accepts(self, word):
        """Teste l'appartenance d'un mot au langage."""
        return self._dfa.run(word)

    def contains(self, word):
        """Alias de ``accepts``."""
        return self.accepts(word)

    def enumerate(self, max_length):
        """Enumere les mots acceptes de longueur au plus ``max_length``."""
        if max_length < 0:
            raise ValueError("max_length doit etre positif ou nul")
        words, frontier = set(), [(self._dfa.initial_state, "")]
        for _ in range(max_length + 1):
            next_frontier = []
            for state, word in frontier:
                if state in self._dfa.final_states:
                    words.add(word)
                if len(word) == max_length:
                    continue
                for symbol in self.alphabet:
                    target = self._dfa.transitions.get(state, {}).get(symbol)
                    if target is not None:
                        next_frontier.append((target, word + symbol))
            frontier = next_frontier
        return frozenset(words)

    def to_dfa(self):
        """Retourne une copie du DFA representant le langage."""
        return self._dfa.copy()

    def to_nfa(self):
        """Convertit le langage en AFN etendu."""
        return self._dfa.to_nfa()

    def to_regex(self):
        """Retourne une expression reguliere equivalente."""
        return self._dfa.to_regex()

    def to_regular_grammar(self):
        """Retourne une grammaire reguliere a droite."""
        from automata_extensions.grammar import RegularGrammar
        return RegularGrammar.from_automaton(self._dfa)

    def to_cfg(self):
        """Convertit la grammaire reguliere associee en grammaire hors-contexte."""
        from automata_extensions.grammar import ContextFreeGrammar
        grammar = self._dfa.to_right_grammar()
        productions = {}
        for nonterminal, rules in grammar["productions"].items():
            productions[nonterminal] = [() if rule in ((), (None,)) else rule for rule in rules]
        return ContextFreeGrammar(grammar["start"], productions)

    def union(self, other):
        """Retourne l'union avec un autre langage regulier.

        Returns
        -------
        RegularLanguage
            Langage reconnu par le produit des DFA alignes sur leur alphabet.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|).
        """
        left, right = self._align(other)
        return RegularLanguage(left.union(right))

    def intersection(self, other):
        """Retourne l'intersection de deux langages reguliers.

        Returns
        -------
        RegularLanguage
            Langage defini par les deux DFA alignes.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|).
        """
        left, right = self._align(other)
        return RegularLanguage(left.intersection(right))

    def difference(self, other):
        """Retourne les mots de ``self`` absents de ``other``.

        Returns
        -------
        RegularLanguage
            Difference reconnue par un produit de DFA.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|).
        """
        left, right = self._align(other)
        return RegularLanguage(left.difference(right))

    def concatenate(self, other):
        """Retourne la concatenation des deux langages reguliers.

        Returns
        -------
        RegularLanguage
            Langage des mots ``uv`` avec ``u`` dans self et ``v`` dans other.

        Complexity
        ----------
        Jusqu'a O(2^(|Q1| + |Q2|) * |Sigma|) apres determinisation.
        """
        return RegularLanguage(self._dfa.concatenate(self._coerce(other)))

    def star(self):
        """Retourne l'etoile de Kleene du langage.

        Returns
        -------
        RegularLanguage
            Langage des concatenations finies de mots de self.

        Complexity
        ----------
        Jusqu'a O(2^|Q| * |Sigma|) apres determinisation.
        """
        return RegularLanguage(self._dfa.kleene_star())

    def reverse(self):
        """Retourne le langage des mots inverses.

        Returns
        -------
        RegularLanguage
            Langage miroir de self.

        Complexity
        ----------
        Jusqu'a O(2^|Q| * |Sigma|) apres determinisation.
        """
        return RegularLanguage(self._dfa.reverse())

    def shuffle(self, other):
        """Retourne le shuffle de self et other.

        Returns
        -------
        RegularLanguage
            Langage de melanges conservant l'ordre relatif des deux mots.

        Complexity
        ----------
        Jusqu'a exponentiel apres determinisation de l'AFN produit.
        """
        return RegularLanguage(self._dfa.shuffle(self._coerce(other)))

    def is_subset_of(self, other):
        """Teste l'inclusion de langages via un produit et un test du vide.

        Returns
        -------
        bool
            ``True`` si chaque mot de self appartient a other.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|).
        """
        left, right = self._align(other)
        return left.is_language_subset(right)

    def is_equivalent_to(self, other):
        """Teste l'egalite des langages via leur difference symetrique.

        Returns
        -------
        bool
            ``True`` si les deux langages contiennent les memes mots.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|).
        """
        left, right = self._align(other)
        return left.is_language_equivalent(right)

    def is_disjoint_from(self, other):
        """Teste si l'intersection des deux langages est vide.

        Returns
        -------
        bool
            ``True`` si aucun mot n'est accepte par les deux langages.

        Complexity
        ----------
        O(|Q1| * |Q2| * |Sigma|).
        """
        left, right = self._align(other)
        return left.is_language_disjoint(right)

    def is_empty(self):
        """Indique si le langage ne contient aucun mot."""
        return self._dfa.is_empty()

    @staticmethod
    def _coerce(other):
        return other._dfa if isinstance(other, RegularLanguage) else other

    def _align(self, other):
        """Lift both operands to the union alphabet, rejecting new symbols."""
        from automata_extensions.fa import ExtendedDFA
        other = self._coerce(other)
        alphabet = set(self.alphabet) | set(other.input_symbols)

        def lift(dfa):
            states = set(dfa.states)
            transitions = {q: dict(row) for q, row in dfa.transitions.items()}
            missing = [(q, symbol) for q in states for symbol in alphabet
                       if symbol not in transitions.get(q, {})]
            if missing:
                sink = "__language_sink__"
                suffix = 0
                while sink in states:
                    suffix += 1
                    sink = f"__language_sink_{suffix}__"
                states.add(sink)
                transitions[sink] = {symbol: sink for symbol in alphabet}
                for state, symbol in missing:
                    transitions.setdefault(state, {})[symbol] = sink
            return ExtendedDFA(states=states, input_symbols=alphabet, transitions=transitions,
                               initial_state=dfa.initial_state, final_states=set(dfa.final_states),
                               allow_partial=True)

        return lift(self._dfa), lift(other)


Language = RegularLanguage

__all__ = ["Language", "RegularLanguage"]
