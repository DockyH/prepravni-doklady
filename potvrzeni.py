"""Samostatný model opakování požadavku. Python 3.9+, bez sítě a fotografií."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import sqlite3
import tempfile
import threading
import unittest


class JinyObsah(ValueError):
    """Stejný identifikátor už byl použit s jiným obsahem."""


def ulozit(databaze, pozadavek, obsah, pred_potvrzenim=None):
    if not pozadavek or not obsah:
        raise ValueError("Chybí označení požadavku nebo obsah.")
    otisk = sha256(obsah).hexdigest()
    with closing(sqlite3.connect(databaze, timeout=5)) as db, db:
        # Zápis i porovnání se dokončí uvnitř jedné transakce.
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "INSERT INTO doklady (pozadavek, otisk) VALUES (?, ?) "
            "ON CONFLICT(pozadavek) DO NOTHING", (pozadavek, otisk)
        )
        cislo, ulozeny = db.execute(
            "SELECT cislo, otisk FROM doklady WHERE pozadavek = ?", (pozadavek,)
        ).fetchone()
        if otisk != ulozeny:
            raise JinyObsah("Pod tímto označením už je jiný obsah.")
        if pred_potvrzenim:
            pred_potvrzenim()
    return f"D-{cislo:03}"


class Predani(unittest.TestCase):
    def setUp(self):
        slozka = tempfile.TemporaryDirectory()
        self.addCleanup(slozka.cleanup)
        self.db = Path(slozka.name) / "model.sqlite"
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("CREATE TABLE doklady (cislo INTEGER PRIMARY KEY, "
                       "pozadavek TEXT UNIQUE NOT NULL, otisk TEXT NOT NULL)")

    def pocet(self):
        with closing(sqlite3.connect(self.db)) as db:
            return db.execute("SELECT COUNT(*) FROM doklady").fetchone()[0]

    def test_potvrzeni_nedorazilo(self):
        ulozit(self.db, "A", b"vzor1")  # Telefon první potvrzení nedostal.
        self.assertEqual(ulozit(self.db, "A", b"vzor1"), "D-001")
        self.assertEqual(self.pocet(), 1)

    def test_soubeh(self):
        start = threading.Barrier(2, timeout=5)

        def pokus():
            start.wait()
            return ulozit(self.db, "A", b"vzor1")

        with ThreadPoolExecutor(max_workers=2) as fond:
            pokusy = [fond.submit(pokus) for _ in range(2)]
            self.assertEqual([p.result() for p in pokusy], ["D-001", "D-001"])
        self.assertEqual(self.pocet(), 1)

    def test_zamena(self):
        kod = ulozit(self.db, "A", b"vzor1")
        with self.assertRaises(JinyObsah):
            ulozit(self.db, "A", b"vzor2")
        self.assertEqual(ulozit(self.db, "A", b"vzor1"), kod)
        self.assertEqual(self.pocet(), 1)

    def test_preruseni(self):
        def chyba():
            raise OSError("Modelová chyba před dokončením transakce")

        with self.assertRaises(OSError):
            ulozit(self.db, "A", b"vzor1", chyba)
        self.assertEqual(self.pocet(), 0)
        self.assertEqual(ulozit(self.db, "A", b"vzor1"), "D-001")
        self.assertEqual(self.pocet(), 1)

    def test_novy_pozadavek(self):
        prvni = ulozit(self.db, "A", b"vzor1")
        druhy = ulozit(self.db, "B", b"vzor1")
        self.assertNotEqual(prvni, druhy)
        self.assertEqual(self.pocet(), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
