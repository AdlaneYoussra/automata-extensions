# Compte rendu détaillé du projet INF352

## Extension pédagogique de la bibliothèque Python automata-lib

**Étudiante :** Adlane Youssra

**Date des vérifications :** 12 décembre 2026

**Sujet de référence :** projet d'extension de la bibliothèque Python automata, sections 4.1 à 4.9.

## Résultats des vérifications

Le projet associe les 62 exigences numérotées du sujet aux méthodes de l'extension. Les 62 exemples documentés ont été exécutés sans exception. Les 37 tests automatisés ont réussi dans l'environnement de travail et dans un environnement virtuel neuf. La commande pip check n'a signalé aucune dépendance incohérente.

L'installation en mode éditable a également réussi dans les deux environnements. Les exports SVG, PDF et PNG ont été vérifiés avec Graphviz disponible dans le chemin de recherche du terminal. Les descriptions DOT et TikZ sont produites par le code de l'extension.

Ces vérifications couvrent les exemples et les cas testés. Des limites subsistent pour certaines recherches bornées et pour les entrées de grande taille, comme détaillé dans la section 8.

## 1. Contexte du projet

### Objectif initial

Le projet étend `automata-lib` 9.2.0 pour fournir une boîte à outils pédagogique sur les langages formels, les automates, les expressions régulières et les grammaires. Le sujet demande 62 fonctionnalités réparties en trois niveaux, puis impose des contraintes de conception, de tests, de packaging et de documentation.

Le problème visé est l'absence, dans l'API d'origine, de plusieurs méthodes pratiques pour un cours : calculer les états accessibles, analyser la finitude, comparer des langages, convertir des représentations, construire des arbres de dérivation ou examiner des monoïdes.

### Différence avec la bibliothèque d'origine

Le code est un **paquet d'extension séparé** nommé `automata-extensions`. Il ajoute `ExtendedFA`, `ExtendedDFA`, `ExtendedNFA`, `ExtendedGNFA`, des mixins et des modules pour les grammaires, les expressions régulières et les langages. La dépendance `automata-lib==9.2.0` est déclarée dans `pyproject.toml`; le code source de cette dépendance n'est pas copié dans le paquet.

Les différences présentées dans ce compte rendu portent sur les fonctionnalités de l'extension et leur organisation. La bibliothèque d'origine reste une dépendance séparée.

### Architecture générale

Les automates finis étendus combinent l'héritage des classes de `automata-lib` avec des mixins spécialisés. Les parcours et propriétés structurelles sont regroupés dans le mixin d'analyse; les conversions de représentations sont regroupées dans le mixin de conversions; les méthodes propres aux AFN et aux transitions epsilon sont regroupées séparément. Des modules autonomes couvrent les grammaires, les expressions régulières et la façade de langage.

## 2. État actuel du projet

### Éléments vérifiés

- `Python 3.13.15` est l'interpréteur de l'environnement virtuel utilisé pour les tests.
- `python -m pytest -q -p no:cacheprovider` : **37 tests réussis** en 32,37 secondes avant réinstallation, puis **37 réussis** en 20,04 secondes après réinstallation depuis un répertoire extérieur au projet.
- Dans un environnement virtuel neuf, l'installation avec l'extra dev a réussi et les 37 tests ont également réussi.
- `python -m pip check` : aucune dépendance incohérente détectée.
- `pip show automata-extensions` confirme maintenant que l'emplacement editable est le dossier `Downloads\MIN\instalation python\automata-etendu` et que les métadonnées indiquent l'auteur et la licence MIT.
- Le générateur API a été exécuté dans un dossier de vérification temporaire. Il exécute ses exemples thématiques, puis chaque extrait numéroté de 1 à 62; l'exécution s'est terminée sans exception.
- En ajoutant temporairement `C:\Program Files\Graphviz\bin` au `PATH`, les méthodes d'export ont produit SVG, PDF et PNG; TikZ a également généré du texte.
- La documentation répertorie les 62 numéros dans `docs/algorithmes.md`.
- Le contrôle syntaxique des déclarations publiques a recensé 151 méthodes et fonctions publiques munies d'une docstring. Ce contrôle ne juge pas la qualité pédagogique de chaque docstring.

