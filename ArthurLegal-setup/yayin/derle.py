"""ArthurLegal kurulum dosyasını derler.

    python yayin/derle.py                    ArthurLegal-Kurulum.exe ve ArthurLegal-Kurulum.zip
    python yayin/derle.py --firma <kod>      büroya özel kurulum (firma/<kod>/ katmanı gömülü)
    python yayin/derle.py --exe-yok          yalnız hazırlık klasörü ve güncelleme paketi (Inno Setup gerekmez)

Kaynaklar kaynaklar.json'daki yerel klonlardan, her deponun commitlenmiş HEAD'inden alınır:
paketler bu deponun kendisinden, Tapu public arthurlegal-mcp klonundan. Her paketin (Law Firm,
Corporate, Courthouse, Academician) en yeni klasörü kendiliğinden seçilir; hangilerinin kurulacağını
kullanıcı kurulumdaki modül ekranında seçer. Çıktı yayin/cikti/ altına yazılır; yayinla.py
derleme.json'u okuyup imzalı manifest üretir.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

BURASI = Path(__file__).resolve().parents[1]
CIKTI = BURASI / "yayin" / "cikti"
ONBELLEK = BURASI / "yayin" / ".onbellek"
sys.path.insert(0, str(BURASI / "istemci"))
import ortak  # noqa: E402

BOM = b"\xef\xbb\xbf"


def kaynaklar() -> dict:
    return json.loads((BURASI / "kaynaklar.json").read_text(encoding="utf-8"))


def kaynaklar_yaz(k: dict) -> None:
    (BURASI / "kaynaklar.json").write_text(json.dumps(k, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


CALISMA_AGACI = False  # --calisma-agaci: commitlenmemiş değişiklikler de derlemeye girer


def depo_klonu(k: dict, ad: str) -> Path:
    yol = (BURASI / k["depolar"][ad]).resolve()
    if not yol.is_dir():
        sys.exit(f"{ad} deposu bulunamadı: {yol}\n  git clone https://github.com/beerbottle90/{ad}.git  (kaynaklar.json 'depolar')")
    return yol


def depo(k: dict, ad: str) -> Path:
    """Varsayılan olarak deponun commitlenmiş HEAD'i (git archive) kullanılır: aynı depoda çalışan başka
    bir oturumun yarım işi kuruluma girmez. Anlık görüntü commit'e göre önbellekte tutulur.
    kaynaklar.json 'alt_yol' verirse o alt klasör döner (ör. arthurlegal-mcp içindeki tkgm-mcp)."""
    alt = k.get("alt_yol", {}).get(ad, "")
    klon = depo_klonu(k, ad)
    if CALISMA_AGACI:
        return klon / alt if alt else klon
    ref = k.get("dallar", {}).get(ad, "HEAD")  # public sürüm sabit bir dala bakar, çalışılan dala değil
    commit = git(klon, "rev-parse", "--short", ref)
    hedef = ONBELLEK / f"agac-{ad}-{commit}"
    if not hedef.is_dir():
        ONBELLEK.mkdir(parents=True, exist_ok=True)
        arsiv = ONBELLEK / f"agac-{ad}-{commit}.zip"
        subprocess.run(["git", "-C", str(klon), "archive", "--format=zip", "-o", str(arsiv), ref], check=True)
        with zipfile.ZipFile(arsiv) as z:
            z.extractall(hedef)
        arsiv.unlink()
    return hedef / alt if alt else hedef


def git(yol: Path, *args) -> str:
    r = subprocess.run(["git", "-C", str(yol), *args], capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip()


def depo_bilgisi(yol: Path, ref: str = "HEAD") -> dict:
    degisen = [s for s in git(yol, "status", "--porcelain").splitlines() if s.strip()]
    return {"commit": git(yol, "rev-parse", "--short", ref), "ref": ref,
            "dal": git(yol, "branch", "--show-current"), "commitlenmemis_dosya": len(degisen)}


def sha256(yol: Path) -> str:
    return ortak.sha256_dosya(yol)


def en_yeni_paket(kok: Path, desen: str) -> Path:
    adaylar = [Path(p) for p in glob.glob(str(kok / desen)) if re.search(r"v\d+\.\d+\.\d+", p)]
    if not adaylar:
        sys.exit(f"Paket klasörü yok: {kok / desen}")
    return max(adaylar, key=lambda p: tuple(int(x) for x in re.search(r"v(\d+)\.(\d+)\.(\d+)", p.name).groups()))


def kopyala(kaynak: Path, hedef: Path, dahil=lambda g: True) -> int:
    sayi = 0
    for y in sorted(kaynak.rglob("*")):
        g = y.relative_to(kaynak).as_posix()
        if not y.is_file() or any(p.startswith(".") or p == "__pycache__" for p in g.split("/")) or not dahil(g):
            continue
        (hedef / g).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(y, hedef / g)
        sayi += 1
    return sayi


def modul_surumu(dosya: Path) -> str:
    m = re.search(r'^__version__\s*=\s*"([^"]+)"', dosya.read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "?"


def modul_surumu_sabit(dosya: Path, ad: str) -> str | None:
    """Bir Python dosyasındaki SABIT = "x.y.z" değerini okur (ör. masanın SURUM'u); yoksa None."""
    try:
        m = re.search(rf'^{ad}\s*=\s*"([^"]+)"', dosya.read_text(encoding="utf-8"), re.M)
    except OSError:
        return None
    return m.group(1) if m else None


def python_hazirla(k: dict, hedef: Path) -> None:
    p = k["python"]
    arsiv = ONBELLEK / Path(p["url"]).name
    if not arsiv.exists():
        print(f"  Python {p['surum']} gömülü dağıtımı indiriliyor...")
        ortak.indir(p["url"], arsiv, zaman=300)
    ozet = sha256(arsiv)
    if p.get("sha256") and p["sha256"] != ozet:
        sys.exit(f"Python arşivinin sha256'sı sabitlenenle uyuşmuyor: {ozet}")
    if not p.get("sha256"):
        p["sha256"] = ozet
        kaynaklar_yaz(k)
        print(f"  Python arşivi sha256 sabitlendi: {ozet}")
    with zipfile.ZipFile(arsiv) as z:
        z.extractall(hedef)
    # Varsayılan ._pth (pythonXY.zip + .) yeterli: bin\al.py hedefin klasörünü sys.path'e kendisi ekler.


def mask_bilgisi(k: dict, alan: str = "mask") -> dict:
    """Mask sürümü ve sha256'sı yayındaki güncel dosyadan okunur (etiket sabit, dosya yenilenebiliyor).
    alan="mask_macos": macOS disk görüntüsü (ArthurMask-Kurulum.dmg); güncelleyici Mac'te ilk kurulumda indirir."""
    m = dict(k[alan])
    try:
        with ortak.istek("https://api.github.com/repos/beerbottle90/ArthurLegal/releases/tags/arthur-mask",
                         {"Accept": "application/vnd.github+json"}, zaman=30) as r:
            yayin = json.loads(r.read().decode("utf-8"))
        varlik = next(a for a in yayin["assets"] if a["name"] == Path(m["url"]).name)
        m.update(sha256=varlik["digest"].split(":", 1)[1], boyut=varlik["size"])
        s = re.search(r"(\d+\.\d+\.\d+)", yayin.get("name", ""))
        if s:
            m["surum"] = s.group(1)
    except Exception as e:  # noqa: BLE001 — çevrimdışı derlemede sabitlenen değer kullanılır
        print(f"  Uyarı: ArthurMask yayın bilgisi okunamadı, kaynaklar.json kullanılıyor ({e})")
    return m


def anahtarlar(k: dict) -> list:
    """Kurulumların güvendiği açık anahtarlar: günlük yayın anahtarı ve kasadaki yedek. Paketle gider;
    güncelleyici listeyi çalışan sürümün icerik.json'undan okur (ortak.guvenilen_anahtarlar)."""
    return [a for a in (k.get("yayin_anahtari"), k.get("kasa_anahtari")) if a]


def paket_hazirla(k: dict, hedef: Path, *, uyap: bool = True) -> dict:
    icerik = {"surum": k["surum"], "paketler": {}, "bilesenler": {}, "kaynak": {}, "anahtarlar": anahtarlar(k)}
    # arayuz/: AL Masası ve kartların HTML, CSS, JS ve SVG dosyaları da gider (yalnız .py değil).
    kopyala(BURASI / "istemci", hedef / "istemci", lambda g: g.endswith(".py") or g.startswith("arayuz/"))
    al = depo(k, "ArthurLegal")
    for profil, desen in k["paketler"].items():
        klasor = en_yeni_paket(al, desen)
        sayi = kopyala(klasor, hedef / "paketler" / profil)
        icerik["paketler"][profil] = re.search(r"v(\d+\.\d+\.\d+)", klasor.name).group(1)
        print(f"  {profil}: {klasor.name} ({sayi} dosya)")
    # ChatGPT masaüstü (16.11.2026, K6/K21): kural becerisi ve 11 alan becerisi. Kurulumda ChatGPT seçildiyse
    # ~/.codex/skills altına kurulur (codex_ayari.beceriler_kur). Klasör paketten üretilir (openai_eklenti_uret.py) ve
    # CI üretilmiş hâliyle aynı olduğunu denetler; burada yalnız kopyalanır.
    eklenti = al / "ArthurLegal-openai-plugin"
    if (eklenti / "skills").is_dir():
        sayi = kopyala(eklenti / "skills", hedef / "chatgpt" / "skills")
        surum = ortak.json_oku(eklenti / "plugin.json").get("version", "?")
        icerik["chatgpt"] = {"beceriler": len([d for d in (eklenti / "skills").iterdir() if (d / "SKILL.md").exists()]),
                             "eklenti": surum}
        print(f"  chatgpt: {icerik['chatgpt']['beceriler']} beceri, eklenti {surum} ({sayi} dosya)")
    else:
        print("  Uyarı: ArthurLegal-openai-plugin/skills yok; ChatGPT becerileri pakete girmedi")
    kullanilan = ["ArthurLegal"]
    if k["bilesenler"].get("tapu"):
        tapu = depo(k, "tapu")
        kopyala(tapu, hedef / "tapu", lambda g: not g.startswith(("tests/", "docs/")) and not g.endswith(".cmd"))
        icerik["bilesenler"]["tapu"] = modul_surumu(tapu / "server.py")
        kullanilan.append("tapu")
    # UYAP köprüsü (3.0.0) yalnız Windows kurulumuna girer: pencereleri ve arşiv anahtarı Windows'a bağlıdır. Kaynak
    # private arthur-uyap deposunun sabit dalıdır (kaynaklar.json "dallar"); macOS paketi GitHub Actions'ta derlenir,
    # o depoya erişmez ve uyap=False ile çağırır.
    if k["bilesenler"].get("uyap") and uyap:
        uyap = depo(k, "uyap")
        kopyala(uyap, hedef / "uyap", lambda g: not g.startswith("tests/"))
        icerik["bilesenler"]["uyap"] = modul_surumu(uyap / "server.py")
        kullanilan.append("uyap")
    for ad in kullanilan:
        icerik["kaynak"][ad] = bilgi = depo_bilgisi(depo_klonu(k, ad), k.get("dallar", {}).get(ad, "HEAD"))
        if bilgi["commitlenmemis_dosya"]:
            print(f"  Not: {ad} deposunda {bilgi['commitlenmemis_dosya']} commitlenmemiş dosya var; "
                  + ("derlemeye GİRDİ (--calisma-agaci)." if CALISMA_AGACI else f"derlemeye girmedi (HEAD {bilgi['commit']})."))
    # Masanın sürümü (3.3.1): arayüzlerin "Güncellemeleri denetle" düğmesi masa için bunu karşılaştırır.
    # 18.11.2026'dan beri masanın sürümü her yayında AL sürümüyle aynıdır: masa şeridindeki "v…" GitHub'daki sürümle
    # aynı okunur. Eşit değilse derleme durur; masa app4all'da yükseltilip esitle.py ile buraya kopyalanır.
    masa = modul_surumu_sabit(BURASI / "istemci" / "arayuz" / "al_arayuz.py", "SURUM")
    if masa != k["surum"]:
        sys.exit(f"Masanın sürümü ({masa}) kurulumla ({k['surum']}) aynı değil. app4all'da sunucu/al_arayuz.py ve "
                 "ortak/tasarim/al.js SURUM'unu ve tasarim/yenilikler.json'u bu sürüme getirip "
                 "`python sunucu/esitle.py <AL>/ArthurLegal-setup/istemci/arayuz` çalıştırın.")
    if masa:
        icerik["bilesenler"]["masa"] = masa
    # Yenilikler (3.3.1): bu sürümün en çok beş maddesi, üç dilde; paketle gider (arayüzlerin "Yenilikler" menüsü)
    # ve imzalı manifestte taşınır ("yeni sürüm var" paneli).
    yenilikler = ortak.json_oku(BURASI / "yenilikler.json").get(k["surum"]) or {}
    if yenilikler:
        icerik["yenilikler"] = yenilikler
        ortak.json_yaz(hedef / "yenilikler.json", yenilikler)
    (hedef / "surum.txt").write_text(k["surum"], encoding="utf-8")
    ortak.json_yaz(hedef / "icerik.json", icerik)
    return icerik


def buro_simgesi(firma_dizini: Path, bin_dizini: Path) -> str:
    """Büronun simgesi (``firma/<kod>/marka/simge.ico``) varsa ArthurLegal simgesinin yerini alır ve
    kurulum dosyası, kısayollar ve kaldırma girdisi için döndürdüğü adla da yazılır: ``buro-<özet>.ico``.
    Ad içeriğin özetini taşır, çünkü Windows simgeleri dosya yoluna göre önbelleğe alır; aynı yolda yeni bir
    simge eski resmi göstermeye devam ederdi. Güncelleme paketi ``bin/``'e dokunmadığı için simge
    güncellemelerde korunur. Geçerli bir ICO değilse (başlık 00 00 01 00) ya da 1 MB'tan büyükse boş
    döner, ArthurLegal simgesi kalır."""
    simge = firma_dizini / "marka" / "simge.ico"
    if not simge.is_file() or simge.stat().st_size > 1024 * 1024:
        return ""
    veri = simge.read_bytes()
    if veri[:4] != b"\x00\x00\x01\x00":
        return ""
    ad = "buro-" + hashlib.sha256(veri).hexdigest()[:8] + ".ico"
    shutil.copy2(simge, bin_dizini / "arthurlegal.ico")
    shutil.copy2(simge, bin_dizini / ad)
    return ad


def firma_hazirla(kod: str, hedef: Path) -> dict:
    kaynak = BURASI / "firma" / kod
    bilgi = ortak.json_oku(kaynak / "firma.json")
    if not bilgi:
        sys.exit(f"Büro bulunamadı: {kaynak / 'firma.json'}")
    kopyala(kaynak, hedef, lambda g: g != "firma.json")
    for desen in bilgi.get("buro_kaynaklari", []):
        for y in sorted(glob.glob(str((kaynak / desen).resolve()))):
            (hedef / "buro").mkdir(parents=True, exist_ok=True)
            shutil.copy2(y, hedef / "buro" / Path(y).name)
    ortak.json_yaz(hedef / "firma.json", {"kod": bilgi["kod"], "ad": bilgi["ad"]})
    print(f"  büro katmanı: {bilgi['ad']} ({sum(1 for _ in hedef.rglob('*.md'))} dosya)")
    return bilgi


def _lisans_metni(k: dict, ad: str, yollar, adres: str = "") -> str:
    """Lisansı yerel klondan okur; klon yoksa GitHub'dan çeker (public depo)."""
    for yol in yollar:
        if yol and Path(yol).exists():
            return Path(yol).read_text(encoding="utf-8")
    if adres:
        try:
            return ortak.indir(adres, zaman=30).decode("utf-8")
        except Exception as e:  # noqa: BLE001
            print(f"  Uyarı: {ad} lisansı alınamadı ({e})")
    return "(Lisans metni bileşenin kendi deposundadır.)"


LISANS_BASLIKLARI = {
    "tr": ("1. ArthurLegal Lisansı", "2. ArthurMask Lisansı", "3. ArthurLegal Tapu (tkgm-mcp) — MIT Lisansı",
           "4. Üçüncü taraf bildirimleri (Apache 2.0)"),
    "en": ("1. ArthurLegal License", "2. ArthurMask License", "3. ArthurLegal Tapu (tkgm-mcp) — MIT License",
           "4. Third-party notices (Apache 2.0)"),
    "az": ("1. ArthurLegal Lisenziyası", "2. ArthurMask Lisenziyası", "3. ArthurLegal Tapu (tkgm-mcp) — MIT Lisenziyası",
           "4. Üçüncü tərəf bildirişləri (Apache 2.0)"),
}
# Lisans sayfasının dosyaları: (dil, önsöz, kurulumdaki ad). Kurulum betiğinin [Languages] ve [Files] bölümleriyle aynı.
LISANS_DOSYALARI = (("tr", "lisans_onsoz.txt", "LISANS.txt"), ("en", "lisans_onsoz_en.txt", "LICENSE.txt"),
                    ("az", "lisans_onsoz_az.txt", "LISENZIYA.txt"))


def lisans_yaz(k: dict, hedef: Path) -> None:
    """Kurulumun lisans sayfası, üç dilde: Türkçe sihirbaz LISANS.txt'yi (Türkçe önsöz), İngilizce sihirbaz
    LICENSE.txt'yi (İngilizce önsöz), Azerbaycanca sihirbaz LISENZIYA.txt'yi (Azerbaycanca önsöz) gösterir; lisans
    metinlerinin kendisi üçünde de aynı İngilizce asıllardır.
    UTF-8 BOM ile yazılır; Inno Setup BOM'suz .txt'yi ANSI sanar ve Türkçe bozulur."""
    al = depo(k, "ArthurLegal")
    tapu_klonu = depo_klonu(k, "tapu") if (BURASI / k["depolar"]["tapu"]).is_dir() else None
    govdeler = [
        _lisans_metni(k, "ArthurLegal", [al / "LICENSE"]),
        _lisans_metni(k, "ArthurMask", [(BURASI / k["depolar"].get("arthur-mask", "")) / "LICENSE"],
                      "https://raw.githubusercontent.com/beerbottle90/arthur-mask/main/LICENSE"),
        _lisans_metni(k, "Tapu", [depo(k, "tapu") / "LICENSE", tapu_klonu and tapu_klonu / "LICENSE"],
                      "https://raw.githubusercontent.com/beerbottle90/arthurlegal-mcp/master/LICENSE"),
        _lisans_metni(k, "Apache", [en_yeni_paket(al, k["paketler"]["hukuk-burosu"]) / "LICENSE-APACHE-2.0-THIRD-PARTY.txt"]),
    ]
    for dil, onsoz, dosya in LISANS_DOSYALARI:
        metin = (BURASI / "kurulum" / onsoz).read_text(encoding="utf-8")
        for baslik, govde in zip(LISANS_BASLIKLARI[dil], govdeler):
            metin += f"\n\n{'═' * 70}\n{baslik}\n{'═' * 70}\n\n{govde.strip()}\n"
        (hedef / dosya).write_bytes(BOM + metin.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))


