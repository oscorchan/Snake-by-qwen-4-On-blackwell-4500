# context.md — Passation pour un agent futur

Ce fichier donne à un agent qui reprendrait la main tout le nécessaire : projet,
environnement, état courant, décisions, pièges connus, et **la prochaine étape**.

## Projet

- **Dépôt** : `git@github.com:oscorchan/Snake-by-qwen-4-On-blackwell-4500.git`
- **Dossier absolu de travail** : `/root/test/Snake-by-qwen-4-On-blackwell-4500`
- **Branche** : `main` (instruction utilisateur « Fais tout sur le main » ; la
  mission demandait à la base une branche dédiée + worktree, l'utilisateur a
  validé le travail direct sur `main`).
- **Jeu** : Snake 2D Python/Pygame, interface française, QWERTY, néon sombre.

## Harnais / modèle

- **Harnais** : Hermes Agent (CLI). **Modèle** : qwen4 via service distant
  (provider OpenAI-compatible `custom`) — pas d'inférence locale.
- Outils réellement utilisés : `terminal`, `read_file`/`write_file`/`patch`/
  `search_files`, `clarify` (questions natives), `execute_code`, `skill_view`
  (skill `pygame-games`), `memory`, sous-agents non nécessaires ici.
- `vision_analyze` est **indisponible** sur ce serveur (erreur 500 « image input
  is not supported ») → l'analyse des captures est **programmatique**
  (`e2e/analyser_capture.py`, lecture de pixels via pygame en mode dummy).

## Environnement

- Ubuntu 22.04, noyau 6.8.0-138-generic, 32 cœurs, ~128 Go RAM.
- Python 3.12.3 ; venv `.venv` avec `pygame==2.6.1` (numpy **absent** du venv →
  `pygame.surfarray` indisponible ; l'analyse échantillonne via `get_at`).
- **Aucun affichage physique.** Serveur X virtuel : `Xvfb :99 -screen 0
  1024x900x24 -nolisten tcp` (pid 32062, démarré à la main ; le harnais E2E le
  redémarre si besoin via `demarrer_xvfb`).
- Paquets système installés **avec accord utilisateur** : `xvfb`, `xdotool`,
  `scrot`, `python3.12-venv`.
- Absents : `xdpyinfo`, `gh`, `/usr/bin/time`, `xwininfo`, `fuser`.
- GPU NVIDIA RTX PRO 4500 Blackwell (non utilisé par le jeu).

## État d'avancement (détail dans progress.md)

- **E1 socle** : TERMINÉ (commit `f89a4a3`).
- **E2 logique pure** (`snake/core.py`) : TERMINÉ (commit `abd0489`), 30 tests.
- **E3 stockage meilleur score** (`snake/storage.py`) : TERMINÉ (commit `a01dff4`), 11 tests.
- **E4 app pygame + intégration** (`snake/app.py`, `main.py`, 14 tests) : commité
  (`6f92b62`, poussé sur origin/main). **55 tests unittest OK + smoke OK.**
  Correctifs post-commit non versionnés avant cette passation, désormais inclus :
  `flip()` avant `_ecrire_etat()`, plein écran via `get_desktop_sizes()`, champ
  `plein_ecran` dans le fichier d'état.
- **E5 tests E2E Xvfb (parcours A–H)** : **EN COURS**.
  - Parcours **A, C, D : PASSÉS** (run du 12/12, `SUMMARY 3/3`, exit 0).
    Preuves : `evidence/e2e/E5_resultats.json`, `evidence/e2e/E5_journal.log`.
  - Parcours **B, E, F, G, H : NON EXÉCUTÉS** (arrêt sur consigne utilisateur —
    quotas de la machine épuisés ; H est long, ~20–40 min).
- **E6 revue finale, perf, README final, dernier commit+push, rapport** : À FAIRE.

## Décisions clés (validées par l'utilisateur via `clarify`)

- Univers **néon sombre** : fond bleu nuit/charcoal `(13,18,32)`, serpent vert
  néon `(57,255,136)`, tête `(125,255,176)`, nourriture rouge-orange `(255,85,51)`,
  obstacles violets `(150,110,255)`.
- **Mort immédiate** aux bords (Snake classique). Obstacles : Facile 0, Moyenne 6,
  Difficile 12. Aucune nourriture spéciale. Jeu **muet**.
- Vitesses : Facile 6, Moyenne 9, Difficile 13 cases/s. +10 % tous les 5 aliments,
  plafond ×1,4. Fenêtre fixe 720×800, plein écran avec F.
- Meilleur score : `~/.config/snake-qwen4/highscore.json` (hors dépôt).

## Architecture

- `snake/core.py` et `snake/storage.py` **n'importent jamais pygame** (logique pure,
  testable sans affichage). Seul `snake/app.py` (+ `main.py`) dépend de pygame.
- Instrumentation d'état en **observation seule** : `SNAKE_STATE_FILE` (JSON écrit
  de façon atomique après chaque `flip()`), `SNAKE_ACCELERATION` (accélération
  déterministe du temps, autorisée par le cahier des charges pour le parcours H).

## Pièges connus (déjà résolus — ne pas régresser)

1. **Xvfb sans gestionnaire de fenêtres** : `xdotool search --onlyvisible --name ""`
   ne renvoie que la racine (543). La fenêtre de jeu est un **enfant** → détection
   par `XQueryTree` + `XSetInputFocus` avant frappes XTEST.
