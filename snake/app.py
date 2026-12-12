"""Application pygame : boucle, écrans, entrées clavier et rendu néon.

Toute la logique de jeu vit dans snake.core (sans pygame) ; ce module ne fait
que rendre, capturer les événements et animer. La surface logique de rendu est
fixe (720×800) puis mise à l'échelle vers la fenêtre (plein écran compris).
"""
from __future__ import annotations

import enum
import json
import math
import os
import time
from typing import Optional

import pygame

from snake.core import (
    GRID_SIZE,
    POINTS_PER_FOOD,
    Difficulty,
    Direction,
    GameState,
    SnakeGame,
)
from snake import storage

# ---------------------------------------------------------------- géométrie
CELL = 36
GRID_PX = CELL * GRID_SIZE          # 720
HUD_H = 80
CANVAS_W = GRID_PX                  # 720
CANVAS_H = GRID_PX + HUD_H          # 800
GRID_Y = HUD_H
FPS = 60

# ---------------------------------------------------------------- palette néon
CO_FOND = (13, 18, 32)
CO_GRILLE = (23, 31, 52)
CO_BORDURE = (46, 60, 96)
CO_SERPENT = (57, 255, 136)
CO_TETE = (125, 255, 176)
CO_YEUX = (10, 20, 16)
CO_NOURRITURE = (255, 85, 51)
CO_HALO = (255, 140, 90)
CO_OBSTACLE = (150, 110, 255)
CO_OBSTACLE_BORD = (200, 170, 255)
CO_TEXTE = (226, 235, 255)
CO_TEXTE_TERTIAIRE = (150, 165, 200)
CO_ACCENT = (57, 255, 136)
CO_MORT = (255, 60, 60)
CO_VICTOIRE = (255, 214, 90)

# ---------------------------------------------------------------- clavier QWERTY
TOUCES_DIRECTION = {
    pygame.K_w: Direction.UP,
    pygame.K_a: Direction.LEFT,
    pygame.K_s: Direction.DOWN,
    pygame.K_d: Direction.RIGHT,
    pygame.K_UP: Direction.UP,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_RIGHT: Direction.RIGHT,
}

DIFFICULTES = (Difficulty.FACILE, Difficulty.MOYENNE, Difficulty.DIFFICILE)


class Ecran(enum.Enum):
    MENU = "menu"
    DIFFICulte = "difficulte"
    JEU = "jeu"
    DEFAITE = "defaite"
    VICTOIRE = "victoire"


def _charger_police(taille: int) -> pygame.font.Font:
    for nom in ("dejavusans", "liberationsans", "freesansbold"):
        try:
            police = pygame.font.SysFont(nom, taille)
            if police is not None:
                return police
        except Exception:
            continue
    return pygame.font.Font(None, taille)


