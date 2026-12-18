"""Grammaires algebriques (CFG), analyseur et arbres de derivation."""

from dataclasses import dataclass
import shutil
import subprocess

from .base import Grammar


@dataclass(frozen=True)
class Leaf:
    """Feuille terminale d'un arbre de derivation."""
    symbol: str


@dataclass(frozen=True)
class ParseNode:
    """Noeud non terminal et production utilisee dans un arbre."""
    symbol: str
    production: tuple
    children: tuple

    def to_dot(self):
        """Produit une representation DOT de l'arbre de derivation."""
        lines = ["digraph ParseTree {", "  rankdir=TB;"]
        counter = [0]

        def escape(value):
            return str(value).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")

        def visit(node):
            node_id = f"n{counter[0]}"
            counter[0] += 1
            if isinstance(node, ParseNode):
                rule = "".join(node.production) if node.production else "ε"
                label = f"{node.symbol} → {rule}"
                lines.append(f'  {node_id} [shape=box,label="{escape(label)}"];')
                for child in node.children:
                    child_id = visit(child)
                    lines.append(f"  {node_id} -> {child_id};")
            else:
                lines.append(f'  {node_id} [shape=ellipse,label="{escape(node.symbol)}"];')
            return node_id

        visit(self)
        lines.append("}")
        return "\n".join(lines)

    def render(self, format="svg", filepath=None):
        """Rend l'arbre en SVG, PDF ou PNG a l'aide de Graphviz."""
        if format not in {"svg", "pdf", "png"}:
            raise ValueError("Format accepte : svg, pdf ou png")
        dot = shutil.which("dot")
        if dot is None:
            dot = r"C:\Program Files\Graphviz\bin\dot.exe"
        result = subprocess.run([dot, f"-T{format}"], input=self.to_dot().encode("utf-8"),
                                capture_output=True, check=True)
        if filepath:
            with open(filepath, "wb") as stream:
                stream.write(result.stdout)
        return result.stdout


class ContextFreeGrammar(Grammar):
    """Grammaire hors-contexte sous la forme d'un dictionnaire de productions.

    Chaque partie droite est un tuple de symboles; le tuple vide represente
    epsilon. Les terminaux sont les symboles absents des cles du dictionnaire.
    """

    def __init__(self, start_symbol, productions):
        super().__init__(start_symbol, productions)
        self.terminals = frozenset(symbol for alternatives in self.productions.values()
                                   for rhs in alternatives for symbol in rhs
                                   if symbol not in self.nonterminals)

    def derive(self, sentential_form):
        """Genere toutes les derivations en une etape d'une forme donnee."""
        form = tuple(sentential_form)
        results = []
        for index, symbol in enumerate(form):
            if symbol in self.nonterminals:
                for rhs in self.productions[symbol]:
                    results.append(form[:index] + rhs + form[index + 1:])
        return tuple(results)

    def parse_tree(self, word):
        """Analyse ``word`` et retourne un arbre, ou leve ValueError s'il est refuse."""
        memo, active = {}, set()

        def parse_nonterminal(symbol, begin, end):
            key = (symbol, begin, end)
            if key in memo:
                return memo[key]
            if key in active:
                return None
            active.add(key)
            for rhs in self.productions[symbol]:
                children = parse_sequence(rhs, 0, begin, end)
                if children is not None:
                    node = ParseNode(symbol, rhs, tuple(children))
                    memo[key] = node
                    active.remove(key)
                    return node
            active.remove(key)
            memo[key] = None
            return None

        def parse_sequence(rhs, index, begin, end):
            if index == len(rhs):
                return [] if begin == end else None
            symbol = rhs[index]
            if symbol not in self.nonterminals:
                if not word.startswith(symbol, begin):
                    return None
                next_position = begin + len(symbol)
                rest = parse_sequence(rhs, index + 1, next_position, end)
                return None if rest is None else [Leaf(symbol)] + rest
            for split in range(begin, end + 1):
                child = parse_nonterminal(symbol, begin, split)
                if child is None:
                    continue
                rest = parse_sequence(rhs, index + 1, split, end)
                if rest is not None:
                    return [child] + rest
            return None

        tree = parse_nonterminal(self.start_symbol, 0, len(word))
        if tree is None:
            raise ValueError(f"Le mot {word!r} n'appartient pas au langage de la grammaire")
        return tree

    def parse(self, word):
        """Teste si un mot appartient a la grammaire."""
        try:
            self.parse_tree(word)
            return True
        except ValueError:
            return False

    def _derivation(self, word, rightmost=False):
        root = self.parse_tree(word)
        frontier = [(self.start_symbol, root)]
        forms = [tuple([self.start_symbol])]
        while any(symbol in self.nonterminals for symbol, _ in frontier):
            indices = [i for i, (symbol, _) in enumerate(frontier) if symbol in self.nonterminals]
            index = indices[-1] if rightmost else indices[0]
            _, node = frontier[index]
            replacements = []
            for symbol, child in zip(node.production, node.children):
                replacements.append((symbol, child if isinstance(child, ParseNode) else None))
            frontier[index:index + 1] = replacements
            forms.append(tuple(symbol for symbol, _ in frontier))
        return tuple(forms)

    def leftmost_derivation(self, word):
        """Retourne les formes successives d'une derivation la plus a gauche."""
        return self._derivation(word, rightmost=False)

    def rightmost_derivation(self, word):
        """Retourne les formes successives d'une derivation la plus a droite."""
        return self._derivation(word, rightmost=True)

    def draw(self, word, format="svg", filepath=None):
        """Dessine l'arbre de derivation d'un mot accepte."""
        return self.parse_tree(word).render(format=format, filepath=filepath)

    def to_npda(self):
        """Construit un NPDA standard qui reconnait le langage de la grammaire."""
        from automata.pda.npda import NPDA
        if any(len(symbol) != 1 for symbol in self.terminals):
            raise ValueError("automata-lib NPDA attend des terminaux unitaires")
        bottom, initial, state = "__bottom__", "q_init", "q_work"
        while bottom in self.nonterminals or bottom in self.terminals:
            bottom += "_"
        stack_symbols = set(self.nonterminals) | set(self.terminals) | {bottom}
        transitions = {initial: {"": {bottom: {(state, (self.start_symbol, bottom))}}},
                       state: {"": {}}}
        for nonterminal, alternatives in self.productions.items():
            transitions[state][""].setdefault(nonterminal, set())
            for rhs in alternatives:
                transitions[state][""][nonterminal].add((state, tuple(rhs)))
        for terminal in self.terminals:
            transitions[state].setdefault(terminal, {}).setdefault(terminal, set()).add((state, ()))
        transitions[state][""].setdefault(bottom, set()).add((state, ()))
        return NPDA(states={initial, state}, input_symbols=set(self.terminals), stack_symbols=stack_symbols,
                    transitions=transitions, initial_state=initial, initial_stack_symbol=bottom,
                    final_states=set(), acceptance_mode="empty_stack")

    def to_pda(self):
        """Alias de ``to_npda`` pour la conversion standard CFG vers PDA."""
        return self.to_npda()
