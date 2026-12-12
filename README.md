# Snake — Benchmark Pygame (Hermes Agent / modèle qwen4)

Jeu Snake classique en 2D, interface entièrement en français, clavier QWERTY,
développé en Python + Pygame sur un serveur Linux loué, dans le cadre d'un
**benchmark comparatif de harnais d'agents** utilisant le même modèle.

---

## Harnais et prompt initial

- **Harnais** : Hermes Agent (agent outillé : terminal, lecture/édition de
  fichiers, recherche, `clarify` pour les questions interactives natives,
  gestion Git, sous-agents, mémoire persistente).
- **Modèle** : qwen4, servi via un **service distant** (provider OpenAI-compatible
  `custom`) — le modèle ne tourne pas localement sur cette machine.
- **Plateforme d'exécution** : CLI Hermes sur Ubuntu 22.04 (noyau 6.8.0-138),
  Python 3.12.3, GPU NVIDIA RTX PRO 4500 Blackwell (non utilisé par le jeu).
- **Mécanisme de questions interactives** : l'outil natif `clarify` (formulaires
  à choix simples/multiples/ouverts). 13 questions posées en 3 vagues, toutes
  répondues par l'utilisateur avant de coder.

Le **prompt initial reçu** (mission complète, verbatim) est reproduit ci-dessous.
Il a été suivi, en cours de mission, de messages de cadrage de l'utilisateur
« Fais tout sur le main », accord d'installation Xvfb/xdotool, validations de
plan, et consignes d'arrêt (quotas) ayant conduit à ce dossier de passation.

````text
# MISSION — BENCHMARK QWEN4 : SNAKE PYGAME

## 1. OBJECTIF
Conçois, développe et teste un jeu Snake en Python avec Pygame, complet, agréable
à jouer et visuellement soigné. Cette mission est un benchmark comparatif entre
plusieurs harnais utilisant le même modèle Qwen4. Je souhaite évaluer tes
capacités de dialogue interactif, de planification, d'utilisation des plugins, de
programmation, de débogage, de gestion Git et de tests de bout en bout. Tu
travailles actuellement sur un serveur loué, dans un dépôt Git relié à GitHub.
Privilégie la simplicité, la qualité, l'autonomie et la fiabilité.

## 2. CAHIER DES CHARGES IMPOSÉ
- Python et Pygame obligatoires.
- Application graphique de bureau compatible Linux.
- Aucune interface web.
- Interface entièrement en français.
- Clavier QWERTY obligatoire.
- Commandes directionnelles avec WASD et les flèches du clavier.
- W : haut. A : gauche. S : bas. D : droite.
- Ne pas utiliser ZQSD comme configuration par défaut.
- Jeu Snake classique en 2D.
- Grille de 20 × 20 cases.
- Déplacement continu du serpent.
- Nourriture apparaissant aléatoirement sur une case libre.
- Agrandissement du serpent lorsqu'il mange.
- Augmentation progressive du score et de la vitesse.
- Trois niveaux de difficulté.
- Détection des collisions.
- Menu principal avec les règles et les commandes du jeu.
- Pause et reprise.
- Affichage du score et du meilleur score.
- Conservation du meilleur score après fermeture de l'application.
- Écran de victoire lorsque la grille est remplie.
- Écran de défaite.
- Possibilité de recommencer ou de quitter.
- Animations fluides.
- Direction artistique cohérente et soignée.
- Fonctionnement sans connexion Internet une fois les dépendances installées.
Tous les textes d'aide et les instructions de jeu doivent correspondre aux
commandes QWERTY. Le jeu doit être réellement jouable et ne pas ressembler à une
simple démonstration technique. Hors périmètre : multijoueur, comptes
utilisateurs, serveur applicatif, base de données et achats intégrés.

## 3. IDENTIFICATION ET AUDIT DE L'ENVIRONNEMENT
Avant toute modification : identifier harnais et modèle exact, local ou distant ;
lire AGENTS.md ; identifier le dossier de travail ; vérifier Git (branche, dernier
commit, distant), propreté ; vérifier plugins/skills/MCP/sous-agents disponibles ;
identifier le mécanisme natif de questions ; vérifier versions Python/Pygame ;
capacités graphiques du serveur, affichage virtuel éventuel ; capacité à lancer
une application graphique, envoyer des touches, faire des captures, analyser des
images. Ne modifier aucun fichier à ce stade. N'inventer aucun outil. Signaler
toute transmission externe. Ne divulguer aucune information sensible.

