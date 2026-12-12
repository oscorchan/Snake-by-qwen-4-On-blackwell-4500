# progress.md — Journal d'avancement

Journal factuel : étapes, commits (SHA), tests (sortie + code de sortie),
difficultés rencontrées et solutions. Distingue **réalisé / vérifié /
non vérifié / non réalisé**.

## Légende

- ✅ **Réalisé et vérifié** (preuve brute conservée).
- 🟡 **Réalisé, vérification partielle**.
- ⬜ **Non réalisé / non vérifié**.

## E1 — Socle du projet ✅

- Audit dépôt : distant `git@github.com:oscorchan/Snake-by-qwen-4-On-blackwell-4500.git`
  **vide** au départ ; authentification SSH OK (`git ls-remote`).
- Audit environnement : Ubuntu 22.04, Python 3.12.3, venv `.venv`,
  `pygame==2.6.1` (wheel manylinux), pas d'affichage physique, GPU RTX PRO 4500.
- Questions `clarify` (3 vagues, 13 questions) → décisions consignedes dans
  `SUIVI.md` et `README.md`.
- Commit **`f89a4a3f744c8299e6e3e207a05ed72dd1e2fc28`** « E1: socle du projet »
  (4 fichiers, 129 insertions), push `main` → `[new branch]`, `SHA_CORRESPONDANTS_OUI`.

## E2 — Logique pure (`snake/core.py`) ✅ (TDD)

- **Rouge** : `python -m unittest discover -s tests` → `ModuleNotFoundError:
  No module named 'snake'`, `EXIT=1` — `evidence/tests/E2_red.log`.
- Implémentation `snake/core.py` (214 lignes) + `tests/test_core.py` (342 lignes, 30 tests).
- **Vert** : `Ran 30 tests … OK`, `EXIT=0` — `evidence/tests/E2_green.log`.
- Commit **`abd0489617621a231d6de0e989a1656c91616fa9`** (8 fichiers, 627 insertions),
  push `f89a4a3..abd0489`, `SHA_OK`.
- Correctifs apportés (côté **tests**, pas logique) : `def test multiplicateur_paliers`
  → underscore ; bloc `if False else` ; test victoire→`test_cases_libieres_par_difficulte`
  (400/394/388) ; demi-tour + file de directions ; aliasing de liste ; `_food`→`food`.

## E3 — Stockage meilleur score (`snake/storage.py`) ✅ (TDD)

- **Rouge** : `ModuleNotFoundError: snake.storage`, `EXIT=1` — `E3_red.log`.
- Implémentation `snake/storage.py` (47 lignes) + `tests/test_storage.py` (11 tests).
- **Vert** : `Ran 11 tests … OK`, `EXIT=0` ; suite complète `Ran 41 tests … OK` —
  `E3_green.log`, `E3_full.log`.
- Commit **`a01dff4ee4eb4f166b40ff062b7a2ed5558dc32a`** (6 fichiers, 170 insertions),
  push `abd0489..a01dff4`, `SHA_OK`.

## E4 — Application Pygame + intégration ✅

- `snake/app.py` (écrans, rendu néon, plein écran, instrumentation `SNAKE_STATE_FILE`),
  `main.py` (+ `--smoke`), `tests/test_app_pygame.py` (14 tests, SDL dummy imposé
  dans `tests/__init__.py`).
- 4 échecs initiaux corrigés (direction initiale compatible par cas ; 3 tests de
  défaite `frames(10)`→`frames(15)`).
- Correctifs app : `_mettre_a_jour` retour tôt si PAUSED ; `_ecrire_etat()` atomique
  (tmp + `os.replace`) ; champ `index_difficulte`.
- **Vert** : `Ran 55 tests … OK`, `EXIT=0` — `evidence/tests/E4_full.log`.
- Smoke réécrit (boucle inlinée fidèle à `run()`, 240 images) → `SMOKE JEU … OK`,
  `SMOKE_EXIT=0` — `E4_smoke.log`.
- Commit **`6f92b62`** « E4: application pygame … + 14 tests d'intégration sans
  affichage », poussé sur origin/main (local == distant vérifié à la passation).

