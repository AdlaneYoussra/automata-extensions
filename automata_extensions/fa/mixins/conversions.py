"""Conversions entre automates finis, expressions et grammaires regulieres."""


class ConversionMixin:
    """Surcouche pedagogique des conversions de automata-lib 9.2."""

    @classmethod
    def from_regex(cls, regex, input_symbols=None):
        """Construit un DFA etendu depuis une expression reguliere (Thompson)."""
        from automata.fa.nfa import NFA
        from automata_extensions.fa import ExtendedNFA
        base = NFA.from_regex(regex, input_symbols=input_symbols)
        nfa = ExtendedNFA(states=set(base.states), input_symbols=set(base.input_symbols),
                          transitions=base.transitions, initial_state=base.initial_state,
                          final_states=set(base.final_states))
        if any(parent.__name__ == "NFA" for parent in cls.__mro__):
            return nfa
        return nfa.determinize()

    @classmethod
    def from_regex_ast(cls, regex, input_symbols=None):
        """Construit directement un DFA depuis l'AST par derivees accessibles."""
        from automata_extensions.regex import RegexAST
        return RegexAST(regex, input_symbols).to_dfa()

    @classmethod
    def derivative(cls, regex, symbol, input_symbols=None):
        """Calcule la derivee de Brzozowski depuis l'AST regex."""
        from automata_extensions.regex import RegexAST
        return RegexAST(regex, input_symbols).derivative(symbol).to_regex()

    @classmethod
    def nullable(cls, regex, input_symbols=None):
        """Indique si l'expression reguliere accepte le mot vide."""
        from automata_extensions.regex import RegexAST
        return RegexAST(regex, input_symbols).nullable()

    @classmethod
    def simplify_regex(cls, regex, input_symbols=None):
        """Simplifie l'expression via la forme normale de son AST."""
        from automata_extensions.regex import RegexAST
        return RegexAST(regex, input_symbols).simplify().to_regex()

    def to_regex_ast(self):
        """Retourne un AST de l'expression reguliere equivalente a l'automate."""
        from automata_extensions.regex import RegexAST
        expression = self.to_regex()
        return RegexAST.empty(self.input_symbols) if expression is None else RegexAST(expression, self.input_symbols)

    def to_nfa(self):
        """Convertit en AFN etendu. O(|Q| + |E|)."""
        from automata_extensions.fa import ExtendedNFA
        if any(base.__name__ == "NFA" for base in type(self).__mro__):
            return ExtendedNFA(states=set(self.states), input_symbols=set(self.input_symbols),
                               transitions=self.transitions, initial_state=self.initial_state,
                               final_states=set(self.final_states))
        base = ExtendedNFA.from_dfa(self)
        return ExtendedNFA(states=set(base.states), input_symbols=set(base.input_symbols),
                           transitions=base.transitions, initial_state=base.initial_state,
                           final_states=set(base.final_states))

    def reverse(self):
        """Construit un AFN qui reconnait les mots inverses. O(|Q| + |E|)."""
        from automata_extensions.fa import ExtendedNFA
        start = ("reverse-start", 0)
        while start in self.states:
            start = ("reverse-start", start[1] + 1)
        states = set(self.states) | {start}
        transitions = {q: {} for q in states}
        for source, row in self.transitions.items():
            for symbol, value in row.items():
                for target in self._targets(value):
                    transitions[target].setdefault(symbol, set()).add(source)
        if self.final_states:
            transitions[start][""] = set(self.final_states)
        return ExtendedNFA(states=states, input_symbols=set(self.input_symbols),
                           transitions=transitions, initial_state=start,
                           final_states={self.initial_state})

    def concatenate(self, other):
        """Construit la concatenation, en convertissant les DFA en AFN."""
        return self.to_nfa().concatenate(other.to_nfa())

    def kleene_star(self):
        """Construit l'etoile de Kleene du langage sous forme d'AFN."""
        return self.to_nfa().kleene_star()

    def shuffle(self, other):
        """Construit le shuffle des langages via le produit AFN."""
        return self.to_nfa().shuffle(other.to_nfa())

    def to_dfa(self):
        """Convertit en DFA etendu, en determinisant si necessaire. O(2^|Q|.|Sigma|)."""
        if self.is_deterministic():
            from automata_extensions.fa import ExtendedDFA
            if any(base.__name__ == "NFA" for base in type(self).__mro__):
                return self.determinize()
            return ExtendedDFA(states=set(self.states), input_symbols=set(self.input_symbols),
                               transitions=self.transitions, initial_state=self.initial_state,
                               final_states=set(self.final_states), allow_partial=True)
        return self.determinize()

    def to_gnfa(self):
        """Convertit en GNFA de automata-lib pour elimination d'etats."""
        from automata_extensions.fa import ExtendedGNFA
        if any(base.__name__ == "NFA" for base in type(self).__mro__):
            base = ExtendedGNFA.from_nfa(self)
        else:
            base = ExtendedGNFA.from_dfa(self)
        if isinstance(base, ExtendedGNFA):
            return base
        return ExtendedGNFA(states=set(base.states), input_symbols=set(base.input_symbols),
                            transitions=base.transitions, initial_state=base.initial_state,
                            final_state=base.final_state)

    def to_regex(self):
        """Produit une expression reguliere par elimination des etats. O(|Q|^3)."""
        return self.to_gnfa().to_regex()

    def to_regex_arden(self):
        """Convertit en expression reguliere en resolvant le systeme d'equations."""
        from automata_extensions.fa.equations import solve_system
        equations = {}
        for state in self.states:
            coefficients, constant = {}, "()" if state in self.final_states else None
            for symbol, value in self.transitions.get(state, {}).items():
                for target in self._targets(value):
                    term = symbol or "()"
                    coefficients[target] = term if coefficients.get(target) is None else (
                        f"({coefficients[target]}|{term})")
            equations[state] = {"coefficients": coefficients, "constant": constant}
        return solve_system(equations, self.initial_state)

    def to_right_grammar(self):
        """Convertit l'automate en grammaire reguliere a droite.

        Retourne un dictionnaire ``{non_terminal: set(regles)}``; ``None``
        represente le mot vide comme partie droite.
        """
        if any("" in row for row in self.transitions.values()):
            return self.remove_epsilon().to_right_grammar()
        productions = {state: set() for state in self.states}
        for source, row in self.transitions.items():
            for symbol, targets in row.items():
                for target in self._targets(targets):
                    productions[source].add((symbol, target))
        for final in self.final_states:
            productions[final].add((None,))
        return {"start": self.initial_state, "productions": productions}

    def to_left_grammar(self):
        """Convertit en grammaire reguliere a gauche, sous forme de dictionnaire."""
        if any("" in row for row in self.transitions.values()):
            return self.remove_epsilon().to_left_grammar()
        productions = {state: set() for state in self.states}
        start = "__grammar_start__"
        while start in productions:
            start += "_"
        productions[start] = set()
        for source, row in self.transitions.items():
            for symbol, targets in row.items():
                for target in self._targets(targets):
                    productions[target].add((source, symbol))
        for final in self.final_states:
            productions[start].add((final,))
        # Dans une grammaire a gauche, la lecture se termine a l'etat initial.
        productions[self.initial_state].add((None,))
        if self.initial_state in self.final_states:
            productions[start].add((None,))
        return {"start": start, "productions": productions,
                "automaton_initial": self.initial_state,
                "automaton_finals": frozenset(self.final_states)}

    @classmethod
    def from_right_grammar(cls, grammar, input_symbols=None):
        """Construit un AFN depuis le dictionnaire produit par ``to_right_grammar``."""
        from automata_extensions.fa import ExtendedNFA
        productions = grammar["productions"]
        final = "__grammar_final__"
        while final in productions:
            final += "_"
        states = set(productions) | {final}
        transitions = {state: {} for state in states}
        alphabet = set(input_symbols or ())
        finals = set()
        for source, rules in productions.items():
            for rule in rules:
                if rule == (None,) or rule == ():
                    finals.add(source)
                elif len(rule) == 2:
                    symbol, target = rule
                    alphabet.add(symbol)
                    states.add(target)
                    transitions.setdefault(target, {})
                    transitions[source].setdefault(symbol, set()).add(target)
                elif len(rule) == 1:
                    symbol = rule[0]
                    alphabet.add(symbol)
                    transitions[source].setdefault(symbol, set()).add(final)
        return ExtendedNFA(states=states, input_symbols=alphabet,
                           transitions=transitions, initial_state=grammar["start"], final_states=finals | {final}
                           if any(len(rule) == 1 and rule[0] is not None
                                  for rules in productions.values() for rule in rules) else finals)

    @classmethod
    def from_left_grammar(cls, grammar, input_symbols=None):
        """Construit un AFN depuis une grammaire a gauche issue de ``to_left_grammar``."""
        from automata_extensions.fa import ExtendedNFA
        productions = grammar["productions"]
        grammar_start = grammar["start"]
        states, alphabet = set(productions) - {grammar_start}, set(input_symbols or ())
        transitions = {q: {} for q in states}
        for lhs, rules in productions.items():
            for rule in rules:
                if len(rule) == 2:
                    source, symbol = rule
                    alphabet.add(symbol)
                    states.add(source)
                    transitions.setdefault(source, {}).setdefault(symbol, set()).add(lhs)
        initial_states = {lhs for lhs, rules in productions.items()
                          if lhs != grammar_start and (None,) in rules}
        if len(initial_states) != 1:
            raise ValueError("Une grammaire reguliere a gauche doit avoir un unique non-terminal de base")
        initial = next(iter(initial_states))
        finals = {rule[0] for rule in productions.get(grammar_start, ()) if len(rule) == 1 and rule[0] is not None}
        if (None,) in productions.get(grammar_start, ()):
            finals.add(initial)
        states |= finals | {initial}
        for state in states:
            transitions.setdefault(state, {})
        return ExtendedNFA(states=states, input_symbols=alphabet, transitions=transitions,
                           initial_state=initial, final_states=finals)

    @classmethod
    def solve_arden_equation(cls, coefficient, constant):
        """Resout X = A X union B avec la solution X = A*B."""
        from automata_extensions.fa.equations import solve_arden
        return solve_arden(coefficient, constant)

    @classmethod
    def solve_language_equations(cls, equations, target):
        """Resout un systeme d'equations de langages au format documente."""
        from automata_extensions.fa.equations import solve_system
        return solve_system(equations, target)

    def derivation_tree(self, word):
        """Construit un arbre de derivation pour un mot du langage (grammaire reguliere)."""
        grammar = self.to_right_grammar()
        productions = grammar["productions"]
        memo = {}

        def build(state, offset):
            key = (state, offset)
            if key in memo:
                return memo[key]
            memo[key] = None
            for rule in productions[state]:
                if rule == (None,) and offset == len(word):
                    result = {"nonterminal": state, "production": [state, "epsilon"], "children": []}
                    memo[key] = result
                    return result
                if len(rule) == 2:
                    symbol, target = rule
                    if offset < len(word) and word[offset] == symbol:
                        child = build(target, offset + 1)
                        if child is not None:
                            result = {"nonterminal": state, "production": [state, symbol, target],
                                      "children": [{"terminal": symbol}, child]}
                            memo[key] = result
                            return result
            return None

        tree = build(grammar["start"], 0)
        if tree is None:
            raise ValueError(f"Le mot {word!r} n'appartient pas au langage.")
        return tree

    def morphism(self, state_mapping):
        """Applique un morphisme d'etats qui preserve transitions et acceptation."""
        from automata_extensions.fa import ExtendedDFA
        if not self.is_deterministic():
            raise TypeError("Le morphisme de cette methode attend un automate deterministe")
        if set(state_mapping) != set(self.states):
            raise ValueError("Le morphisme doit definir l'image de chaque etat")
        finals = {state_mapping[q] for q in self.final_states}
        if any((q in self.final_states) != (state_mapping[q] in finals) for q in self.states):
            raise ValueError("Le morphisme ne peut fusionner un etat final et non final")
        transitions = {}
        for source, row in self.transitions.items():
            mapped_source = state_mapping[source]
            mapped_row = transitions.setdefault(mapped_source, {})
            for symbol, target in row.items():
                for destination in self._targets(target):
                    mapped_target = state_mapping[destination]
                    if symbol in mapped_row and mapped_row[symbol] != mapped_target:
                        raise ValueError("Le morphisme ne preserve pas les transitions")
                    mapped_row[symbol] = mapped_target
        states = set(state_mapping.values())
        for state in states:
            transitions.setdefault(state, {})
        return ExtendedDFA(states=states, input_symbols=set(self.input_symbols),
                           transitions=transitions, initial_state=state_mapping[self.initial_state],
                           final_states=finals, allow_partial=True)

    def to_residual_automaton(self):
        """Retourne l'automate residuel canonique via minimisation du DFA."""
        return self.to_dfa().minimize()

    def transition_monoid(self):
        """Calcule le monoide de transformations induites par les mots (DFA fini)."""
        dfa = self.to_dfa().complete()
        states = tuple(sorted(dfa.states, key=repr))
        identity = tuple(states)
        generators = [tuple(dfa.transitions[q][a] for q in states) for a in sorted(dfa.input_symbols)]
        monoid, queue = {identity}, [identity]
        while queue:
            current = queue.pop()
            for generator in generators:
                composed = tuple(generator[states.index(current[i])] for i in range(len(states)))
                if composed not in monoid:
                    monoid.add(composed)
                    queue.append(composed)
        return frozenset(monoid)

    def syntactic_monoid(self):
        """Alias pedagogique du monoide des transformations du DFA minimal."""
        return self.to_dfa().minimize().transition_monoid()