Ces résultats sont des preuves de vérification, pas une preuve mathématique de correction pour toutes les entrées possibles.

### Ce qui fonctionne et ce qui reste partiel

| Partie | État observé | Commentaire |
|---|---|---|
| Algorithmes des niveaux 1 à 3 | Présents dans l'API et associés aux 62 points | Les exemples du générateur s'exécutent; la suite pytest contient 37 tests, pas 62 tests séparés. |
| Tests unitaires | Réussis | 37 tests passés dans l'environnement actuel. |
| Documentation API | Présente | PDF de 29 pages; générateur et liste d'exemples inclus. |
| README, schéma et complexités | Présents | Le README décrit l'installation et des exemples; le SVG illustre un automate; `algorithmes.md` explique les méthodes et les coûts annoncés. |
| Installation editable actuelle | Vérifiée après correction | `pip install -e .` a réussi depuis le nouveau dossier; le chemin de `pip show` est à jour. |
| Installation dans un environnement neuf | Vérifiée avec l'extra `dev` | L'installation editable a réussi dans un venv propre; les 37 tests passent depuis ce venv. |
| Rendus Graphviz | Vérifiés avec configuration temporaire | `dot.exe` existe, mais son dossier n'est pas dans le `PATH` du terminal par défaut. Les méthodes ont rendu SVG, PDF, PNG et TikZ avec le chemin ajouté temporairement. |

### Fichiers modifiés, ajoutés ou supprimés

Les sources disponibles ne contiennent pas l'historique Git; il est donc impossible de confirmer exactement chaque fichier modifié ou supprimé par rapport à l'état initial. Dans l'arborescence examinée, les nouveaux éléments du paquet sont les modules sous `automata_extensions/`, les tests, les exemples et la documentation décrits plus loin. Aucun fichier de `automata-lib` n'est inclus sous `automata_extensions/`.

Aucune suppression de code d'origine n'a été observée dans cette copie. Les dossiers `build/`, `automata_extensions.egg-info/` et `.pytest_cache/` sont des artefacts générés; ils ne constituent pas les sources des algorithmes. Ils peuvent être reconstruits par les outils concernés.

## 3. Historique des décisions importantes

| Problème | Options | Décision retenue et raison | Compromis |
|---|---|---|---|
| Ajouter une API à une dépendance | Modifier les classes importées par monkey patching, copier le code amont ou créer des sous-classes | Sous-classes étendues et mixins. Les méthodes sont visibles dans l'API et le code amont reste séparé. | L'héritage doit rester compatible avec la version de dépendance; celle-ci est donc épinglée. |
| Version variable de `automata-lib` | Tenter de supporter toutes les versions ou fixer une version connue | `automata-lib==9.2.0` est fixé dans les dépendances. | Une mise à jour future exigera une nouvelle vérification des wrappers et des tests. |
| Transformations d'automates | Modifier l'objet reçu ou produire un nouvel automate | Les méthodes de transformation sont conçues pour retourner une nouvelle structure, ce qui facilite les chaînes d'opérations et protège la source. | Certaines API déléguées héritent du comportement de la bibliothèque; l'immuabilité doit rester couverte par les tests. |
| Partager le code DFA/NFA | Dupliquer les parcours ou les mutualiser | Les méthodes communes sont dans `ExtendedFA` et les mixins; les opérations epsilon/non déterministes restent dans `NFAMixin`. | Certaines méthodes imposent un DFA et le vérifient à l'exécution. |
| Comparer des automates d'alphabets différents | Refuser la comparaison ou compléter les automates sur l'union des alphabets | La construction aligne les alphabets et utilise un état puits pour les lettres absentes. | Le produit peut comporter jusqu'au produit des nombres d'états. |
| Détecter un langage infini avec des epsilon-cycles | Traiter toute boucle comme génératrice d'infinité ou vérifier si elle consomme une lettre | Un cycle epsilon seul ne crée pas de nouveaux mots; l'analyse considère les cycles utiles qui lisent un symbole. | Les cas avec NFA nécessitent d'analyser les états utiles et les transitions epsilon. |
| Analyser les grammaires non restreintes | Présenter une recherche bornée comme un décideur ou expliciter la borne | Les opérations sont bornées et cette limite est documentée. | Un résultat négatif après épuisement d'une borne n'est pas une preuve d'absence de dérivation. |

