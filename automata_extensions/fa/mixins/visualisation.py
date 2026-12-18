"""Export texte DOT, TikZ et rendu Graphviz des automates finis."""

from __future__ import annotations

import math
import html
import json
import shutil
import subprocess


class VisualisationMixin:
    """Methodes de visualisation basees sur une representation DOT."""

    @staticmethod
    def _quote(text):
        return str(text).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")

    @staticmethod
    def _quote_tikz(text):
        replacements = {
            "\\": r"\textbackslash{}", "{": r"\{", "}": r"\}",
            "$": r"\$", "&": r"\&", "#": r"\#", "%": r"\%",
            "_": r"\_", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}",
        }
        return "".join(replacements.get(char, char) for char in str(text))

    def to_dot(self) -> str:
        """Produit la description Graphviz DOT de l'automate. O(|Q|+|E|)."""
        states = sorted(self.states, key=repr)
        ids = {state: f"q{i}" for i, state in enumerate(states)}
        lines = ["digraph Automaton {", "  rankdir=LR;", "  __start [shape=point];",
                 f'  __start -> {ids[self.initial_state]};']
        for state in states:
            shape = "doublecircle" if state in self.final_states else "circle"
            lines.append(f'  {ids[state]} [shape={shape}, label="{self._quote(state)}"];')
        for source in sorted(self.transitions, key=repr):
            row = self.transitions[source]
            for symbol in sorted(row, key=repr):
                for target in sorted(self._targets(row[symbol]), key=repr):
                    lines.append(f'  {ids[source]} -> {ids[target]} [label="{self._quote(symbol or "ε")}"];')
        lines.append("}")
        return "\n".join(lines)

    def dot(self) -> str:
        """Alias court de ``to_dot``. O(|Q| + |E|)."""
        return self.to_dot()

    def graph(self):
        """Construit un objet ``graphviz.Digraph`` pour personnalisation.

        Returns
        -------
        graphviz.Digraph
            Graphe dirige de l'automate, avec un noeud par etat.

        Raises
        ------
        RuntimeError
            Si l'extra Python ``graphviz`` n'est pas installe.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        try:
            from graphviz import Digraph
        except ImportError as error:
            raise RuntimeError(
                "Installe l'extra visuel avec `python -m pip install -e '.[visual]'`."
            ) from error

        states = sorted(self.states, key=repr)
        identifiers = {state: f"q{index}" for index, state in enumerate(states)}
        graph = Digraph(name="Automaton")
        graph.attr(rankdir="LR")
        graph.node("__start", shape="point")
        graph.edge("__start", identifiers[self.initial_state])
        for state in states:
            graph.node(identifiers[state], label=str(state),
                       shape="doublecircle" if state in self.final_states else "circle")
        for source in sorted(self.transitions, key=repr):
            row = self.transitions[source]
            for symbol in sorted(row, key=repr):
                for target in sorted(self._targets(row[symbol]), key=repr):
                    graph.edge(identifiers[source], identifiers[target], label=symbol or "ε")
        return graph

    def render(self, format="svg", filepath=None) -> bytes:
        """Rend le graphe avec Graphviz (SVG, PDF ou PNG)."""
        if format not in {"svg", "pdf", "png"}:
            raise ValueError("Format accepte : svg, pdf ou png")
        dot = shutil.which("dot")
        rendered = None
        if dot is not None:
            try:
                rendered = self.graph().pipe(format=format)
            except RuntimeError:
                # L'extra Python graphviz est optionnel; le CLI Graphviz suffit.
                rendered = None
        if dot is None and __import__("os").path.isfile(r"C:\Program Files\Graphviz\bin\dot.exe"):
            dot = r"C:\Program Files\Graphviz\bin\dot.exe"
        if dot is None:
            raise RuntimeError("Graphviz (dot) est introuvable. Installe-le ou ajoute son dossier bin au PATH.")
        if rendered is None:
            result = subprocess.run([dot, f"-T{format}"], input=self.to_dot().encode("utf-8"),
                                    capture_output=True, check=True)
            rendered = result.stdout
        if filepath:
            with open(filepath, "wb") as stream:
                stream.write(rendered)
        return rendered

    def svg(self, filepath=None) -> bytes:
        """Exporte le diagramme en SVG."""
        return self.render("svg", filepath)

    def pdf(self, filepath=None) -> bytes:
        """Exporte le diagramme en PDF."""
        return self.render("pdf", filepath)

    def png(self, filepath=None) -> bytes:
        """Exporte le diagramme en PNG."""
        return self.render("png", filepath)

    def draw(self, format="svg", filepath=None) -> bytes:
        """Dessine ou enregistre le diagramme dans un format Graphviz."""
        return self.render(format, filepath)

    def to_svg(self, filepath=None) -> bytes:
        """Alias explicite de l'export SVG."""
        return self.svg(filepath)

    def to_pdf(self, filepath=None) -> bytes:
        """Alias explicite de l'export PDF."""
        return self.pdf(filepath)

    def to_png(self, filepath=None) -> bytes:
        """Alias explicite de l'export PNG."""
        return self.png(filepath)

    def tikz(self) -> str:
        """Produit un diagramme TikZ simple sans dependance supplementaire."""
        states = sorted(self.states, key=repr)
        if not states:
            return "\\begin{tikzpicture}\\end{tikzpicture}"
        positions = {}
        for index, state in enumerate(states):
            angle = 2 * math.pi * index / max(1, len(states))
            positions[state] = (3 * math.cos(angle), 3 * math.sin(angle))
        lines = [r"\begin{tikzpicture}[->,>=stealth,auto,node distance=2cm]"]
        for index, state in enumerate(states):
            x, y = positions[state]
            shape = "draw,double,circle" if state in self.final_states else "draw,circle"
            lines.append(f'\\node[{shape}] (q{index}) at ({x:.2f},{y:.2f}) {{{self._quote_tikz(state)}}};')
        ids = {state: f"q{i}" for i, state in enumerate(states)}
        start_x, start_y = positions[self.initial_state]
        lines.append(f"\\node[inner sep=0pt] (start) at ({start_x-1:.2f},{start_y:.2f}) {{}};")
        lines.append(f"\\path (start) edge ({ids[self.initial_state]});")
        for source in sorted(self.transitions, key=repr):
            row = self.transitions[source]
            for symbol in sorted(row, key=repr):
                for target in sorted(self._targets(row[symbol]), key=repr):
                    lines.append(f"\\path ({ids[source]}) edge node {{{self._quote_tikz(symbol or 'ε')}}} ({ids[target]});")
        lines.append(r"\end{tikzpicture}")
        return "\n".join(lines)

    def latex(self) -> str:
        """Alias de l'export TikZ utilisable dans un document LaTeX."""
        return self.tikz()

    def animate_html(self, word, filepath=None) -> str:
        """Cree une animation HTML autonome de la trace d'execution du mot."""
        trace = self.trace(word)
        steps = []
        is_nfa = any(base.__name__ == "NFA" for base in type(self).__mro__)
        for index, states in enumerate(trace):
            if is_nfa:
                active = sorted((str(state) for state in states))
            else:
                active = [str(states)]
            steps.append({"index": index, "symbol": "∅" if index == 0 else str(word[index - 1]),
                          "active": active})
        safe_json = json.dumps(steps, ensure_ascii=False).replace("<", "\\u003c").replace("&", "\\u0026")
        document = f"""<!doctype html>
<html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Simulation d'automate</title>
<style>body{{font:16px system-ui,sans-serif;max-width:760px;margin:3rem auto;padding:0 1rem;color:#202124}} .state{{display:inline-block;padding:.5rem .8rem;margin:.3rem;border:1px solid #777;border-radius:1rem}} .active{{background:#d7ebff;border-color:#1769aa;font-weight:700}} input{{width:100%}} button{{padding:.45rem .8rem}}</style>
<h1>Simulation de l'automate</h1><p>Mot lu : <code>{html.escape(str(word))}</code></p>
<label for="step">Etape</label><input id="step" type="range" min="0" max="{len(steps)-1}" value="0">
<button id="play" type="button">Lire l'animation</button><p id="caption" aria-live="polite"></p><div id="states"></div>
<script id="trace" type="application/json">{safe_json}</script>
<script>
const steps=JSON.parse(document.querySelector('#trace').textContent), slider=document.querySelector('#step');
const caption=document.querySelector('#caption'), states=document.querySelector('#states');
function show(i){{const s=steps[i]; caption.textContent='Etape '+i+' — symbole lu : '+s.symbol+' — etats actifs : '+(s.active.join(', ')||'aucun'); states.replaceChildren(...s.active.map(q=>{{const e=document.createElement('span');e.className='state active';e.textContent=q;return e}}));}}
slider.addEventListener('input',()=>show(Number(slider.value))); let timer=null;
document.querySelector('#play').addEventListener('click',function(){{if(timer){{clearInterval(timer);timer=null;this.textContent="Lire l'animation";return}}this.textContent='Pause';timer=setInterval(()=>{{if(Number(slider.value)>=Number(slider.max)){{clearInterval(timer);timer=null;this.textContent="Lire l'animation";return}}slider.value=Number(slider.value)+1;show(Number(slider.value))}},700)}});show(0);
</script></html>"""
        if filepath:
            with open(filepath, "w", encoding="utf-8") as stream:
                stream.write(document)
        return document
