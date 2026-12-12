"""Paquet de tests du projet Snake.

Le pilote vidéo/audio SDL « dummy » est imposé AVANT tout import de pygame :
les tests d'intégration rendent de véritables surfaces sans affichage.
"""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")