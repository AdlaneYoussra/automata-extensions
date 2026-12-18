from automata_extensions.fa import ExtendedNFA

nfa = ExtendedNFA.from_regex("a|b", {"a", "b"})

print("L'AFN accepte a :", nfa.accepts_word("a"))
print("Fermeture epsilon :", nfa.epsilon_closure({nfa.initial_state}))

dfa_converti = nfa.determinize()
print("Le DFA converti accepte b :", dfa_converti.run("b"))