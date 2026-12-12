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
| E2 logique pure | TERMINÉ | abd0489 | 30 tests unittest : OK, sortie 0 — evidence/tests/E2_red.log (rouge : ModuleNotFoundError) et E2_green.log (vert) |
| E3 stockage meilleur score | TERMINÉ | a01dff4 | 11 tests unittest : OK, sortie 0 — evidence/tests/E3_red.log, E3_green.log, E3_full.log (suite complète 41 tests OK) |
| E4 app pygame + intégration | TERMINÉ | 6f92b62 | 55 tests unittest : OK, sortie 0 (E4_full.log) ; smoke scripté 240 images : OK, sortie 0 (E4_smoke.log) |
| E5 E2E Xvfb parcours A–H | EN COURS | (à venir) | **A, C, D : OK (3/3, exit 0)** — evidence/e2e/E5_resultats.json. B, E, F, G, H : non exécutés (arrêt quotas utilisateur). |
| E6 revue, perf, README final | à faire | — | — |

### Détail E5 (run du 12/12/2026, `SUMMARY 3/3`, exit 0)

- **Parcours A (6/6)** : menu + rendu (texte_clair 381, taille_jeu 719×799),
  difficultés, Facile, partie rendue serpent+nourriture (nourriture_rouge_orange 28).
- **Parcours C (13/13)** : W/A/S/D + 4 flèches équivalentes, demi-tour interdit,
  pause/reprise, **plein écran basculé par l'état** (drapeau `plein_ecran`).
- **Parcours D (4/4)** : collision bord réelle (DEAD), écran défaite rendu
  (defaite_rouge 693), réinitialisation complète.
- **C03 (plein écran) = « vérifié par l'état, pas par la capture »** : sous Xvfb
  sans gestionnaire de fenêtres, la fenêtre plein écran (1024×900) reste en
  (152,50) et déborde de l'écran → `XGetImage` = BadMatch (limite d'environnement,
  pas un défaut du jeu). F est donc testé via le drapeau `plein_ecran` du fichier
  d'état + le jeu qui continue de tourner. C02/C04 (fenêtrées 720×800) subsistent.
- **B, E, F, G, H : ⬜ non exécutés** (consigne utilisateur : quotas machine).
  Reprise : `DISPLAY=:99 .venv/bin/python e2e/run_e2e.py --scenarios B,E,F,G` puis H.

## Journal des outils

- clarify : 13 questions posées en 3 vagues, toutes répondues (univers, bords,
  obstacles, bonus, son, difficultés, vitesse, fenêtre, animations, apparence, Git, Xvfb, validation).
- skill_view(pygame-games) : chargé pour l'architecture et la stratégie de vérification.
- terminal : audit environnement, apt (xvfb/xdotool/scrot/python3.12-venv), venv + pygame 2.6.1.
- git : fetch/ls-remote vérifiés (dépôt vide), authentification SSH OK.

## Prochaine action

**Reprise E5 (parcours restants B, E, F, G, H), puis E6.** Voir `context.md`
(« PROCHAINE ÉTAPE ») pour la marche à suivre détaillée.

- E5 : parcours **A, C, D passés** (3/3, exit 0). Il reste **B, E, F, G, H**
  (non exécutés — arrêt sur consigne utilisateur, quotas machine). H est long
  (~20–40 min) et son bot cycle hamiltonien doit d'abord être validé via
  `e2e/simuler_cycle.py` (le bot glouton `--bot-sim` reste à ~50–70 nourritures).
- Captures analysées **programmatiquement** (`e2e/analyser_capture.py`) car
  `vision_analyze` est indisponible sur ce serveur (erreur 500).
- E6 : relecture, perf, README final, vérif Git, dernier commit+push, rapport final.

Notes E4 : 55 tests (30 core + 11 storage + 14 intégration pygame sans
affichage). Bugs corrigés en cours de route : gel de la pause qui basculait
à tort en écran de défaite (app.py), événements du smoke postés d'un bloc au
lieu qu'image par image, deux tests mal écrits (demi-tour légitime refusé,
10 images trop juste pour la bascule d'écran après la mort).