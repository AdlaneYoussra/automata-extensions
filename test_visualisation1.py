"""
Test de visualisation avec automata-lib + Graphviz.
"""

import matplotlib
matplotlib.use("TkAgg")

import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from automata.fa.dfa import DFA


automate = DFA(
    states={'1', '2', '3'},
    input_symbols={'a', 'b'},
    transitions={
        '1': {'a': '2', 'b': '3'},
        '2': {'a': '2', 'b': '3'},
        '3': {'a': '3', 'b': '3'},
    },
    initial_state='1',
    final_states={'2'},
)

print("Automate cree avec succes !")
print("Etats :", automate.states)
print("Etat initial :", automate.initial_state)
print("Etats accepteurs :", automate.final_states)

print("")
print("Generation du diagramme...")
fig = automate.show_diagram()
fig.draw("test.png", prog="dot")
print("Image enregistree dans test.png")

img = mpimg.imread("test.png")
plt.figure(figsize=(8, 8))
plt.imshow(img)
plt.axis("off")
plt.title("Diagramme du DFA")
plt.show()

print("")
print("Termine !")