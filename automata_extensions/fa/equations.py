"""Outils simples pour resoudre les equations de langages par le lemme d'Arden."""


def union(*expressions):
    """Combine des regex par union, en supprimant les doublons evidents.

    Returns
    -------
    str | None
        Expression unie, ou ``None`` pour le langage vide.

    Complexity
    ----------
    O(k log k + L), avec k expressions et L longueur du resultat.
    """
    items = sorted({item for item in expressions if item is not None})
    if not items:
        return None
    if len(items) == 1:
        return items[0]
    return "(" + "|".join(items) + ")"


def concat(*expressions):
    """Concatene des regex; ``None`` represente le langage vide.

    Returns
    -------
    str | None
        Expression concatenee, ou ``None`` si un facteur est vide.

    Complexity
    ----------
    O(L), ou L est la longueur du resultat.
    """
    if any(item is None for item in expressions):
        return None
    items = [item for item in expressions if item != "()"]
    return "".join(f"({item})" if "|" in item else item for item in items) or "()"


def star(expression):
    """Construit l'etoile de Kleene en preservant les parentheses necessaires.

    Returns
    -------
    str
        Regex reconnaissant zero ou plusieurs repetitions.

    Complexity
    ----------
    O(L), ou L est la longueur de l'expression en entree.
    """
    if expression is None or expression == "()":
        return "()"
    # Les symboles d'un alphabet peuvent etre concatenees sans operateur ;
    # parentheses indispensables pour distinguer (ac)* de ac*.
    if len(expression) == 1 and expression.isalnum():
        return f"{expression}*"
    return f"({expression})*"


def solve_arden(coefficient, constant):
    """Resout ``X = coefficient X union constant`` par le lemme d'Arden.

    Parameters
    ----------
    coefficient, constant : str | None
        Expressions representant A et B dans ``X = A X union B``.

    Returns
    -------
    str | None
        Regex ``A*B``; une exception est levee si A accepte epsilon et que
        l'unicite de la solution n'est pas garantie.

    Complexity
    ----------
    Depend de la taille des regex et de leur analyse par automata-lib.
    """
    from automata.fa.nfa import NFA
    if coefficient is not None:
        coefficient_nfa = NFA.from_regex(coefficient)
        if coefficient_nfa.accepts_input(""):
            raise ValueError("Le coefficient contient epsilon : le lemme d'Arden ne garantit pas l'unicite.")
    return concat(star(coefficient), constant)


def solve_system(equations, target):
    """Resout un systeme d'equations de langages par elimination successive.

    Parameters
    ----------
    equations : Mapping
        Dictionnaire ``variable -> {coefficients, constant}``.
    target : Hashable
        Variable dont on veut la regex solution.

    Returns
    -------
    str | None
        Expression reguliere de la solution cible.

    Complexity
    ----------
    Exponentielle au pire dans la taille du systeme, car les regex intermediaires
    peuvent croitre a chaque elimination.
    """
    coefficients = {name: dict(data.get("coefficients", {})) for name, data in equations.items()}
    constants = {name: data.get("constant") for name, data in equations.items()}
    if target not in coefficients:
        raise KeyError(f"Variable inconnue : {target}")
    for eliminated in [name for name in coefficients if name != target]:
        loop_star = star(coefficients[eliminated].get(eliminated))
        for name in list(coefficients):
            if name == eliminated:
                continue
            to_eliminated = coefficients[name].get(eliminated)
            if to_eliminated is None:
                continue
            constants[name] = union(constants[name], concat(to_eliminated, loop_star,
                                                             constants[eliminated]))
            for other, term in coefficients[eliminated].items():
                if other == eliminated:
                    continue
                coefficients[name][other] = union(coefficients[name].get(other),
                                                  concat(to_eliminated, loop_star, term))
            coefficients[name].pop(eliminated, None)
        coefficients.pop(eliminated)
        constants.pop(eliminated)
    loop = coefficients[target].get(target)
    return solve_arden(loop, constants[target])
