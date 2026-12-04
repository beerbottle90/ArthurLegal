"""ArthurLegal kurulum görsellerini üretir (stdlib).

    python varlik/gorseller.py

Üretilenler (hepsi bu klasöre):
    arthurlegal.ico        kurulum ve kısayol simgesi (16/24/32/48/64/128/256)
    banner.png             yatay logo (kurulum README'si)
    banner-en.png          yatay logo (depo README'sinin İngilizce bölümü)
    rehber-banner.png      başlangıç rehberi başlığı, yatay logo
    rehber-banner-en.png   aynısı (İngilizce rehber)
    sihirbaz.png           Inno Setup sihirbaz görseli (164x312'nin iki katı, 328x624)
    sihirbaz-kucuk.png     Inno Setup küçük görsel (55x55'in iki katı, 110x110)

Hepsi tek çizimden (simge.py): ince lacivert ve altın çerçeve, beyaz iç, lacivert "Arthur" yazısı (04.12.2026,
ofis kararı A24). Afişler yazısızdır; ürün adı ve açıklama README'nin ve rehberin kendi metninde.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import simge as simge_cizimi  # noqa: E402

BURASI = Path(__file__).resolve().parent


def simge() -> Path:
    """Kurulum ve kısayol simgesi (16–256 px, her boyut ayrı çizilir); macOS'un .icns'i aynı çizimden
    (yayin/derle_macos.py)."""
    return simge_cizimi.ico_yaz(BURASI / "arthurlegal.ico")


def _yatay(ad: str, en: int) -> Path:
    yol = BURASI / ad
    yol.write_bytes(simge_cizimi.yatay_png(en))
    return yol


def afis() -> Path:
    return _yatay("banner.png", 1160)


def afis_en() -> Path:
    return _yatay("banner-en.png", 1160)


def rehber_afisi() -> Path:
    return _yatay("rehber-banner.png", 580)


def rehber_afisi_en() -> Path:
    return _yatay("rehber-banner-en.png", 580)


def sihirbaz() -> Path:
    yol = BURASI / "sihirbaz.png"
    yol.write_bytes(simge_cizimi.sihirbaz_tuvali().png())
    return yol


def sihirbaz_kucuk() -> Path:
    yol = BURASI / "sihirbaz-kucuk.png"
    yol.write_bytes(simge_cizimi.simge_png(110))
    return yol


def main() -> int:
    for uret in (simge, afis, afis_en, rehber_afisi, rehber_afisi_en, sihirbaz, sihirbaz_kucuk):
        yol = uret()
        print(f"  {yol.name} ({yol.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
