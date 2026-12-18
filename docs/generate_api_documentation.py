"""Generate the French API reference PDF for this project.

Run from the repository root after installing the ``docs`` extra:
    python docs/generate_api_documentation.py
"""
from __future__ import annotations

import inspect
import contextlib
import io
import os
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

# Optional build-time aid for using the project's installed automata-lib while
# generating with another Python that already provides ReportLab.
extra_site = os.environ.get("AUTOMATA_EXTENSIONS_SITE_PACKAGES")
if extra_site:
    sys.path.append(extra_site)
    # An optional, partially installed pygraphviz binary can be present in a
    # local virtualenv. Tell automata-lib to treat that optional extra as absent.
    if os.environ.get("AUTOMATA_EXTENSIONS_SKIP_OPTIONAL_PYGRAPHVIZ") == "1":
        import importlib.util
        _original_find_spec = importlib.util.find_spec
        importlib.util.find_spec = lambda name, *args, **kwargs: (
            None if name == "pygraphviz" else _original_find_spec(name, *args, **kwargs)
        )

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs"))

from exemples_algorithmes import EXEMPLES_62

from automata_extensions.fa import ExtendedDFA, ExtendedFA, ExtendedGNFA, ExtendedNFA
from automata_extensions.fa.equations import (concat as regex_concat,
    solve_arden, solve_system, star as regex_star, union as regex_union)
from automata_extensions.grammar import (ContextFreeGrammar,
    ContextSensitiveGrammar, Grammar, Leaf, ParseNode, RegularGrammar,
    UnrestrictedGrammar)
from automata_extensions.language import Language, RegularLanguage
from automata_extensions.regex import RegexAST, RegexNode

OUT = ROOT / "docs" / "Documentation_API.pdf"

# The classes are named explicitly so the reference also includes classes that
# inherit their public methods from a mixin or from automata-lib.
CLASSES = [ExtendedFA, ExtendedDFA, ExtendedNFA, ExtendedGNFA, Grammar,
           RegularGrammar, ContextFreeGrammar, ContextSensitiveGrammar,
           UnrestrictedGrammar, Leaf, ParseNode, Language, RegularLanguage,
           RegexAST, RegexNode]
from automata_extensions.fa.mixins.analyse import AnalyseMixin
from automata_extensions.fa.mixins.conversions import ConversionMixin
from automata_extensions.fa.mixins.nfa import NFAMixin
from automata_extensions.fa.mixins.visualisation import VisualisationMixin
CLASSES += [AnalyseMixin, ConversionMixin, NFAMixin, VisualisationMixin]
FUNCTIONS = [regex_union, regex_concat, regex_star, solve_arden, solve_system]