## 4. QUESTIONS INTERACTIVES OBLIGATOIRES
Le cahier des charges est volontairement incomplet. Avant de proposer un plan ou
de coder, interroger l'utilisateur : univers graphique et palette ; apparence du
serpent et de la nourriture ; comportement en bord de grille ; obstacles ;
nourritures spéciales/bonus ; différences entre les trois difficultés ;
progression de la vitesse ; effets sonores et musique ; dimensions de la fenêtre
et plein écran ; animations et effets visuels. Utiliser de préférence le mécanisme
natif de questions. Questions par groupes cohérents, choix concrets, options
recommandées, conséquences expliquées, adaptations aux réponses, ne jamais repose
une question résolue, ne pas solliciter pour des détails techniques sans
conséquence, ne pas remettre en question le QWERTY.

## 5. PLANIFICATION
Après les réponses : présenter cahier des charges définitif, règles détaillées,
direction artistique, architecture technique et justification, liste fermée des
fichiers autorisés, étapes de développement, plugins/outils par étape, commandes
exactes d'installation/lancement/test, stratégie de tests graphiques sur serveur
loué, critères de réussite, risques et limites. Architecture simple et
proportionnée. Séparer logique / rendu Pygame / interactions. Commit + push après
chaque étape vérifiée. Attendre la validation explicite du plan avant l'implémentation.

## 6. UTILISATION MAXIMALE DES PLUGINS
Découvrir et utiliser au maximum les capacités pertinentes (questions interactives,
conception/planification, doc Python/Pygame, création graphique/sonore,
développement, tests automatisés, automatisation des interactions, captures,
analyse visuelle, débogage, revue de code, Git/GitHub, vérification finale).
Sous-agents pour tâches indépendantes si bénéfice réel ; jamais deux sous-agents
sur les mêmes fichiers ; utiliser réellement les outils ; n'installer aucun plugin
ni modifier la configuration globale sans accord ; conserver un journal des outils.

## 7. GIT ET GITHUB — OBLIGATOIRE
Travailler dans le dépôt GitHub existant. Vérifier le distant, `git fetch origin`,
identifier la branche de référence, utiliser `origin/main` si pertinent, branche de
travail dédiée `<harnais>-qwen4/benchmark-snake-pygame-20261212`, worktree isolé.
Annonce SHA de départ, branche, dossier. Après CHAQUE étape vérifiée : tests,
sortie brute + code de sortie, mise à jour du suivi, `git status --short`, indexation
des seuls fichiers autorisés, relecture `git diff --cached`, commit descriptif avec
`Co-Authored-By: <agent> (<modèle>)`, push `-u origin <branche>`, vérification
SHA local == distant, consignation. Ne pas attendre la fin pour committer. Ne pas
présenter une étape comme terminée si le push a échoué. Ne pas fusionner de branche.

## 8. RÈGLES PROPRES AU SERVEUR LOUÉ
venv Python propre ; déclarer les dépendances ; ne pas modifier les paquets système ;
pas de sudo sans autorisation ; ne pas modifier services/pare-feu/SSH/réseau ; aucun
port public ; aucun service graphique exposé ; ne pas modifier les autres projets ;
éviter processus/consommations excessifs ; arrêter les processus de test ; ne pas
consulter de secrets. Affichage virtuel adapté (Xvfb) si pas d'affichage physique.
Accord utilisateur requis pour toute dépendance système. Ne pas confondre affichage
virtuel (vrai rendu) et SDL sans affichage.

## 9. DÉVELOPPEMENT
Développer par étapes après validation. Tests d'abord (échec pour la bonne raison),
puis implémentation. Logique déterministe pour tests (temps, nourriture). Boucle
Pygame gérant événements clavier, rafraîchissement, fermeture. Fréquence d'affichage
indépendante de la vitesse du serpent. WASD et flèches opérationnels et équivalents.
Constantes clavier Pygame, comportement réel vérifié. Aucun bouton décoratif non
fonctionnel, aucun écran simulé, aucune fonctionnalité fictive. Ressources originales
ou librement licenciables. Fichier de suivi (décisions, étapes, tests, difficultés,
prochaine action). Commit + push après chaque étape vérifiée.

