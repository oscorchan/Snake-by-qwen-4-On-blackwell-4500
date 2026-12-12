"""Persistance du meilleur score dans un fichier JSON.

Indépendant de pygame et du jeu : utilisable et testable hors écran.
Le fichier vit hors du dépôt (par défaut ~/.config/snake-qwen4/highscore.json)
pour ne jamais polluer Git avec des données personnelles.
"""
from __future__ import annotations

import json
from pathlib import Path

DEFAULT_PATH = Path.home() / ".config" / "snake-qwen4" / "highscore.json"
_KEY = "best_score"


def load_high_score(path: Path | str = DEFAULT_PATH) -> int:
    """Retourne le meilleur score, ou 0 si le fichier est absent, vide,
    illisible ou invalide (JSON malformé, structure inattendue, valeur non
    entière positive)."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    if not isinstance(data, dict):
        return 0
    value = data.get(_KEY)
    if isinstance(value, bool) or not isinstance(value, int):
        return 0
    if value < 0:
        return 0
    return value


def save_high_score(score: int, path: Path | str = DEFAULT_PATH) -> int:
    """N'écrit que si `score` dépasse le meilleur score existant.

    Retourne le meilleur score stocké après l'opération.
    Lève ValueError si `score` n'est pas un entier positif (bool excluded).
    """
    if isinstance(score, bool) or not isinstance(score, int) or score < 0:
        raise ValueError(f"score invalide : {score!r}")
    path = Path(path)
    best = max(load_high_score(path), score)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({_KEY: best}, ensure_ascii=False),
                    encoding="utf-8")
    return best