EXAMPLES = [
    ("Créer un DFA, parcourir ses états et tester un mot", """from automata_extensions.fa import ExtendedDFA
dfa = ExtendedDFA.from_regex("a*b", {"a", "b"})
print(dfa.dfs_iterative())
print(dfa.bfs())
assert dfa.is_accessible(dfa.initial_state)
assert dfa.run("aaab")"""),
    ("Élaguer les états inutiles et analyser le langage", """useful = dfa.useful_states()
trimmed = dfa.trim()
print(useful, trimmed.is_trim())
print(dfa.is_empty(), dfa.is_finite(), dfa.is_infinite())"""),
    ("Compléter, complémenter et comparer des DFA", """other = ExtendedDFA.from_regex("b*", {"a", "b"})
complete = dfa.complete()
complement = dfa.complement()
print(dfa.is_language_subset(other))
print(dfa.is_language_equivalent(other))
print(dfa.is_language_disjoint(other))
print(dfa.product(other).states)"""),
    ("Construire et transformer un AFN avec epsilon", """from automata_extensions.fa import ExtendedNFA
nfa = ExtendedNFA.from_regex("a|b", {"a", "b"})
print(nfa.epsilon_closure(nfa.initial_state))
dfa2 = nfa.remove_epsilon().determinize()
assert dfa2.run("a")"""),
    ("Convertir entre regex et automate", """ast = dfa.to_regex_ast()
print(ast.nullable(), ast.derivative("a"))
print(dfa.to_regex())
ExtendedDFA.from_regex_ast("a*b", {"a", "b"})
ExtendedDFA.simplify_regex("a|a", {"a", "b"})
ExtendedDFA.solve_arden_equation("a", "b")
brzozowski = dfa.to_brzozowski_minimal()"""),
    ("Convertir un automate en grammaire régulière", """from automata_extensions.grammar import RegularGrammar
rg = RegularGrammar.from_automaton(dfa)
back = rg.to_nfa()
print(rg.derive((rg.start_symbol,)))"""),
    ("Parser une grammaire hors-contexte et obtenir un arbre", """from automata_extensions.grammar import ContextFreeGrammar
cfg = ContextFreeGrammar("S", {"S": [("a", "S", "b"), ()]})
tree = cfg.parse_tree("aabb")
cfg.derive(("S",))
print(cfg.parse("aabb"), cfg.leftmost_derivation("aabb"))
print(cfg.rightmost_derivation("aabb"), tree.to_dot())"""),
    ("Utiliser la façade Language", """from automata_extensions.language import Language
language = Language(dfa)
print(language.alphabet, language.accepts("ab"), language.enumerate(max_length=3))
print(language.to_regex(), language.is_empty())"""),
    ("Visualiser en DOT et en TikZ", """print(dfa.to_dot())
print(dfa.tikz())
# svg/pdf/png demandent aussi l'exécutable système Graphviz (dot)."""),
    ("Résoudre des équations régulières", """from automata_extensions.fa.equations import solve_arden
print(solve_arden("a", "b"))"""),
    ("Grammaires génériques, contextuelles et non restreintes", """from automata_extensions.grammar import Grammar, ContextSensitiveGrammar, UnrestrictedGrammar
grammar = Grammar("S", {"S": [("a", "S"), ("b",)]})
print(grammar.derive(("S",)), grammar.generate(max_steps=3))
contextual = ContextSensitiveGrammar("S", {"S": [("a", "S", "b"), ("a", "b")]})
assert contextual.parse("aabb")
unrestricted = UnrestrictedGrammar("S", {"S": [("a", "S"), ("b",)]})
print(unrestricted.generate(max_steps=3))"""),
    ("Toutes les opérations de la façade de langage", """from automata_extensions.language import Language, RegularLanguage
language = Language(dfa)
other_language = RegularLanguage(other)
RegularLanguage.from_regex("a*")
language.union(other_language); language.intersection(other_language)
language.difference(other_language); language.concatenate(other_language)
language.star(); language.reverse(); language.shuffle(other_language)
language.is_subset_of(other_language); language.is_equivalent_to(other_language)
language.is_disjoint_from(other_language); language.to_dfa(); language.to_nfa()
language.to_regular_grammar(); language.to_cfg(); language.contains("b")"""),
    ("API complète de l'AST regex", """from automata_extensions.regex import RegexAST, RegexNode
ast = RegexAST("(a|b)*abb", {"a", "b"})
print(ast.nullable(), ast.derivative("a"), ast.simplify(), ast.to_regex())
print(ast.firstpos(), ast.followpos(), ast.to_dfa().run("aabb"))
empty_ast = RegexAST.empty({"a", "b"})
node = RegexNode("symbol", "a")
print(empty_ast.to_regex(), node)"""),
    ("Arbres, PDA et types de grammaire", """from automata_extensions.grammar import Leaf, ParseNode, ContextFreeGrammar
cfg = ContextFreeGrammar("S", {"S": [("a", "S", "b"), ()]})
tree = cfg.parse_tree("aabb")
assert cfg.parse("aabb")
cfg.to_npda(); cfg.to_pda()
if __import__("shutil").which("dot"):
    cfg.draw("aabb")
    tree.render("svg")
print(Leaf("a"), ParseNode("S", ("a", "b"), (Leaf("a"), Leaf("b"))).to_dot())"""),
    ("Objets DFA, AFN, automate étendu et GNFA", """from automata_extensions.fa import ExtendedFA, ExtendedGNFA
assert isinstance(dfa, ExtendedFA)
assert isinstance(nfa, ExtendedFA)
gnfa = dfa.to_gnfa()
assert isinstance(gnfa, ExtendedGNFA)
assert isinstance(dfa.to_nfa(), ExtendedNFA)
assert isinstance(nfa.to_dfa(), ExtendedDFA)"""),
    ("Exports et animation de visualisation", """import shutil
try:
    dot_graph = dfa.graph()
    print(dot_graph.source)
except RuntimeError:
    print("Installer l'extra visual pour obtenir un objet Digraph")
if shutil.which("dot"):
    dfa.render("svg"); dfa.svg(); dfa.pdf(); dfa.png(); dfa.draw("svg")
    dfa.to_svg(); dfa.to_pdf(); dfa.to_png()
else:
    print("Installer Graphviz pour les rendus")
print(dfa.animate_html("aaab")[:60])"""),
    ("Opérations propres aux AFN", """nfa_other = ExtendedNFA.from_regex("ab", {"a", "b"})
nfa.concatenate(nfa_other); nfa.kleene_star(); nfa.union_nfa(nfa_other)
nfa.union(nfa_other); nfa.shuffle(nfa_other); nfa.intersection(nfa_other)
nfa.difference(nfa_other); nfa.is_language_equivalent(nfa.copy())
nfa.is_language_subset(nfa_other); nfa.is_language_disjoint(nfa_other)
nfa.complement(); nfa.is_universal()"""),
    ("Fonctions publiques de combinaison d'expressions", """from automata_extensions.fa.equations import union, concat, star, solve_arden, solve_system
print(union("a", "b"), concat("a", "b"), star("a"))
print(solve_arden("a", "b"))
print(solve_system({"X": {"coefficients": {"X": "a"}, "constant": "b"}}, "X"))
ExtendedDFA.solve_language_equations({"X": {"coefficients": {"X": "a"}, "constant": "b"}}, "X")"""),
    ("Mixins étendus des DFA et AFN", """from automata_extensions.fa.mixins.analyse import AnalyseMixin
from automata_extensions.fa.mixins.conversions import ConversionMixin
from automata_extensions.fa.mixins.nfa import NFAMixin
from automata_extensions.fa.mixins.visualisation import VisualisationMixin
assert isinstance(dfa, AnalyseMixin) and isinstance(dfa, ConversionMixin)
assert isinstance(nfa, NFAMixin) and isinstance(dfa, VisualisationMixin)"""),
]