## 4. Modifications techniques détaillées

| Fichier ou groupe | Rôle et API principale | Dépendances / limites |
|---|---|---|
| `automata_extensions/fa/base.py` | Définit `ExtendedFA`, classe commune qui assemble analyse, conversions et visualisation avec `automata-lib.FA`. | Héritage de la version 9.2.0. |
| `fa/dfa.py`, `fa/nfa.py`, `fa/gnfa.py` | Définissent `ExtendedDFA`, `ExtendedNFA`, `ExtendedGNFA`. Les classes DFA et NFA sont courtes car leur comportement vient des classes parentes et mixins. | Le GNFA est spécialisé pour l'élimination d'états; ce n'est pas l'automate d'exécution usuel. |
| `fa/mixins/analyse.py` | DFS itératif/récursif, BFS, accessibilité, coaccessibilité, trim, cycles, finitude, simulation, traces, completion, relations, produits, minimisation et quotients. | Algorithmes pédagogiques; certaines recherches récursives sont limitées par la profondeur de récursion Python. |
| `fa/mixins/nfa.py` | Fermeture epsilon, déterminisation, suppression epsilon, opérations sur AFN, acceptation et reverse. | La représentation epsilon est la chaîne vide `""`. |
| `fa/mixins/conversions.py` | Passages regex/automates/grammaires, Arden, dérivation de grammaire, morphismes, automates résiduels et monoïdes. | Certaines constructions peuvent grossir rapidement; les conventions de grammaire doivent être respectées. |
| `fa/mixins/visualisation.py` | Texte DOT, objet Graphviz, TikZ/LaTeX, rendu SVG/PDF/PNG, animation HTML. | Le rendu Graphviz requiert le programme système `dot` accessible depuis le terminal. |
| `fa/equations.py` | Opérateurs regex (union, concaténation, étoile) et résolution d'équations d'Arden/systèmes. | Taille des regex produites potentiellement exponentielle. |
| `grammar/base.py`, `grammar/regular.py` | `Grammar` et `RegularGrammar`, règles de production, génération bornée et conversion d'une grammaire régulière. | Une génération bornée ne caractérise pas à elle seule tout le langage. |
| `grammar/context_free.py` | `ContextFreeGrammar`, `Leaf`, `ParseNode`, dérivations, parsing, arbres, rendu, conversion PDA/NPDA. | L'arbre et le parseur peuvent être coûteux sur des grammaires ambiguës ou récursives. |
| `grammar/context_sensitive.py` | Grammaires contextuelles et non restreintes avec recherche/génération contrôlée par des bornes. | Pas de décision générale annoncée pour les grammaires non restreintes. |
| `regex/ast.py` | `RegexAST`, `RegexNode`, parsing d'une syntaxe classique, simplification, nullable, dérivées, firstpos/followpos et DFA direct. | Ce n'est pas un remplacement de toutes les extensions syntaxiques de la dépendance regex. |
| `language/__init__.py` | `RegularLanguage` et l'interface `Language` : appartenance, énumération bornée, conversions et opérations de langages. | L'énumération demande une longueur maximale et un alphabet fini fourni. |
| `tests/test_dfa_algorithms.py`, `test_extended_algorithms.py`, `test_pdf_edge_cases.py` | Cas de référence, transformations, cas limites et non-régression. | 37 tests au total; ce nombre ne signifie pas un test pytest isolé par chacune des 62 exigences. |
| `docs/algorithmes.md` | Table de correspondance des exigences, explications, complexités, tests et limites. | Les références de méthodes doivent être maintenues si l'API change. |
| `docs/exemples_algorithmes.py`, `docs/generate_api_documentation.py` | Contiennent les exemples numérotés et construisent le PDF de référence API. Le générateur exécute les exemples avant d'écrire le PDF. | Le générateur requiert ReportLab; les rendus graphiques sont conditionnels à Graphviz. |
| `README.md`, `pyproject.toml`, `requirements*.txt`, `LICENSE` | Présentation, installation, métadonnées, dépendances optionnelles et licence MIT au nom d'Adlane Youssra. | La configuration déclare les dépendances et permet l'installation éditable du paquet. |
| `docs/Compte_rendu.pdf`, `docs/compte_rendu.md`, `docs/Documentation_API.pdf` | Rapport, source éditable du rapport et documentation API. | Le compte rendu présente l'architecture et les résultats des vérifications. La documentation API décrit les méthodes et leurs exemples. |
| Scripts de visualisation | Exemples de production de schémas. | Les tests automatisés se trouvent dans `tests/`. |

