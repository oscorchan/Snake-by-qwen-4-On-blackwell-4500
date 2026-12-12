"""Tests unitaires du stockage du meilleur score (snake/storage.py).

Aucun pygame, aucun fichier système touché : dossier temporaire uniquement.
"""
import json
import tempfile
import unittest
from pathlib import Path

from snake.storage import load_high_score, save_high_score


class TestMeilleurScore(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = Path(self._tmp.name) / "highscore.json"
        self.addCleanup(self._tmp.cleanup)

    def test_fichier_absent_retourne_zero(self):
        self.assertEqual(load_high_score(self.path), 0)

    def test_aller_retour(self):
        self.assertEqual(save_high_score(120, self.path), 120)
        self.assertEqual(load_high_score(self.path), 120)

    def test_seul_un_meilleur_score_est_ecrit(self):
        save_high_score(120, self.path)
        save_high_score(50, self.path)   # score inférieur : ignoré
        self.assertEqual(load_high_score(self.path), 120)
        save_high_score(200, self.path)  # meilleur : écrit
        self.assertEqual(load_high_score(self.path), 200)

    def test_egalite_conserve_la_valeur(self):
        save_high_score(120, self.path)
        save_high_score(120, self.path)
        self.assertEqual(load_high_score(self.path), 120)

    def test_fichier_vide_retourne_zero(self):
        self.path.write_text("", encoding="utf-8")
        self.assertEqual(load_high_score(self.path), 0)

    def test_json_invalide_retourne_zero_puis_repare(self):
        self.path.write_text("{pas du json", encoding="utf-8")
        self.assertEqual(load_high_score(self.path), 0)
        save_high_score(30, self.path)
        self.assertEqual(load_high_score(self.path), 30)

    def test_structure_inattendue_retourne_zero(self):
        self.path.write_text("[1, 2, 3]", encoding="utf-8")
        self.assertEqual(load_high_score(self.path), 0)
        self.path.write_text("{}", encoding="utf-8")
        self.assertEqual(load_high_score(self.path), 0)

    def test_valeurs_invalides_retournent_zero(self):
        for invalide in ("abc", -5, 12.5, True, None, []):
            self.path.write_text(
                json.dumps({"best_score": invalide}), encoding="utf-8")
            self.assertEqual(load_high_score(self.path), 0,
                             msg=f"valeur {invalide!r} devrait être rejetée")

    def test_zero_est_valide(self):
        self.path.write_text(json.dumps({"best_score": 0}), encoding="utf-8")
        self.assertEqual(load_high_score(self.path), 0)

    def test_dossier_parent_cree(self):
        profond = Path(self._tmp.name) / "a" / "b" / "c" / "hs.json"
        save_high_score(7, profond)
        self.assertEqual(load_high_score(profond), 7)

    def test_score_invalide_refuse_a_ecriture(self):
        with self.assertRaises(ValueError):
            save_high_score(-1, self.path)
        with self.assertRaises(ValueError):
            save_high_score("cent", self.path)
        self.assertFalse(self.path.exists())


if __name__ == "__main__":
    unittest.main()