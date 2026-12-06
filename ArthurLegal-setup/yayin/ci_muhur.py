"""GitHub Actions'taki derlemeyi tek commit'e bağlar ve teslim klasörünü hazırlar.

    python yayin/ci_muhur.py windows --uyap-beklenir           derle.py'den sonra (yayına aday Windows derlemesi)
    python yayin/ci_muhur.py windows --izinli kaynaklar.json   UYAP'sız deneme (kaynaklar.json yalnız o bilgisayarda değişti)
    python yayin/ci_muhur.py macos                             derle_macos.py'den sonra

yayin/cikti/teslim/ altına derlemenin dosyalarını kopyalar, yanına bu koşunun kaydını (derleme-<platform>-ci.json),
zip'lerin dosya listesini (dosya-listesi.txt) ve bütün dosyaların SHA256 listesini (SHA256SUMS.txt, `sha256sum -c`
biçimi) yazar. Durur, eğer: derlemenin sürümü kaynaklar.json'dakiyle aynı değilse, derlenen ArthurLegal commit'i bu
koşunun commit'i (GITHUB_SHA) değilse, depoda izinli olmayan commitlenmemiş bir dosya varsa, kaynak dalları
kaynaklar.json'dakiler değilse ya da UYAP köprüsü beklendiği gibi derlemede değilse. İş çıktısının adını
GITHUB_OUTPUT'a `ad=ArthurLegal-Kurulum-<platform>-<sürüm>-<commit>` olarak yazar.
Kayıttaki `yayina_aday` yalnız main dalından ya da v* sürüm etiketinden derlenen (Windows'ta UYAP'lı) derlemede
doğrudur; başka bir daldan derlenen paket yayına aday değildir.
Ağa çıkmaz, anahtar ya da sır okumaz.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

BURASI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BURASI / "istemci"))
import ortak  # noqa: E402

DOSYALAR = {
    "windows": ("derleme.json", "ArthurLegal-Kurulum.exe", "ArthurLegal-Kurulum.zip", "arthurlegal-paket-{surum}.zip"),
    "macos": ("derleme-macos.json", "ArthurLegal-Kurulum.pkg"),
}


class MuhurHatasi(Exception):
    pass


def commitlenmemis(depo: Path) -> list:
    r = subprocess.run(["git", "-C", str(depo), "status", "--porcelain"], capture_output=True, text=True,
                       encoding="utf-8", check=True)
    return [s[3:].strip().strip('"') for s in r.stdout.splitlines() if s.strip()]


def denetle(platform: str, derleme: dict, kaynaklar: dict, commit: str, kirli: list, izinli: set,
            uyap_beklenir: bool) -> list:
    """Derlemenin bu koşuya ait olduğunu denetler; sorunları liste olarak döndürür (boş liste: tamam)."""
    sorunlar = []
    if derleme.get("surum") != kaynaklar.get("surum"):
        sorunlar.append(f"derlemenin sürümü {derleme.get('surum')}, kaynaklar.json {kaynaklar.get('surum')}")
    kaynak = derleme.get("kaynak") or {}
    al = (kaynak.get("ArthurLegal") or {}).get("commit") or ""
    if len(al) < 7 or not commit.startswith(al):
        sorunlar.append(f"derlenen ArthurLegal commit'i {al or 'yok'}, bu koşunun commit'i {commit}")
    fazla = [y for y in kirli if y not in izinli]
    if fazla:
        sorunlar.append("commitlenmemiş dosyalar: " + ", ".join(fazla))
    dallar = kaynaklar.get("dallar") or {}
    for ad, bilgi in kaynak.items():
        if ad in dallar and bilgi.get("ref") != dallar[ad]:
            sorunlar.append(f"{ad} {bilgi.get('ref')} dalından derlendi, beklenen {dallar[ad]}")
    uyap_var = "uyap" in ((derleme.get("icerik") or {}).get("bilesenler") or {})
    if platform == "windows" and uyap_var != uyap_beklenir:
        sorunlar.append("UYAP köprüsü derlemede " + ("yok" if uyap_beklenir else "var") + ", beklenen tersi")
    if platform == "macos" and uyap_var:
        sorunlar.append("macOS derlemesinde UYAP köprüsü olmamalı")
    return sorunlar


def yayin_refi_mi(ref: str) -> bool:
    """Yayına girebilecek derlemeler yalnız main dalından ya da v* sürüm etiketinden çıkar."""
    return ref == "refs/heads/main" or ref.startswith("refs/tags/v")


def zip_listesi(yol: Path) -> list:
    with zipfile.ZipFile(yol) as z:
        return [f"{yol.name}\t{b.file_size}\t{b.filename}" for b in sorted(z.infolist(), key=lambda b: b.filename)
                if not b.is_dir()]


def muhurle(platform: str, cikti: Path, kaynaklar: dict, commit: str, kirli: list, izinli: set,
            uyap_beklenir: bool, ortam: dict) -> str:
    surum = kaynaklar["surum"]
    adlar = [a.format(surum=surum) for a in DOSYALAR[platform]]
    eksik = [a for a in adlar if not (cikti / a).is_file()]
    if eksik:
        raise MuhurHatasi("derleme çıktısında eksik: " + ", ".join(eksik))
    derleme = ortak.json_oku(cikti / adlar[0])
    sorunlar = denetle(platform, derleme, kaynaklar, commit, kirli, izinli, uyap_beklenir)
    # derleme.json'daki kurulum özetleri dosyalarla uyuşmalı (yayinla.py de bunu ister).
    for ad, ozet in (derleme.get("kurulum") or {}).items():
        if (cikti / ad).is_file() and ortak.sha256_dosya(cikti / ad) != ozet:
            sorunlar.append(f"{ad} özeti {adlar[0]} ile uyuşmuyor")
    if sorunlar:
        raise MuhurHatasi("; ".join(sorunlar))

    teslim = cikti / "teslim"
    shutil.rmtree(teslim, ignore_errors=True)
    teslim.mkdir(parents=True)
    for a in adlar:
        shutil.copy2(cikti / a, teslim / a)
    liste = [s for a in adlar if a.endswith(".zip") for s in zip_listesi(teslim / a)]
    if liste:
        (teslim / "dosya-listesi.txt").write_text("\n".join(liste) + "\n", encoding="utf-8")
    uyap = "uyap" in ((derleme.get("icerik") or {}).get("bilesenler") or {})
    ortam = {k.upper(): v for k, v in ortam.items()}  # Windows ortam adlarını büyük harfle verir (ImageOS → IMAGEOS)
    kayit = {
        "platform": platform, "surum": surum, "commit": commit,
        "yayina_aday": yayin_refi_mi(ortam.get("GITHUB_REF", "")) and (platform == "macos" or uyap),
        "uyap": uyap, "commitlenmemis_izinli": sorted(set(kirli) & izinli),
        "kaynak": derleme.get("kaynak") or {},
        "kosu": {k: ortam.get(v, "") for k, v in (
            ("depo", "GITHUB_REPOSITORY"), ("ref", "GITHUB_REF"), ("olay", "GITHUB_EVENT_NAME"),
            ("is_akisi", "GITHUB_WORKFLOW_REF"), ("no", "GITHUB_RUN_ID"), ("deneme", "GITHUB_RUN_ATTEMPT"),
            ("isletim", "IMAGEOS"), ("goruntu", "IMAGEVERSION"), ("inno_setup", "INNO_SURUM"))},
    }
    if ortam.get("GITHUB_SERVER_URL") and ortam.get("GITHUB_RUN_ID"):
        kayit["kosu"]["adres"] = (f"{ortam['GITHUB_SERVER_URL']}/{ortam.get('GITHUB_REPOSITORY', '')}"
                                  f"/actions/runs/{ortam['GITHUB_RUN_ID']}")
    ortak.json_yaz(teslim / f"derleme-{platform}-ci.json", kayit)
    satirlar = [f"{ortak.sha256_dosya(y)}  {y.name}" for y in sorted(teslim.iterdir()) if y.name != "SHA256SUMS.txt"]
    (teslim / "SHA256SUMS.txt").write_text("\n".join(satirlar) + "\n", encoding="utf-8", newline="\n")
    return f"ArthurLegal-Kurulum-{platform}-{surum}-{commit}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("platform", choices=sorted(DOSYALAR))
    ap.add_argument("--uyap-beklenir", action="store_true", help="Windows: derlemede UYAP köprüsü olmalı")
    ap.add_argument("--izinli", action="append", default=[],
                    help="commitlenmemiş olabilecek dosya (depo köküne göre), birden çok verilebilir")
    args = ap.parse_args(argv)
    commit = os.environ.get("GITHUB_SHA", "")
    if len(commit) != 40:
        sys.exit("GITHUB_SHA yok: bu betik GitHub Actions içindir.")
    kaynaklar = ortak.json_oku(BURASI / "kaynaklar.json")
    kok = BURASI.parent
    izinli = {f"{BURASI.name}/{y}" for y in args.izinli}
    try:
        ad = muhurle(args.platform, BURASI / "yayin" / "cikti", kaynaklar, commit, commitlenmemis(kok), izinli,
                     args.uyap_beklenir, dict(os.environ))
    except MuhurHatasi as e:
        print(f"::error title=Derleme bu commit'e bağlanamadı::{e}")
        return 1
    print(f"Teslim: yayin/cikti/teslim ({ad})")
    print((BURASI / "yayin" / "cikti" / "teslim" / "SHA256SUMS.txt").read_text(encoding="utf-8"))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"ad={ad}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