Les modules `automata_extensions/pda/__init__.py` et `tm/__init__.py` ne définissent pas de nouvelles classes étendues dans le projet. La conversion CFG vers PDA se trouve dans le module de grammaire; une extension complète de machines de Turing n'est pas établie par les 62 points numérotés.

## 5. Architecture actuelle et flux de données

### Responsabilités

- `fa/` définit les classes d'automates finis et leurs algorithmes.
- `grammar/` traite les règles, les dérivations et les arbres de grammaire.
- `regex/` construit et simplifie l'arbre syntaxique d'une expression régulière.
- `language/` présente une interface de haut niveau autour d'un automate.
- `docs/` relie le code au sujet et génère une référence API exécutable.
- `tests/` vérifie les comportements par des exemples et des cas limites.

### Parcours de données principaux

```text
expression régulière -> construction de Thompson -> ExtendedNFA
ExtendedNFA -> fermeture epsilon et sous-ensembles -> ExtendedDFA
ExtendedDFA -> produit, comparaison, minimisation, analyse du langage
ExtendedDFA -> GNFA ou équations d'Arden -> expression régulière
automate fini <-> grammaire régulière
grammaire hors-contexte -> arbre/parsing ou PDA
automate -> DOT/TikZ -> Graphviz -> SVG/PDF/PNG si dot est installé
```

Les requêtes telles que `accessible_states()` calculent un résultat sans remplacer l'automate. Les transformations telles que `trim()`, `complete()`, `complement()`, `minimize()` et `determinize()` construisent un nouvel objet. L'extension peut évoluer en ajoutant une méthode au mixin responsable, puis en ajoutant un test et une entrée de documentation.

## 6. Changements par rapport au package d'origine

Les différences fonctionnelles constatées sont regroupées ci-dessous. La table de `docs/algorithmes.md` fournit la correspondance point par point.

| Exigences | Fonctionnalités ajoutées |
|---|---|
| 1-9 | DFS, BFS, accessibilité, coaccessibilité, états utiles, trim. |
| 10-14 | Composantes fortement connexes, cycles, langages vide/fini/infini. |
| 15-19 | Simulation, trace, états atteignables depuis un état, prédécesseurs, sous-automate induit. |
| 20-28 | Complétude, complétion, complément, produits et relations de langages, fermeture par préfixe. |
| 29-38 | Paires distinguables, classes/minimalité/minimisation, déterminisme, epsilon, reverse et universalité. |
| 39-41 | GNFA vers regex, export DOT et visualisation SVG/PDF/TikZ. |
| 42-48 | Union, intersection, différence, concaténation, étoile et quotients gauche/droit. |
| 49-54 | Dérivées de Brzozowski, construction minimale associée, regex vers AFN, AFN vers DFA, automate vers regex par GNFA et Arden. |
| 55-62 | Grammaires régulières, arbres de dérivation, Arden/systèmes, classes de Myhill-Nerode, automate résiduel, morphismes et monoïdes. |