## 10. TESTS AUTOMATISÉS OBLIGATOIRES
préférence unittest. Tester au minimum : initialisation ; déplacements 4 directions ;
correspondance WASD ; flèches ; interdiction demi-tour ; changements rapides de
direction ; nourriture sur case libre ; agrandissement ; score ; vitesse ; trois
difficultés ; collisions bords/corps/obstacles ; pause/reprise ; conservation
meilleur score ; fichier sauvegarde absent/invalide ; victoire grille remplie ;
défaite ; réinitialisation complète. Conserver pour chaque commande : commande
exacte, sortie BRUTE, dernières lignes `Ran N`/`OK`/`FAILED`, code de sortie réel.
Un test sans sortie brute + code de sortie = NON VÉRIFIÉ. Ne jamais déclarer un test
réussi sans l'avoir exécuté.

## 11. TESTS DE BOUT EN BOUT OBLIGATOIRES
Lancer réellement l'application Pygame (affichage physique ou virtuel), interagir
avec sa fenêtre. Parcours A (première utilisation), B (partie réelle ≥10 nourritures,
agrandissement, score, vitesse), C (W/A/S/D + flèches individuellement, équivalence,
demi-tour interdit, pause/gel/reprise, plein écran), D (défaite réelle, écran+score,
recommencer, réinitialisation), E (persistance meilleur score fermeture/relance,
score inférieur ne change pas le record), F (trois difficultés, différences), G
(fermeture menu + fermeture fenêtre en partie, processus propre), H (victoire grille
entièrement remplie, écran de victoire, recommencer ; distinguer partie réellement
jouée vs scénario d'intégration à état préparé). Interactions par les véritables
commandes de l'application. Interdit de modifier score/taille/état pour réussir
artificiellement. Accélération déterministe du temps autorisée si elle ne modifie
pas les règles. Distinguer tests unitaires / intégration Pygame sans affichage /
graphiques sur affichage virtuel / véritables E2E. Signaler toute limite
d'automatisation.

## 12. CONTRÔLE VISUEL ET PERFORMANCES
Captures de l'application réellement exécutée (menu, règles/commandes QWERTY,
difficultés, début de partie, partie après plusieurs nourritures, pause, défaite,
victoire). Examiner réellement les captures si possible. Contrôler qualité graphique,
cohérence couleurs, lisibilité, contrastes, alignements, visibilité serpent/nourriture,
compréhension des commandes, débordements, fluidité. Viser 60 images/s. Mesurer les
performances réelles sans inventer. Surveiller mémoire/processeur. Distinguer perfs du
jeu et du modèle. Corriger les défauts, relancer, commit + push. Conserve captures et
rapports dans un dossier de preuves dédié, sans données sensibles.

## 13. REVUE FINALE
Relire l'intégralité du code ; outil/sous-agent de revue indépendant si disponible ;
chercher bugs/incohérences/régressions ; vérifier respect du cahier des charges ;
vérifier instructions QWERTY ; relancer tous les tests sur la version finale ; vérifier
installation/lancement depuis une copie propre de la branche ; README avec instructions
exactes installation/lancement/test ; documenter WASD et flèches ; vérifier que venv,
caches, sauvegardes personnelles, secrets ne sont pas suivis ; mettre à jour le suivi ;
dernier commit + push ; vérifier SHA local == distant ; dossier propre. Si CI, consulter
son résultat sur le dernier commit poussé (ne pas prétendre une CI verte inexistante).
Après deux échecs successifs sur le même point, s'arrêter, conserver, expliquer.

## 14. INTERDICTIONS ABSOLUES
Fusion de branches ; création de PR sans autorisation ; push sur main/master ; force
push ; rebase/réécriture d'historique ; git reset/clean/stash/restore/checkout -- ;
suppression du travail d'un autre agent ; modification d'un autre dépôt ; modification
de la configuration système sans autorisation ; modification des paramètres clavier du
serveur ; déploiement ; publication de secrets ; modification des identifiants GitHub ;
falsification de résultats de tests.

