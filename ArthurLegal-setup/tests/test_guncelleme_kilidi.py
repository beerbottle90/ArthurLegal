"""T095: yarıda ölen güncelleyicinin kilidi bayattır; "Güncelleniyor" iki saat dönmez, sonraki güncelleme başlar.

    python -m unittest tests.test_guncelleme_kilidi
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

BURASI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BURASI / "istemci"))
import guncelle  # noqa: E402
import ortak  # noqa: E402


class GuncellemeKilidiTesti(unittest.TestCase):
    def setUp(self):
        gecici = tempfile.TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.veri = Path(gecici.name) / "veri"
        self.veri.mkdir()
        self.kilit = self.veri / "guncelle.kilit"
        y = mock.patch.object(ortak, "VERI", self.veri)
        y.start()
        self.addCleanup(y.stop)

    def surec(self, *ek) -> subprocess.Popen:
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", *ek],
                             creationflags=ortak.PENCERESIZ)
        self.addCleanup(lambda: (p.poll() is None and p.kill(), p.wait(timeout=10)))
        self.kilit.write_text(str(p.pid), encoding="ascii")
        return p

    def guncelle(self) -> int:
        with mock.patch.object(guncelle, "manifest_getir", return_value=(None, None)), \
                mock.patch.object(guncelle, "_claude_kaydet"), mock.patch.object(guncelle, "eski_surumleri_sil"), \
                mock.patch.object(guncelle, "_gunluk_yoklama_guvenli"):
            return guncelle.main(["--sessiz", "--mask-yok"])

    def test_oldurulen_guncelleyicinin_kilidi_bayat(self):
        p = self.surec("guncelle", "--sessiz")
        self.assertTrue(guncelle._guncelleme_durumu()["calisiyor"])
        self.guncelle()
        self.assertEqual(self.kilit.read_text(encoding="ascii"), str(p.pid), "çalışan güncelleyicinin kilidi durur")
        self.assertFalse((self.veri / "durum.json").exists(), "ikinci güncelleyici işe başlamaz")
        p.kill()
        p.wait(timeout=10)
        self.assertFalse(guncelle._guncelleme_durumu()["calisiyor"])
        self.guncelle()
        self.assertFalse(self.kilit.exists())
        self.assertEqual(json.loads((self.veri / "durum.json").read_text(encoding="utf-8"))["son_sonuc"],
                         "yayında manifest yok")

    def test_numara_baska_programa_gectiyse_bayat(self):
        self.surec()
        self.assertFalse(guncelle.guncelleyici_canli(self.kilit))

    def test_emin_olunamazsa_canli_ama_iki_saat_sinirli(self):
        self.kilit.write_text("4242", encoding="ascii")
        with mock.patch.object(guncelle, "_surec_komutu", return_value="?"):
            self.assertTrue(guncelle.guncelleyici_canli(self.kilit))
            eski = time.time() - 7300
            os.utime(self.kilit, (eski, eski))
            self.assertFalse(guncelle.guncelleyici_canli(self.kilit))

    def test_numarasi_yazilmamis_kilit(self):
        self.kilit.write_text("", encoding="ascii")
        self.assertTrue(guncelle.guncelleyici_canli(self.kilit), "yeni açılmış")
        eski = time.time() - 120
        os.utime(self.kilit, (eski, eski))
        self.assertFalse(guncelle.guncelleyici_canli(self.kilit))
        self.kilit.unlink()
        self.assertFalse(guncelle.guncelleyici_canli(self.kilit))


if __name__ == "__main__":
    unittest.main()