Les objectifs généraux du début du sujet ajoutent aussi une façade `RegularLanguage`, un AST regex et une animation HTML. Le code délègue à `automata-lib` lorsqu'une conversion équivalente existe déjà, plutôt que de copier ses sources. La comparaison porte sur les fonctionnalités exposées par l'extension.

## 7. Choix techniques importants

- **Version fixe :** `automata-lib==9.2.0`, afin de stabiliser l'API héritée.
- **Architecture :** héritage multiple et mixins; pas de monkey patching des classes globales.
- **Immutabilité :** les conversions produisent une nouvelle structure; les ensembles de résultats sont souvent exposés sous forme gelée.
- **Nommage :** méthodes proches des termes du cours (`accessible_states`, `is_complete`, `is_finite`, `to_regex`).
- **Epsilon :** représenté par `""` dans les transitions AFN.
- **Comparaison :** les produits alignent les alphabets et dirigent les transitions manquantes vers un état puits.
- **Dépendances :** Python 3.10+; les extras séparent tests, visualisation et documentation.
- **Complexité :** le sujet privilégie la clarté pédagogique. La déterminisation, les monoïdes et certaines éliminations peuvent être exponentiels; ces coûts sont indiqués dans la documentation.
- **Grammaires :** les algorithmes de génération/reconnaissance bornés ne sont pas présentés comme des décideurs généraux.

## 8. Bugs connus, limites et dette technique

### Installation et environnement

L'installation éditable a été vérifiée depuis la racine du projet et dans un environnement virtuel neuf avec l'extra dev. Les tests ont réussi dans ce dernier. Les outils de construction setuptools et wheel sont installés dans l'environnement de construction isolé par pip.

### Limites fonctionnelles établies

- `ContextSensitiveGrammar.parse` explore dans des limites de formes/longueur; `False` après la limite n'est pas une preuve générale.
- `UnrestrictedGrammar` propose une génération bornée; l'appartenance générale est indécidable.
- `RegexAST` couvre une syntaxe classique précise et non toutes les extensions d'expressions régulières possibles.
- La minimisation par paires distinguables est pédagogique et n'est pas l'algorithme de Hopcroft.
- Les sorties regex par élimination d'états peuvent devenir très longues.
- DFS récursif, Tarjan et parcours d'arbres peuvent atteindre la limite de récursion sur des entrées profondes.
- Le binaire `dot.exe` existe sous `C:\Program Files\Graphviz\bin`, mais le shell ne le trouve pas sans modification du `PATH`. Les rendus ont été testés avec un `PATH` temporairement complété; une configuration persistante côté utilisateur reste utile.
- 37 tests et 62 exemples exécutables ne garantissent pas la correction pour toutes les entrées ni ne remplacent une analyse formelle.

### Qualité de code

Le contrôle de la syntaxe des sources a trouvé une docstring pour chaque méthode/fonction publique directe comptée dans les classes et modules publics. Aucun linter PEP 8 n'a été exécuté dans ce contrôle; le respect intégral de PEP 8 reste donc à établir par un outil ou une revue dédiée.

## 9. TODO classé par priorité

### Critique

Aucune lacune critique de code ou d'installation n'a été trouvée parmi les éléments vérifiés. Les 62 exemples, les tests et l'installation dans un environnement propre ont été vérifiés.

### Important

