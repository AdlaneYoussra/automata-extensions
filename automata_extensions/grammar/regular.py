"""Grammaire reguliere a droite basee sur des productions explicites."""


class RegularGrammar:
    """Grammaire reguliere sous la forme A -> aB, A -> a ou A -> epsilon."""

    def __init__(self, start_symbol, productions):
        self.start_symbol = start_symbol
        self.productions = {name: tuple(tuple(rule) for rule in rules)
                            for name, rules in productions.items()}
        if start_symbol not in self.productions:
            raise ValueError("Le symbole initial doit avoir une entree dans productions")
        for lhs, rules in self.productions.items():
            for rule in rules:
                if rule not in ((), (None,)) and len(rule) not in (1, 2):
                    raise ValueError(f"Production reguliere invalide pour {lhs!r}: {rule!r}")

    @classmethod
    def from_automaton(cls, automaton):
        """Convertit un automate en grammaire reguliere a droite."""
        grammar = automaton.to_right_grammar()
        return cls(grammar["start"], grammar["productions"])

    def to_nfa(self):
        """Convertit la grammaire en ExtendedNFA."""
        from automata_extensions.fa import ExtendedNFA
        return ExtendedNFA.from_right_grammar({"start": self.start_symbol,
                                               "productions": self.productions})

    def derive(self, sentential_form):
        """Retourne toutes les formes obtenues en une derivation."""
        sentential_form = tuple(sentential_form)
        results = []
        for index, symbol in enumerate(sentential_form):
            for rhs in self.productions.get(symbol, ()):
                replacement = () if rhs in ((), (None,)) else rhs
                results.append(sentential_form[:index] + replacement + sentential_form[index + 1:])
        return tuple(results)