REHBER_KIMLIGI = {"hukuk-burosu": "hukuk", "kurumsal": "kurumsal", "adliye": "adliye", "akademisyen": "akademisyen",
                  "profesyonel": "profesyonel", "bireysel": "bireysel"}
KART_BASLIGI = {"tr": {"hukuk-burosu": "Hukuk Bürosu (Law Firm)", "kurumsal": "Kurumsal Asistan (Corporate)",
                       "adliye": "Courthouse (Adliye)", "akademisyen": "Akademisyen (Academician)",
                       "profesyonel": "Profesyonel (Professional)", "bireysel": "Bireysel (Personal)"},
                "en": {"hukuk-burosu": "Law Firm", "kurumsal": "Corporate Assistant", "adliye": "Courthouse",
                       "akademisyen": "Academician", "profesyonel": "Professional", "bireysel": "Personal"},
                "az": {"hukuk-burosu": "Hüquq Bürosu (Law Firm)", "kurumsal": "Korporativ Köməkçi (Corporate)",
                       "adliye": "Courthouse (Məhkəmə)", "akademisyen": "Akademik (Academician)",
                       "profesyonel": "Peşəkar (Professional)", "bireysel": "Fərdi (Personal)"}}
# Talimatın kendisi Claude'a verilir: Azerbaycanca sayfada Türkçe talimat kopyalanır (paketler Türk hukuku içindir).
KOPYALA_DUGMESI = {"tr": "Talimatı kopyala", "en": "Copy instructions", "az": "Təlimatı kopyala"}


