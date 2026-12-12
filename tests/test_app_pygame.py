"""Tests d'intégration pygame SANS affichage (pilote SDL dummy).

Ce ne sont pas des tests de bout en bout : la fenêtre réelle, les frappes
externes et le rendu écran sont vérifiés en étape E5 sur Xvfb.
Ici : mapping clavier exact, navigation des écrans, pause, défaite,
persistance du meilleur score, victoire (état préparé), rendu sans exception.
"""
import json
import os
import tempfile
import unittest
from pathlib import Path

# Pilote dummy imposé AVANT tout import de pygame, quelle que soit la façon
# dont unittest est lancé (« discover -s tests » importe les modules au niveau
# top-level sans exécuter tests/__init__.py ; sur un poste avec affichage
# Wayland/HiDPI, sinon pygame prend le vrai pilote et redimensionne la fenêtre).
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from snake.app import (
    TOUCES_DIRECTION,
    CANVAS_W,
    CANVAS_H,
    DIFFICULTES,
    Ecran,
    SnakeApp,
)
from snake.core import Difficulty, Direction, GameState, GRID_SIZE


class CasIntegration(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.chemin_score = Path(self._tmp.name) / "hs.json"
        self.addCleanup(self._tmp.cleanup)
        self.app = SnakeApp(highscore_path=self.chemin_score, seed=1)
        self.app.demarrer_pygame()
        self.addCleanup(pygame.quit)

    def touches(self, *cles):
        for cle in cles:
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=cle))

    def frames(self, n, dt=1 / 60):
        self.app.run(frame_limit=n, fixed_dt=dt)

    def demarrer_facile(self):
        self.app.nouvelle_partie(Difficulty.FACILE)

    # ------------------------------------------------------------ clavier
    def test_mapping_qwerty_exact(self):
        self.assertEqual(TOUCES_DIRECTION, {
            pygame.K_w: Direction.UP,
            pygame.K_a: Direction.LEFT,
            pygame.K_s: Direction.DOWN,
            pygame.K_d: Direction.RIGHT,
            pygame.K_UP: Direction.UP,
            pygame.K_LEFT: Direction.LEFT,
            pygame.K_DOWN: Direction.DOWN,
            pygame.K_RIGHT: Direction.RIGHT,
        })
        self.assertEqual(len(TOUCES_DIRECTION), 8)

    def test_equivalence_wasd_fleches(self):
        # (touche QWERTY, touche flèche, direction attendue, direction initiale
        # compatible — un demi-tour étant légitimement refusé)
        cas = (
            (pygame.K_w, pygame.K_UP, Direction.UP, Direction.RIGHT),
            (pygame.K_s, pygame.K_DOWN, Direction.DOWN, Direction.RIGHT),
            (pygame.K_a, pygame.K_LEFT, Direction.LEFT, Direction.UP),
            (pygame.K_d, pygame.K_RIGHT, Direction.RIGHT, Direction.UP),
        )
        for qwerty, fleche, attendue, initiale in cas:
            self.demarrer_facile()
            self.app.jeu.direction = initiale
            self.app.jeu.pending.clear()
            self.app._touche(qwerty)
            par_qwerty = list(self.app.jeu.pending)
            self.app.jeu.pending.clear()
            self.app._touche(fleche)
            par_fleche = list(self.app.jeu.pending)
            self.assertEqual(par_qwerty, [attendue])
            self.assertEqual(par_fleche, par_qwerty)

    def test_touche_direction_appliquee_au_pas_suivant(self):
        self.demarrer_facile()
        self.touches(pygame.K_w)
        self.frames(1)
        self.app.jeu.step()  # consomme la file
        self.assertEqual(self.app.jeu.direction, Direction.UP)

    # ------------------------------------------------------------ navigation
    def test_menu_difficultes_jeu(self):
        self.assertEqual(self.app.ecran, Ecran.MENU)
        self.touches(pygame.K_RETURN)
        self.frames(1)
        self.assertEqual(self.app.ecran, Ecran.DIFFICulte)
        self.touches(pygame.K_s, pygame.K_s)
        self.frames(1)
        self.assertEqual(self.app.index_difficulte, 0)  # wrap : 1 -> 2 -> 0
        self.touches(pygame.K_RETURN)
        self.frames(1)
        self.assertEqual(self.app.ecran, Ecran.JEU)
        self.assertEqual(self.app.jeu.difficulty, Difficulty.FACILE)

    def test_escape_retour_menu_puis_quit(self):
        self.demarrer_facile()
        self.app.ecran = Ecran.JEU
        self.touches(pygame.K_ESCAPE)
        self.frames(1)
        self.assertEqual(self.app.ecran, Ecran.MENU)
        self.touches(pygame.K_ESCAPE)
        self.frames(1)
        self.assertTrue(self.app._quitter)

    def test_quit_event_arrete_la_boucle(self):
        pygame.event.post(pygame.event.Event(pygame.QUIT))
        ecran = self.app.run(frame_limit=100)
        self.assertTrue(self.app._quitter)
        self.assertEqual(ecran, Ecran.MENU)

    # ------------------------------------------------------------ pause
    def test_pause_et_reprise(self):
        self.demarrer_facile()
        self.app.ecran = Ecran.JEU
        self.touches(pygame.K_p)
        self.frames(1)
        self.assertEqual(self.app.jeu.state, GameState.PAUSED)
        avant = list(self.app.jeu.snake)
        self.frames(30)
        self.assertEqual(self.app.jeu.snake, avant)  # gelé pendant la pause
        self.touches(pygame.K_p)
        self.frames(30)
        self.assertEqual(self.app.jeu.state, GameState.PLAYING)
        self.assertNotEqual(self.app.jeu.snake, avant)  # reprise effective

    # ------------------------------------------------------------ défaite
    def test_defaite_sur_le_bord_enregistre_le_meilleur_score(self):
        self.demarrer_facile()
        self.app.ecran = Ecran.JEU
        self.app.jeu.snake = [(19, 10), (18, 10), (17, 10)]
        self.app.jeu.direction = Direction.RIGHT
        self.app.jeu.pending.clear()
        self.app.jeu.score = 70
        self.frames(15)
        self.assertEqual(self.app.jeu.state, GameState.DEAD)
        self.assertEqual(self.app.ecran, Ecran.DEFAITE)
        donnees = json.loads(self.chemin_score.read_text(encoding="utf-8"))
        self.assertEqual(donnees["best_score"], 70)

    def test_recommencer_reinitialise_tout(self):
        self.demarrer_facile()
        self.app.ecran = Ecran.JEU
        self.app.jeu.snake = [(19, 10), (18, 10), (17, 10)]
        self.app.jeu.direction = Direction.RIGHT
        self.app.jeu.pending.clear()
        self.app.jeu.score = 40
        self.frames(15)
        self.assertEqual(self.app.ecran, Ecran.DEFAITE)
        self.touches(pygame.K_r)
        self.frames(1)
        self.assertEqual(self.app.ecran, Ecran.JEU)
        jeu = self.app.jeu
        self.assertEqual(jeu.score, 0)
        self.assertEqual(jeu.food_eaten, 0)
        self.assertEqual(jeu.state, GameState.PLAYING)
        self.assertEqual(jeu.head, (10, 10))
        self.assertEqual(len(jeu.snake), 3)
        self.assertEqual(jeu.direction, Direction.RIGHT)

    def test_meilleur_score_inchange_si_inferieur(self):
        self.chemin_score.write_text('{"best_score": 500}', encoding="utf-8")
        app2 = SnakeApp(highscore_path=self.chemin_score, seed=1)
        self.assertEqual(app2.meilleur_score, 500)
        app2.demarrer_pygame()
        app2.nouvelle_partie(Difficulty.FACILE)
        app2.ecran = Ecran.JEU
        app2.jeu.snake = [(19, 10), (18, 10), (17, 10)]
        app2.jeu.direction = Direction.RIGHT
        app2.jeu.pending.clear()
        app2.jeu.score = 30
        app2.run(frame_limit=15, fixed_dt=1 / 60)
        self.assertEqual(app2.ecran, Ecran.DEFAITE)
        self.assertEqual(app2.meilleur_score, 500)
        donnees = json.loads(self.chemin_score.read_text(encoding="utf-8"))
        self.assertEqual(donnees["best_score"], 500)
        pygame.quit()

    # ------------------------------------------------------------ victoire
    def test_victoire_ete_prepare(self):
        """Scénario d'intégration avec état préparé (pas une partie réelle) :
        serpent Hamiltonien ne laissant qu'une case, nourriture dessus."""
        self.demarrer_facile()
        self.app.ecran = Ecran.JEU
        chemin = []
        for y in range(GRID_SIZE):
            xs = range(GRID_SIZE) if y % 2 == 0 else range(GRID_SIZE - 1, -1, -1)
            chemin.extend((x, y) for x in xs)
        corps = chemin[:-1]
        self.app.jeu.snake = corps[::-1]
        tete, suivante = corps[-1], corps[-2]
        dx, dy = tete[0] - suivante[0], tete[1] - suivante[1]
        self.app.jeu.direction = next(d for d in Direction if d.vector == (dx, dy))
        self.app.jeu.pending.clear()
        self.app.jeu.food = chemin[-1]
        self.app.jeu.score = 3970
        self.frames(20)
        self.assertEqual(self.app.jeu.state, GameState.VICTORY)
        self.assertEqual(self.app.ecran, Ecran.VICTOIRE)
        self.assertEqual(len(self.app.jeu.snake), GRID_SIZE * GRID_SIZE)

    # ------------------------------------------------------------ rendu
    def test_rendu_sans_exception_sur_tous_les_ecrans(self):
        ecrans = [Ecran.MENU, Ecran.DIFFICulte]
        self.demarrer_facile()
        ecrans += [Ecran.JEU, Ecran.DEFAITE, Ecran.VICTOIRE]
        for ecran in ecrans:
            self.app.ecran = ecran
            if ecran in (Ecran.JEU, Ecran.DEFAITE, Ecran.VICTOIRE) and self.app.jeu is None:
                self.demarrer_facile()
            self.frames(2)  # chaque écran est réellement dessiné

    def test_plein_ecran_ne_plante_pas_sous_dummy(self):
        self.demarrer_facile()
        self.app.ecran = Ecran.JEU
        self.app._basculer_plein_ecran()  # doit lever aucune exception
        self.assertIsInstance(self.app._plein_ecran, bool)
        self.app._basculer_plein_ecran()

    def test_surface_logique_aux_dimensions_prevues(self):
        self.demarrer_facile()
        self.frames(1)
        self.assertEqual(self.app._surface_logique.get_size(), (CANVAS_W, CANVAS_H))
        self.assertEqual(self.app._fenetre.get_size(), (CANVAS_W, CANVAS_H))


if __name__ == "__main__":
    unittest.main()