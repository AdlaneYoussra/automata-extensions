"""Petit AST immutable pour les expressions regulieres classiques."""

from __future__ import annotations

from dataclasses import dataclass
from collections import deque
from typing import FrozenSet, Optional


@dataclass(frozen=True)
class RegexNode:
    """Noeud immutable d'une expression reguliere."""

    op: str
    value: Optional[str] = None
    children: tuple = ()


EMPTY = RegexNode("empty")
EPSILON = RegexNode("epsilon")


def _symbol(value):
    return RegexNode("symbol", value)


def _union(*nodes):
    items = set()
    for node in nodes:
        if node.op == "empty":
            continue
        items.update(node.children if node.op == "union" else (node,))
    if not items:
        return EMPTY
    if len(items) == 1:
        return next(iter(items))
    return RegexNode("union", children=tuple(sorted(items, key=_format)))


def _concat(*nodes):
    items = []
    for node in nodes:
        if node.op == "empty":
            return EMPTY
        if node.op == "epsilon":
            continue
        items.extend(node.children if node.op == "concat" else (node,))
    if not items:
        return EPSILON
    if len(items) == 1:
        return items[0]
    return RegexNode("concat", children=tuple(items))


def _star(node):
    if node.op in {"empty", "epsilon"}:
        return EPSILON
    if node.op == "star":
        return node
    return RegexNode("star", children=(node,))


def _format(node, parent_precedence=0):
    precedence = {"union": 1, "concat": 2, "star": 3,
                  "symbol": 4, "epsilon": 4, "empty": 4}[node.op]
    if node.op == "empty":
        result = "∅"
    elif node.op == "epsilon":
        result = "()"
    elif node.op == "symbol":
        value = node.value
        result = "\\" + value if value in "|*+?()\\" else value
    elif node.op == "union":
        result = "|".join(_format(child, precedence) for child in node.children)
    elif node.op == "concat":
        result = "".join(_format(child, precedence) for child in node.children)
    else:
        child = node.children[0]
        result = f"({_format(child)})*"
    return f"({result})" if precedence < parent_precedence else result


class _Parser:
    def __init__(self, source):
        self.source = source
        self.index = 0
        self.alphabet = set()

    def parse(self):
        node = self.parse_union()
        if self.index != len(self.source):
            raise ValueError(f"Caractere inattendu dans l'expression a la position {self.index}")
        return node

    def parse_union(self):
        parts = [self.parse_concat()]
        while self.peek() == "|":
            self.index += 1
            parts.append(self.parse_concat())
        return _union(*parts)

    def parse_concat(self):
        parts = []
        while self.index < len(self.source) and self.peek() not in ")|":
            parts.append(self.parse_repeat())
        return _concat(*parts)

    def parse_repeat(self):
        node = self.parse_atom()
        while self.peek() in {"*", "+", "?"}:
            operator = self.source[self.index]
            self.index += 1
            if operator == "*":
                node = _star(node)
            elif operator == "+":
                node = _concat(node, _star(node))
            else:
                node = _union(EPSILON, node)
        return node

    def parse_atom(self):
        char = self.peek()
        if char is None:
            raise ValueError("Expression reguliere incomplete")
        if char == "(":
            self.index += 1
            if self.peek() == ")":
                self.index += 1
                return EPSILON
            node = self.parse_union()
            if self.peek() != ")":
                raise ValueError("Parenthese fermante manquante")
            self.index += 1
            return node
        if char in "|)*+?":
            raise ValueError(f"Operateur inattendu : {char}")
        if char == "\\":
            self.index += 1
            if self.index >= len(self.source):
                raise ValueError("Echappement incomplet")
            char = self.source[self.index]
        self.index += 1
        self.alphabet.add(char)
        return _symbol(char)

    def peek(self):
        return self.source[self.index] if self.index < len(self.source) else None


