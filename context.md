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
- **E5 tests E2E Xvfb (parcours A–H)** : **7/8 — run complet du 12/12 (Fedora 44),
  `SUMMARY 7/8`, exit 1**. A, B, C, D, E, F, G passés ; **H échoue après ses 2
  tentatives autorisées** (règle utilisateur « 2 essais max/problème » épuisée —
  ne pas relancer H sans accord explicite) ; note de repli consignée dans le JSON :
  la détection de victoire reste prouvée par le test d'intégration à état préparé
  (`tests/test_app_pygame.py::test_victoire_ete_prepare`, 55/55 tests OK),
  explicitement distinguée d'une partie réellement jouée. Preuves :
  `evidence/e2e/E5_resultats.json` (8 scénarios, un seul fichier),
  `evidence/e2e/E5_journal.log` (non suivi par Git).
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

> **⏸ MIS EN PAUSE le 12/12/2026 (2e suspension).** Run E2E complet A–H
> exécuté sur Fedora 44 : **7/8 OK** (A, B, C, D, E, F, G) ; **H consigné
> après 2 tentatives** (règle des 2 essais épuisée — ne pas relancer sans
> accord explicite). Détail : `progress.md` sections E5 et PAUSE.

**Prochaine action (UNE SEULE) : commit + push de l'état E5**, puis E6 sur
accord explicite.

1. Committer et pousser (tout sur `main`, instruction utilisateur) :
   ```bash
   cd /home/oscar/benchmarks/Snake-by-qwen-4-On-blackwell-4500
   git add e2e/run_e2e.py tests/test_app_pygame.py evidence/e2e/E5_resultats.json \
           progress.md SUIVI.md context.md
   git commit -m "E5: run E2E complet A–H (7/8) — correctifs harnais C/E/F/G + preuves + docs"
   git push origin main
   git rev-parse HEAD origin/main   # contrôle SHA local == distant
   ```
   Ne pas committer : `.venv/`, `evidence/e2e/E5_journal.log` (ignoré),
   les captures (`evidence/e2e/captures/`, ignorées), `~/.config/snake-qwen4/`.
2. **E6 (accord utilisateur requis)** : relecture du code, mesure perf (FPS
   via l'état, `ps -o %cpu,rss` — déjà mesuré en B : 62,2 fps / 74,9 % /
   142 Mo), finaliser le README (amorcé), vérifier qu'aucun venv/cache/
   sauvegarde/secrets n'est suivi, dernier commit+push, contrôle SHA, et
   rédiger le **rapport final** (mission §15) en distinguant réalisé /
   vérifié / non vérifié / non réalisé. Pour H, formuler : « victoire non
   réalisée en partie réellement jouée (bot XTEST insuffisant à ×6, 2 essais) ;
   détection de victoire prouvée par test d'intégration à état préparé ;
   bot cycle validé hors écran ».
3. **Pièges-specificques Fedora 44** (vs serveur Ubuntu d'origine) :
   - `xdotool`/`scrot` absents → harnais 100 % ctypes X11 (XTEST, XGetImage,
     XSendEvent WM_DELETE_WINDOW, XKillClient) — déjà en place, ne pas régresser.
   - Wayland/HiDPI : `lancer_jeu()` impose `SDL_VIDEODRIVER=x11` et retire
     `WAYLAND_DISPLAY` ; `tests/test_app_pygame.py` impose SDL dummy **dans le
     module** (`discover -s tests` n'exécute pas `tests/__init__.py`).
   - SDL 2.32.74 sous Xvfb sans WM : bascule plein écran ~5 s (jeu gelé,
     message « Time out elapsed after mode switch... reverting ») → timeout
     harnais 10 s (C03 testé par l'état, jamais par capture).
   - Fondu d'apparition 0,4 s : toute capture de jeu doit attendre ≥ 0,5 s
     (sinon scène assombrie sous la tolérance ±45 de l'analyseur).
4. **Hypothèse échec H (NON vérifiée, si un jour accordée)** : à ×6
   (36 cases/s, 28 ms/case), la boucle XTEST (poll 2 ms) réagit à l'état
   écrit à 60 fps ; la file `pending` (max 2) sature de virages pour des
   cases déjà dépassées → DEAD à ~6,6 s. Piste : envoyer la direction de la
   case cible du cycle *en avance* (prédiction) plutôt que réagir, ou
   réduire l'accélération. Le bot hors écran (`simuler_cycle.py`) gagne, donc
   la logique de cycle elle-même est saine.

## Commandes de vérification rapides (déjà validées)

```bash
.venv/bin/python -m unittest discover -s tests    # 55 tests, OK, exit 0
.venv/bin/python main.py --smoke                  # smoke scripté, OK, exit 0
```