2. **Plein écran sous Xvfb** : la fenêtre plein écran (1024×900) reste positionnée
   en (152,50) et **déborde de l'écran** → `XGetImage` renvoie **BadMatch** et,
   sans gestionnaire d'erreurs X, **tuait le processus harnais**. Deux parades en
   place : (a) gestionnaire d'erreurs X personnalisé (`XSetErrorHandler`, callback
   conservé en `self._cb_erreur_x`) → l'erreur renvoie NULL au lieu de tuer ;
   (b) **par instruction utilisateur, F est testé par l'état** (drapeau
   `plein_ecran` dans le fichier d'état), **pas par capture** (C03 = « vérifié par
   l'état, pas par la capture »). Ne pas repartir en diagnostic capture plein écran.
3. **`pygame.display.Info()`** renvoie la taille de la fenêtre courante, pas celle
   de l'écran → utiliser `pygame.display.get_desktop_sizes()` pour le plein écran.
4. **Course d'affichage E2E** : l'état doit être écrit **après** `flip()` ; une
   stabilisation de ~1,0 s avant la capture A03 est nécessaire (sinon la nourriture
   n'est pas encore présentée → compteur 0).
5. **`SDL_VIDEODRIVER=dummy`** imposé par `analyser_capture` à son import **fuit**
   dans l'env du jeu si on ne le retire pas → `env.pop("SDL_VIDEODRIVER")` dans
   `lancer_jeu()` (sinon aucune fenêtre X créée).
6. **ctypes X11** : tampon `XGetWindowAttributes` ≥ 512 octets (64 octets =
   débordement de tas = segfaults) ; lire tous les champs d'un `XImage` **avant**
   `XDestroyImage` ; `XImage.data` en `c_void_p` ; signature XTEST
   `(display, keycode, is_press, delay)`.
7. **`pkill -f <MAIN absolu>`** du harnais ne tue que les jeux qu'il a lui-même
   lancés (cmdline avec chemin absolu) ; les jeux de diagnostic lancés en `main.py`
   relatif survivent → tuer par PID (script `/tmp/kill_jeux.py`, correspondance par
   jeton, exclut le PID courant).

## Outils / capacités à ne pas chercher

- `vision_analyze` (erreur 500), `pygame.surfarray`/numpy (absents du venv),
  `gh`, `xdpyinfo`, `/usr/bin/time`. Les captures s'analysent via
  `e2e/analyser_capture.py` (comptage de pixels cibles).

## ⚠ PROCHAINE ÉTAPE (à exécuter en premier par l'agent qui reprend)

**Exécuter les parcours E2E restants B, E, F, G puis H, puis finaliser (E6).**

1. S'assurer qu'aucun jeu parasite ne tourne et que Xvfb est actif :
   ```bash
   cd /root/test/Snake-by-qwen-4-On-blackwell-4500
   .venv/bin/python /tmp/kill_jeux.py        # si le script existe encore
   pgrep -af "Xvfb :99" || (Xvfb :99 -screen 0 1024x900x24 -nolisten tcp &)
   ```
2. Lancer les parcours restants (B et H sont lents ; H ≈ 20–40 min) :
   ```bash
   DISPLAY=:99 .venv/bin/python e2e/run_e2e.py --scenarios B,E,F,G
   # puis, séparément (long) :
   DISPLAY=:99 .venv/bin/python e2e/run_e2e.py --scenarios H
   ```
   Chaque run **réécrit** `evidence/e2e/E5_resultats.json` avec seulement les
   scénarios sélectionnés → **fusionner** les résultats A/C/D (déjà obtenus) avec
   B/E/F/G/H dans un seul JSON final (les résultats A/C/D du run courant sont
   déjà dans le fichier ; les sauvegarder avant de relancer, ou relancer la suite
   complète `--scenarios A,B,C,D,E,F,G,H` d'un seul coup pour un fichier unique).
3. **Vigilance parcours H (victoire)** : la simulation hors écran `--bot-sim`
   montre le bot *glouton* rester à ~50–70 nourritures (état `PLAYING`, pas
   victoire) en ~800–1900 pas. Le parcours H utilise un **bot cycle hamiltonien**
   (`e2e/simuler_cycle.py`, victoire annoncée en ~40 000 pas) sous
   `SNAKE_ACCELERATION=6`. **Vérifier d'abord** que `simuler_cycle.py` mène bien à
   `VICTORY` (`.venv/bin/python e2e/simuler_cycle.py` ou
   `run_e2e.py --bot-sim`) ; si le bot cycle n'atteint pas la victoire en 2
   tentatives (timeout 1500 s chacune), **noter l'échec** (règle utilisateur :
   2 essais max/problème) en distinguant clairement la détection de victoire déjà
   prouvée par le test d'intégration à état préparé
   (`tests/test_core.py::test_victoire_ete_prepare` ou équivalent).
4. Puis **E6** : relecture du code, mesure perf (FPS via l'état, `ps -o %cpu,rss`),
   finaliser le README (déjà amorcé), vérifier qu'aucun venv/cache/sauvegarde/secrets
   n'est suivi par Git, dernier commit + push, contrôle SHA local == distant, et
   rédiger le **rapport final** (section 15 de la mission) en distinguant
   réalisé / vérifié / non vérifié / non réalisé.

## Commandes de vérification rapides (déjà validées)

```bash
.venv/bin/python -m unittest discover -s tests    # 55 tests, OK, exit 0
.venv/bin/python main.py --smoke                  # smoke scripté, OK, exit 0
```