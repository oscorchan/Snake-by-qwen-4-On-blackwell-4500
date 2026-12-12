# Snake — Benchmark Pygame (Hermes Agent / qwen4)

Jeu Snake classique en 2D, interface entièrement en français, clavier QWERTY.

## Installation

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Lancement

```bash
.venv/bin/python main.py
```

## Tests

```bash
# Tests unitaires et d'intégration (sans affichage)
.venv/bin/python -m unittest discover -s tests -v

# Démonstration scriptée (120 images, événements injectés)
.venv/bin/python main.py --smoke
```

## Commandes

| Touche | Action |
|--------|--------|
| W ou ↑ | haut |
| A ou ← | gauche |
| S ou ↓ | bas |
| D ou → | droite |
| P | pause / reprise |
| F | plein écran |
| Échap | retour au menu / quitter |
| Entrée | valider (menus) |
| R | recommencer (écran de fin) |

Les deux systèmes de commandes (WASD et flèches directionnelles) sont strictement
équivalents. Configuration QWERTY : W = haut, A = gauche, S = bas, D = droite.

## Règles

Grille 20×20. Le serpent grandit en mangeant (+10 points par nourriture).
La vitesse augmente de 10 % tous les 5 aliments (plafond +40 %).
La collision avec un bord, un obstacle ou le corps du serpent termine la partie.
Toutes les cases libres remplies = victoire. Le meilleur score est conservé
entre les sessions.

(README provisoire — finalisé en étape E6.)