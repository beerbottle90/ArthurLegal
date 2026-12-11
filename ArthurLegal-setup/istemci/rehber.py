"""Başlangıç sayfası (rehber/baslangic*.html): her güncellemede tazelenir.

Sayfa eskiden yalnız kurulum dosyasıyla yazılırdı; arka plan güncellemesi (guncelle.py) sürüm klasörünü yenilediği
hâlde simge eski sayfayı açıyordu (12.12.2026: 07.12'deki 3.6 sayfası, "ArthurLegal" adı ve eski bölümlerle).
Artık derleme sayfaları yarı doldurulmuş hâlde pakete koyar (surumler/<sürüm>/rehber/); bu bilgisayara özgü üç alan
(ürün adı, büro satırı, kaldırma uygulamasının adı) burada doldurulur ve sayfa kurulumun rehber/ klasörüne yazılır.
Simge her tıklamada durum.js'i yazarken (kisayol.durum_yaz) önce bunu çağırır; içerik aynıysa dosyaya dokunulmaz.
"""

from __future__ import annotations

import html
from pathlib import Path

import ortak

SAYFALAR = ortak.REHBER_SAYFALARI  # dil → sayfa adı


def doldur(sablon: str, urun: str, firma_ad: str, dil: str) -> str:
    """Pakete giden yarı dolu sayfanın bu kuruluma özgü alanları; derleme (derle.rehber_yaz) de aynı işlevi kullanır."""
    import kur
    degerler = {
        "{{URUN}}": html.escape(urun),
        "{{FIRMA_SATIRI}}": html.escape(firma_ad) + " · " if firma_ad else "",
        "{{KALDIR}}": html.escape(kur._kaldir_adi(urun, dil)),  # macOS'taki kaldırma uygulamasının adı
    }
    for anahtar, deger in degerler.items():
        sablon = sablon.replace(anahtar, deger)
    return sablon


def tazele(kaynak: Path | None = None, hedef: Path | None = None) -> list:
    """Etkin sürümün sayfalarını kurulumun rehber/ klasörüne yazar; değişen dosyaların adlarını döndürür.

    Sürüm klasöründe rehber/ yoksa (bu düzenden önceki paket) hiçbir şeye dokunulmaz. durum.js ayrı yazılır."""
    kaynak = kaynak or ortak.SURUM_DIZINI / "rehber"
    hedef = hedef or ortak.KOK / "rehber"
    if not (kaynak / SAYFALAR["tr"]).is_file():
        return []
    urun = ortak.urun_adi()
    firma = ortak.json_oku(ortak.FIRMA / "firma.json")
    firma_ad = str(firma.get("ad") or "") if isinstance(firma, dict) else ""
    hedef.mkdir(parents=True, exist_ok=True)
    degisen = []
    for dosya in sorted(p for p in kaynak.iterdir() if p.is_file()):
        dil = next((d for d, ad in SAYFALAR.items() if ad == dosya.name), None)
        yeni = (doldur(dosya.read_text(encoding="utf-8"), urun, firma_ad, dil).encode("utf-8")
                if dil else dosya.read_bytes())
        yol = hedef / dosya.name
        if yol.is_file() and yol.read_bytes() == yeni:
            continue
        gecici = yol.with_name(yol.name + ".yeni")
        gecici.write_bytes(yeni)
        gecici.replace(yol)
        degisen.append(dosya.name)
    return degisen
