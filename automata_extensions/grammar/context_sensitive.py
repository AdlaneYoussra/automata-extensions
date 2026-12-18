"""Grammaires contextuelles et non restreintes."""

from collections import deque

from .base import Grammar


class ContextSensitiveGrammar(Grammar):
    """Grammaire contextuelle non contractante, avec reconnaissance bornee."""

    def __init__(self, start_symbol, productions):
        super().__init__(start_symbol, productions)
        start = self._lhs_tokens(start_symbol)
        start_epsilon = () in self.productions.get(start_symbol, ())
        start_occurs_on_right = any(start_symbol in rhs
                                    for alternatives in self.productions.values() for rhs in alternatives)
        if start_epsilon and start_occurs_on_right:
            raise ValueError("La regle speciale S -> epsilon exige que S n'apparaisse pas a droite")
        for lhs, alternatives in self.productions.items():
            left = self._lhs_tokens(lhs)
            if not left:
                raise ValueError("Une partie gauche contextuelle ne peut pas etre vide")
            for rhs in alternatives:
                if len(rhs) < len(left) and not (left == start and not rhs):
                    raise ValueError("La grammaire contient une production contractante")

    def parse(self, word, max_forms=100000):
        """Teste l'appartenance par exploration finie des formes de longueur <= |mot|."""
        if word == "" and () in self.productions.get(self.start_symbol, ()):
            return True
        queue = deque([self._lhs_tokens(self.start_symbol)])
        seen = set()
        bound = len(word)
        while queue and len(seen) < max_forms:
            form = queue.popleft()
            if form in seen or len(form) > bound:
                continue
            seen.add(form)
            if not any(symbol in self.nonterminals for symbol in form):
                if "".join(form) == word:
                    return True
                continue
            for next_form in self.derive(form):
                if len(next_form) <= bound and next_form not in seen:
                    queue.append(next_form)
        return False


class UnrestrictedGrammar(Grammar):
    """Grammaire non restreinte; generation possible sous limite d'etapes.

    Le probleme general d'appartenance est indecidable: utiliser ``generate``
    avec des bornes explicites plutot que presenter un parseur incomplet comme
    une decision exacte.
    """

