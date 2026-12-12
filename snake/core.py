"""Logique pure du jeu Snake.

Aucun import pygame, aucun affichage, aucune horloge : tout est déterministe
et testable hors écran (graine aléatoire injectable, pas de temps réel).
"""
from __future__ import annotations

import enum
import random
from collections import deque
from typing import Iterable

GRID_SIZE = 20
START_LENGTH = 3
POINTS_PER_FOOD = 10
SPEEDUP_EVERY = 5          # accélération tous les N aliments mangés
SPEEDUP_STEP = 0.10        # +10 % de vitesse par palier
SPEED_CAP = 1.4            # plafond : +40 % maximum


class Direction(enum.Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @property
    def vector(self) -> tuple[int, int]:
        return self.value

    @property
    def opposite(self) -> "Direction":
        return _OPPOSITES[self]


_OPPOSITES = {
    Direction.UP: Direction.DOWN,
    Direction.DOWN: Direction.UP,
    Direction.LEFT: Direction.RIGHT,
    Direction.RIGHT: Direction.LEFT,
}


class Difficulty(enum.Enum):
    """Niveaux : (étiquette française, vitesse de base en cases/s, obstacles)."""

    FACILE = ("Facile", 6, 0)
    MOYENNE = ("Moyenne", 9, 6)
    DIFFICILE = ("Difficile", 13, 12)

    def __init__(self, label: str, cells_per_second: int, obstacle_count: int):
        self.label = label
        self.cells_per_second = cells_per_second
        self.obstacle_count = obstacle_count


class GameState(enum.Enum):
    PLAYING = "playing"
    PAUSED = "paused"
    DEAD = "dead"
    VICTORY = "victory"


class SnakeGame:
    """État complet d'une partie, pas à pas, sans dépendance graphique."""

    def __init__(self, difficulty: Difficulty = Difficulty.FACILE,
                 seed: int | None = None):
        self.difficulty = difficulty
        self._seed = seed
        self.pending: deque[Direction] = deque()
        self._setup()

    # ------------------------------------------------------------------ mise en place

    def _setup(self) -> None:
        self.rng = random.Random(self._seed)
        mid = GRID_SIZE // 2
        self.snake: list[tuple[int, int]] = [
            (mid, mid), (mid - 1, mid), (mid - 2, mid)
        ]
        self.direction = Direction.RIGHT
        self.pending.clear()
        self.obstacles: list[tuple[int, int]] = self._place_obstacles()
        self.score = 0
        self.food_eaten = 0
        self.state = GameState.PLAYING
        self.food: tuple[int, int] = self._spawn_food()

    def reset(self, seed: int | None = None) -> None:
        """Réinitialisation complète ; même graine par défaut (rejeu déterministe)."""
        if seed is not None:
            self._seed = seed
        self._setup()

    def _place_obstacles(self) -> list[tuple[int, int]]:
        count = self.difficulty.obstacle_count
        if count == 0:
            return []
        start_row = GRID_SIZE // 2
        occupied = set(self.snake)
        candidates = [
            (x, y) for y in range(GRID_SIZE) for x in range(GRID_SIZE)
            if y != start_row and (x, y) not in occupied
        ]
        return self.rng.sample(candidates, count)

    def _free_cells(self) -> list[tuple[int, int]]:
        blocked = set(self.snake) | set(self.obstacles)
        return [
            (x, y) for y in range(GRID_SIZE) for x in range(GRID_SIZE)
            if (x, y) not in blocked
        ]

    def _spawn_food(self) -> tuple[int, int] | None:
        free = self._free_cells()
        if not free:
            return None
        return self.rng.choice(free)

    # ------------------------------------------------------------------ entrées

    def queue_direction(self, direction: Direction) -> None:
        """File d'attente (max 2) tolerant aux changements rapides de direction.

        Un demi-tour par rapport à la direction effective est refusé.
        """
        if len(self.pending) >= 2:
            return
        effective = self.pending[-1] if self.pending else self.direction
        if direction is effective.opposite:
            return
        self.pending.append(direction)

    def toggle_pause(self) -> None:
        if self.state is GameState.PLAYING:
            self.state = GameState.PAUSED
        elif self.state is GameState.PAUSED:
            self.state = GameState.PLAYING

    # ------------------------------------------------------------------ progression

    def speed_multiplier(self) -> float:
        paliers = self.food_eaten // SPEEDUP_EVERY
        return min(1.0 + SPEEDUP_STEP * paliers, SPEED_CAP)

    def tick_interval(self) -> float:
        """Intervalle entre deux pas de logique, en secondes (indépendant du rendu)."""
        return 1.0 / (self.difficulty.cells_per_second * self.speed_multiplier())

    @property
    def head(self) -> tuple[int, int]:
        return self.snake[0]

    @property
    def free_cell_count(self) -> int:
        return GRID_SIZE * GRID_SIZE - len(self.obstacles)

    def step(self) -> None:
        """Un pas de logique. Aucune effet si le jeu n'est pas en cours."""
        if self.state is not GameState.PLAYING:
            return
        if self.pending:
            self.direction = self.pending.popleft()

        hx, hy = self.head
        dx, dy = self.direction.vector
        new_head = (hx + dx, hy + dy)

        # Collision avec un bord.
        nx, ny = new_head
        if not (0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE):
            self.state = GameState.DEAD
            return

        # Collision avec un obstacle.
        if new_head in self.obstacles:
            self.state = GameState.DEAD
            return

        eating = new_head == self.food
        # La queue va se déplacer sauf si le serpent grandit : elle n'est
        # pas un obstacle dans ce cas.
        body = self.snake if eating else self.snake[:-1]
        if new_head in body:
            self.state = GameState.DEAD
            return

        self.snake.insert(0, new_head)
        if eating:
            self.score += POINTS_PER_FOOD
            self.food_eaten += 1
            if len(self.snake) >= self.free_cell_count:
                # Grille entièrement remplie : victoire.
                self.food = None
                self.state = GameState.VICTORY
                return
            self.food = self._spawn_food()
        else:
            self.snake.pop()

    # ------------------------------------------------------------------ sérialisation (tests/E2E)

    def snapshot(self) -> dict:
        """État lisible pour journaux de test et vérifications."""
        return {
            "state": self.state.name,
            "score": self.score,
            "food_eaten": self.food_eaten,
            "head": self.head,
            "length": len(self.snake),
            "direction": self.direction.name,
            "food": self.food,
        }