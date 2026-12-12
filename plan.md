# plan.md — Plan d'implémentation (Snake Pygame, benchmark Qwen4)

Plan validé par l'utilisateur avant implémentation. Séparation stricte
logique / rendu / interactions. Commit + push après chaque étape vérifiée.

## Cahier des charges définitif (issues des questions `clarify`)

- Snake 2D, grille 20×20, Python 3.12 + Pygame 2.6.1, interface française, QWERTY.
- Univers **néon sombre** ; serpent vert néon à tête claire + yeux ; nourriture
  rouge-orange avec halo pulsé ; obstacles violets ; fond bleu nuit/charcoal.
- **Mort immédiate** aux bords. Obstacles : Facile 0, Moyenne 6, Difficile 12
  (placés hors du couloir de départ, jamais sur serpent/nourriture).
- Aucune nourriture spéciale. Jeu **muet**.
- Vitesses de base : Facile 6, Moyenne 9, Difficile 13 cases/s.
  +10 % tous les 5 aliments, plafond ×1,4.
- Fenêtre fixe 720×800 (grille 720×720 de cellules 36 px + HUD 80 px) ;
  plein écran avec F.
- Meilleur score conservé (`~/.config/snake-qwen4/highscore.json`, hors dépôt).
- Victoire : toutes les cases libres remplies. Défaite : collision bord/obstacle/corps.

## Architecture technique

| Fichier | Rôle | Dépend de pygame ? |
|---------|------|--------------------|
| `snake/core.py` | Logique pure : `Direction`, `Difficulty`, `GameState`, `SnakeGame` (grille, serpent, nourriture aléatoire sur case libre, collisions, score, vitesse par paliers, pause, victoire/défaite, réinit.) | **Non** |
| `snake/storage.py` | Persistance meilleur score (JSON, gestion fichier absent/invalide) | **Non** |
| `snake/app.py` | Boucle Pygame, écrans MENU/DIFFICulte/JEU/PAUSE/DEFAITE/VICTOIRE, rendu néon, plein écran F, instrumentation `SNAKE_STATE_FILE`/`SNAKE_ACCELERATION`, `run_smoke()` | Oui |
| `main.py` | Point d'entrée (+ `--smoke`) | Oui |
| `tests/` | unittest : core (30), storage (11), intégration app sans affichage (14) | dummy |
| `e2e/` | Harnais E2E X11 : `run_e2e.py` (parcours A–H, XTEST, XGetImage→PNG pur Python), `analyser_capture.py` (analyse pixels), `simuler_cycle.py` (bot hamiltonien hors écran) | Oui (dummy) |

Justification : la logique pure sans pygame permet des tests unitaires
déterministes rapides (seed fixe) ; le rendu est isolé ; l'instrumentation
d'état est en observation seule (n'altère aucune règle).

## Étapes de développement

| Étape | Contenu | Outils | Critère de réussite |
|-------|---------|--------|---------------------|
| **E1** socle | venv `.venv`, `pygame==2.6.1`, `.gitignore`, README provisoire, `SUIVI.md`, audit dépôt/environnement | terminal, git, clarify | venv OK, dépôt identified, commit+push |
| **E2** logique pure | `snake/core.py` + `tests/test_core.py` (30) — TDD rouge→vert | write_file, terminal (unittest) | 30 tests OK, sortie brute + exit 0 conservés |
| **E3** stockage | `snake/storage.py` + `tests/test_storage.py` (11) — TDD rouge→vert | write_file, terminal | 11 tests OK, suite 41 OK |
| **E4** app pygame | `snake/app.py`, `main.py --smoke`, `tests/test_app_pygame.py` (14, SDL dummy) | write_file, terminal | 55 tests OK + smoke OK, commit+push |
| **E5** E2E Xvfb | `e2e/run_e2e.py` (parcours A–H), `analyser_capture.py`, `simuler_cycle.py` ; Xvfb :99 ; frappes XTEST ; captures XGetImage→PNG ; analyse programmatique | terminal, Xvfb, xdotool | parcours passés, preuves (JSON+journal), commit+push |
| **E6** finalisation | relecture code, perf (FPS, `ps`), README final, vérif Git (pas de venv/cache/secrets), dernier commit+push, rapport final | terminal, git, revue | SHA local==distant, dossier propre, rapport §15 |

## Commandes exactes

```bash
# Installation
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

# Tests unitaires + intégration (sans affichage)
.venv/bin/python -m unittest discover -s tests -v

# Smoke scripté (sans fenêtre)
.venv/bin/python main.py --smoke

# E2E sur affichage virtuel
Xvfb :99 -screen 0 1024x900x24 -nolisten tcp &
DISPLAY=:99 .venv/bin/python e2e/run_e2e.py --scenarios A,B,C,D,E,F,G,H

# Lancement réel du jeu
.venv/bin/python main.py
```

## Stratégie de tests graphiques sur serveur loué

- Pas d'affichage physique → **Xvfb :99** (vrai rendu X11, pas de SDL dummy).
- Interactions fenêtre via **XTEST bas niveau** (ctypes/libXtst, latence ~0,01 ms)
  + `XSetInputFocus` sur la fenêtre de jeu (détectée par `XQueryTree`).
- Captures via **`XGetImage`** direct sur la fenêtre + **PNG pur Python**
  (zlib+CRC) — `scrot` capture la racine (noire sans compositeur).
- Analyse des captures **programmatique** (`analyser_capture.py`) car
  `vision_analyze` indisponible (erreur 500).
- Distinction explicite : tests unitaires / intégration sans affichage /
  graphiques sur Xvfb / véritables E2E. Accélération déterministe du temps
  (`SNAKE_ACCELERATION`) autorisée pour H sans modifier les règles.

## Critères de réussite

- 55+ tests unittest OK (sortie brute + code de sortie conservés).
- Jeu réellement jouable (pas de démo) : menu, règles, difficultés, pause,
  défaite, victoire, meilleur score persistant, HUD, commandes QWERTY.
- Parcours E2E A–H passés (ou échecs notés avec limite d'environnement).
- 60 images/s visées ; perf mesurée sans invention.
- README complet ; Git propre (SHA local==distant) ; rapport final §15.

## Risques et limites

- **Plein écran sous Xvfb sans WM** : fenêtre hors écran → `XGetImage` BadMatch.
  Contournement : F testé **par l'état** (drapeau `plein_ecran`), capture C03
  « vérifiée par l'état » (instruction utilisateur).
- **`vision_analyze` indisponible** → analyse de captures programmatique.
- **numpy absent du venv** → pas de `surfarray`, échantillonnage `get_at`.
- **Parcours H long** (~20–40 min) ; bot cycle hamiltonien à valider
  (`simuler_cycle.py`) ; 2 essais max puis échec noté.
- **Quotas machine** (motif de l'arrêt) : B/E/F/G/H non exécutés à la passation.