### Correctifs E4 post-commit (versionnés à la passation)

- `run()` : `pygame.display.flip()` déplacé **avant** `_ecrire_etat()` (quand le
  fichier d'état annonce un écran, l'image est déjà affichée).
- `_basculer_plein_ecran()` : utilise `pygame.display.get_desktop_sizes()`
  (`Info()` renvoie la taille de la fenêtre courante, pas l'écran).
- `_ecrire_etat()` : ajout du champ **`plein_ecran`** (permet de tester F par
  l'état — voir E5/parcours C).
- Revalidé : `unittest` → `OK` (55), `--smoke` → `SMOKE_EXIT=0`, champ
  `plein_ecran` présent dans le fichier d'état (vérifié via `main.py` sous Xvfb).

## E5 — Tests E2E sur Xvfb (parcours A–H) 🟡 7/8 — H consigné (règle 2 essais)

Harnais `e2e/run_e2e.py` (~1150 lignes) : Xvfb :99, détection fenêtre par
`XQueryTree` + `XSetInputFocus`, frappes **XTEST** (ctypes/libXtst), captures
**`XGetImage` → PNG pur Python**, analyse programmatique (`analyser_capture.py`),
gestionnaire d'erreurs X personnalisé.

### Run initial (serveur Ubuntu, 12/12) — A/C/D ✅ (`SUMMARY 3/3`, exit 0)

Preuve d'origine : JSON serveur sauvé dans
`~/.hermes/cache/scratch/E5_resultats_serveur_origine.json` (le JSON courant
`evidence/e2e/E5_resultats.json` contient le run complet Fedora 44 — voir
section suivante, 8 scénarios en un seul fichier).

- **Parcours A (première utilisation) — 6/6 OK** : menu affiché + rendu (texte_clair
  381, taille_jeu 719×799, contraste 12.9), menu→difficultés, sélection Facile,
  partie démarrée, **partie rendue serpent+nourriture** (serpent_vert_neon 224,
  **nourriture_rouge_orange 28** > 3 — après stabilisation 1,0 s).
- **Parcours C (commandes QWERTY) — 13/13 OK** : W/A/S/D → UP/LEFT/DOWN/RIGHT,
  4 flèches équivalentes, demi-tour interdit (RIGHT conservé), pause (etat PAUSED,
  serpent gelé), reprise effective (serpent bouge), **plein écran basculé par
  l'état** (apres_F `plein_ecran=True`/`ecran=JEU`, apres_retour_F
  `plein_ecran=False`/`ecran=JEU`). **C03 = « vérifié par l'état, pas par la
  capture »** (limite Xvfb sans WM).
- **Parcours D (défaite) — 4/4 OK** : collision bord réelle (DEAD), écran DEFAITE,
  écran rendu (defaite_rouge 693 > 10), réinitialisation complète (score 0, tête
  [10,10], longueur 3).

### Run complet A–H (Fedora 44, 12/12) — `SUMMARY 7/8`, exit 1

Commande : `.venv/bin/python e2e/run_e2e.py --scenarios A,B,C,D,E,F,G,H`
(run unique → un seul `E5_resultats.json` contenant les 8 scénarios, fusion
inutile ; journal `evidence/e2e/E5_journal.log`, non suivi par Git).

- **A 6/6 ✅ · B 5/5 ✅ · C 13/13 ✅ · D 4/4 ✅ · E 6/6 ✅ · F 5/5 ✅ · G 4/4 ✅**
- **B** : 10 nourritures réelles mangées, score 100, longueur 13,
  multiplicateur ×1,2 ; perf mesurée 62,2 fps / 74,9 % CPU / 142 Mo RSS.
- **C** : W/A/S/D + 4 flèches, demi-tour interdit, pause/reprise ; plein
  écran basculé **par l'état** (`plein_ecran` True puis False, jeu vivant) —
  timeout porté à 10 s (SDL 2.32.74 met ~5 s à basculer sous Xvfb sans WM ;
  correctif appliqué et **vérifié**). C03 = « vérifié par l'état, pas par la
  capture » (limite Xvfb, pas un défaut du jeu).
- **D** : collision bord réelle (DEAD), écran DEFAITE rendu (defaite_rouge
  701 > 10), réinitialisation complète (score 0, tête [10,10], longueur 3).
- **E** : persistance vérifiée — session 1 : score 30, DEFAITE, fermeture
  code 0 ; disque 100 ≥ score session 30 (record antérieur conservé,
  attendu) ; rechargé au démarrage (`meilleur_score` 100) ; session 2 avec
  score inférieur ne modifie pas le record (100 → 100).
- **F** : Facile 0 obstacle / Moyenne 6 / Difficile 12 (état), vitesses de
  base 6/9/13 cases/s ; obstacles **rendus** après stabilisation 0,5 s avant
  capture (correctif appliqué et **vérifié** : 516 px violets Moyenne, 1032
  px Difficile — le fondu d'apparition de 0,4 s assombrissait la scène sous
  la tolérance ±45 de l'analyseur).
- **G** : quitter depuis le menu → code 0 sans traceback ; fermeture de la
  fenêtre en partie → `WM_DELETE_WINDOW` ignoré par SDL sans gestionnaire de
  fenêtres (8 s), repli `XKillClient` → code 1, sans traceback (repli
  documenté dans le harnais).
- **H — ÉCHEC CONSIGNED (règle utilisateur : 2 essais max/problème)** : 2
  tentatives sous `SNAKE_ACCELERATION=6` (Facile → 36 cases/s), chacune DEAD
  à ~6,6 s (~390 frappes XTEST envoyées, 2 puis 0 nourritures). Note de repli
  dans le JSON : la détection de victoire reste prouvée par le test
  d'intégration à état préparé `tests/test_app_pygame.py::test_victoire_ete_
  prepare` (55/55 tests OK), **explicitement distinguée** d'une partie
  réellement jouée. Le bot cycle hors écran (`e2e/simuler_cycle.py`) atteint
  VICTORY sur 3 graines (~38–41 k pas, 397 nourritures, longueur 400).
  **Hypothèse de diagnostic (NON vérifiée)** : décalage temporel entre la
  boucle XTEST du harnais (poll 2 ms, état écrit à 60 fps) et la vitesse
  réelle (28 ms/case) — la file `pending` (max 2) sature, des virages sont
  envoyés pour des cases déjà dépassées et le serpent meurt. Piste si reprise
  (nouvel accord requis, la règle des 2 essais étant épuisée) : prédire la
  position cible plutôt que réagir à l'état, ou réduire l'accélération.

### Correctifs harnais appliqués pendant cette session (dans `e2e/run_e2e.py`)
1. Timeout C03 (plein écran) : 3 s → 10 s + commentaire limitatif.
2. `parcours_f` : `time.sleep(0.5)` avant capture (fin du fondu 0,4 s ;
   mort du serpent Difficile à ~0,77 s → marge conservée).
3. (session précédente, désormais vérifiée) `vers_le_bord()` : KeyError
   'RIGHT' corrigé ; `h.log` → `j.log` (E/G).

## E6 — Finalisation ⬜ À FAIRE

Relecture code, perf (FPS via état, `ps -o %cpu,rss`), README final (amorcé),
vérif Git (pas de venv/cache/sauvegardes/secrets suivis), dernier commit+push,
contrôle SHA local==distant, **rapport final** (mission §15).

---

## ⏸ PAUSE — 12/12/2026 (2e suspension, après le run complet A–H)

Reprise possible sur cette machine (Fedora 44, Python 3.14.9, SDL 2.32.74)
ou sur le serveur Ubuntu d'origine (`/root/test/...`). Résumé de l'état :

### Fait et vérifié
- Run E2E complet `A,B,C,D,E,F,G,H` en un seul fichier : **7/8 OK, exit 1**
  (détail ci-dessus, section E5). H échoue après ses 2 tentatives autorisées ;
  l'échec est consigné avec la note de repli exigée par la règle
  « 2 essais max/problème » — **ne pas relancer H sans accord explicite**.
- 55/55 tests unittest OK (suite intacte depuis ; aucun code `snake/` modifié
  depuis la dernière vérification — ne pas relancer « pour l'outillage »).
- Harnais E2E adapté à Fedora (X11 ctypes : sonde Xvfb, XTEST, XGetImage→PNG,
  WM_DELETE_WINDOW/XKillClient, `SDL_VIDEODRIVER=x11` + retrait de
  `WAYLAND_DISPLAY`) + correctifs C/E/F/G — tous **vérifiés par le run**.
- `tests/test_app_pygame.py` : SDL dummy imposé dans le module (sinon
  `discover -s tests` sous Wayland/HiDPI ouvre une fenêtre 540×600).
- Bot cycle hamiltonien validé hors écran (`e2e/simuler_cycle.py`, VICTORY
  sur 3 graines) — le bot *glouton* `--bot-sim` reste à ~50–70 nourritures.

### État Git / processus
- Modifications **non commitées** (volontairement laissées pour l'étape
  suivante) : `e2e/run_e2e.py`, `tests/test_app_pygame.py`,
  `evidence/e2e/E5_resultats.json` (run complet 7/8), `progress.md`,
  `SUIVI.md`, `context.md`. Dernier commit : `6a1f8f1` (docs de passation).
- `evidence/e2e/E5_journal.log` et les captures : non suivis par Git
  (`*.log` ignoré hors `evidence/tests/`). Journal du run aussi copié dans
  `~/.hermes/cache/scratch/run_complet_ABH.log`.
- Xvfb :99 actif (pid 1835964) ; aucun jeu parasite.
- Meilleur score réel : `~/.config/snake-qwen4/highscore.json` (hors dépôt,
  valeur 100 après les runs).
- JSON d'origine du serveur Ubuntu sauvé dans
  `~/.hermes/cache/scratch/E5_resultats_serveur_origine.json`.

### Prochaine action (UNE SEULE, à la reprise)
1. **Commit + push** de l'état E5 (correctifs harnais/tests + preuves 7/8 +
   docs), contrôle SHA local == distant.
2. Ensuite (accord utilisateur requis) : **E6** — relecture code, perf
   (FPS via l'état, `ps -o %cpu,rss`), README final, vérification Git
   (aucun venv/cache/secrets suivi), rapport final §15 distinguant
   réalisé / vérifié / non vérifié / non réalisé (H : « non réalisé en partie
   jouée ; détection de victoire prouvée par test d'intégration »).

## Difficultés majeures rencontrées et résolues (E5)

1. `xdotool search --onlyvisible` ne voit que la racine → `XQueryTree` + focus.
2. Plein écran hors écran → `XGetImage` BadMatch **tuait** le harnais →
   gestionnaire d'erreurs X + **F testé par l'état** (instruction utilisateur).
3. `pygame.display.Info()` ≠ taille écran → `get_desktop_sizes()`.
4. Course d'affichage (état écrit avant flip) → flip avant `_ecrire_etat()` +
   stabilisation 1,0 s avant capture A03.
5. Fuite `SDL_VIDEODRIVER=dummy` dans l'env du jeu → `env.pop(...)`.
6. Segfaults ctypes X11 (tampon 64 o, champs lus après destroy, `data` mal typé)
   → tampon 512 o, lecture avant destroy, `c_void_p`, signature XTEST corrigée.
7. `scrot` capture la racine (noire) → `XGetImage` fenêtre + PNG pur Python.

## Commits (résumé)

| SHA | Message | Push |
|-----|---------|------|
| `f89a4a3` | E1: socle du projet | ✅ origin/main |
| `abd0489` | E2: logique pure + 30 tests | ✅ |
| `a01dff4` | E3: stockage meilleur score + 11 tests | ✅ |
| `6f92b62` | E4: app pygame + 14 tests intégration | ✅ |
| *(à venir)* | E5 correctifs + harnais E2E + docs passation (README/context/plan/progress) + résultats A/C/D | ⏳ |