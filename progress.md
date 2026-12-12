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

## E5 — Tests E2E sur Xvfb (parcours A–H) 🟡 EN COURS

Harnais `e2e/run_e2e.py` (~1150 lignes) : Xvfb :99, détection fenêtre par
`XQueryTree` + `XSetInputFocus`, frappes **XTEST** (ctypes/libXtst), captures
**`XGetImage` → PNG pur Python**, analyse programmatique (`analyser_capture.py`),
gestionnaire d'erreurs X personnalisé.

### Parcours passés ✅ (run du 12/12, `SUMMARY 3/3`, exit 0)

Preuves : `evidence/e2e/E5_resultats.json`, `evidence/e2e/E5_journal.log`.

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

### Parcours non exécutés ⬜ (arrêt sur consigne utilisateur — quotas)

- **B** (partie réelle ≥10 nourritures, agrandissement, score, vitesse) : ⬜
- **E** (persistance meilleur score fermeture/relance) : ⬜
- **F** (trois difficultés : vitesses/obstacles/rendus) : ⬜
- **G** (fermeture menu + fermeture fenêtre en partie) : ⬜
- **H** (victoire, bot cycle hamiltonien, accélération ×6) : ⬜ — **à vérifier** :
  `--bot-sim` montre le bot glouton à ~50–70 nourritures (`PLAYING`) ; le bot
  cycle (H) doit d'abord être validé via `simuler_cycle.py`.

Commande (quand quotas disponibles) :
```bash
DISPLAY=:99 .venv/bin/python e2e/run_e2e.py --scenarios B,E,F,G   # puis H séparément
```

## E6 — Finalisation ⬜ À FAIRE

Relecture code, perf (FPS via état, `ps -o %cpu,rss`), README final (amorcé),
vérif Git (pas de venv/cache/sauvegardes/secrets suivis), dernier commit+push,
contrôle SHA local==distant, **rapport final** (mission §15).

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