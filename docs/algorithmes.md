# Correspondance avec le cahier des charges

Les transformations de `automata-lib` sont utilisees comme wrappers quand la
bibliotheque fournit deja un algorithme; les classes d'origine ne sont jamais
modifiees. Les autres operations sont implementees dans `automata_extensions`.

## Niveau 1

| No | Fonctionnalite | API |
|---:|---|---|
| 1 | DFS iteratif et recursif | `dfs_iterative`, `dfs_recursive` |
| 2 | BFS | `bfs` |
| 3-4 | Calcul et test d'accessibilite | `accessible_states`, `is_accessible` |
| 5-6 | Coaccessibilite | `coaccessible_states`, `is_coaccessible` |
| 7-9 | Etats utiles et emondage | `useful_states`, `trim`, `is_trim` |
| 10-12 | Composantes et cycles | `strongly_connected_components`, `has_cycle`, `has_cycle_from` |
| 13-14 | Vide et finitude du langage | `is_empty`, `is_finite`, `is_infinite` |
| 15-18 | Execution, trace, atteignabilite et predecesseurs | `run`, `accepts_word`, `trace`, `reachable_from`, `predecessors` |
| 19 | Sous-automate induit | `induced_subautomaton` |
| 20-22 | Completion et complement | `is_complete`, `complete`, `complement` |
| 23-26 | Produit et relations entre langages | `product`, `is_language_subset`, `is_language_equivalent`, `is_isomorphic` |
| 27-28 | Fermeture par prefixe | `is_prefix_closed`, `largest_prefix_closed_sublanguage` |
| 29-32 | Distinguabilite, classes et minimisation | `distinguishable_pairs`, `equivalence_classes`, `is_minimal`, `minimize` |
| 33-38 | Determinisme, epsilon, renversement et universalite | `is_deterministic`, `epsilon_closure`, `determinize`, `reverse`, `remove_epsilon`, `is_universal` |
| 39-41 | Elimination et visualisation | `to_gnfa().to_regex()`, `to_dot`, `svg`, `pdf`, `tikz`, `png` |

## Niveau 2

| No | Fonctionnalite | API |
|---:|---|---|
| 42-46 | Union, intersection, difference, concatenation et etoile | `union`, `intersection`, `difference`, `concatenate`, `kleene_star` |
| 47-48 | Quotients gauche et droit par un mot | `left_quotient`, `right_quotient` |
| 49 | Derivee de Brzozowski | `RegexAST.derivative`, `ExtendedDFA.derivative` |
| 50 | Automate minimal de Brzozowski | `to_brzozowski_minimal` |
| 51-52 | Regex vers AFN et AFN vers DFA | `ExtendedNFA.from_regex`, `determinize` |
| 53-54 | Automate vers regex par GNFA ou systeme d'equations | `to_regex`, `to_regex_arden`, `solve_language_equations` |

## Niveau 3

| No | Fonctionnalite | API |
|---:|---|---|
| 55 | Automate et grammaire reguliere dans les deux sens | `to_right_grammar`, `to_left_grammar`, `from_right_grammar`, `from_left_grammar`, `RegularGrammar` |
| 56 | Arbres de derivation | `derivation_tree`, `ContextFreeGrammar.parse_tree` |
| 57-58 | Lemme d'Arden et systemes | `solve_arden_equation`, `solve_language_equations` |
| 59-60 | Myhill-Nerode et automate residuel | `equivalence_classes`, `to_residual_automaton` |
| 61 | Morphisme d'etats preservant la structure | `morphism` |
| 62 | Monoides de transition et syntactique | `transition_monoid`, `syntactic_monoid` |

## Controle point par point du PDF

Les numeros ci-dessous correspondent aux 62 items de la section 4.1 du PDF.
Le shuffle est aussi implemente (`shuffle`) dans les objectifs generaux, mais
ne fait pas partie des items numerotes 42 a 46.

Un exemple de code executable correspondant a chaque numero est fourni dans
`exemples_algorithmes.py` et reproduit dans la documentation PDF.

