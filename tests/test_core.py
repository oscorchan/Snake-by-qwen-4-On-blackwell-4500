"""Tests unitaires de la logique pure du Snake (aucun pygame, aucun affichage).

Commande : .venv/bin/python -m unittest tests.test_core -v
"""
import random
import unittest

from snake.core import (
    GRID_SIZE,
    POINTS_PER_FOOD,
    SPEEDUP_EVERY,
    SPEEDUP_STEP,
    SPEED_CAP,
    START_LENGTH,
    Direction,
    Difficulty,
    GameState,
    SnakeGame,
)


class TestInitialisation(unittest.TestCase):
    def test_taille_initiale_et_position(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        self.assertEqual(len(jeu.snake), START_LENGTH)
        self.assertEqual(jeu.head, (10, 10))
        self.assertEqual(jeu.direction, Direction.RIGHT)
        self.assertEqual(jeu.state, GameState.PLAYING)
        self.assertEqual(jeu.score, 0)

    def test_nourriture_sur_case_libre(self):
        for seed in range(30):
            jeu = SnakeGame(Difficulty.FACILE, seed=seed)
            self.assertNotIn(jeu.food, jeu.snake)
            self.assertNotIn(jeu.food, jeu.obstacles)
            x, y = jeu.food
            self.assertTrue(0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE)

    def test_nb_obstacles_par_difficulte(self):
        self.assertEqual(len(SnakeGame(Difficulty.FACILE, seed=1).obstacles), 0)
        self.assertEqual(len(SnakeGame(Difficulty.MOYENNE, seed=1).obstacles), 6)
        self.assertEqual(len(SnakeGame(Difficulty.DIFFICILE, seed=1).obstacles), 12)

    def test_obstacles_ne_bloquent_pas_le_couloir_de_depart(self):
        for seed in range(30):
            jeu = SnakeGame(Difficulty.DIFFICILE, seed=seed)
            for obs in jeu.obstacles:
                self.assertNotIn(obs, jeu.snake)
                # Le serpent démarre sur la ligne 10 direction droite :
                # aucune obstacle sur cette ligne pour un départ juste.
                self.assertNotEqual(obs[1], 10)

    def test_determinisme_meme_graine(self):
        a = SnakeGame(Difficulty.MOYENNE, seed=42)
        b = SnakeGame(Difficulty.MOYENNE, seed=42)
        self.assertEqual(a.food, b.food)
        self.assertEqual(sorted(a.obstacles), sorted(b.obstacles))
        for _ in range(20):
            a.step()
            b.step()
        self.assertEqual(a.snake, b.snake)
        self.assertEqual(a.food, b.food)


class TestDeplacements(unittest.TestCase):
    def test_deplacement_droite(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        avant = jeu.head
        jeu.step()
        self.assertEqual(jeu.head, (avant[0] + 1, avant[1]))

    def test_deplacement_haut(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        jeu.queue_direction(Direction.UP)
        jeu.step()
        self.assertEqual(jeu.direction, Direction.UP)
        self.assertEqual(jeu.head, (10, 9))

    def test_deplacement_bas(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        jeu.queue_direction(Direction.DOWN)
        jeu.step()
        self.assertEqual(jeu.direction, Direction.DOWN)
        self.assertEqual(jeu.head, (10, 11))

    def test_deplacement_gauche_apres_demi_tour_interdit(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        # Direction droite initiale : gauche est un demi-tour, ignoré.
        jeu.queue_direction(Direction.LEFT)
        jeu.step()
        self.assertEqual(jeu.direction, Direction.RIGHT)
        # Deux ticks pour arriver à gauche légalement : haut puis gauche.
        jeu.queue_direction(Direction.UP)
        jeu.queue_direction(Direction.LEFT)
        jeu.step()
        jeu.step()
        self.assertEqual(jeu.direction, Direction.LEFT)
        self.assertEqual(jeu.head[0], 10)  # colonne inchangée par haut/bas

    def test_interdiction_demi_tour(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        # Direction droite initiale : LEFT est un demi-tour, ignoré.
        jeu.queue_direction(Direction.LEFT)
        jeu.step()
        self.assertEqual(jeu.direction, Direction.RIGHT)
        # Montée, puis tentative de demi-tour_descendant : refusé.
        jeu.queue_direction(Direction.UP)
        jeu.step()
        self.assertEqual(jeu.direction, Direction.UP)
        jeu.queue_direction(Direction.DOWN)  # opposé de UP : refusé
        jeu.step()
        self.assertEqual(jeu.direction, Direction.UP)

    def test_changements_rapides_de_direction_file(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        # File de deux directions dans le même tick : UP puis LEFT, appliquées
        # sur deux ticks successifs, sans jamais faire demi-tour.
        jeu.queue_direction(Direction.UP)
        jeu.queue_direction(Direction.LEFT)
        jeu.step()
        self.assertEqual(jeu.direction, Direction.UP)
        jeu.step()
        self.assertEqual(jeu.direction, Direction.LEFT)

    def test_file_limitee_a_deux(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        jeu.queue_direction(Direction.UP)
        jeu.queue_direction(Direction.LEFT)
        jeu.queue_direction(Direction.DOWN)  # 3e entrée : ignorée (file pleine)
        jeu.step()
        jeu.step()
        self.assertEqual(jeu.direction, Direction.LEFT)


class TestNourritureEtScore(unittest.TestCase):
    def test_agrandissement_en_mangeant(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        longueur_avant = len(jeu.snake)
        score_avant = jeu.score
        # Place la nourriture juste devant la tête.
        hx, hy = jeu.head
        jeu.food = (hx + 1, hy)
        jeu.step()
        self.assertEqual(len(jeu.snake), longueur_avant + 1)
        self.assertEqual(jeu.score, score_avant + POINTS_PER_FOOD)
        self.assertEqual(jeu.food_eaten, 1)
        # Nouvelle nourriture sur une case libre.
        self.assertNotIn(jeu.food, jeu.snake)
        self.assertNotIn(jeu.food, jeu.obstacles)

    def test_score_incremental(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        for i in range(5):
            hx, hy = jeu.head
            dx, dy = jeu.direction.vector
            jeu.food = (hx + dx, hy + dy)
            jeu.step()
        self.assertEqual(jeu.score, 5 * POINTS_PER_FOOD)
        self.assertEqual(jeu.food_eaten, 5)

    def test_nouvelle_nourriture_jamais_sur_obstacle(self):
        jeu = SnakeGame(Difficulty.DIFFICILE, seed=7)
        for _ in range(50):
            hx, hy = jeu.head
            dx, dy = jeu.direction.vector
            jeu.food = (hx + dx, hy + dy)
            avant = len(jeu.snake)
            jeu.step()
            if len(jeu.snake) == avant + 1:
                self.assertNotIn(jeu.food, jeu.obstacles)
                self.assertNotIn(jeu.food, jeu.snake)


class TestVitesse(unittest.TestCase):
    def test_multiplicateur_paliers(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        self.assertEqual(jeu.speed_multiplier(), 1.0)
        jeu.food_eaten = SPEEDUP_EVERY - 1
        self.assertEqual(jeu.speed_multiplier(), 1.0)
        jeu.food_eaten = SPEEDUP_EVERY
        self.assertAlmostEqual(jeu.speed_multiplier(), 1.0 + SPEEDUP_STEP)
        jeu.food_eaten = 2 * SPEEDUP_EVERY
        self.assertAlmostEqual(jeu.speed_multiplier(), 1.0 + 2 * SPEEDUP_STEP)
        # Plafond.
        jeu.food_eaten = 100
        self.assertAlmostEqual(jeu.speed_multiplier(), SPEED_CAP)

    def test_intervalle_diminue_avec_la_vitesse(self):
        jeu = SnakeGame(Difficulty.MOYENNE, seed=1)
        intervalle_base = jeu.tick_interval()
        jeu.food_eaten = 10 * SPEEDUP_EVERY
        self.assertLess(jeu.tick_interval(), intervalle_base)
        self.assertAlmostEqual(
            jeu.tick_interval(),
            1.0 / (Difficulty.MOYENNE.cells_per_second * SPEED_CAP),
        )

    def test_vitesse_de_base_par_difficulte(self):
        for diff, cps in ((Difficulty.FACILE, 6), (Difficulty.MOYENNE, 9),
                          (Difficulty.DIFFICILE, 13)):
            jeu = SnakeGame(diff, seed=1)
            self.assertAlmostEqual(jeu.tick_interval(), 1.0 / cps)


class TestCollisions(unittest.TestCase):
    def test_collision_bord_gauche(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        # Amène la tête sur la colonne 0 puis continue à gauche.
        jeu.snake = [(0, 10), (1, 10), (2, 10)]
        jeu.direction = Direction.LEFT
        jeu.pending.clear()
        jeu.step()
        self.assertEqual(jeu.state, GameState.DEAD)

    def test_collision_bord_droit(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        jeu.snake = [(19, 10), (18, 10), (17, 10)]
        jeu.direction = Direction.RIGHT
        jeu.pending.clear()
        jeu.step()
        self.assertEqual(jeu.state, GameState.DEAD)

    def test_collision_bord_haut(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        jeu.snake = [(10, 0), (10, 1), (10, 2)]
        jeu.direction = Direction.UP
        jeu.pending.clear()
        jeu.step()
        self.assertEqual(jeu.state, GameState.DEAD)

    def test_collision_bord_bas(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        jeu.snake = [(10, 19), (10, 18), (10, 17)]
        jeu.direction = Direction.DOWN
        jeu.pending.clear()
        jeu.step()
        self.assertEqual(jeu.state, GameState.DEAD)

    def test_collision_corps(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        # Corps en boucle : la tête va foncer dans son propre corps.
        jeu.snake = [(5, 5), (5, 6), (6, 6), (6, 5), (7, 5)]
        jeu.direction = Direction.RIGHT  # (5,5) -> (6,5) occupé
        jeu.pending.clear()
        jeu.step()
        self.assertEqual(jeu.state, GameState.DEAD)

    def test_collision_obstacle(self):
        jeu = SnakeGame(Difficulty.DIFFICILE, seed=3)
        obs = jeu.obstacles[0]
        x, y = obs
        # Place la tête juste à côté de l'obstacle, direction vers lui.
        for dx, dy, d in ((1, 0, Direction.RIGHT), (-1, 0, Direction.LEFT),
                          (0, 1, Direction.DOWN), (0, -1, Direction.UP)):
            nx, ny = x - dx, y - dy
            if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE:
                jeu.snake = [(nx, ny), (nx - dx, ny - dy), (nx - 2 * dx, ny - 2 * dy)]
                jeu.direction = d
                jeu.pending.clear()
                jeu.step()
                self.assertEqual(jeu.state, GameState.DEAD)
                break

    def test_mort_ne_pas_nourriture(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        jeu.snake = [(19, 10), (18, 10), (17, 10)]
        jeu.direction = Direction.RIGHT
        jeu.pending.clear()
        jeu.step()
        self.assertEqual(jeu.state, GameState.DEAD)
        self.assertEqual(jeu.score, 0)


class TestPause(unittest.TestCase):
    def test_pause_gele_le_jeu(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        jeu.toggle_pause()
        self.assertEqual(jeu.state, GameState.PAUSED)
        avant = list(jeu.snake)  # copie : step() mute la liste en place
        jeu.step()
        self.assertEqual(jeu.snake, avant)  # rien ne bouge
        jeu.toggle_pause()
        self.assertEqual(jeu.state, GameState.PLAYING)
        jeu.step()
        self.assertNotEqual(jeu.snake, avant)  # reprise effective

    def test_pause_inutile_apres_mort(self):
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        jeu.state = GameState.DEAD
        jeu.toggle_pause()
        self.assertEqual(jeu.state, GameState.DEAD)


class TestVictoireEtReinitialisation(unittest.TestCase):
    def _jeu_presque_plein(self):
        """Serpent en chemin serpent (boustrophedon) couvrant tout sauf la
        dernière case, où repose la nourriture. État préparé pour test
        unitaire de détection de victoire."""
        jeu = SnakeGame(Difficulty.FACILE, seed=1)
        chemin = []
        for y in range(GRID_SIZE):
            xs = range(GRID_SIZE) if y % 2 == 0 else range(GRID_SIZE - 1, -1, -1)
            chemin.extend((x, y) for x in xs)
        corps = chemin[:-1]
        jeu.snake = corps[::-1]  # tête = avant-dernière case
        tete, suivante = corps[-1], corps[-2]
        dx, dy = tete[0] - suivante[0], tete[1] - suivante[1]
        jeu.direction = next(d for d in Direction if d.vector == (dx, dy))
        jeu.pending.clear()
        jeu.food = chemin[-1]
        return jeu

    def test_victoire_grille_pline(self):
        jeu = self._jeu_presque_plein()
        self.assertEqual(len(jeu.snake), GRID_SIZE * GRID_SIZE - 1)
        jeu.step()
        self.assertEqual(jeu.state, GameState.VICTORY)
        self.assertEqual(len(jeu.snake), GRID_SIZE * GRID_SIZE)

    def test_cases_libieres_par_difficulte(self):
        self.assertEqual(SnakeGame(Difficulty.FACILE, seed=1).free_cell_count, 400)
        self.assertEqual(SnakeGame(Difficulty.MOYENNE, seed=1).free_cell_count, 394)
        self.assertEqual(SnakeGame(Difficulty.DIFFICILE, seed=1).free_cell_count, 388)

    def test_reinitialisation_complete(self):
        jeu = SnakeGame(Difficulty.DIFFICILE, seed=9)
        jeu.score = 120
        jeu.food_eaten = 7
        jeu.state = GameState.DEAD
        obstacles_avant = sorted(jeu.obstacles)
        jeu.reset()
        self.assertEqual(jeu.state, GameState.PLAYING)
        self.assertEqual(jeu.score, 0)
        self.assertEqual(jeu.food_eaten, 0)
        self.assertEqual(len(jeu.snake), START_LENGTH)
        self.assertEqual(jeu.head, (10, 10))
        self.assertEqual(jeu.direction, Direction.RIGHT)
        self.assertEqual(sorted(jeu.obstacles), obstacles_avant)  # même graine


if __name__ == "__main__":
    unittest.main()