"""Analyse programmatique des captures (remplace vision_analyze, indisponible
sur ce serveur : le provider du modèle ne supporte pas les images).

Vérifie : dimensions, zone de contenu, couleurs dominantes, présence des
couleurs néon attendues, contraste texte/fond, débordements.
Usage : .venv/bin/python e2e/analyser_capture.py <capture.png>
"""
import json
import os
import sys
from collections import Counter

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

COULEURS_CIBLES = {
    "serpent_vert_neon": (57, 255, 136),
    "nourriture_rouge_orange": (255, 85, 51),
    "texte_clair": (226, 235, 255),
    "obstacle_violet": (150, 110, 255),
    "victoire_or": (255, 214, 90),
    "defaite_rouge": (255, 60, 60),
}


def luminance(c):
    r, g, b = c
    return 0.299 * r + 0.587 * g + 0.114 * b


def analyser(chemin: str, pas: int = 3, region: tuple | None = None) -> dict:
    pygame.init()
    surface = pygame.image.load(chemin)
    l, h = surface.get_size()
    if region:
        rx, ry, rw, rh = region
        surface = surface.subsurface((rx, ry, rw, rh))
        l, h = rw, rh
    rapport = {"fichier": chemin, "largeur": l, "hauteur": h}

    compteur = Counter()
    for y in range(0, h, pas):
        for x in range(0, l, pas):
            compteur[surface.get_at((x, y))[:3]] += 1
    rapport["couleurs_dominantes"] = [
        (list(c), n) for c, n in compteur.most_common(6)]

    fond = compteur.most_common(1)[0][0]
    xmin, ymin, xmax, ymax = l, h, -1, -1
    non_fond = 0
    for y in range(0, h, 2):
        for x in range(0, l, 2):
            if surface.get_at((x, y))[:3] != fond:
                non_fond += 1
                xmin, ymin = min(xmin, x), min(ymin, y)
                xmax, ymax = max(xmax, x), max(ymax, y)
    rapport["fond"] = list(fond)
    rapport["zone_contenu"] = [xmin, ymin, xmax, ymax]
    rapport["pixels_non_fond"] = non_fond
    rapport["debordement"] = bool(xmax >= l - 1 or ymax >= h - 1)

    # Zone de la fenêtre de jeu : boîte englobante des pixels non noirs
    # (le fond Xvfb hors fenêtre est noir pur).
    jxmin, jymin, jxmax, jymax = l, h, -1, -1
    for y in range(0, h, 2):
        for x in range(0, l, 2):
            pr, pg, pb = surface.get_at((x, y))[:3]
            if pr > 20 or pg > 20 or pb > 20:
                jxmin, jymin = min(jxmin, x), min(jymin, y)
                jxmax, jymax = max(jxmax, x), max(jymax, y)
    rapport["zone_jeu"] = [jxmin, jymin, jxmax, jymax]
    rapport["taille_jeu"] = [jxmax - jxmin + 1, jymax - jymin + 1]

    found = {}
    for nom, (r, g, b) in COULEURS_CIBLES.items():
        count = 0
        for y in range(0, h, 3):
            for x in range(0, l, 3):
                pr, pg, pb = surface.get_at((x, y))[:3]
                if abs(pr - r) <= 45 and abs(pg - g) <= 45 and abs(pb - b) <= 45:
                    count += 1
        found[nom] = count
    rapport["couleurs_cibles"] = found

    rapport["luminance_fond"] = round(luminance(fond), 1)
    lum_texte = luminance(COULEURS_CIBLES["texte_clair"])
    rapport["luminance_texte"] = round(lum_texte, 1)
    rapport["contraste_texte_fond"] = round(
        (max(luminance(fond), lum_texte) + 0.05)
        / (min(luminance(fond), lum_texte) + 0.05), 1)
    pygame.quit()
    return rapport


if __name__ == "__main__":
    region = None
    if len(sys.argv) > 2:
        region = tuple(int(v) for v in sys.argv[2].split(","))
    print(json.dumps(analyser(sys.argv[1], region=region),
                     indent=2, ensure_ascii=False))