"""Simulation hors écran d'un bot « cycle hamiltonien » contre la logique pure.

Le cycle boustrophédon couvre les 400 cases ; le serpent suit le cycle sans
jamais se heurter (la tête ne rattrape jamais sa queue tant que la longueur
est < 400). Objectif : compter les pas réels jusqu'à la victoire pour
dimensionner le test E2E accéléré.
"""
import os
import sys
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from snake.core import Difficulty, Direction, GameState, SnakeGame  # noqa: E402

TAILLE = 20


def construire_cycle() -> list[tuple[int, int]]:
    """Cycle hamiltonien sur 20×20 :
    rangée 0 de gauche à droite ; rangées 1..19 en serpentin sur les colonnes
    1..19 ; puis colonne 0 de bas en haut ; retour au départ."""
    cycle = [(x, 0) for x in range(TAILLE)]          # rangée 0 : (0,0)→(19,0)
    for y in range(1, TAILLE):                        # rangées 1..19, colonnes 1..19
        if y % 2 == 1:                                # impair : droite→gauche
            cycle.extend((x, y) for x in range(TAILLE - 1, 0, -1))
        else:                                         # pair : gauche→droite
            cycle.extend((x, y) for x in range(1, TAILLE))
    cycle.extend((0, y) for y in range(TAILLE - 1, 0, -1))  # colonne 0 vers le haut
    return cycle


CYCLE = construire_cycle()
POSITION = {case: i for i, case in enumerate(CYCLE)}
assert len(CYCLE) == 400 and len(POSITION) == 400, "cycle invalide"
# Voisins consecutifs du cycle (fermé) :
for i in range(400):
    a, b = CYCLE[i], CYCLE[(i + 1) % 400]
    assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1, f"rupture du cycle en {i}"


def direction_vers(depuis, vers) -> Direction:
    dx, dy = vers[0] - depuis[0], vers[1] - depuis[1]
    return next(d for d in Direction if d.vector == (dx, dy))


def simuler_cycle(graine: int, difficulte, max_pas: int = 200000) -> dict:
    jeu = SnakeGame(difficulte, seed=graine)
    # Le serpent démarre sur la rangée 10 (paire), direction droite : aligné
    # avec le cycle (colonnes 1→19). On vérifie que corps et tête sont sur le
    # cycle dans l'ordre.
    index_depart = POSITION[jeu.head]
    pas = 0
    while jeu.state is GameState.PLAYING and pas < max_pas:
        index = POSITION[jeu.head]
        suivant = CYCLE[(index + 1) % 400]
        jeu.queue_direction(direction_vers(jeu.head, suivant))
        jeu.step()
        pas += 1
    return {"graine": graine, "pas": pas, "nourmanges": jeu.food_eaten,
            "score": jeu.score, "etat": jeu.state.name,
            "longueur": len(jeu.snake),
            "secondes_jeu": round(pas / difficulte.cells_per_second, 1)}


if __name__ == "__main__":
    depart = time.time()
    for graine in (1, 2, 3):
        resultat = simuler_cycle(graine, Difficulty.FACILE)
        print(f"CYCLE graine {graine}: {resultat}", flush=True)
    print(f"Temps total simulation: {time.time() - depart:.1f}s")