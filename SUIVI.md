# SUIVI — Benchmark Snake Pygame (Hermes Agent / qwen4)

Fichier de suivi : décisions, étapes réalisées, tests, difficultés, prochaine action.

## Décisions (validées par l'utilisateur le 12/12/2026)

- Univers : néon sombre. Fond bleu nuit/charcoal, grille fine à peine visible.
- Serpent : rectangles arrondis vert néon, tête plus claire avec deux yeux.
- Nourriture : cercle rouge-orangé lumineux, halo pulsé.
- Bords : mort immédiate en cas de collision (Snake classique).
- Obstacles : statiques, générés aléatoirement — Facile 0, Moyenne 6, Difficile 12.
  Placement évitant le couloir de départ ; jamais sur le serpent ni la nourriture.
- Aucune nourriture spéciale / bonus. Jeu entièrement muet.
- Vitesses de base : Facile 6 cases/s, Moyenne 9 cases/s, Difficile 13 cases/s.
- Vitesse : +10 % tous les 5 aliments mangés, plafond ×1,4 (+40 %).
- Fenêtre fixe 720×800 (grille 20×20 de 36 px + HUD 80 px) ; plein écran avec F.
- Animations modérées : interpolation entre cases, pulsation nourriture, halo tête,
  flash à la mort, fondu d'apparition.
- Commandes : WASD + flèches (équivalentes), P pause/reprise, Échap menu/quit,
  F plein écran, Entrée valider, R recommencer en fin de partie.
- Meilleur score : JSON dans ~/.config/snake-qwen4/, hors dépôt.
- Score : +10 points par nourriture. Victoire : toutes les cases libres remplies.

## Git

- Dépôt : git@github.com:oscorchan/Snake-by-qwen-4-On-blackwell-4500.git (vide au départ).
- Instruction utilisateur : « Fais tout sur le main » → travail sur main, push origin main,
  pas de branche dédiée ni worktree (soulève les interdictions sections 7/14, validé).
- SHA de départ : aucun (dépôt vide).
- Identité Git locale du dépôt : Hermes Agent (qwen4).

## Environnement

- Ubuntu 22.04, Python 3.12.3, venv .venv, pygame 2.6.1 (wheel manylinux, pip freeze).
- Paquets système installés avec accord utilisateur : xvfb, xdotool, scrot, python3.12-venv.
- Aucun affichage physique ; DISPLAY fourni par Xvfb pour les tests E2E.

## Étapes

| Étape | État | Commit | Tests |
|-------|------|--------|-------|
| E1 socle | TERMINÉ | f89a4a3 | — (socle) |
| E2 logique pure | TERMINÉ | (commit suivant) | 30 tests unittest : OK, sortie 0 — evidence/tests/E2_red.log (rouge : ModuleNotFoundError) et E2_green.log (vert) |
| E3 stockage meilleur score | TERMINÉ | (commit suivant) | 11 tests unittest : OK, sortie 0 — evidence/tests/E3_red.log, E3_green.log, E3_full.log (suite complète 41 tests OK) |
| E4 app pygame + intégration | TERMINÉ | (commit suivant) | 55 tests unittest : OK, sortie 0 (E4_full.log) ; smoke scripté 240 images : OK, sortie 0 (E4_smoke.log) |
| E5 E2E Xvfb parcours A–H | à faire | — | — |
| E6 revue, perf, README final | à faire | — | — |

## Journal des outils

- clarify : 13 questions posées en 3 vagues, toutes répondues (univers, bords,
  obstacles, bonus, son, difficultés, vitesse, fenêtre, animations, apparence, Git, Xvfb, validation).
- skill_view(pygame-games) : chargé pour l'architecture et la stratégie de vérification.
- terminal : audit environnement, apt (xvfb/xdotool/scrot/python3.12-venv), venv + pygame 2.6.1.
- git : fetch/ls-remote vérifiés (dépôt vide), authentification SSH OK.

## Prochaine action

E5 : tests graphiques de bout en bout sur Xvfb (parcours A–H) avec xdotool et
scrot, captures analysées par vision_analyze, correctifs éventuels, commit+push.

Notes E4 : 55 tests (30 core + 11 storage + 14 intégration pygame sans
affichage). Bugs corrigés en cours de route : gel de la pause qui basculait
à tort en écran de défaite (app.py), événements du smoke postés d'un bloc au
lieu qu'image par image, deux tests mal écrits (demi-tour légitime refusé,
10 images trop juste pour la bascule d'écran après la mort).