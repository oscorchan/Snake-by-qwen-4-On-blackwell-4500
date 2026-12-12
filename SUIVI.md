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
| E5 E2E Xvfb parcours A–H | 7/8 — H consigné | (à venir) | **Run complet A–H (Fedora 44, 12/12) : A, B, C, D, E, F, G OK ; H échoue après 2 tentatives (règle 2 essais), note de repli dans le JSON** — evidence/e2e/E5_resultats.json (SUMMARY 7/8, exit 1). |
| E6 revue, perf, README final | à faire | — | — |

### Détail E5 — run complet du 12/12/2026 (Fedora 44, `SUMMARY 7/8`, exit 1)

- **A (6/6), B (5/5), C (13/13), D (4/4), E (6/6), F (5/5), G (4/4) : OK.**
  B : 10 nourritures réelles, score 100, longueur 13, ×1,2, 62 fps / 74,9 %
  CPU / 142 Mo RSS. C : plein écran basculé par l'état (timeout 10 s — SDL
  2.32.74 met ~5 s sous Xvfb). E : persistance vérifiée (fermeture code 0,
  rechargement, score inférieur sans effet). F : obstacles rendus (516 /
  1032 px violets) après stabilisation 0,5 s (fin du fondu d'apparition).
  G : menu → code 0 ; fenêtre en partie → repli XKillClient documenté.
- **H : ÉCHEC CONSIGNED.** 2 tentatives (règle utilisateur : 2 essais max),
  chacune DEAD à ~6,6 s sous accélération ×6. Note de repli dans le JSON :
  la détection de victoire est prouvée par le test d'intégration à état
  préparé (`test_victoire_ete_prepare`), distinguée d'une partie réellement
  jouée. Bot cycle validé hors écran (`simuler_cycle.py`, VICTORY ×3 graines).
  Hypothèse (non vérifiée) : saturation de la file `pending` à 36 cases/s.
- **C03 (plein écran) = « vérifié par l'état, pas par la capture »** : sous
  Xvfb sans gestionnaire de fenêtres, `XGetImage` renvoie BadMatch (limite
  d'environnement, pas un défaut du jeu). C02/C04 (fenêtrées 720×800) subsistent.
- Détails complets : `progress.md` sections E5 et PAUSE.

## Journal des outils

- clarify : 13 questions posées en 3 vagues, toutes répondues (univers, bords,
  obstacles, bonus, son, difficultés, vitesse, fenêtre, animations, apparence, Git, Xvfb, validation).
- skill_view(pygame-games) : chargé pour l'architecture et la stratégie de vérification.
- terminal : audit environnement, apt (xvfb/xdotool/scrot/python3.12-venv), venv + pygame 2.6.1.
- git : fetch/ls-remote vérifiés (dépôt vide), authentification SSH OK.

## Prochaine action

**⏸ PAUSE le 12/12/2026 (2e suspension)** — voir `progress.md` section
« PAUSE » pour l'état complet. Run E2E complet A–H : **7/8 OK** (A, B, C, D,
E, F, G) ; **H consigné après 2 tentatives** (règle utilisateur épuisée — ne
pas relancer sans accord). 55/55 tests unittest OK. Modifications non
commitées (harnais, tests, preuves, docs).

À la reprise (UNE SEULE prochaine action) : **commit + push** de l'état E5
(correctifs harnais/tests + `E5_resultats.json` 7/8 + docs), contrôle SHA
local == distant ; puis E6 sur accord explicite.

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