class SnakeApp:
    """Application complète : écrans, boucle 60 FPS, rendu interpolé."""

    def __init__(self, highscore_path=storage.DEFAULT_PATH, seed: Optional[int] = None):
        self.highscore_path = highscore_path
        self.seed = seed
        # Instrumentation de test (observation seule, sans effet sur les règles) :
        # si SNAKE_STATE_FILE est défini, un instantané de l'état est écrit
        # à chaque image pour permettre aux scripts E2E de piloter un bot réel.
        self.fichier_etat = os.environ.get("SNAKE_STATE_FILE")
        self.fps = 0.0
        self.ecran = Ecran.MENU
        self.index_difficulte = 1  # Moyenne au centre de la liste
        self.meilleur_score = storage.load_high_score(highscore_path)
        self.jeu: Optional[SnakeGame] = None
        self._precedent_snake: list[tuple[int, int]] = []
        self._accumulateur = 0.0
        self._temps = 0.0            # secondes de rendu (animations)
        self._moment_mort: Optional[float] = None
        self._moment_debut_partie: float = 0.0
        self._score_enregistre = False
        self._plein_ecran = False
        self._quitter = False
        self._polices: dict[int, pygame.font.Font] = {}
        self._surface_logique: Optional[pygame.Surface] = None
        self._fenetre: Optional[pygame.Surface] = None

    # ----------------------------------------------------------------初始化 pygame
    def demarrer_pygame(self) -> None:
        pygame.init()
        pygame.display.set_caption("Snake — Néon")
        self._fenetre = pygame.display.set_mode((CANVAS_W, CANVAS_H))
        self._surface_logique = pygame.Surface((CANVAS_W, CANVAS_H))
        self._polices = {
            20: _charger_police(20),
            26: _charger_police(26),
            34: _charger_police(34),
            54: _charger_police(54),
        }

    def police(self, taille: int) -> pygame.font.Font:
        return self._polices[taille]

    # ---------------------------------------------------------------- boucle
    def run(self, frame_limit: Optional[int] = None,
            fixed_dt: Optional[float] = None) -> Ecran:
        """Boucle principale. frame_limit/fixed_dt : mode scripté (tests, --smoke).

        SNAKE_ACCELERATION : accélération déterministe du temps (autorisée par
        le cahier des charges pour les tests de victoire). Elle ne change ni
        les règles ni la logique par pas : seule le temps simulé par seconde
        réelle est multiplié.
        """
        facteur = float(os.environ.get("SNAKE_ACCELERATION", "1"))
        horloge = pygame.time.Clock()
        frame = 0
        while not self._quitter:
            dt = horloge.tick(FPS) / 1000.0 if fixed_dt is None else fixed_dt
            if fixed_dt is None:
                dt = min(dt, 0.1) * facteur
            if dt > 0:
                instantane = 1.0 / dt
                self.fps = (instantane if self.fps == 0.0
                            else self.fps * 0.95 + instantane * 0.05)
            self._temps += dt
            self._evenements()
            self._mettre_a_jour(dt)
            self._dessiner()
            pygame.display.flip()
            # L'état est écrit APRÈS le flip : quand le fichier d'instrumentation
            # annonce un écran, cette image est déjà affichée (sinon les
            # captures E2E pouvaient photographier la frame précédente).
            self._ecrire_etat()
            frame += 1
            if frame_limit is not None and frame >= frame_limit:
                break
        return self.ecran

    def _ecrire_etat(self) -> None:
        """Instrumentation d'observation seule : instantané JSON de l'état.

        Activée uniquement si la variable d'environnement SNAKE_STATE_FILE est
        définie (scripts E2E). N'a aucun effet sur les règles du jeu.
        """
        if not self.fichier_etat:
            return
        jeu = self.jeu
        etat = {
            "ecran": self.ecran.name,
            "fps": round(self.fps, 1),
            "meilleur_score": self.meilleur_score,
            "index_difficulte": self.index_difficulte,
            "difficulte": jeu.difficulty.name if jeu is not None else None,
            # Drapeau plein écran : permet aux tests E2E de vérifier la
            # bascule F par l'état du jeu (sans capture — limite Xvfb).
            "plein_ecran": self._plein_ecran,
        }
        if jeu is not None:
            etat.update({
                "etat": jeu.state.name,
                "score": jeu.score,
                "nourmanges": jeu.food_eaten,
                "tete": list(jeu.head),
                "serpent": [list(case) for case in jeu.snake],
                "nourriture": list(jeu.food) if jeu.food else None,
                "direction": jeu.direction.name,
                "obstacles": [list(o) for o in jeu.obstacles],
                "multiplicateur_vitesse": round(jeu.speed_multiplier(), 3),
            })
        temporaire = self.fichier_etat + ".tmp"
        try:
            with open(temporaire, "w", encoding="utf-8") as flux:
                json.dump(etat, flux)
            os.replace(temporaire, self.fichier_etat)
        except OSError:
            pass

    def _evenements(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quitter = True
            elif event.type == pygame.KEYDOWN:
                self._touche(event.key)

    def _touche(self, touche: int) -> None:
        if self.ecran is Ecran.MENU:
            if touche == pygame.K_RETURN:
                self.ecran = Ecran.DIFFICulte
            elif touche in (pygame.K_ESCAPE, pygame.K_q):
                self._quitter = True
        elif self.ecran is Ecran.DIFFICulte:
            if touche in (pygame.K_w, pygame.K_UP):
                self.index_difficulte = (self.index_difficulte - 1) % len(DIFFICULTES)
            elif touche in (pygame.K_s, pygame.K_DOWN):
                self.index_difficulte = (self.index_difficulte + 1) % len(DIFFICULTES)
            elif touche == pygame.K_RETURN:
                self.nouvelle_partie(DIFFICULTES[self.index_difficulte])
            elif touche == pygame.K_ESCAPE:
                self.ecran = Ecran.MENU
        elif self.ecran is Ecran.JEU:
            if touche in TOUCES_DIRECTION:
                self.jeu.queue_direction(TOUCES_DIRECTION[touche])
            elif touche == pygame.K_p:
                self.jeu.toggle_pause()
            elif touche == pygame.K_f:
                self._basculer_plein_ecran()
            elif touche == pygame.K_ESCAPE:
                self.ecran = Ecran.MENU
        else:  # DEFAITE ou VICTOIRE
            if touche in (pygame.K_r, pygame.K_RETURN):
                self.nouvelle_partie(self.jeu.difficulty)
            elif touche == pygame.K_q:
                self._quitter = True
            elif touche == pygame.K_ESCAPE:
                self.ecran = Ecran.MENU

    def _basculer_plein_ecran(self) -> None:
        self._plein_ecran = not self._plein_ecran
        try:
            if self._plein_ecran:
                # pygame.display.Info() renvoie la taille de la Fenêtre
                # courante, pas celle de l'écran : get_desktop_sizes() donne
                # la taille réelle de l'écran X (vérifié sous Xvfb le 12/12).
                tailles = pygame.display.get_desktop_sizes()
                if tailles:
                    largeur, hauteur = max(tailles,
                                           key=lambda t: t[0] * t[1])
                else:
                    largeur, hauteur = CANVAS_W, CANVAS_H
                self._fenetre = pygame.display.set_mode(
                    (largeur, hauteur), pygame.FULLSCREEN)
            else:
                self._fenetre = pygame.display.set_mode((CANVAS_W, CANVAS_H))
        except pygame.error:
            # Le pilote peut refuser le plein écran (dummy, X limité) : on
            # revient à l'état fenêtre sans planter.
            self._plein_ecran = False
            self._fenetre = pygame.display.set_mode((CANVAS_W, CANVAS_H))

    # ---------------------------------------------------------------- partie
    def nouvelle_partie(self, difficulte: Difficulty) -> None:
        self.jeu = SnakeGame(difficulte, seed=self.seed)
        self._precedent_snake = list(self.jeu.snake)
        self._accumulateur = 0.0
        self._moment_mort = None
        self._score_enregistre = False
        self._moment_debut_partie = self._temps
        self.ecran = Ecran.JEU

    def _mettre_a_jour(self, dt: float) -> None:
        if self.ecran is not Ecran.JEU or self.jeu is None:
            return
        jeu = self.jeu
        if jeu.state is GameState.PAUSED:
            return  # la pause gèle accumulation, pas et enregistrement
        if jeu.state is not GameState.PLAYING:
            if jeu.state is GameState.DEAD and self._moment_mort is None:
                self._moment_mort = self._temps
            if not self._score_enregistre:
                try:
                    self.meilleur_score = storage.save_high_score(
                        jeu.score, self.highscore_path)
                except (OSError, ValueError):
                    self.meilleur_score = max(self.meilleur_score, jeu.score)
                self._score_enregistre = True
                self.ecran = (Ecran.VICTOIRE if jeu.state is GameState.VICTORY
                              else Ecran.DEFAITE)
            return
        intervalle = jeu.tick_interval()
        self._accumulateur += dt
        while self._accumulateur >= intervalle and jeu.state is GameState.PLAYING:
            self._accumulateur -= intervalle
            self._precedent_snake = list(jeu.snake)
            jeu.step()

    # ---------------------------------------------------------------- rendu
    def _case_vers_rect(self, case, decalage: float = 0.0) -> pygame.Rect:
        x, y = case
        return pygame.Rect(
            x * CELL + 2, GRID_Y + y * CELL + 2 + decalage,
            CELL - 4, CELL - 4,
        )

    def _interpole(self, index: int, alpha: float) -> tuple[float, float]:
        case = self.jeu.snake[index]
        if index < len(self._precedent_snake):
            ancien = self._precedent_snake[index]
            return (ancien[0] + (case[0] - ancien[0]) * alpha,
                    ancien[1] + (case[1] - ancien[1]) * alpha)
        return float(case[0]), float(case[1])

    def _dessiner(self) -> None:
        surface = self._surface_logique
        surface.fill(CO_FOND)
        if self.ecran is Ecran.MENU:
            self._dessiner_menu(surface)
        elif self.ecran is Ecran.DIFFICulte:
            self._dessiner_difficultes(surface)
        else:
            self._dessiner_jeu(surface)
        # Mise à l'échelle vers la fenêtre (gère le plein écran).
        self._fenetre.blit(
            pygame.transform.scale(surface, self._fenetre.get_size()), (0, 0))

    def _texte(self, surface, texte, taille, couleur, centre=None, haut_gauche=None):
        rendu = self.police(taille).render(texte, True, couleur)
        pos = centre if centre is not None else haut_gauche
        surface.blit(rendu, rendu.get_rect(center=pos) if centre
                     else rendu.get_rect(topleft=pos))

    def _dessiner_grille(self, surface) -> None:
        for i in range(GRID_SIZE + 1):
            x = i * CELL
            pygame.draw.line(surface, CO_GRILLE, (x, GRID_Y), (x, CANVAS_H), 1)
            y = GRID_Y + i * CELL
            pygame.draw.line(surface, CO_GRILLE, (0, y), (CANVAS_W, y), 1)
        pygame.draw.rect(surface, CO_BORDURE, (0, GRID_Y, CANVAS_W, GRID_PX), 2)

    def _dessiner_serpent(self, surface, alpha_mouvement: float, fondu: float) -> None:
        jeu = self.jeu
        if not jeu.snake:
            return
        intervalle = jeu.tick_interval()
        alpha = min(self._accumulateur / intervalle, 1.0) if intervalle else 1.0
        if jeu.state is not GameState.PLAYING:
            alpha = 1.0
        # Halo de la tête.
        hx, hy = self._interpole(0, alpha)
        centre = (int(hx * CELL + CELL / 2), int(GRID_Y + hy * CELL + CELL / 2))
        halo = pygame.Surface((CELL * 2, CELL * 2), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*CO_ACCENT, 46), (CELL, CELL), int(CELL * 0.9))
        surface.blit(halo, halo.get_rect(center=centre))
        # Segment après segment, de la queue à la tête.
        for i in range(len(jeu.snake) - 1, -1, -1):
            px, py = self._interpole(i, alpha)
            rect = pygame.Rect(int(px * CELL) + 2, int(GRID_Y + py * CELL) + 2,
                               CELL - 4, CELL - 4)
            couleur = CO_TETE if i == 0 else CO_SERPENT
            pygame.draw.rect(surface, couleur, rect, border_radius=10)
            if i == 0:
                self._dessiner_yeux(surface, rect)
        if fondu < 1.0:
            voile = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            voile.fill((13, 18, 32, int(255 * (1.0 - fondu))))
            surface.blit(voile, (0, 0))

    def _dessiner_yeux(self, surface, rect: pygame.Rect) -> None:
        direction = self.jeu.direction
        dx, dy = direction.vector
        cx, cy = rect.center
        offset_principal = CELL * 0.22
        offset_secondaire = CELL * 0.16
        for signe in (-1, 1):
            if dx != 0:
                oeil = (cx + dx * offset_principal, cy + signe * offset_secondaire)
            else:
                oeil = (cx + signe * offset_secondaire, cy + dy * offset_principal)
            pygame.draw.circle(surface, CO_YEUX, (int(oeil[0]), int(oeil[1])), 4)

    def _dessiner_nourriture(self, surface) -> None:
        if self.jeu.food is None:
            return
        fx, fy = self.jeu.food
        centre = (fx * CELL + CELL // 2, GRID_Y + fy * CELL + CELL // 2)
        pulsation = 0.5 + 0.5 * math.sin(self._temps * 5.0)
        # Halo pulsé.
        halo = pygame.Surface((CELL * 2, CELL * 2), pygame.SRCALPHA)
        pygame.draw.circle(halo, (*CO_HALO, int(40 + 50 * pulsation)),
                           (CELL, CELL), int(CELL * (0.62 + 0.1 * pulsation)))
        surface.blit(halo, halo.get_rect(center=centre))
        rayon = int(CELL * 0.30 + CELL * 0.06 * pulsation)
        pygame.draw.circle(surface, CO_NOURRITURE, centre, rayon)
        pygame.draw.circle(surface, (255, 190, 150), centre, rayon, 2)

    def _dessiner_obstacles(self, surface) -> None:
        for obstacle in self.jeu.obstacles:
            rect = self._case_vers_rect(obstacle)
            pygame.draw.rect(surface, CO_OBSTACLE, rect, border_radius=6)
            pygame.draw.rect(surface, CO_OBSTACLE_BORD, rect, 2, border_radius=6)

    def _hud(self, surface) -> None:
        pygame.draw.rect(surface, (18, 24, 42), (0, 0, CANVAS_W, HUD_H))
        pygame.draw.line(surface, CO_BORDURE, (0, HUD_H), (CANVAS_W, HUD_H), 2)
        jeu = self.jeu
        self._texte(surface, f"Score : {jeu.score}", 26, CO_TEXTE,
                    haut_gauche=(16, 12))
        self._texte(surface, f"Record : {self.meilleur_score}", 26, CO_ACCENT,
                    haut_gauche=(16, 44))
        self._texte(surface, jeu.difficulty.label, 26, CO_TEXTE_TERTIAIRE,
                    centre=(CANVAS_W // 2 + 120, 26))
        vitesse = jeu.speed_multiplier()
        texte_vitesse = f"Vitesse x{vitesse:.1f}".replace(".", ",")
        self._texte(surface, texte_vitesse, 26, CO_TEXTE_TERTIAIRE,
                    centre=(CANVAS_W // 2 + 120, 56))

    def _overlay(self, surface, alpha: int = 170) -> None:
        voile = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        voile.fill((8, 12, 24, alpha))
        surface.blit(voile, (0, 0))

    def _dessiner_jeu(self, surface) -> None:
        jeu = self.jeu
        self._dessiner_grille(surface)
        if jeu is None:
            return
        self._dessiner_obstacles(surface)
        self._dessiner_nourriture(surface)
        fondu = 1.0
        if self._moment_debut_partie:
            ecoule = self._temps - self._moment_debut_partie
            fondu = min(ecoule / 0.4, 1.0)
        self._dessiner_serpent(surface, 1.0, fondu)
        self._hud(surface)
        if jeu.state is GameState.PAUSED:
            self._overlay(surface)
            self._texte(surface, "PAUSE", 54, CO_TEXTE,
                        centre=(CANVAS_W // 2, CANVAS_H // 2 - 40))
            self._texte(surface, "P : reprendre    Échap : menu", 26,
                        CO_TEXTE_TERTIAIRE,
                        centre=(CANVAS_W // 2, CANVAS_H // 2 + 20))
        if jeu.state is GameState.DEAD and self._moment_mort is not None:
            pass  # flash drawn after overlays (see below)
        if self.ecran is Ecran.DEFAITE:
            self._overlay(surface)
            self._texte(surface, "PARTIE TERMINÉE", 54, CO_MORT,
                        centre=(CANVAS_W // 2, CANVAS_H // 2 - 90))
            self._texte(surface, f"Score : {jeu.score}", 34, CO_TEXTE,
                        centre=(CANVAS_W // 2, CANVAS_H // 2 - 20))
            self._texte(surface, f"Record : {self.meilleur_score}", 26,
                        CO_ACCENT, centre=(CANVAS_W // 2, CANVAS_H // 2 + 20))
            self._texte(surface, "R : recommencer    Échap : menu    Q : quitter",
                        26, CO_TEXTE_TERTIAIRE,
                        centre=(CANVAS_W // 2, CANVAS_H // 2 + 80))
        if self.ecran is Ecran.VICTOIRE:
            self._overlay(surface)
            self._texte(surface, "VICTOIRE !", 54, CO_VICTOIRE,
                        centre=(CANVAS_W // 2, CANVAS_H // 2 - 90))
            self._texte(surface, "La grille est entièrement remplie !", 26,
                        CO_TEXTE, centre=(CANVAS_W // 2, CANVAS_H // 2 - 30))
            self._texte(surface, f"Score : {jeu.score}", 34, CO_TEXTE,
                        centre=(CANVAS_W // 2, CANVAS_H // 2 + 10))
            self._texte(surface, "R : recommencer    Échap : menu    Q : quitter",
                        26, CO_TEXTE_TERTIAIRE,
                        centre=(CANVAS_W // 2, CANVAS_H // 2 + 70))
        # Flash de mort : au-dessus des overlays pour rester visible.
        if jeu.state is GameState.DEAD and self._moment_mort is not None:
            ecoule = self._temps - self._moment_mort
            if ecoule < 0.35:
                flash = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
                alpha = int(160 * (1.0 - ecoule / 0.35))
                flash.fill((*CO_MORT, alpha))
                surface.blit(flash, (0, 0))

    def _dessiner_menu(self, surface) -> None:
        self._texte(surface, "SNAKE", 54, CO_ACCENT,
                    centre=(CANVAS_W // 2, 90))
        self._texte(surface, "Édition néon — clavier QWERTY", 20,
                    CO_TEXTE_TERTIAIRE, centre=(CANVAS_W // 2, 140))
        lignes_regles = [
            "RÈGLES",
            "Déplacez le serpent pour manger et grandir (+10 points).",
            "La vitesse augmente tous les 5 aliments (+10 %, plafond +40 %).",
            "Collision avec un bord, un obstacle ou votre corps : défaite.",
            "Remplissez toute la grille : victoire.",
        ]
        y = 210
        for i, ligne in enumerate(lignes_regles):
            self._texte(surface, ligne, 26 if i == 0 else 20,
                        CO_TEXTE if i == 0 else CO_TEXTE_TERTIAIRE,
                        centre=(CANVAS_W // 2, y))
            y += 44 if i == 0 else 34
        y += 20
        self._texte(surface, "COMMANDES (QWERTY)", 26, CO_TEXTE,
                    centre=(CANVAS_W // 2, y))
        y += 40
        commandes = [
            "W = haut    A = gauche    S = bas    D = droite",
            "Les flèches directionnelles sont équivalentes.",
            "P = pause    F = plein écran    Échap = menu / quitter",
        ]
        for ligne in commandes:
            self._texte(surface, ligne, 20, CO_TEXTE_TERTIAIRE,
                        centre=(CANVAS_W // 2, y))
            y += 32
        y += 24
        self._texte(surface, f"Record : {self.meilleur_score}", 26, CO_ACCENT,
                    centre=(CANVAS_W // 2, y))
        y += 50
        self._texte(surface, "Entrée : jouer", 34, CO_TEXTE,
                    centre=(CANVAS_W // 2, y))
        self._texte(surface, "Échap : quitter", 20, CO_TEXTE_TERTIAIRE,
                    centre=(CANVAS_W // 2, y + 40))

    def _dessiner_difficultes(self, surface) -> None:
        self._texte(surface, "CHOISISSEZ LA DIFFICULTÉ", 34, CO_ACCENT,
                    centre=(CANVAS_W // 2, 120))
        y = 240
        for i, difficulte in enumerate(DIFFICULTES):
            obstacles = ("sans obstacle" if difficulte.obstacle_count == 0
                         else f"{difficulte.obstacle_count} obstacles")
            ligne = (f"{difficulte.label} — {difficulte.cells_per_second} cases/s, "
                     f"{obstacles}")
            if i == self.index_difficulte:
                pygame.draw.rect(surface, (24, 34, 58),
                                 (60, y - 26, CANVAS_W - 120, 52),
                                 border_radius=12)
                pygame.draw.rect(surface, CO_ACCENT,
                                 (60, y - 26, CANVAS_W - 120, 52),
                                 2, border_radius=12)
                self._texte(surface, ligne, 26, CO_TEXTE,
                            centre=(CANVAS_W // 2, y))
            else:
                self._texte(surface, ligne, 26, CO_TEXTE_TERTIAIRE,
                            centre=(CANVAS_W // 2, y))
            y += 80
        self._texte(surface, "Haut/Bas : choisir    Entrée : jouer    Échap : retour",
                    20, CO_TEXTE_TERTIAIRE, centre=(CANVAS_W // 2, CANVAS_H - 80))


def run(highscore_path=storage.DEFAULT_PATH, seed: Optional[int] = None) -> None:
    application = SnakeApp(highscore_path=highscore_path, seed=seed)
    application.demarrer_pygame()
    application.run()
    pygame.quit()


def run_smoke() -> int:
    """Mode scripté : 240 images à pas fixe, événements injectés image par
    image, aucune fenêtre. Boucle équivalente à run() (mêmes méthodes
    _evenements/_mettre_a_jour/_dessiner) pour rester fidèle au jeu réel.
    Retourne 0 si le scénario complet tient, 1 sinon.
    """
    import os
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    application = SnakeApp(seed=0)
    application.demarrer_pygame()
    scenario = {
        2: pygame.K_RETURN,   # menu -> écran difficultés
        4: pygame.K_w,        # Moyenne -> Facile (sans obstacle)
        6: pygame.K_RETURN,   # lance la partie Facile
        36: pygame.K_w,       # tête : droite -> haut
        96: pygame.K_a,       # tête : haut -> gauche
        156: pygame.K_s,      # tête : gauche -> bas
        180: pygame.K_p,      # pause
        190: pygame.K_p,      # reprise
    }
    dt = 1 / 60
    for frame in range(240):
        if frame in scenario:
            pygame.event.post(
                pygame.event.Event(pygame.KEYDOWN, key=scenario[frame]))
        application._temps += dt
        application._evenements()
        application._mettre_a_jour(dt)
        application._dessiner()
        pygame.display.flip()
    try:
        pygame.quit()
    except Exception:
        pass
    jeu = application.jeu
    ok = (application.ecran is Ecran.JEU and jeu is not None
          and jeu.state is GameState.PLAYING and jeu.head != (10, 10))
    print("SMOKE", application.ecran.name,
          jeu.snapshot() if jeu else None, "OK" if ok else "ECHEC")
    return 0 if ok else 1