def onyukleme_kartlari(profiller, dil: str) -> str:
    """Başlangıç sayfasındaki "talimatı kopyala" kartları, derlemedeki her paket için. Kart data-modul taşır: sayfa,
    kurulumda seçilmeyen paketin kartını gizler (durum.js → moduller)."""
    metinler, dugme = (ortak.ONYUKLEME_EN if dil == "en" else ortak.ONYUKLEME), KOPYALA_DUGMESI[dil]
    return "\n".join(
        f'<div class="kart" data-modul="{p}">\n  <h3>{html.escape(KART_BASLIGI[dil][p])}</h3>\n'
        f'  <textarea id="{REHBER_KIMLIGI[p]}" readonly>{html.escape(metinler[p])}</textarea>\n'
        f'  <button data-hedef="{REHBER_KIMLIGI[p]}">{dugme}</button>\n</div>' for p in profiller)


def logo_svg() -> str:
    """Başlangıç sayfasının logosu: güncel Arthur logosunun yatay biçimi, logoyu çizen tek kaynaktan (varlik/simge.py).
    Yanına ayrıca ARTHURLEGAL etiketi konmaz (A61)."""
    import importlib.util
    tanim = importlib.util.spec_from_file_location("al_simge", BURASI / "varlik" / "simge.py")
    simge = importlib.util.module_from_spec(tanim)
    tanim.loader.exec_module(simge)
    return simge.yatay_svg()


