"""Point d'entrée du jeu Snake.

Usage :
    python main.py           — lance le jeu (fenêtre graphique requise)
    python main.py --smoke   — scénario scripté sans fenêtre (vérification)
"""
import sys


def cli(argv: list[str]) -> int:
    if "--smoke" in argv:
        from snake.app import run_smoke
        return run_smoke()
    from snake.app import run
    run()
    return 0


if __name__ == "__main__":
    sys.exit(cli(sys.argv))