def page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#526071"))
    canvas.drawString(18 * mm, 12 * mm, "Extension pédagogique d'automata-lib | Adlane Youssra")
    canvas.drawRightString(192 * mm, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()


def public_members(cls):
    members = []
    for name, member in inspect.getmembers(cls):
        if name.startswith("_") or not (inspect.isfunction(member) or inspect.ismethod(member)):
            continue
        try:
            signature = str(inspect.signature(member))
            source_file = inspect.getsourcefile(member)
        except (TypeError, ValueError):
            signature = "(...)"
            source_file = None
        if not source_file or Path(source_file).resolve().is_relative_to(Path(ROOT).resolve()) is False:
            continue
        doc = inspect.getdoc(member) or "Méthode publique héritée ou sans description dédiée."
        doc = " ".join(doc.split())
        members.append((name, signature, doc))
    return members


def build():
    # Execute every published example in order with a shared namespace, matching
    # the copy/paste instructions in the PDF.
    example_namespace = {}
    for title, code in EXAMPLES:
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile(code, f"<exemple: {title}>", "exec"), example_namespace)
        except Exception as exc:
            raise RuntimeError(f"Exemple non exécutable : {title}: {exc}") from exc

    # Verify each numbered requirement's example in the same shared context.
    import shutil
    import os
    example_namespace.update({
        "ExtendedDFA": ExtendedDFA, "ExtendedNFA": ExtendedNFA,
        "dfa": ExtendedDFA.from_regex("a*b", {"a", "b"}),
        "other": ExtendedDFA.from_regex("b*", {"a", "b"}),
        "nfa": ExtendedNFA.from_regex("a|b", {"a", "b"}),
        "cfg": ContextFreeGrammar("S", {"S": [("a", "S", "b"), ()]}),
        "regex_ast": RegexAST("(a|b)*abb", {"a", "b"}),
        "solve_arden": solve_arden,
        "solve_language_equations": solve_system,
        "graphviz_disponible": bool(shutil.which("dot") or os.path.isfile(r"C:\Program Files\Graphviz\bin\dot.exe")),
    })
    for number, title, code in EXEMPLES_62:
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile(code, f"<point {number}: {title}>", "exec"), example_namespace)
        except Exception as exc:
            raise RuntimeError(f"Exemple du point {number} non exécutable ({title}): {exc}") from exc

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"],
                              fontName="Helvetica-Bold", fontSize=25, leading=31,
                              textColor=colors.HexColor("#17365D"), alignment=TA_CENTER,
                              spaceAfter=15))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading1"],
                              textColor=colors.HexColor("#17365D"), spaceBefore=12))
    styles.add(ParagraphStyle(name="Subsection", parent=styles["Heading2"],
                              textColor=colors.HexColor("#245A81"), fontSize=11))
    styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontSize=8,
                              leading=10, spaceAfter=3))
    styles.add(ParagraphStyle(name="CodeSmall", fontName="Courier", fontSize=7.2,
                              leading=9, backColor=colors.HexColor("#F2F5F8"),
                              borderPadding=6, leftIndent=5, rightIndent=5,
                              spaceAfter=9))
    story = [Spacer(1, 35 * mm), Paragraph("Documentation de l'API", styles["CoverTitle"]),
             Paragraph("Extension pédagogique de la bibliothèque Python automata-lib",
                       styles["Heading2"]), Spacer(1, 8 * mm),
             Paragraph("Auteur : Adlane Youssra | Licence du projet : MIT", styles["BodyText"]),
             Spacer(1, 5 * mm), Paragraph("Version 0.1.0 — 29 novembre 2026", styles["BodyText"]),
             Spacer(1, 15 * mm),
             Paragraph("Ce document décrit les classes et méthodes publiques développées dans le paquet. "
                       "Les membres hérités uniquement d'automata-lib ne sont pas répétés ici. "
                       "Les exemples utilisent un DFA qui reconnaît a*b. Pour les exécuter, installer "
                       "d'abord le paquet et ses dépendances, puis copier le bloc de préparation ci-dessous.",
                       styles["BodyText"]), PageBreak()]

    story += [Paragraph("Démarrage rapide", styles["Section"]),
              Paragraph("Installation depuis la racine du dépôt :", styles["BodyText"]),
              Preformatted("python -m pip install -e .", styles["CodeSmall"]),
              Paragraph("Exemple autonome minimal :", styles["BodyText"]),
              Preformatted("from automata_extensions.fa import ExtendedDFA\n"
                           "dfa = ExtendedDFA.from_regex(\"a*b\", {\"a\", \"b\"})\n"
                           "assert dfa.run(\"aaab\")\n"
                           "print(dfa.bfs())\n"
                           "print(dfa.to_regex())", styles["CodeSmall"]),
              Paragraph("Préparation commune à tous les exemples (à exécuter une fois dans le même interpréteur) :",
                        styles["BodyText"]),
              Preformatted("from shutil import which\n"
                           "from automata_extensions.fa import ExtendedDFA, ExtendedNFA\n"
                           "from automata_extensions.fa.equations import solve_arden, solve_system\n"
                           "from automata_extensions.grammar import ContextFreeGrammar\n"
                           "from automata_extensions.regex import RegexAST\n"
                           "dfa = ExtendedDFA.from_regex(\"a*b\", {\"a\", \"b\"})\n"
                           "other = ExtendedDFA.from_regex(\"b*\", {\"a\", \"b\"})\n"
                           "nfa = ExtendedNFA.from_regex(\"a|b\", {\"a\", \"b\"})\n"
                           "cfg = ContextFreeGrammar(\"S\", {\"S\": [(\"a\", \"S\", \"b\"), ()]})\n"
                           "regex_ast = RegexAST(\"(a|b)*abb\", {\"a\", \"b\"})\n"
                           "graphviz_disponible = which(\"dot\") is not None",
                           styles["CodeSmall"]),
              Paragraph("Les exemples des 62 points peuvent chacun être exécutés après cette préparation. "
                        "L'extra Python visual et l'exécutable système Graphviz sont nécessaires aux rendus graphiques.",
                        styles["Small"]),
              Paragraph("Exemples commentés par thème", styles["Section"])]
    for title, code in EXAMPLES:
        story += [Paragraph(title, styles["Subsection"]), Preformatted(code, styles["CodeSmall"])]

    story += [PageBreak(), Paragraph("Exemple exécutable pour chacun des 62 points", styles["Section"]),
              Paragraph("Exécuter d'abord la préparation commune de la section Démarrage rapide dans le même "
                        "interpréteur. Chaque ligne ci-dessous est ensuite un appel indépendant au point nommé. "
                        "Les appels sont aussi exécutés automatiquement lors de la génération du PDF.",
                        styles["BodyText"])]
    for number, title, code in EXEMPLES_62:
        story += [Paragraph(f"Point {number} — {title}", styles["Subsection"]),
                  Preformatted(code, styles["CodeSmall"])]

    story += [PageBreak(), Paragraph("Référence exhaustive des classes", styles["Section"]),
              Paragraph("Les signatures sont extraites automatiquement du code source lors de la génération "
                        "du PDF. La description courte reprend la docstring de chaque membre public.",
                        styles["BodyText"])]
    for cls in CLASSES:
        story.append(Paragraph(f"{cls.__module__}.{cls.__name__}", styles["Subsection"]))
        doc = inspect.getdoc(cls) or "Classe publique du paquet."
        story.append(Paragraph(" ".join(doc.split()), styles["Small"]))
        rows = [[Paragraph("Membre", styles["Small"]), Paragraph("Signature et description", styles["Small"])]]
        for name, signature, description in public_members(cls):
            rows.append([Paragraph(f"<font name='Courier'>{name}</font>", styles["Small"]),
                         Paragraph(f"<font name='Courier'>{signature}</font><br/>{description}", styles["Small"])])
        if len(rows) == 1:
            rows.append([Paragraph("—", styles["Small"]), Paragraph("Aucun membre public supplémentaire.", styles["Small"])])
        table = Table(rows, colWidths=[37 * mm, 137 * mm], repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE8F2")),
            ("GRID", (0, 0), (-1, -1), .25, colors.HexColor("#B7C6D3")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        story += [table, Spacer(1, 4 * mm)]

    story += [Paragraph("Fonctions publiques", styles["Section"])]
    for func in FUNCTIONS:
        story.append(Paragraph(f"{func.__module__}.{func.__name__}{inspect.signature(func)}", styles["Subsection"]))
        story.append(Paragraph(" ".join((inspect.getdoc(func) or "Fonction publique.").split()), styles["Small"]))
    story += [PageBreak(), Paragraph("Périmètre et attribution", styles["Section"]),
              Paragraph("La liste numérotée des 62 exigences du sujet et leur correspondance avec l'API est dans "
                        "docs/algorithmes.md. Cette extension s'appuie sur automata-lib, créée par Caleb Evans "
                        "et ses contributeurs : https://github.com/caleb531/automata. Le projet automata-extensions "
                        "est distinct de la bibliothèque d'origine. Voir le fichier LICENSE pour les conditions "
                        "de licence du présent projet.", styles["BodyText"]),
              Spacer(1, 4 * mm),
              Paragraph("Limite pédagogique : la reconnaissance générale des grammaires hors-contexte non restreintes "
                        "n'est pas décidable. Les méthodes de génération/reconnaissance bornée exposent donc leurs "
                        "limites dans leurs paramètres et docstrings.", styles["BodyText"])]

    doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm,
                            topMargin=17*mm, bottomMargin=20*mm,
                            title="Documentation API — automata-extensions",
                            author="Adlane Youssra", subject="Référence de l'API Python")
    doc.build(story, onFirstPage=page, onLaterPages=page)
    print(f"PDF généré : {OUT}")


if __name__ == "__main__":
    build()