| No | Methode(s) verifiee(s) dans le code |
|---:|---|
| 1 | `dfs_iterative`, `dfs_recursive` |
| 2 | `bfs` |
| 3 | `accessible_states` |
| 4 | `is_accessible` |
| 5 | `coaccessible_states` |
| 6 | `is_coaccessible` |
| 7 | `useful_states` |
| 8 | `trim` |
| 9 | `is_trim` |
| 10 | `strongly_connected_components` |
| 11 | `has_cycle` |
| 12 | `has_cycle_from` |
| 13 | `is_empty` |
| 14 | `is_finite`, `is_infinite` |
| 15 | `run`, `accepts_word` |
| 16 | `trace` |
| 17 | `reachable_from` |
| 18 | `predecessors` |
| 19 | `induced_subautomaton` |
| 20 | `is_complete` |
| 21 | `complete` |
| 22 | `complement` |
| 23 | `product` |
| 24 | `is_language_subset` |
| 25 | `is_language_equivalent` |
| 26 | `is_isomorphic` |
| 27 | `is_prefix_closed` |
| 28 | `largest_prefix_closed_sublanguage` |
| 29 | `distinguishable_pairs` |
| 30 | `equivalence_classes` |
| 31 | `is_minimal` |
| 32 | `minimize` |
| 33 | `is_deterministic` |
| 34 | `epsilon_closure` |
| 35 | `determinize` |
| 36 | `reverse` |
| 37 | `remove_epsilon` |
| 38 | `is_universal` |
| 39 | `to_gnfa().to_regex()` (elimination des etats via GNFA) |
| 40 | `dot`, `to_dot`, `graph` |
| 41 | `svg`, `pdf`, `tikz`, `latex` |
| 42 | `union` |
| 43 | `intersection` |
| 44 | `difference` |
| 45 | `concatenate` |
| 46 | `kleene_star` |
| 47 | `left_quotient` |
| 48 | `right_quotient` |
| 49 | `RegexAST.derivative`, `ExtendedDFA.derivative` |
| 50 | `to_brzozowski_minimal` |
| 51 | `ExtendedNFA.from_regex` (Thompson via automata-lib) |
| 52 | `determinize` (construction des sous-ensembles) |
| 53 | `to_regex` (elimination d'etats) |
| 54 | `to_regex_arden` |
| 55 | `to_right_grammar`, `to_left_grammar`, `from_right_grammar`, `from_left_grammar` |
| 56 | `derivation_tree`, `ContextFreeGrammar.parse_tree` |
| 57 | `solve_arden_equation` |
| 58 | `solve_language_equations` |
| 59 | `equivalence_classes` |
| 60 | `to_residual_automaton` |
| 61 | `morphism` |
| 62 | `syntactic_monoid` |

L'audit a aussi ajoute des tests de regression pour la comparaison de DFA dont
les alphabets sont differents et pour la finitude d'un AFN ayant des cycles
epsilon. Ces cas etaient importants pour eviter une erreur de resultat sur les
points 14 et 23-25.

## Explication des familles d'algorithmes

### Parcours, accessibilite et emondage

DFS utilise une pile (ou la pile d'appels pour sa variante recursive); BFS
utilise une file FIFO. Les deux marquent chaque etat des sa premiere visite,
ce qui evite de boucler sur les cycles. La coaccessibilite est calculee en
parcourant le graphe inverse depuis les etats accepteurs. Un etat est utile
exactement lorsqu'il est accessible et coaccessible; `trim()` conserve ces
etats et les transitions entre eux. Les transformations retournent un nouvel
automate.

Tarjan calcule les composantes fortement connexes en un passage DFS. Un cycle
dans une composante utile peut rendre le langage infini seulement s'il lit au
moins un symbole. Un cycle epsilon seul ne cree pas de nouveaux mots; le test
de finitude traite donc explicitement les transitions epsilon.

### Relations, produits et minimisation

Le produit explore seulement les paires d'etats accessibles. Les DFA sont
completes sur l'union de leurs alphabets: une lettre absente d'un automate va
vers son etat puits. Les conditions d'acceptation du produit donnent
l'intersection, l'union, la difference ou la difference symetrique. Inclusion
et equivalence se reduisent ensuite a un test de langage vide.

La minimisation commence par retirer les etats inaccessibles. Elle marque les
paires distinguables: d'abord les paires final/non-final, puis celles dont une
transition mene a une paire deja marquee. Les paires non marquees forment les
classes de Myhill-Nerode; chaque classe devient un etat du DFA quotient.

### AFN, transitions epsilon et conversions regex

La fermeture epsilon explore les transitions qui ne lisent aucun symbole.
La determinisation explore ensuite les sous-ensembles atteignables d'etats,
avec la fermeture epsilon avant et apres chaque symbole. Le sous-ensemble vide
sert d'etat puits, ce qui donne un DFA complet. La suppression des transitions
epsilon propage les transitions et les etats accepteurs a travers ces memes
fermetures.

La construction regex vers AFN delegue a la construction de Thompson de la
version epinglee d'`automata-lib`. Dans l'autre sens, le GNFA represente chaque
arete par une expression; l'elimination d'un etat combine les chemins entrants,
la boucle et les chemins sortants. La methode par equations construit une
equation par etat et resout le systeme par eliminations successives et lemme
d'Arden.

### Grammaires et objets algebriques

Une transition `q --a--> r` devient la production reguliere `q -> a r`; un
etat final donne une production epsilon. La conversion inverse interprete les
productions regulieres comme transitions. Les grammaires hors-contexte
fournissent des derivations gauche/droite et des arbres; leur conversion PDA
remplace un non-terminal en sommet de pile par une production possible.

Le monoid de transition est ferme par composition des transformations induites
par les lettres. Le monoid syntactique est calcule sur le DFA minimal, dont les
etats representent les quotients residuels distincts du langage.

## Complexites temporelles

`|Q|` designe le nombre d'etats, `|E|` le nombre de transitions, `|Sigma|`
l'alphabet, `n` le nombre d'etats du DFA, `m` le nombre de symboles du mot et
`r` la taille de l'expression reguliere.

| Famille | Complexite annoncee | Remarque |
|---|---:|---|
| DFS, BFS, accessibilite, coaccessibilite, SCC, vide, cycles, emondage | `O(|Q| + |E|)` | Parcours du graphe |
| Completer un DFA | `O(|Q| * |Sigma|)` | Ajout des transitions manquantes |
| Simulation d'un DFA | `O(m)` | Un pas par symbole |
| Simulation/trace d'un AFN | `O(m * (|Q| + |E|))` | Fermeture epsilon comprise; borne conservatrice |
| Produit de deux DFA | `O(|Q1| * |Q2| * |Sigma|)` | Au plus le produit des etats |
| Inclusion, equivalence, disjonction | `O(|Q1| * |Q2| * |Sigma|)` | Produit puis accessibilite |
| Paires distinguables / classes / minimisation | `O(n^2 * |Sigma|)` | Raffinement pedagogique par paires, pas Hopcroft |
| Determinisation d'un AFN | `O(2^|Q| * |Sigma|)` | Borne exponentielle habituelle |
| Quotient gauche | `O(m)` | Lecture du prefixe dans le DFA |
| Quotient droit | `O(m * |Q|)` | Lecture du suffixe depuis chaque etat |
| Construction Thompson regex -> AFN | `O(r)` en nombre d'etats | Les tailles d'expressions intermediaires peuvent varier |
| Derivees regex / DFA des derivees | Jusqu'a exponentiel en `r` | Nombre de derivees distinctes borne par les residuels |
| Elimination GNFA / equations regex | Croissance potentiellement exponentielle | Le nombre d'etats seul ne borne pas la taille des regex produites |
| Monoide de transition | `O(|M| * |Sigma| * |Q|)` | `|M|` peut etre exponentiel en `|Q|` |

Les bornes sont des ordres de grandeur pour l'implementation pedagogique; les
operations sur les regex peuvent dominer le cout par la taille des expressions.
Les fonctions deleguees a `automata-lib` conservent aussi les couts de sa
version 9.2.0.

## Strategie de tests

Les tests automatises se repartissent entre exemples de reference et cas
limites: langage vide, epsilon seul, alphabet vide, automate a un etat, etat
inaccessible, etat puits, composantes separees, transitions epsilon,
epsilon-cycles, alphabets differents et grammaire recursive. Les transformations
sont comparees par equivalence de langage lorsque c'est applicable; les
automates sources sont aussi verifies apres les transformations pour controler
qu'ils restent inchanges.

## References

- J. E. Hopcroft, R. Motwani et J. D. Ullman, *Introduction to Automata Theory,
  Languages, and Computation*, 3e edition.
- `automata-lib` 9.2.0, documentation et code des conversions deleguees.

## Notions ajoutees aux objectifs generaux

- `RegexAST` fournit un AST immutable pour les operateurs `|`, concatenation,
  `*`, `+` et `?`, avec simplification, derivees, `nullable`, `firstpos`,
  `followpos` et construction directe d'un DFA.
- `Language` / `RegularLanguage` expose une interface de haut niveau pour
  accepter/enumerer des mots et composer les operations sur les langages.
- `ContextFreeGrammar` fournit les derivations gauche/droite, l'analyse d'un
  mot, l'arbre de derivation et la conversion vers un NPDA.
- `Grammar`, `ContextSensitiveGrammar` et `UnrestrictedGrammar` fournissent
  derivees generiques et generation bornee; la reconnaissance contextuelle est
  bornee par la longueur du mot, et aucune decision generale n'est annoncee
  pour les grammaires non restreintes.
- `animate_html` produit une simulation HTML autonome de la trace d'un mot.

Les tests sont dans `tests/`. Les methodes algorithmiques principales donnent
leur complexite dans leur docstring; les conversions deleguees conservent le
comportement documente de `automata-lib` 9.2.0.
