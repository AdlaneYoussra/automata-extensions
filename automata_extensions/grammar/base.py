"""Representation et exploration generiques de grammaires formelles."""

from collections import deque


class Grammar:
    """Grammaire generique avec productions et derivations en une etape.

    Une partie gauche peut etre un non-terminal (chaine) ou un tuple de
    symboles. Une partie droite est un tuple; ``()`` represente epsilon.
    """

    def __init__(self, start_symbol, productions):
        self.start_symbol = start_symbol
        self.productions = {}
        for lhs, alternatives in productions.items():
            normalized = []
            for rhs in alternatives:
                normalized.append(() if rhs is None else tuple(rhs))
            self.productions[lhs] = tuple(normalized)
        if start_symbol not in self.productions:
            raise ValueError("Le symbole initial doit apparaitre dans productions")
        self.nonterminals = frozenset(self.productions)

    @staticmethod
    def _lhs_tokens(lhs):
        return tuple(lhs) if isinstance(lhs, tuple) else (lhs,)

    def derive(self, sentential_form):
        """Retourne toutes les formes obtenues par une derivation en une etape."""
        form = tuple(sentential_form)
        results = set()
        for lhs, alternatives in self.productions.items():
            pattern = self._lhs_tokens(lhs)
            for start in range(len(form) - len(pattern) + 1):
                if form[start:start + len(pattern)] != pattern:
                    continue
                for rhs in alternatives:
                    results.add(form[:start] + rhs + form[start + len(pattern):])
        return tuple(sorted(results, key=repr))

    def generate(self, max_steps=20, max_symbols=20):
        """Genere les mots terminaux atteignables sous des bornes explicites."""
        queue, seen, words = deque([(self._lhs_tokens(self.start_symbol), 0)]), set(), set()
        alphabet = {symbol for alternatives in self.productions.values()
                    for rhs in alternatives for symbol in rhs
                    if symbol not in self.nonterminals}
        while queue:
            form, steps = queue.popleft()
            if form in seen or len(form) > max_symbols:
                continue
            seen.add(form)
            if not any(symbol in self.nonterminals for symbol in form):
                words.add("".join(form))
                continue
            if steps >= max_steps:
                continue
            queue.extend((next_form, steps + 1) for next_form in self.derive(form)
                         if len(next_form) <= max_symbols)
        return frozenset(words)
