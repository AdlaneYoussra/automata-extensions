# Extension pedagogique d'automata-lib

**Auteur : Adlane Youssra**  
**Licence : MIT** (voir [LICENSE](LICENSE)).

Ce projet ajoute des algorithmes de théorie des automates à
[`automata-lib`](https://pypi.org/project/automata-lib/), version 9.2.0.
La bibliothèque d'origine reste intacte. Les nouvelles méthodes sont fournies
par `ExtendedDFA` et `ExtendedNFA` au moyen de mixins; `ExtendedGNFA` conserve
le GNFA natif pour la conversion vers les expressions régulières.

## Installation

Python 3.10 ou plus récent est nécessaire. Depuis la racine du projet, crée un
environnement virtuel puis installe le paquet et les dépendances de test :

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Pour produire les images, installe Graphviz et ajoute son dossier `bin` au
`PATH`. DOT et TikZ sont générés directement; les rendus SVG, PDF et PNG
utilisent l'exécutable `dot`. Sous Windows, tu peux l'installer avec
`winget install Graphviz.Graphviz`, puis redémarrer VS Code pour actualiser le
`PATH`. Pour obtenir aussi un objet `graphviz.Digraph` avec `graph()`, installe
l'extra Python `python -m pip install -e ".[dev,visual]"`.

## Diagramme

Le diagramme ci-dessous est généré à partir du DFA de l'exemple.

![DFA d'exemple](docs/automate_exemple.svg)

## Exemple DFA

```python
from automata_extensions.fa import ExtendedDFA

dfa = ExtendedDFA(
    states={"q0", "q1", "qf", "inaccessible"},
    input_symbols={"a", "b"},
    transitions={
        "q0": {"a": "q1", "b": "q0"},
        "q1": {"a": "q1", "b": "qf"},
        "qf": {"a": "qf", "b": "qf"},
        "inaccessible": {"a": "inaccessible", "b": "inaccessible"},
    },
    initial_state="q0",
    final_states={"qf"},
)

print(dfa.dfs_iterative())
print(dfa.bfs())
print(dfa.is_accessible("qf"))
print(dfa.trim().states)
print(dfa.is_language_equivalent(dfa.minimize()))
print(dfa.to_regex())
dfa.svg("automate.svg")
```

Les transformations retournent de nouveaux automates et laissent l'objet
d'origine intact. Les DFA peuvent etre partiels ; `complete()` ajoute un etat
puits avant le complement.

## Exemple AFN avec transitions epsilon

```python
from automata_extensions.fa import ExtendedNFA

nfa = ExtendedNFA(
    states={"start", "final"},
    input_symbols={"a"},
    transitions={"start": {"": {"final"}}, "final": {"a": {"final"}}},
    initial_state="start",
    final_states={"final"},
)

assert nfa.epsilon_closure("start") == frozenset({"start", "final"})
assert nfa.accepts_word("aaa")
dfa = nfa.determinize()
```

## Langages, regex et grammaires

```python
from automata_extensions.fa import ExtendedDFA, ExtendedNFA
from automata_extensions.grammar import RegularGrammar
from automata_extensions.language import Language
from automata_extensions.regex import RegexAST

dfa = ExtendedDFA.from_regex("a*b", {"a", "b"})
assert dfa.accepts_input("aaab")
assert not dfa.accepts_input("aba")

regex_ast = RegexAST("(a|b)*abb", {"a", "b"})
assert regex_ast.to_dfa().accepts_input("aabb")

regular_grammar = RegularGrammar.from_automaton(dfa)
assert regular_grammar.to_nfa().is_language_equivalent(dfa.to_nfa())

language = Language(dfa)
print(language.enumerate(max_length=4))
```

## API principale

- Parcours : `dfs_iterative`, `dfs_recursive`, `bfs`, `reachable_from`.
- Analyse : `accessible_states`, `coaccessible_states`, `useful_states`,
  `trim`, `strongly_connected_components`, `has_cycle`, `is_empty`,
  `is_finite`, `is_infinite`.
- Execution : `run`, `accepts_word` (AFN), `trace`.
- Operations DFA : `complete`, `complement`, `product`, `union`,
  `intersection`, `difference`, inclusions, equivalence, minimisation,
  quotients, tests de prefixe et universalite.
- Operations AFN : `epsilon_closure`, `remove_epsilon`, `determinize`,
  `reverse`, `concatenate`, `kleene_star`, `union`, `shuffle`.
- Conversions : `from_regex`, `to_nfa`, `to_dfa`, `to_gnfa`, `to_regex`,
  `derivative`, `nullable`, `simplify_regex`, grammaires regulieres,
  equations d'Arden, arbres de derivation, classes de Myhill-Nerode,
  morphismes et monoides de transition.
- AST regex : `RegexAST`, derivees simplifiees, `nullable`, `firstpos`,
  `followpos` et construction directe d'un DFA par derivees accessibles.
- Facade de langage : `Language` / `RegularLanguage` regroupe acceptation,
  enumeration bornee, conversions et operations algebriques.
- Grammaires : `RegularGrammar` fournit les conversions AFN; `ContextFreeGrammar`
  permet derive, analyse, derivations gauche/droite, arbres et conversion en
  NPDA. `ContextSensitiveGrammar` fournit une reconnaissance par exploration
  bornee; `UnrestrictedGrammar` permet la generation bornee (l'appartenance
  generale est indecidable).
- Visualisation : `dot` / `to_dot`, `graph`, `tikz`, `svg`, `pdf`, `png` et
  `animate_html` pour visualiser pas a pas la trace d'un mot.

Les methodes qui s'appuient sur une fonctionnalite deja presente dans
`automata-lib` servent de wrappers et ne reimplementent pas le meme algorithme.

## Vérifications

```powershell
python -m pytest
```

La suite couvre les cas nominaux et limites: langage vide, alphabet vide,
automate à un seul état, état inaccessible, état puits, composantes séparées,
transitions epsilon, cycles epsilon, alphabets différents et grammaire
récursive. Les tests sont conçus pour s'exécuter sans Graphviz; les rendus
nécessitent l'installation système de Graphviz.

La correspondance exacte avec les 62 points du sujet, les explications des
algorithmes et leurs complexités se trouvent dans
[`docs/algorithmes.md`](docs/algorithmes.md). Le compte rendu technique et le
guide de reprise sont dans [`docs/compte_rendu.md`](docs/compte_rendu.md).


## Attribution et documentation de livraison

Ce projet s'appuie sur [automata-lib](https://github.com/caleb531/automata), la bibliothèque créée par Caleb Evans et ses contributeurs. Cette extension pédagogique est indépendante du projet officiel automata-lib.

La référence de l'API, les signatures publiques et des exemples exécutables pour chacun des 62 points du sujet sont réunis dans [docs/Documentation_API.pdf](docs/Documentation_API.pdf). Les appels de démonstration sont aussi listés dans [docs/exemples_algorithmes.py](docs/exemples_algorithmes.py). Pour régénérer le PDF, installe `python -m pip install -e ".[docs]"`, puis lance `python docs/generate_api_documentation.py` depuis la racine du projet. Le [script de présentation vidéo](docs/script_video.md) aide à préparer la démonstration demandée.