class RegexAST:
    """Parse, simplifie et transforme un AST regex (|, concatenation, *, +, ?)."""

    def __init__(self, expression, input_symbols=None):
        if isinstance(expression, RegexNode):
            self.root = expression
            self.alphabet = frozenset(input_symbols or self._symbols(expression))
        else:
            parser = _Parser(expression)
            self.root = parser.parse()
            self.alphabet = frozenset(input_symbols or parser.alphabet)

    @classmethod
    def empty(cls, input_symbols=()):
        """Construit l'expression vide (langage vide)."""
        return cls(EMPTY, input_symbols)

    @staticmethod
    def _symbols(node):
        if node.op == "symbol":
            return {node.value}
        return set().union(*(RegexAST._symbols(c) for c in node.children)) if node.children else set()

    def nullable(self):
        """Indique si l'expression accepte epsilon."""
        def visit(node):
            if node.op == "epsilon" or node.op == "star":
                return True
            if node.op in {"symbol", "empty"}:
                return False
            values = [visit(child) for child in node.children]
            return any(values) if node.op == "union" else all(values)
        return visit(self.root)

    def derivative(self, symbol):
        """Retourne la derivee de Brzozowski par ``symbol`` avec simplification."""
        def derive(node):
            if node.op in {"empty", "epsilon"}:
                return EMPTY
            if node.op == "symbol":
                return EPSILON if node.value == symbol else EMPTY
            if node.op == "union":
                return _union(*(derive(c) for c in node.children))
            if node.op == "star":
                child = node.children[0]
                return _concat(derive(child), _star(child))
            # D(r1...rn) = D(r1)r2...rn | nullable(r1)D(r2)...
            terms = []
            prefix_nullable = True
            for index, child in enumerate(node.children):
                if not prefix_nullable:
                    break
                terms.append(_concat(derive(child), *node.children[index + 1:]))
                prefix_nullable = self._nullable(child)
            return _union(*terms)
        return RegexAST(derive(self.root), self.alphabet)

    @staticmethod
    def _nullable(node):
        if node.op in {"epsilon", "star"}:
            return True
        if node.op in {"empty", "symbol"}:
            return False
        values = [RegexAST._nullable(child) for child in node.children]
        return any(values) if node.op == "union" else all(values)

    def simplify(self):
        """Retourne un AST simplifie (les constructeurs maintiennent la forme normale)."""
        return RegexAST(self.root, self.alphabet)

    def __str__(self):
        return _format(self.root)

    def to_regex(self) -> Optional[str]:
        """Produit une expression compatible avec automata-lib; None represente ∅."""
        return None if self.root.op == "empty" else str(self)

    def firstpos(self):
        """Calcule les positions de premiere occurrence dans l'AST."""
        return self._position_data()[0]

    def followpos(self):
        """Calcule followpos pour chaque occurrence de symbole (positions 1..n)."""
        return self._position_data()[1]

    def _position_data(self):
        counter, follows = [0], {}

        def visit(node):
            if node.op == "symbol":
                counter[0] += 1
                position = counter[0]
                follows[position] = set()
                return False, {position}, {position}
            if node.op in {"epsilon", "empty"}:
                return node.op == "epsilon", set(), set()
            if node.op == "union":
                infos = [visit(child) for child in node.children]
                return (any(x[0] for x in infos),
                        set().union(*(x[1] for x in infos)),
                        set().union(*(x[2] for x in infos)))
            if node.op == "star":
                nullable, first, last = visit(node.children[0])
                for position in last:
                    follows[position].update(first)
                return True, first, last
            infos = [visit(child) for child in node.children]
            for index, left in enumerate(infos[:-1]):
                first_right = set()
                for right in infos[index + 1:]:
                    first_right.update(right[1])
                    if not right[0]:
                        break
                for position in left[2]:
                    follows[position].update(first_right)
            first, last = set(), set()
            for nullable, first_child, _ in infos:
                first.update(first_child)
                if not nullable:
                    break
            for nullable, _, last_child in reversed(infos):
                last.update(last_child)
                if not nullable:
                    break
            return all(x[0] for x in infos), first, last

        _, first, _ = visit(self.root)
        return frozenset(first), {p: frozenset(v) for p, v in follows.items()}

    def to_dfa(self):
        """Construit directement un DFA en explorant les derivees accessibles."""
        from automata_extensions.fa import ExtendedDFA
        start = self.root
        states, state_ids, transitions, queue = {start}, {start: 0}, {}, deque([start])
        while queue:
            expression = queue.popleft()
            source = state_ids[expression]
            transitions[source] = {}
            for symbol in sorted(self.alphabet):
                target = RegexAST(expression, self.alphabet).derivative(symbol).root
                if target not in state_ids:
                    state_ids[target] = len(state_ids)
                    states.add(target)
                    queue.append(target)
                transitions[source][symbol] = state_ids[target]
        finals = {state_ids[node] for node in states if RegexAST._nullable(node)}
        return ExtendedDFA(states=set(state_ids.values()), input_symbols=set(self.alphabet),
                           transitions=transitions, initial_state=0, final_states=finals)