## 15. RAPPORT FINAL OBLIGATOIRE
Rapport factuel : harnais/modèle/environnement ; questions et décisions ; architecture ;
fonctionnalités réalisées/non réalisées ; dépôt GitHub (sans identifiants sensibles) ;
dossier absolu, branche, SHA de départ ; liste des commits (SHA + message) ; SHA final
local et distant + correspondance ; liste exhaustive des fichiers ; plugins/skills/MCP/
sous-agents disponibles ; outils réellement utilisés (nombre d'appels, utilité,
résultats) ; outils absents/inutilisables ; commandes exactes de test ; sorties BRUTES
+ codes de sortie ; résultats des huit parcours E2E ; confirmation WASD/flèches avec
preuves ; chemins captures/preuves ; défauts visuels corrigés ; bugs corrigés/restants ;
performances mesurées ; temps/tokens si mesurables ; résultat CI ; instructions
installation/lancement ; limites et blocages. Distinguer réalisé/vérifié/non vérifié/
non réalisé. Un résultat sans preuve brute = non vérifié. Le jeu sera vérifié
indépendamment (Claude Code modèle qualifié ou CI) avant validation.

## 16. PREMIÈRE RÉPONSE ATTENDUE
Commencer par : identification exacte ; état vérifié du dépôt GitHub ; environnement
d'exécution ; inventaire vérifié des outils/capacités ; capacités graphiques du
serveur ; premières questions fermées à choix multiples. Mécanisme natif de questions
si disponible. Ne pas coder, ne pas créer de fichier/branche, ne pas proposer de plan
définitif. Attendre les réponses.
````

> **Note de passation** : la mission demandait une branche dédiée + worktree
> (section 7), mais l'utilisateur a explicitement donné l'instruction « **Fais tout
> sur le main** » — le travail a donc été fait directement sur `main` (choix validé,
> soulevant les interdictions sections 7/14 « push sur main » ; validé par
> l'utilisateur).

---

## Installation

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt   # pygame==2.6.1
```

Dépendances système pour les tests graphiques E2E (affichage virtuel) :
`xvfb`, `xdotool` (installés avec l'accord de l'utilisateur).

## Lancement

```bash
.venv/bin/python main.py
```

## Tests

```bash
# 1) Tests unitaires + intégration Pygame SANS affichage (55 tests)
.venv/bin/python -m unittest discover -s tests -v

# 2) Démonstration scriptée (240 images, événements injectés, sans fenêtre)
.venv/bin/python main.py --smoke

# 3) Tests de bout en bout sur affichage virtuel Xvfb (parcours A–H)
#    Nécessite un serveur X virtuel :
Xvfb :99 -screen 0 1024x900x24 -nolisten tcp &
DISPLAY=:99 .venv/bin/python e2e/run_e2e.py --scenarios A,B,C,D,E,F,G,H
```

Les captures E2E sont écrites dans `evidence/captures/` (ignoré par Git) et les
résultats dans `evidence/e2e/E5_resultats.json`.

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
équivalents. Configuration QWERTY : W = haut, A = gauche, S = bas, D = droite
(pas de ZQSD par défaut, conformément au cahier des charges).

## Règles

Grille 20×20. Le serpent grandit en mangeant (+10 points par nourriture).
La vitesse augmente de 10 % tous les 5 aliments (plafond ×1,4). Trois difficultés
(Facile 6 cases/s sans obstacle, Moyenne 9 cases/s + 6 obstacles, Difficile
13 cases/s + 12 obstacles). La collision avec un bord, un obstacle ou le corps du
serpent termine la partie (mort immédiate aux bords). Toutes les cases libres
remplies = victoire. Le meilleur score est conservé entre les sessions
(`~/.config/snake-qwen4/highscore.json`, hors dépôt). Jeu entièrement muet.

## Architecture

- `snake/core.py` — logique de jeu pure (grille, serpent, nourriture, collisions,
  score, vitesse, difficultés, victoire/défaite). **N'importe jamais pygame.**
- `snake/storage.py` — persistance du meilleur score (JSON). **N'importe jamais pygame.**
- `snake/app.py` — boucle Pygame, écrans (menu, difficultés, jeu, pause, défaite,
  victoire), rendu néon, plein écran, instrumentation d'état (`SNAKE_STATE_FILE`).
- `main.py` — point d'entrée (+ option `--smoke`).
- `tests/` — unittest (core, storage, intégration app sans affichage).
- `e2e/` — harnais de tests de bout en bout X11 (`run_e2e.py`,
  `analyser_capture.py`, `simuler_cycle.py`).

Séparation stricte : logique (sans pygame) / rendu (pygame) / interactions
(clavier). Voir `plan.md`, `progress.md` et `context.md` pour le détail et la
passation.