# Başlangıç sayfasının yazı tipi (Inter, SIL Open Font License 1.1): sayfanın yanına kopyalanır, internet gerekmez.
YAZI_DOSYALARI = {"inter-latin.woff2": "inter-latin.woff2", "inter-latin-ext.woff2": "inter-latin-ext.woff2",
                  "OFL.txt": "INTER-OFL.txt"}


def rehber_yaz(hedef: Path, firma_ad: str, icerik: dict, urun: str = ortak.URUN_VARSAYILAN) -> None:
    """Başlangıç rehberi üç dilde: baslangic.html (Türkçe), baslangic-az.html (Azerbaycanca) ve baslangic-en.html
    (İngilizce). Simge her zaman Türkçe sayfayı açar (ortak.rehber_dosyasi); üç sayfa birbirine bayraklı bağlantı verir.
    Derlemedeki her paket için bir kart yazılır; sayfa seçilmeyenleri kendisi gizler. Görünüm arthurlegal.ai'ninkidir:
    Inter yazı tipi ve logo sayfanın yanında durur, sayfa çevrimdışı açılır (T086)."""
    import kur
    (hedef / "rehber").mkdir(parents=True, exist_ok=True)
    for kaynak, ad in YAZI_DOSYALARI.items():
        shutil.copy2(BURASI / "kurulum" / "yazi" / kaynak, hedef / "rehber" / ad)
    logo = logo_svg()
    # Paket bilgisi olmayan içerik (eski derleme biçimi) iki avukat paketini gösterir.
    profiller = [p for p in ortak.PAKETLER if p in icerik.get("paketler", {})] or ["hukuk-burosu", "kurumsal"]
    for sablon_adi, sayfa, dil in (("rehber.html", "baslangic.html", "tr"), ("rehber-en.html", "baslangic-en.html", "en"),
                                   ("rehber-az.html", "baslangic-az.html", "az")):
        sablon = (BURASI / "kurulum" / sablon_adi).read_text(encoding="utf-8")
        degerler = {
            "{{LOGO}}": logo,
            "{{URUN}}": html.escape(urun),
            "{{FIRMA_SATIRI}}": html.escape(firma_ad) + " · " if firma_ad else "",
            "{{SURUM}}": icerik["surum"],
            "{{ONYUKLEME_KARTLARI}}": onyukleme_kartlari(profiller, dil),
            "{{KALDIR}}": html.escape(kur._kaldir_adi(urun, dil)),  # macOS'taki kaldırma uygulamasının adı
        }
        for anahtar, deger in degerler.items():
            sablon = sablon.replace(anahtar, deger)
        (hedef / "rehber" / sayfa).write_text(sablon, encoding="utf-8")


