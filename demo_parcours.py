## Exemple DFA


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

print("États coaccessibles :", dfa.coaccessible_states())
print("États utiles :", dfa.useful_states())

emonde = dfa.trim()
print("États après trim :", emonde.states)
print("Automate après trim :", emonde.is_trim())

print("Contient un cycle :", dfa.has_cycle())
print("Langage vide :", dfa.is_empty())
print("Langage fini :", dfa.is_finite())
print("Langage infini :", dfa.is_infinite())

autre = ExtendedDFA.from_regex("b*", {"a", "b"})

union = dfa.union(autre)
intersection = dfa.intersection(autre)
minimum = dfa.minimize()

print("L'union accepte aab :", union.run("aab"))
print("L'union accepte bb :", union.run("bb"))
print("L'intersection est vide :", intersection.is_empty())
print("L'original et le minimum sont équivalents :",
      dfa.is_language_equivalent(minimum))


print("Expression régulière :", dfa.to_regex())

grammaire = dfa.to_right_grammar()
print("Grammaire régulière :", grammaire)