1. Ajouter `C:\Program Files\Graphviz\bin` au `PATH` utilisateur de Windows, rouvrir VS Code et confirmer `dot -V`.
2. Garder la commande de vérification propre dans le README afin de pouvoir la rejouer après un déplacement du dossier.
3. Vérifier les liens README, l'identité de version et le nom des fichiers du rapport après mise à jour de la copie du projet.

### Améliorations

1. Ajouter des tests pytest indépendants pour les comportements actuellement illustrés surtout par les exemples numérotés.
2. Ajouter un linter PEP 8 et éventuellement un contrôle de types au cycle de vérification.
3. Ajouter quelques exemples de contre-exemples pour l'équivalence et l'inclusion.
4. Étendre l'AST regex uniquement si la syntaxe supplémentaire devient une exigence explicite.

## 10. Conventions et contexte technique

- L'extension utilise Python 3.10 ou une version ultérieure et fixe automata-lib à la version 9.2.0.
- Les noms des méthodes suivent les opérations étudiées en cours. Les transitions epsilon sont représentées par la chaîne vide.
- Les opérations de grammaire qui explorent des dérivations utilisent des bornes explicites.
- Les fonctions de rendu graphique dépendent de la présence de Graphviz pour les formats image.

## 11. Guide de reprise

Depuis la racine du projet, commencer par README.md et pyproject.toml pour l'installation et les dépendances. La table docs/algorithmes.md relie les exigences aux méthodes.

Lire ensuite automata_extensions/fa/base.py, les mixins d'analyse, de conversion et d'AFN, puis les modules grammar, regex et language. Les tests sous tests/ illustrent les comportements attendus. Les exemples de référence se trouvent sous docs/.

Pour installer les dépendances de développement et lancer les tests depuis la racine

~~~powershell
python -m pip install -e ".[dev]"
python -m pytest -q -p no:cacheprovider
python -m pip check
~~~

## 12. Glossaire

| Terme | Définition |
|---|---|
| AFD / DFA | Automate fini déterministe : une transition au plus pour chaque état et symbole. |
| AFN / NFA | Automate fini non déterministe : plusieurs choix d'état sont possibles. |
| État initial | État de départ de la lecture du mot. |
| État final | État qui permet d'accepter un mot lorsque sa lecture est terminée. |
| Accessible | Atteignable depuis l'état initial. |
| Coaccessible | Depuis cet état, un état final peut être atteint. |
| État utile | État accessible et coaccessible. |
| DFS | Parcours en profondeur, avec pile ou appels récursifs. |
| BFS | Parcours en largeur, avec file FIFO. |
| Épsilon | Transition qui ne consomme aucun symbole; ici écrite `""`. |
| GNFA | Automate généralisé dont les arcs portent des expressions régulières; utilisé pour éliminer des états. |
| RegexAST | Arbre syntaxique représentant une expression régulière. |
| Résiduel | Langage qui reste possible après la lecture d'un préfixe. |
| Lemme d'Arden | Règle pour résoudre des équations de langages réguliers, sous sa condition d'application. |
| Mix-in | Classe qui ajoute un groupe de méthodes à une classe par héritage multiple. |
| État puits | État qui reçoit les transitions manquantes dans un automate complété. |
| Graphe DOT | Représentation textuelle lisible par Graphviz. |

## Mémoire de travail

- Les 62 exemples numérotés ont été exécutés par le générateur de documentation.
- L'installation éditable et les 37 tests ont été vérifiés dans un environnement virtuel neuf.
- Pour les exports SVG, PDF et PNG, rendre la commande Graphviz dot accessible depuis le terminal.
- Lors d'une évolution de l'API, mettre à jour les tests, les exemples et la table de correspondance des exigences.

## Verdict final

Les méthodes associées aux 62 exigences sont présentes dans l'extension et les exemples documentés s'exécutent. Les 37 tests automatisés ont réussi dans les deux environnements utilisés. L'installation éditable et les dépendances ont été vérifiées. Les exports graphiques ont été produits avec Graphviz accessible depuis le terminal.