def zip_yap(kaynak: Path, hedef: Path) -> None:
    """Aynı içerik aynı sha256'yı verir (sabit tarih, sıralı giriş)."""
    with zipfile.ZipFile(hedef, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for y in sorted(p for p in kaynak.rglob("*") if p.is_file()):
            bilgi = zipfile.ZipInfo(y.relative_to(kaynak).as_posix(), (2026, 1, 1, 0, 0, 0))
            bilgi.compress_type = zipfile.ZIP_DEFLATED
            bilgi.external_attr = 0o644 << 16
            z.writestr(bilgi, y.read_bytes())


# Zip yolu, Windows 11 Akıllı Uygulama Denetimi açık bilgisayarlar içindir. Denetim internetten gelen .cmd dosyasını
# engeller ve Gezgin internet işaretini zipten çıkan dosyalara taşır; bu yüzden işaret ayıklamadan önce kaldırılır.
ZIP_BENIOKU = (
    "Arthur kurulumu (zip)\r\n\r\n"
    "Bu zip, kurulum dosyası (.exe) Windows tarafından engellendiğinde kullanılır: Windows 11'de\r\n"
    "Akıllı Uygulama Denetimi açıksa \"Yine de çalıştır\" düğmesi çıkmaz ya da \"Hata 4551\" görünür.\r\n\r\n"
    "1. Ayıklamadan önce zip dosyasına sağ tıklayın, Özellikler'i açın. Genel sekmesinin altında\r\n"
    "   \"Bu dosya başka bir bilgisayardan geldi...\" yazıyorsa Engellemeyi Kaldır kutusunu işaretleyip\r\n"
    "   Tamam'a tıklayın.\r\n"
    "2. Zip dosyasına sağ tıklayın, Tümünü Ayıkla... ve Ayıkla'yı seçin (zip içinden çalıştırmayın).\r\n"
    "3. Açılan klasörde KUR dosyasına (Windows Komut Dosyası) çift tıklayın. Yönetici yetkisi gerekmez.\r\n"
    "   Siyah pencere modülleri sorar: kurmak istediklerinizin numaralarını virgülle yazıp Enter'a basın\r\n"
    "   (ör. hâkim ve kalem için Courthouse ve Tapu: 3,7). Sonra yapay zekâ uygulamasını sorar:\r\n"
    "   Claude Desktop, ChatGPT ya da ikisi (numarayı yazıp Enter'a basın).\r\n"
    "4. Kurulum bitince masaüstündeki Arthur simgesine (Courthouse ya da Akademisyen seçtiyseniz\r\n"
    "   onların simgesine) çift tıklayın; seçtiğiniz uygulama (Claude Desktop ya da ChatGPT) açılır,\r\n"
    "   sorunuzu yazın.\r\n\r\n"
    "Bu dosyayı zip'i ayıkladıktan sonra okuyorsanız ve KUR engellenirse: ayıklanan klasörü silin,\r\n"
    "1. adımı yapın ve zip'i yeniden ayıklayın.\r\n\r\n"
    "Bu yolla ArthurMask kurulmaz: müvekkil belgesi maskeleme ve UYAP bağlantısı çalışmaz.\r\n"
    "Arthur paketleri, araştırma araçları ve Tapu çalışır.\r\n\r\n"
    "Kaldırmak için: %LOCALAPPDATA%\\Programs\\ArthurLegal\\KALDIR.cmd\r\n"
    "English: README.txt · Azərbaycanca: OXU.txt\r\n"
)
ZIP_README = (
    "Arthur setup (zip)\r\n\r\n"
    "Use this zip when Windows blocks the installer (.exe): on Windows 11 with Smart App Control on,\r\n"
    "there is no \"Run anyway\" button, or \"Error 4551\" appears.\r\n\r\n"
    "1. Before extracting, right-click the zip file and open Properties. If the General tab says\r\n"
    "   \"This file came from another computer...\", tick Unblock and click OK.\r\n"
    "2. Right-click the zip file, choose Extract All... and then Extract (do not run it from inside the zip).\r\n"
    "3. In the folder that opens, double-click KUR (Windows Command Script). No administrator rights are needed.\r\n"
    "   The black window asks for the modules: type the numbers of the ones you want, separated by commas,\r\n"
    "   and press Enter (e.g. Courthouse and Tapu for judges and court clerks: 3,7). Then it asks for the\r\n"
    "   AI app: Claude Desktop, ChatGPT or both (type the number and press Enter).\r\n"
    "4. When setup finishes, double-click the Arthur icon on the desktop (or the Courthouse or\r\n"
    "   Academician icon if you chose those); the app you chose (Claude Desktop or ChatGPT) opens, type\r\n"
    "   your question.\r\n\r\n"
    "If you are reading this after extracting the zip and KUR is blocked: delete the extracted folder,\r\n"
    "do step 1 and extract the zip again.\r\n\r\n"
    "ArthurMask is not installed this way: client-document masking and the UYAP bridge do not work.\r\n"
    "The Arthur packages, the research tools and Tapu work.\r\n\r\n"
    "To uninstall: %LOCALAPPDATA%\\Programs\\ArthurLegal\\KALDIR.cmd\r\n"
    "Türkçe: BENIOKU.txt · Azərbaycanca: OXU.txt\r\n"
)
# Azerbaycanca karşılığı (OXU.txt). Windows'un kendi düğme ve menü adları İngilizce karşılıklarıyla birlikte yazılır:
# Azerbaycanlı kullanıcının Windows'u çoğunlukla başka bir dildedir.
ZIP_OXU = (
    "Arthur quraşdırması (zip)\r\n\r\n"
    "Bu zip quraşdırma faylı (.exe) Windows tərəfindən bloklananda istifadə olunur: Windows 11-də\r\n"
    "Smart App Control (Ağıllı Tətbiq Nəzarəti) aktivdirsə, \"Run anyway\" (Yenə də işə sal) düyməsi çıxmır\r\n"
    "və ya \"Error 4551\" görünür.\r\n\r\n"
    "1. Arxivdən çıxarmazdan əvvəl zip faylına sağ klikləyib Properties (Xüsusiyyətlər) pəncərəsini açın.\r\n"
    "   General (Ümumi) vərəqinin aşağısında \"This file came from another computer...\" yazılıbsa,\r\n"
    "   Unblock (Bloku götür) xanasını işarələyib OK düyməsinə klikləyin.\r\n"
    "2. Zip faylına sağ klikləyin, Extract All... (Hamısını çıxar...), sonra Extract (Çıxar) seçin\r\n"
    "   (faylı zip-in içindən işə salmayın).\r\n"
    "3. Açılan qovluqda KUR faylına (Windows Command Script) iki dəfə klikləyin. Administrator hüquqları\r\n"
    "   tələb olunmur. Qara pəncərə modulları soruşur: quraşdırmaq istədiklərinizin nömrələrini vergüllə\r\n"
    "   yazıb Enter düyməsini basın (məs. hakim və məhkəmə dəftərxanası üçün Courthouse və Tapu: 3,7).\r\n"
    "   Sonra süni intellekt tətbiqini soruşur: Claude Desktop, ChatGPT və ya hər ikisi (nömrəni yazıb\r\n"
    "   Enter düyməsini basın).\r\n"
    "4. Quraşdırma bitəndə iş masasındakı Arthur nişanına (Courthouse və ya Akademik seçmisinizsə,\r\n"
    "   onların nişanına) iki dəfə klikləyin; seçdiyiniz tətbiq (Claude Desktop və ya ChatGPT) açılır,\r\n"
    "   sualınızı yazın.\r\n\r\n"
    "Bu faylı zip-i çıxardıqdan sonra oxuyursunuzsa və KUR bloklanırsa: çıxarılmış qovluğu silin,\r\n"
    "1-ci addımı yerinə yetirin və zip-i yenidən çıxarın.\r\n\r\n"
    "Bu yolla ArthurMask quraşdırılmır: müvəkkil sənədlərinin maskalanması və UYAP bağlantısı işləmir.\r\n"
    "Arthur paketləri, araşdırma alətləri və Tapu işləyir.\r\n\r\n"
    "Silmək üçün: %LOCALAPPDATA%\\Programs\\ArthurLegal\\KALDIR.cmd\r\n"
    "Türkçe: BENIOKU.txt · English: README.txt\r\n"
)


def varlik_uret() -> None:
    """Logo görselleri: simge, afiş ve sihirbaz (varlik/gorseller.py)."""
    sonuc = subprocess.run([sys.executable, str(BURASI / "varlik" / "gorseller.py")], capture_output=True, text=True,
                           encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if sonuc.returncode:
        sys.exit(f"Görseller üretilemedi:\n{sonuc.stdout}{sonuc.stderr}")


def iscc_bul() -> Path:
    adaylar = [Path(os.environ.get(v, "")) / "Inno Setup 6" / "ISCC.exe" for v in ("ProgramFiles(x86)", "ProgramFiles")]
    adaylar.insert(0, Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Inno Setup 6" / "ISCC.exe")
    bulunan = next((a for a in adaylar if a.exists()), None) or (shutil.which("ISCC") and Path(shutil.which("ISCC")))
    if not bulunan:
        sys.exit("Inno Setup 6 bulunamadı: winget install -e --id JRSoftware.InnoSetup --scope user")
    return bulunan


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="ArthurLegal kurulum dosyasını derler")
    ap.add_argument("--firma", help="büro kodu (firma/<kod>/firma.json)")
    ap.add_argument("--exe-yok", action="store_true")
    ap.add_argument("--calisma-agaci", action="store_true", help="commitlenmemiş değişiklikleri de al")
    args = ap.parse_args(argv)
    global CALISMA_AGACI
    CALISMA_AGACI = args.calisma_agaci
    k = kaynaklar()
    if len(bytes.fromhex(k.get("yayin_anahtari") or "")) != 32:
        sys.exit("Yayın anahtarı yok: önce  python yayin/yayinla.py --anahtar-uret")
    if k.get("kasa_anahtari") and len(bytes.fromhex(k["kasa_anahtari"])) != 32:
        sys.exit("kaynaklar.json → kasa_anahtari geçersiz: 64 onaltılık karakter olmalı.")
    if not k.get("kasa_anahtari"):
        print("  Uyarı: kasa anahtarı yok; günlük anahtar kaybolursa kurulumlar güncelleme alamaz"
              " (python yayin/yayinla.py --kasa-anahtari-uret).")
    iss = BURASI / "kurulum" / "ArthurLegal.iss"
    if not iss.read_bytes().startswith(BOM):
        sys.exit(f"{iss.name} UTF-8 BOM olmadan kaydedilmiş; Türkçe karakterler bozulur. BOM ile yeniden kaydedin.")
    isl = iss.with_name("Azerbaijani.isl")  # Azerbaycanca iletiler Inno Setup'la gelmez; betiğin yanında durur
    if not isl.read_bytes().startswith(BOM):
        sys.exit(f"{isl.name} UTF-8 BOM olmadan kaydedilmiş; Azerbaycanca harfler bozulur. BOM ile yeniden kaydedin.")

    surum = k["surum"]
    ad = "ArthurLegal-Kurulum" + (f"-{ortak.json_oku(BURASI / 'firma' / args.firma / 'firma.json').get('kurulum_adi', args.firma)}" if args.firma else "")
    hazirlik = CIKTI / f"hazirlik-{args.firma or 'genel'}"
    shutil.rmtree(hazirlik, ignore_errors=True)
    hazirlik.mkdir(parents=True)
    print(f"ArthurLegal yerel kurulum {surum} derleniyor → {ad}.exe")

    python_hazirla(k, hazirlik / "runtime")
    kopyala(BURASI / "bin", hazirlik / "bin", lambda g: g.endswith(".py"))
    varlik_uret()
    for ad_varlik in ("arthurlegal.ico", "rehber-banner.png"):
        shutil.copy2(BURASI / "varlik" / ad_varlik, hazirlik / "bin" / ad_varlik)
    icerik = paket_hazirla(k, hazirlik / "surumler" / surum)
    firma = firma_hazirla(args.firma, hazirlik / "firma") if args.firma else {}
    # Büroya özel kurulumda ürün adı ve simge büronun markasından: kısayollar, Başlat menüsü, başlangıç
    # sayfası ve programlar listesi. Kurulumdan sonra kur.py aynı adı kurulu büro katmanından okur.
    urun = ortak.urun_adi(BURASI / "firma" / args.firma) if args.firma else ortak.URUN_VARSAYILAN
    simge = buro_simgesi(BURASI / "firma" / args.firma, hazirlik / "bin") if args.firma else ""
    if simge:
        print(f"  büro simgesi: firma/{args.firma}/marka/simge.ico → bin/{simge}")
    if urun != ortak.URUN_VARSAYILAN:
        print(f"  ürün adı: {urun} (kısayollar, Başlat menüsü, başlangıç sayfası, programlar listesi)")
    rehber_yaz(hazirlik, firma.get("ad", ""), icerik, urun)
    # Başlangıç sayfasının tek görseli masanın açılış ekranı; başlıktaki simge sayfanın içinde (SVG).
    shutil.copy2(BURASI / "varlik" / "rehber-masa.png", hazirlik / "rehber" / "masa.png")
    lisans_yaz(k, hazirlik)
    ayar = {"manifest_url": f"https://github.com/{k['yayin_deposu']}/releases/latest/download/arthurlegal-manifest.json",
            "yedek_depo": k["yayin_deposu"], "kanal": k.get("kanal", "kararli"),
            "uzak_mcp": k["uzak_mcp"], "yayin_anahtari": k["yayin_anahtari"]}
    if k.get("dagitim_deposu"):  # private dağıtım: indirme GitHub API'siyle, gömülü salt okunur jetonla
        ayar.update(dagitim_deposu=k["dagitim_deposu"], jeton=k.get("istemci_jetonu", ""), manifest_url="")
        if not k.get("istemci_jetonu"):
            print("  Uyarı: private dağıtım seçili ama istemci jetonu yok; kurulumlar güncelleme alamaz.")
    if simge:
        ayar["simge"] = simge  # kur.py kısayollara bu simgeyi koyar
    ortak.json_yaz(hazirlik / "ayar.json", ayar)

    # Yedek kurulum yolu: Akıllı Uygulama Denetimi açık bilgisayarlarda imzasız kurulum motoru
    # engellenir, PSF imzalı python.exe engellenmez. Aynı içerik, motor yerine Python.
    (hazirlik / "KUR.cmd").write_text(
        '@echo off\r\nchcp 65001 >nul\r\nset PYTHONIOENCODING=utf-8\r\ntitle Arthur setup / kurulumu\r\n'
        'echo Arthur is being installed, please wait... / Arthur kuruluyor, lutfen bekleyin...\r\necho.\r\n'
        '"%~dp0runtime\\python.exe" -B "%~dp0bin\\al.py" kur --zip-kurulum\r\necho.\r\npause\r\n', encoding="ascii")
    (hazirlik / "BENIOKU.txt").write_text(ZIP_BENIOKU, encoding="utf-8-sig")
    (hazirlik / "README.txt").write_text(ZIP_README, encoding="utf-8-sig")
    (hazirlik / "OXU.txt").write_text(ZIP_OXU, encoding="utf-8-sig")
    kurulum_zip = CIKTI / f"{ad}.zip"
    zip_yap(hazirlik, kurulum_zip)
    print(f"  yedek kurulum: {kurulum_zip.name} ({kurulum_zip.stat().st_size // (1024 * 1024)} MB)")

    zip_adi = f"arthurlegal-paket-{surum}.zip"
    zip_yap(hazirlik / "surumler" / surum, CIKTI / zip_adi)
    mask = mask_bilgisi(k)
    ortak.json_yaz(CIKTI / "derleme.json", {
        "surum": surum, "icerik": {"paketler": icerik["paketler"], "bilesenler": icerik["bilesenler"]},
        "yenilikler": icerik.get("yenilikler") or {},
        "kaynak": icerik["kaynak"], "mask": mask, "mask_macos": mask_bilgisi(k, "mask_macos"),
        "anahtarlar": icerik["anahtarlar"],
        # yayinla.py yalnız bu derlemenin kurulum dosyalarını yükler: özetler burada (exe ISCC'den sonra eklenir)
        "kurulum": {kurulum_zip.name: sha256(kurulum_zip)},
        "paket": {"dosya": zip_adi, "sha256": sha256(CIKTI / zip_adi), "boyut": (CIKTI / zip_adi).stat().st_size}})
    print(f"  paket: {zip_adi} ({(CIKTI / zip_adi).stat().st_size // 1024} KB)")

    if not args.exe_yok:
        # Kod imzalama (isteğe bağlı): signtool komutu, imzalanacak dosya yerine $f, tırnak yerine $q.
        # Ör. Azure Trusted Signing: signtool sign /fd SHA256 /tr http://timestamp.acs.microsoft.com /td SHA256
        #     /dlib <Azure.CodeSigning.Dlib.dll> /dmdf <metadata.json> $f
        imza = os.environ.get("ARTHURLEGAL_IMZA_KOMUTU") or k.get("imzalama", {}).get("komut")
        imza_args = [f"/Simzaci={imza}", "/DImzali=1"] if imza else []
        if not imza:
            print("  Uyarı: kod imzası yok. Windows 11 Akıllı Uygulama Denetimi açık bilgisayarlarda kurulum çalışmaz;"
                  " SmartScreen 'Yine de çalıştır' ister (README: Kod imzalama).")
        r = subprocess.run([str(iscc_bul()), f"/DKaynak={hazirlik}", f"/DSurum={surum}", f"/DFirmaAd={firma.get('ad', '')}",
                            f"/DUrunAd={urun}", f"/DSimge={simge or 'arthurlegal.ico'}",
                            f"/DCiktiDizini={CIKTI}", f"/DCiktiAdi={ad}", f"/DMaskUrl={mask['url']}",
                            f"/DMaskSha={mask['sha256']}", f"/DVarlik={BURASI / 'varlik'}",
                            # Modül ekranı yalnız bu derlemedeki paketleri ve bileşenleri gösterir.
                            f"/DPaketler={','.join(p for p in ortak.PAKETLER if p in icerik['paketler'])}",
                            f"/DTapuVar={1 if icerik['bilesenler'].get('tapu') else 0}",
                            f"/DUyapVar={1 if icerik['bilesenler'].get('uyap') else 0}", *imza_args, "/Qp", str(iss)])
        if r.returncode:
            sys.exit(f"ISCC hata verdi ({r.returncode})")
        exe = CIKTI / f"{ad}.exe"
        derleme = ortak.json_oku(CIKTI / "derleme.json")
        derleme["kurulum"] = {**derleme.get("kurulum", {}), exe.name: sha256(exe)}
        ortak.json_yaz(CIKTI / "derleme.json", derleme)
        print(f"  kurulum: {exe} ({exe.stat().st_size // (1024 * 1024)} MB, sha256 {sha256(exe)[:16]}…)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
