"""T028: belgeler kurulumun kısayollarını yeni adıyla anar ("ArthurLegal · <ad>"); tireli eski ad yalnız arsiv/'de ve
sürüm notlarında (README'deki ilk "<a id=\"setup-" çapasından sonrası) kalabilir.

    python -m unittest tests.test_kisayol_adlari
"""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

BURASI = Path(__file__).resolve().parents[1]
DEPO = BURASI.parent
sys.path.insert(0, str(BURASI / "istemci"))
import kur  # noqa: E402

ATLANAN = {"arsiv", ".git", "node_modules", "cikti", ".onbellek", "tests"}


def eski_ad_deseni() -> re.Pattern:
    """Kurulumun koyduğu kısayol adlarının tireli hâli: "<ürün> - <kısayol adı>" (satır sonunda bölünmüş de)."""
    adlar = {"Tapu", "UYAP Dashboard"}
    for metin in kur.KISAYOL_METNI.values():
        for anahtar in ("adliye", "akademisyen", "rehber", "guncelle", "proje", "hafiza"):
            adlar.add(metin[anahtar])
    secenek = "|".join(sorted((re.escape(a).replace(r"\ ", r"\s+") for a in adlar), key=len, reverse=True))
    return re.compile(r"(\{\{URUN\}\}|ArthurLegal)\s+-\s+(" + secenek + r")(?!\w)")


class KisayolAdlariTesti(unittest.TestCase):
    def test_belgelerde_tireli_kisayol_adi_yok(self):
        desen = eski_ad_deseni()
        kalan = []
        for yol in DEPO.rglob("*"):
            if yol.suffix not in (".md", ".html") or not yol.is_file():
                continue
            goreli = yol.relative_to(DEPO)
            if ATLANAN & set(goreli.parts) or goreli.parts[0].startswith("_wt"):
                continue
            metin = yol.read_text(encoding="utf-8", errors="replace")
            cipa = metin.find('<a id="setup-')
            if cipa >= 0:
                metin = metin[:cipa]           # sürüm notları o günkü adı anar
            for m in desen.finditer(metin):
                kalan.append(f"{goreli}:{metin.count(chr(10), 0, m.start()) + 1}: {m.group(0)!r}")
        self.assertEqual(kalan, [], "kısayolu yeni adıyla anın: \"ArthurLegal · <ad>\" (kur.AYRAC)")

    def test_desen_eski_adi_yakalar_yenisini_degil(self):
        desen = eski_ad_deseni()
        for eski in ("ArthurLegal - Check for\n    Updates", "{{URUN}} - Yaddaş Qovluğu", "ArthurLegal - Tapu"):
            self.assertTrue(desen.search(eski), eski)
        for yeni in ("ArthurLegal · Check for Updates", "ArthurLegal-Courthouse-v1.2.6", "ArthurLegal - Kaldır",
                     "ArthurLegal - Tapular"):
            self.assertFalse(desen.search(yeni), yeni)


if __name__ == "__main__":
    unittest.main()
