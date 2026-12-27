"""Arthur sessiz güncelleyici.

Oturum açılışında (HKCU Run) ve yerel sunucu açıkken 6 saatte bir çalışır:
1. En son GitHub Release'teki arthurlegal-manifest.json ve .sig indirilir; imza güvenilen
   anahtarlardan biriyle (Ed25519: günlük yayın anahtarı ya da kasadaki yedek; liste çalışan
   paketten, ortak.guvenilen_anahtarlar) doğrulanmadan hiçbir şey kurulmaz.
2. Manifest'teki paket sürümü etkin sürümden yeniyse zip indirilir, sha256 doğrulanır, yeni
   bir surumler\\<sürüm> klasörüne açılır ve aktif.txt tek adımda değiştirilir. Çalışan
   sunucular eski klasörle devam eder; yeni sürüm Claude Desktop'ın bir sonraki açılışında
   devreye girer. Bir önceki sürüm geri dönüş için saklanır; daha eskiler yalnız uygulama
   kapalıyken silinir (eski_surumleri_sil). Yerel derlemeyle kurulmuş, pakette olmayan UYAP
   köprüsü yeni sürüme kopyalanır.
3. ArthurMask kurulu sürümden yeniyse (≈1 GB) arka planda indirilir, Claude Desktop kapalıyken
   sessiz kurulur. Açık asistan ya da açık ArthurMask yüzünden kurulamazsa (Windows) indirilen dosya, imzalı
   manifestteki özetiyle veri\\mask-bekleyen.json'a yazılır ve tek bir bekçi başlar (--mask-bekle, T027): dakikada bir
   bakar, seçilen asistanlar ve ArthurMask kapanınca özeti yeniden doğrulayıp kurar, en çok 12 saat bekler; hiçbir
   uygulamayı kapatmaz, kalıcı başlangıç kaydı eklemez. Her çalıştırma önce bekleyen dosyayı dener (ağ beklemeden). Windows 11 Akıllı Uygulama Denetimi açıksa indirilmez: imzasız kurulum orada hiç çalışmaz.
   Kurulu değilse yalnız kurulumda seçildiyse (ortak.moduller) indirilir.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from urllib.parse import urljoin, urlparse

import ed25519
import ortak


class GuncellemeHatasi(Exception):
    pass


def _dogrula(ham: bytes, imza_metni: bytes, ayar: dict) -> dict:
    anahtarlar = ortak.guvenilen_anahtarlar(ayar)
    if not anahtarlar:
        raise GuncellemeHatasi("kurulumda yayın anahtarı yok")
    imza = bytes.fromhex(imza_metni.decode("ascii").strip())
    if not any(ed25519.verify(bytes.fromhex(a), ham, imza) for a in anahtarlar):
        raise GuncellemeHatasi("manifest imzası geçersiz; güncelleme reddedildi")
    return json.loads(ham.decode("utf-8"))


def _api_basliklari(ayar: dict, tur="application/vnd.github+json") -> dict:
    basliklar = {"Accept": tur, "X-GitHub-Api-Version": "2022-11-28"}
    if ayar.get("jeton"):
        basliklar["Authorization"] = "Bearer " + ayar["jeton"]
    return basliklar


def manifest_getir(ayar: dict):
    """(manifest, indirici) döndürür; yayın yoksa (None, None). indirici(dosya_adı, hedef) -> sha256.

    Dağıtım private depodan yapılır: varlıklar GitHub API'sinden, kurulumdaki salt okunur jetonla
    indirilir. manifest_url verilmişse (yerel sunucu, testler) düz HTTP yolu kullanılır.
    """
    depo = ayar.get("dagitim_deposu")
    if depo:
        if not ayar.get("jeton"):
            return None, None  # güncelleme kanalı yapılandırılmamış
        taban_api = ayar.get("api_tabani") or "https://api.github.com"
        yayinlar = json.loads(ortak.indir(f"{taban_api}/repos/{depo}/releases?per_page=10",
                                          zaman=30, basliklar=_api_basliklari(ayar)).decode("utf-8"))
        beta = ayar.get("kanal") == "beta"
        for yayin in yayinlar:
            if yayin.get("draft") or (yayin.get("prerelease") and not beta):
                continue
            varliklar = {a["name"]: a for a in yayin.get("assets", [])}
            if "arthurlegal-manifest.json" not in varliklar or "arthurlegal-manifest.sig" not in varliklar:
                continue

            def indirici(dosya, hedef=None, varliklar=varliklar):
                if dosya not in varliklar:
                    raise GuncellemeHatasi(f"yayında yok: {dosya}")
                return ortak.indir(varliklar[dosya]["url"], hedef, zaman=180,
                                   basliklar=_api_basliklari(ayar, "application/octet-stream"))

            manifest = _dogrula(indirici("arthurlegal-manifest.json"), indirici("arthurlegal-manifest.sig"), ayar)
            return manifest, indirici
        return None, None

    url = ayar.get("manifest_url")
    if not url:
        return None, None
    try:
        ham = ortak.indir(url, zaman=30)
    except urllib.error.HTTPError as e:
        if e.code != 404 or not ayar.get("yedek_depo"):
            raise
        # En son yayın manifest taşımıyorsa (ör. yalnız sürüm notu) taşıyan en yeni yayın aranır.
        taban_api = ayar.get("api_tabani") or "https://api.github.com"
        yayinlar = json.loads(ortak.indir(f"{taban_api}/repos/{ayar['yedek_depo']}/releases?per_page=10", zaman=30,
                                          basliklar=_api_basliklari(ayar)).decode("utf-8"))
        beta = ayar.get("kanal") == "beta"
        url = next((a["browser_download_url"] for y in yayinlar
                    if not y.get("draft") and (beta or not y.get("prerelease"))
                    for a in y.get("assets", []) if a.get("name") == "arthurlegal-manifest.json"), None)
        if not url:
            return None, None
        ham = ortak.indir(url, zaman=30)
    manifest = _dogrula(ham, ortak.indir(url[: -len(".json")] + ".sig", zaman=30), ayar)
    taban = manifest.get("taban") or url.rsplit("/", 1)[0] + "/"

    def indirici(dosya, hedef=None):
        return ortak.indir(urljoin(taban, dosya), hedef, zaman=180)

    return manifest, indirici


def _guvenli_ac(zip_yolu: Path, hedef: Path) -> None:
    with zipfile.ZipFile(zip_yolu) as z:
        for ad in z.namelist():
            yol = (hedef / ad).resolve()
            if not str(yol).startswith(str(hedef.resolve())) or ad.startswith(("/", "\\")):
                raise GuncellemeHatasi(f"zip içinde geçersiz yol: {ad}")
        z.extractall(hedef)


# Yerel derlemeyle kurulup genel pakette bulunmayan bileşenler (UYAP köprüsü) güncellemede yeni sürüme kopyalanır:
# GitHub'daki paket UYAP içermez; köprüsü olmayan sürümde Claude Desktop kaydı UYAP bağlantısını siler
# (claude_ayari.kaydet). Paket kendi köprüsünü getiriyorsa (büro derlemesi) eskisi taşınmaz.
YEREL_BILESENLER = ("uyap",)


def yerel_bilesenleri_tasi(eski: Path, yeni: Path) -> list:
    tasinan = []
    for ad in YEREL_BILESENLER:
        if (eski / ad / "server.py").exists() and not (yeni / ad).exists():
            shutil.copytree(eski / ad, yeni / ad, ignore=shutil.ignore_patterns("__pycache__"))
            tasinan.append(ad)
    return tasinan


def paket_guncelle(manifest: dict, indirici) -> bool:
    yeni, etkin = manifest["surum"], ortak.aktif() or (ortak.surumler() or ["0"])[-1]
    if ortak.surum_demeti(yeni) <= ortak.surum_demeti(etkin):
        return False
    p = manifest["paket"]
    indirilen = ortak.VERI / "indirilen" / p["dosya"]
    sha = indirici(p["dosya"], indirilen)
    if sha != p["sha256"]:
        indirilen.unlink(missing_ok=True)
        raise GuncellemeHatasi(f"paket sha256 uyuşmadı ({p['dosya']})")
    surumler = ortak.KOK / "surumler"
    gecici = surumler / f"{yeni}.yeni"
    shutil.rmtree(gecici, ignore_errors=True)
    _guvenli_ac(indirilen, gecici)
    if (gecici / "surum.txt").read_text(encoding="utf-8").strip() != yeni or not (gecici / "istemci" / "arthurlegal_sunucu.py").exists():
        shutil.rmtree(gecici, ignore_errors=True)
        raise GuncellemeHatasi("paket içeriği beklenen sürümle uyuşmuyor")
    tasinan = yerel_bilesenleri_tasi(surumler / etkin, gecici)
    shutil.rmtree(surumler / yeni, ignore_errors=True)
    os.replace(gecici, surumler / yeni)
    ortak.aktif_yaz(yeni)
    indirilen.unlink(missing_ok=True)
    ortak.gunluk("guncelle", f"paket {etkin} -> {yeni}" + (f"; yerel bileşen taşındı: {', '.join(tasinan)}" if tasinan else ""))
    return True


def eski_surumleri_sil(acik=None) -> list:
    """Etkin sürüm ve bir öncekinden eski sürüm klasörlerini siler (etkin + bir önceki kalır); silinenleri döndürür.

    Seçilen uygulama (Claude Desktop, ChatGPT) açıkken hiçbir klasör silinmez. Açık uygulamanın sunucuları
    başlatıldıkları sürüm klasöründen okumayı sürdürür: paketin varlığı her talimat çağrısında diskten denetlenir,
    masanın görünümleri ilk istekte okunur. Uygulama iki güncelleme boyunca hiç kapanmadıysa "iki önceki" klasör çalışan
    sunucunun klasörüdür; silinince sunucu yaşar ama paketini bulamaz ("Bu kurulumda paket yok", 3.4.0'a kadar).
    Silme, uygulamanın kapalı olduğu ilk denetime kalır (çoğunlukla oturum açılışındaki denetim). ``acik`` testler
    içindir; verilmezse ortak.asistan_calisiyor sorulur (emin olunamıyorsa açık sayar).

    Aynı anda, açık bir sunucu için paketleri geri konmuş klasörler de silinir (kur.calisan_sunucuyu_onar; işaret
    dosyası taşırlar ve istemci kodu taşımadıkları için sürüm sayılmazlar). İşareti olmayan klasöre dokunulmaz:
    kurulumun o sırada dosya kopyaladığı yeni bir sürüm klasörü olabilir."""
    etkin, kok = ortak.aktif(), ortak.KOK / "surumler"
    gecerli = ortak.surumler()
    fazla = [s for s in gecerli[:-2] if s != etkin]
    fazla += sorted(k.name for k in (kok.iterdir() if kok.is_dir() else [])
                    if k.is_dir() and k.name not in gecerli and (k / ortak.GECICI_PAKET_ISARETI).exists())
    if not fazla or (ortak.asistan_calisiyor() if acik is None else acik):
        return []
    for eski in fazla:
        shutil.rmtree(kok / eski, ignore_errors=True)
    ortak.gunluk("guncelle", "eski sürüm klasörleri silindi: " + ", ".join(fazla))
    return fazla


def mask_mac_engeli() -> str:
    """ArthurMask'in Mac sürümü Apple Silicon ve macOS 14 (Sonoma) ister. Uymuyorsa nedeni, uyuyorsa boş."""
    arm = subprocess.run(["sysctl", "-n", "hw.optional.arm64"], capture_output=True, text=True).stdout.strip() == "1"
    if not arm:
        return "ArthurMask Mac'te yalnız Apple Silicon'da çalışır"
    import platform
    try:
        ana = int((platform.mac_ver()[0] or "0").split(".")[0])
    except ValueError:
        ana = 0
    return "" if ana >= 14 else "ArthurMask Mac'te macOS 14 (Sonoma) ya da sonrasını ister"


def mac_mask_kur(manifest: dict) -> str:
    """macOS: ArthurMask'i ilk kez kurar (kurulumda seçildiyse; Apple Silicon ve macOS 14'te). Disk görüntüsü
    indirilir, sha256'sı imzalı manifestteki değerle (mask_macos) doğrulanır, uygulama Uygulamalar klasörüne kopyalanır
    (yazılamıyorsa ~/Applications) ve ArthurMask'in kendi aracıyla Claude Desktop'a kaydedilir. Kurulu ArthurMask
    güncellemesini kendisi yapar; buraya karışılmaz. Bu yolla indirilen dosya karantina işareti taşımaz."""
    kurulu = ortak.mask_surumu()
    if kurulu:
        return f"mask: kurulu ({kurulu}); ArthurMask Mac'te güncellemesini kendisi yapar"
    if "mask" not in ortak.moduller():
        return "mask: kurulumda seçilmedi"
    engel = mask_mac_engeli()
    if engel:
        return f"mask: {engel}"
    m = manifest.get("mask_macos")
    if not m:
        return "mask: manifest'te macOS sürümü yok"
    dmg = ortak.VERI / "indirilen" / f"ArthurMask-Kurulum-{m['surum']}.dmg"
    if not (dmg.exists() and ortak.sha256_dosya(dmg) == m["sha256"]):
        if ortak.indir(m["url"], dmg, zaman=120) != m["sha256"]:
            dmg.unlink(missing_ok=True)
            raise GuncellemeHatasi("ArthurMask (macOS) sha256 uyuşmadı")
    import tempfile
    nokta = Path(tempfile.mkdtemp(prefix="arthurmask-"))
    subprocess.run(["hdiutil", "attach", "-nobrowse", "-readonly", "-noautoopen", "-mountpoint", str(nokta), str(dmg)],
                   check=True, capture_output=True, timeout=600)
    try:
        kok = Path("/Applications") if os.access("/Applications", os.W_OK) else Path.home() / "Applications"
        kok.mkdir(parents=True, exist_ok=True)
        # Mask 1.1.3 ve sonrası paketi "ArthurMask.app" adıyla taşır; 1.1.2 ve öncesi ayrı yazılmış eski adla.
        kaynak = next((nokta / ad for ad in ortak.MASK_UYGULAMA_ADLARI if (nokta / ad).is_dir()),
                      nokta / ortak.MASK_UYGULAMA_ADLARI[0])
        hedef = kok / kaynak.name
        subprocess.run(["ditto", str(kaynak), str(hedef)], check=True, capture_output=True, timeout=1800)
    finally:
        subprocess.run(["hdiutil", "detach", str(nokta), "-force"], capture_output=True, timeout=300)
        shutil.rmtree(nokta, ignore_errors=True)
    subprocess.run(["xattr", "-dr", "com.apple.quarantine", str(hedef)], capture_output=True, timeout=300)
    py = hedef / "Contents" / "Resources" / "runtime" / "bin" / "python3"
    # ArthurMask'in kendi kurulumunun yaptığı gibi (modülü derlenmiş olduğundan -m ile değil, -c ile çağrılır).
    kayit = subprocess.run([str(py), "-I", "-B", "-c", "import sys; from arthur_mask.claude_ayari import main; "
                            "sys.exit(main(['kaydet']))"], capture_output=True, text=True, timeout=300)
    if kayit.returncode and kayit.stderr.strip():  # 1: zaten kayıtlı (değişen dosya yok)
        ortak.gunluk("guncelle", f"ArthurMask Claude kaydı {kayit.returncode}: {kayit.stderr.strip()[-300:]}")
    dmg.unlink(missing_ok=True)
    ortak.gunluk("guncelle", f"ArthurMask (macOS) {m['surum']} kuruldu: {hedef}")
    import mac
    # ChatGPT seçildiyse arthur-mask girdisini ChatGPT ayarına kur --kaydet yazar (codex_ayari; güncelleme sonunda).
    uyg = {"claude": ("Claude Desktop'tan", "Claude Desktop", "Claude Desktop-dan"),
           "chatgpt": ("ChatGPT'den", "ChatGPT", "ChatGPT-dən"),
           "ikisi": ("Claude Desktop'tan ve ChatGPT'den", "Claude Desktop and ChatGPT", "Claude Desktop-dan və ChatGPT-dən")
           }[ortak.asistan_anahtari()]
    mac.bildirim("ArthurMask", ortak.metin(
        f"ArthurMask kuruldu. {uyg[0]} Cmd+Q ile çıkıp yeniden açın; araçları o zaman görünür.",
        f"ArthurMask is installed. Quit {uyg[1]} with Cmd+Q and open it again to see its tools.",
        f"ArthurMask quraşdırıldı. {uyg[2]} Cmd+Q ilə çıxıb yenidən açın; alətləri onda görünəcək."))
    return f"mask: {m['surum']} kuruldu"


def mask_guncelle(manifest: dict) -> str:
    if ortak.MAC:
        return mac_mask_kur(manifest)
    m = manifest.get("mask")
    if not m:
        return "mask: manifest'te yok"
    kurulu = ortak.mask_surumu()
    if kurulu and ortak.surum_demeti(kurulu) >= ortak.surum_demeti(m["surum"]):
        return f"mask: güncel ({kurulu})"
    if not kurulu and "mask" not in ortak.moduller():
        # Kurulumda seçilmedi: kurulu değilse indirilmez. Kendi kurulumuyla eklenmiş bir ArthurMask ise güncellenir.
        return "mask: kurulumda seçilmedi"
    if ortak.akilli_denetim_acik() and not m.get("imzali"):
        # Denetim imzasız kurulumu engeller: ~1 GB boşuna iner ve her denetimde engellenen kurulum yeni bir Windows
        # uyarısı gösterirdi (zip yoluyla kurulan bilgisayarlar). Denetim kapatılırsa ya da ArthurMask kurulumu
        # imzalanırsa (manifest: mask.imzali) bir sonraki denetimde iner. Önceki denemeden kalan dosya silinir.
        for eski in (ortak.VERI / "indirilen").glob("ArthurMask-Kurulum-*.exe*"):
            eski.unlink(missing_ok=True)
        return "mask: Akıllı Uygulama Denetimi açık, ArthurMask bu bilgisayarda kurulamaz"
    exe = ortak.VERI / "indirilen" / f"ArthurMask-Kurulum-{m['surum']}.exe"
    if not (exe.exists() and ortak.sha256_dosya(exe) == m["sha256"]):
        if ortak.indir(m["url"], exe, zaman=120) != m["sha256"]:
            exe.unlink(missing_ok=True)
            raise GuncellemeHatasi("ArthurMask sha256 uyuşmadı")
    if ortak.asistan_calisiyor() or ortak.mask_calisiyor():
        # Açık uygulama ArthurMask köprüsünü kullanıyor olabilir (Claude ya da ChatGPT); ArthurMask'in kurulumu kendi
        # süreçlerini kapatır. Kapatmayız: dosya bekleyen olarak yazılır, bekçi kapanınca kurar (T027).
        _bekleyen_yaz(exe, m["surum"], m["sha256"])
        bekci_baslat()
        return "mask: indirildi, " + {"claude": "Claude Desktop", "chatgpt": "ChatGPT",
                                       "ikisi": "Claude Desktop ve ChatGPT"}[ortak.asistan_anahtari()] + " kapanınca kurulacak"
    sonuc = _mask_kurulumu_calistir(exe, m["surum"], kurulu)
    if not sonuc:
        return "mask: başka bir ArthurMask kurulumu sürüyor"
    _bekleyen_yol().unlink(missing_ok=True)
    return sonuc


# ---- Bekleyen ArthurMask kurulumu ve bekçisi (T027, yalnız Windows) ----
BEKCI_SURE = 12 * 3600   # bekçi en çok bu kadar bekler
BEKCI_ARALIK = 60        # saniye; her turda asistanlara ve ArthurMask'e bakar


def _bekleyen_yol() -> Path:
    return ortak.VERI / "mask-bekleyen.json"


def _bekleyen_yaz(exe: Path, surum: str, sha256: str) -> None:
    """İndirilen ve imzalı manifestteki özetle doğrulanmış dosyayı, o özetle birlikte bekleyen olarak yazar."""
    _bekleyen_yol().write_text(json.dumps({"surum": str(surum), "sha256": str(sha256), "dosya": exe.name},
                                          ensure_ascii=False), encoding="utf-8")


def _mask_kurulumu_calistir(exe: Path, surum: str, kurulu) -> str:
    """İki çalıştırma aynı anda kurmasın: kurulum kilidi (bekçi ile oturum açılışı çakışabilir)."""
    kilit = ortak.VERI / "mask-kurulum.kilit"
    try:
        if kilit.exists() and time.time() - kilit.stat().st_mtime > 7200:
            kilit.unlink()
        os.close(os.open(kilit, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except OSError:
        return ""
    try:
        sonuc = subprocess.run([str(exe), "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-"],
                               creationflags=ortak.PENCERESIZ, timeout=3600)
        if sonuc.returncode != 0:
            raise GuncellemeHatasi(f"ArthurMask kurulumu {sonuc.returncode} ile bitti")
        exe.unlink(missing_ok=True)
        ortak.gunluk("guncelle", f"ArthurMask {kurulu or 'yok'} -> {surum}")
        _mask_kurulumundan_sonra(surum)
        return f"mask: {surum} kuruldu"
    finally:
        kilit.unlink(missing_ok=True)


def _mask_kurulumundan_sonra(surum: str) -> None:
    """Başarılı ArthurMask kurulumunun ardından (doğrudan ya da bekçiyle, T047). ArthurMask'in kendi kurulumu masaüstüne
    sürümsüz "ArthurMask" koyar; bekçi yolu Arthur kurulumunu çalıştırmadığından ad orada düzelmiyordu (F1).
    Kurulumun yaptığının aynısı yapılır (kur.mask_kisayolu_esitle): masaüstünde "ArthurMask <sürüm>", eski adlılar
    silinir; Başlat menüsünde de kurulu sürümün adı kalır (T050, karar A23: 1.5.1 ve sonrası onu kendisi yazar, 1.5.0
    ve öncesinin sürümsüz kısayolu bu ada çevrilir). Sonra kurulan ve daha eski kurulum dosyaları silinir (F4)."""
    try:
        import kur
        kur.mask_kisayolu_esitle()
    except Exception as e:  # kısayol adı kurulumu bozmaz; bir sonraki denetim yeniden dener
        ortak.gunluk("guncelle", f"ArthurMask kısayolu eşitlenemedi: {e!r}")
    silinen = eski_mask_kurulumlarini_sil(surum)
    if silinen:
        ortak.gunluk("guncelle", "eski ArthurMask kurulum dosyaları silindi: " + ", ".join(silinen))


def eski_mask_kurulumlarini_sil(kurulu: str) -> list:
    """veri\\indirilen'deki ArthurMask kurulum dosyalarından (yarım indirmeler dahil) kurulu sürüm ve öncesine ait
    olanları siler; her biri yaklaşık 1 GB'tır (F4). Daha yeni sürümün dosyası (ör. bekleyen indirme) kalır. Yalnız
    başarılı kurulumdan sonra çağrılır: kurulum başarısızsa hiçbir dosya silinmez."""
    import re
    kurulu_demet = ortak.surum_demeti(kurulu)
    silinen = []
    if not kurulu_demet:
        return silinen
    for y in sorted((ortak.VERI / "indirilen").glob("ArthurMask-Kurulum-*.exe*")):
        m = re.fullmatch(r"ArthurMask-Kurulum-(\d+(?:\.\d+){1,3})\.exe(?:\.part)?", y.name)
        if m and ortak.surum_demeti(m.group(1)) <= kurulu_demet:
            try:
                y.unlink()
                silinen.append(y.name)
            except OSError as e:
                ortak.gunluk("guncelle", f"{y.name} silinemedi: {e!r}")
    return silinen


def bekleyen_mask_kur() -> str:
    """Bekleyen ArthurMask dosyası varsa ağ ve manifest beklemeden kurar. "" döner: bekleyen yok ya da hâlâ bekliyor
    (bir asistan ya da ArthurMask açık). Yalnız veri\\indirilen'deki dosya, kaydedilen özetle yeniden doğrulanınca çalışır."""
    if ortak.MAC:
        return ""
    yol = _bekleyen_yol()
    try:
        b = json.loads(yol.read_text(encoding="utf-8"))
        surum, sha, ad = str(b["surum"]), str(b["sha256"]), str(b["dosya"])
    except (OSError, ValueError, KeyError, TypeError):
        yol.unlink(missing_ok=True)
        return ""
    exe = ortak.VERI / "indirilen" / ad
    if Path(ad).name != ad or not ad.startswith("ArthurMask-Kurulum-") or not exe.is_file():
        yol.unlink(missing_ok=True)
        return ""
    kurulu = ortak.mask_surumu()
    if kurulu and ortak.surum_demeti(kurulu) >= ortak.surum_demeti(surum):
        yol.unlink(missing_ok=True)
        exe.unlink(missing_ok=True)
        return f"mask: güncel ({kurulu})"
    if ortak.asistan_calisiyor() or ortak.mask_calisiyor():
        return ""
    if ortak.sha256_dosya(exe) != sha:
        exe.unlink(missing_ok=True)
        yol.unlink(missing_ok=True)
        ortak.gunluk("guncelle", "bekleyen ArthurMask dosyasının özeti uyuşmadı; silindi, yeniden indirilecek")
        return "mask: bekleyen dosyanın özeti uyuşmadı, yeniden indirilecek"
    sonuc = _mask_kurulumu_calistir(exe, surum, kurulu)
    if sonuc:
        yol.unlink(missing_ok=True)
    return sonuc


def _bekci_sureci(pid: int):
    """Windows: süreç numarasının komut satırı ve başlama zamanı (epoch saniye); süreç yoksa None. Emin olunamıyorsa
    (PowerShell çalışmadı) ("?", None): kilit canlı sayılır, yanlışlıkla ikinci bekçi başlamaz."""
    if not pid or sys.platform != "win32":
        return None
    komut = (f"$p = Get-CimInstance Win32_Process -Filter 'ProcessId={int(pid)}' -ErrorAction SilentlyContinue; "
             "if ($p) { [string][int64](($p.CreationDate.ToUniversalTime() - [datetime]'1970-01-01').TotalSeconds) + "
             "\"`t\" + $p.CommandLine }")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", komut], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", creationflags=ortak.PENCERESIZ, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return ("?", None)
    satir = (r.stdout or "").strip()
    if r.returncode != 0:
        return ("?", None)
    if not satir:
        return None
    bas, _, komut_satiri = satir.partition("\t")
    try:
        return (komut_satiri, float(bas))
    except ValueError:
        return (komut_satiri, None)


def _bekci_kilidi_oku(kilit: Path) -> dict:
    """Kilitteki bekçi: {"pid", "baslangic"}; eski biçim yalnız süreç numarasıydı."""
    try:
        metin = kilit.read_text(encoding="utf-8").strip()
    except OSError:
        return {}
    try:
        d = json.loads(metin)
        return d if isinstance(d, dict) else {"pid": int(d)}
    except ValueError:
        return {}


def bekci_canli(kilit: Path) -> bool:
    """Kilitteki bekçi gerçekten çalışıyor mu: süreç var, komut satırı "--mask-bekle" ve başlama zamanı kilittekiyle
    uyuşuyor (süreç numarası başka bir sürece geçmişse canlı değil). İş nesnesiyle ya da Görev Yöneticisi'nden
    öldürülmüş bekçinin kilidi bayat sayılır (T027 r2)."""
    if not kilit.exists():
        return False
    d = _bekci_kilidi_oku(kilit)
    if sys.platform != "win32":
        return time.time() - kilit.stat().st_mtime < BEKCI_SURE + 3600
    surec = _bekci_sureci(int(d.get("pid") or 0))
    if surec is None:
        return False
    komut_satiri, bas = surec
    if komut_satiri == "?":
        return True
    if "--mask-bekle" not in komut_satiri:
        return False
    baslangic = d.get("baslangic")
    return not (bas and baslangic and abs(float(bas) - float(baslangic)) > 300)


def bekci_baslat() -> bool:
    """Bekçi çalışmıyorsa başlatır (asistanın iş nesnesinden kopuk). Başlattıysa True. Bayat kilit (bekçi ölmüş)
    silinir ve yeni bekçi başlar."""
    if ortak.MAC:
        return False
    kilit = ortak.VERI / "mask-bekci.kilit"
    if bekci_canli(kilit):
        return False
    if kilit.exists():
        kilit.unlink(missing_ok=True)
        ortak.gunluk("guncelle", "ArthurMask bekçisinin kilidi bayattı (bekçi çalışmıyor); yeni bekçi başlıyor")
    py = ortak.python_yolu()
    kopuk = ortak.isten_kopuk_baslat([py if py.exists() else sys.executable, "-B", ortak.AL, "guncelle", "--mask-bekle"])
    if not kopuk:
        ortak.gunluk("guncelle", "ArthurMask bekçisi iş nesnesinden koparılamadı; asistanla kapanabilir")
    return True


def bekci_durdur() -> str:
    """Kaldırmada (kur --kaldir): çalışan bekçiyi durdurur, bekleyen kaydı siler. Yalnız kilitteki süreç gerçekten
    "guncelle --mask-bekle" ise sonlandırılır (süreç numarası başka bir uygulamaya geçmişse dokunulmaz)."""
    kilit = ortak.VERI / "mask-bekci.kilit"
    sonuc = "bekçi yok"
    pid = int(_bekci_kilidi_oku(kilit).get("pid") or 0)
    if pid and sys.platform == "win32" and bekci_canli(kilit):
        try:
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, creationflags=ortak.PENCERESIZ,
                           timeout=60)
            sonuc = "bekçi durduruldu"
        except (OSError, subprocess.SubprocessError):
            pass
    kilit.unlink(missing_ok=True)
    _bekleyen_yol().unlink(missing_ok=True)
    return sonuc


def mask_bekci(sure: float = BEKCI_SURE, aralik: float = BEKCI_ARALIK) -> str:
    """Bekleyen ArthurMask kurulumunu bekler: tek örnek (kilit), en çok ``sure`` saniye; hiçbir uygulamayı kapatmaz."""
    kilit = ortak.VERI / "mask-bekci.kilit"
    kilit.parent.mkdir(parents=True, exist_ok=True)
    try:
        if kilit.exists() and not bekci_canli(kilit):
            kilit.unlink()
        fd = os.open(kilit, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, json.dumps({"pid": os.getpid(), "baslangic": time.time()}).encode())
        os.close(fd)
    except OSError:
        return "bekçi zaten çalışıyor"
    ortak.gunluk("guncelle", f"ArthurMask bekçisi başladı (en çok {sure / 3600:g} saat)")
    son = "süre doldu, bir sonraki denetim yeniden dener"
    try:
        bitis = time.time() + sure
        while True:
            if not _bekleyen_yol().exists() or not ortak.AL.exists():   # kaldırıldıysa ArthurMask kurulmaz
                son = "bekleyen kurulum yok"
                break
            try:
                r = bekleyen_mask_kur()
            except (GuncellemeHatasi, OSError, subprocess.SubprocessError) as e:
                son = f"hata: {e}"
                break
            if r:
                son = r
                if r.endswith(" kuruldu"):
                    ortak.durum_guncelle(son_sonuc=r)
                    _mask_sonrasi_kayitlar()
                break
            if time.time() >= bitis:
                break
            time.sleep(aralik)
    finally:
        kilit.unlink(missing_ok=True)
        ortak.gunluk("guncelle", f"ArthurMask bekçisi bitti: {son}")
    return son


def _mask_sonrasi_kayitlar() -> None:
    """Bekçi ArthurMask'i kurduktan hemen sonra (T052): UYAP köprüsünün Claude Desktop kaydı (bütün aday ayar
    dosyaları: klasik, MSIX, Claude-Data) ile ChatGPT'deki ArthurMask ve UYAP girdileri, ArthurMask'in şimdi bulunduğu
    klasörün Python'una yeniden yazılır (kur --kaydet; ortak.mask_koku). ArthurMask yeni sürümünde "ArthurMask"
    klasörüne taşınıp eski "Arthur Mask"i silince eski yol boşa düşmesin diye (T029). Doğrudan güncellemede main bunu
    her çalıştırmada zaten yapar. Claude'daki arthur-mask girdisine dokunulmaz: onu ArthurMask'in kendi kurulumu yazar
    (claude_ayari.ADLAR). Hata bekçiyi düşürmez; bir sonraki güncelleme denetimi kaydı yeniden yazar."""
    try:
        _claude_kaydet()
        ortak.gunluk("guncelle", "ArthurMask kurulumundan sonra Claude ve ChatGPT kayıtları yenilendi")
    except (OSError, subprocess.SubprocessError) as e:
        ortak.gunluk("guncelle", f"ArthurMask kurulumundan sonra Claude ve ChatGPT kayıtları yenilenemedi: {e!r}")


def _claude_kaydet(guncellendi: bool = False) -> None:
    """Etkin (belki yeni) sürümün kodu ile Claude Desktop kaydını (ChatGPT seçildiyse ChatGPT ayarını ve becerilerini
    de; kur.asistan_kayitlari) tazeler. Paket güncellendiyse kısayollar ve
    programlar listesi yeni sürümün koduyla, onun numarasıyla yeniden yazılır; güncellenmediyse yalnız başka
    numara taşıyan (yarım kalmış bir güncellemeden kalan) kısayollar çalışan sürüme eşitlenir. Numara hep
    çalışan kodun surum.txt'sinden gelir: güncelleme olmadıysa ad değişmez."""
    py = ortak.python_yolu()
    if py.exists():
        subprocess.run([str(py), "-B", str(ortak.AL), "kur", "--kaydet", "--kisayol" if guncellendi else "--kisayol-esitle"],
                       creationflags=ortak.PENCERESIZ, timeout=180)


# --- Arayüzlerin "Güncellemeleri denetle" düğmesi (3.3.1) -------------------------------------------------------
# Dört arayüz (masa, ArthurMask, UYAP Dashboard, ArthurTapu) GitHub'a kendileri bağlanmaz: bu komutu alt süreç olarak
# çağırır (al.py guncelle --denetle --json). Hiçbir şey indirilmez ya da kurulmaz; yalnız imzalı manifest okunur ve
# kurulu sürümlerle karşılaştırılır. Sonuç bir saat saklanır: bürodaki bilgisayarlar aynı IP'yi paylaşsa da GitHub'a
# her düğme basışında gidilmez (--zorla hariç).
DENETIM_DOSYASI = "guncelleme-denetimi.json"
DENETIM_ONBELLEK_SN = 3600
MODUL_ADLARI = ("al", "masa", "tapu", "uyap", "mask")
GUVENLI_ONEK = ortak.GUVENLI_ONEK
KURULUM_SAYFASI = ortak.KURULUM_SAYFASI
KURULUM_SAYFASI_MAC = ortak.KURULUM_SAYFASI_MAC
MASK_SAYFASI = GUVENLI_ONEK + "ArthurLegal/releases/tag/arthur-mask"
YENILIK_SINIRI = 5
# Bir Yenilikler maddesinin en çok karakteri (boşluklar sadeleştikten sonra). Pazarlama maddeleri bunun altında yazar;
# yayımlanmış en uzun madde 401 karakter (3.4.5, AZ).
YENILIK_MADDE_SINIRI = 500


def _masa_surumu() -> str | None:
    """Kurulu masanın sürümü: paketin icerik.json'u (3.3.1+), yoksa masa kodundaki SURUM sabiti."""
    s = ortak.json_oku(ortak.SURUM_DIZINI / "icerik.json").get("bilesenler", {}).get("masa")
    if s:
        return str(s)
    try:
        import re
        kod = (ortak.SURUM_DIZINI / "istemci" / "arayuz" / "al_arayuz.py").read_text(encoding="utf-8")
        m = re.search(r'^SURUM\s*=\s*"([^"]+)"', kod, re.M)
        return m.group(1) if m else None
    except OSError:
        return None


def kurulu_surumler() -> dict:
    bilesen = ortak.json_oku(ortak.SURUM_DIZINI / "icerik.json").get("bilesenler", {})
    kurulu = {"al": ortak.surum(), "masa": _masa_surumu(), "tapu": bilesen.get("tapu"), "uyap": bilesen.get("uyap")}
    try:
        kurulu["mask"] = ortak.mask_surumu()
    except OSError:
        kurulu["mask"] = None
    return {k: str(v) for k, v in kurulu.items() if v and v not in ("?", "0.0.0")}


def yenilik_maddesi(metin: str) -> str:
    """Tek Yenilikler maddesi: boşluklar sadeleşir. Sınırı aşan madde sözcük ortasında değil, son tam sözcükten sonra
    "…" ile kesilir (T047, F2: 200 karakterlik kesim "değer kaydetmez"i "değer kaydet" diye gösteriyordu). Yayımlanan
    maddeler sınırın altında kalır (test_yenilikler_kesilmez); kesim yalnız beklenmedik uzun metne karşı korumadır."""
    metin = " ".join(str(metin).split())
    if len(metin) <= YENILIK_MADDE_SINIRI:
        return metin
    kesik = metin[:YENILIK_MADDE_SINIRI]
    bosluk = kesik.rfind(" ")
    if bosluk > 0:
        kesik = kesik[:bosluk]
    return kesik.rstrip(" ,;:.") + "…"


def yenilikleri_temizle(veri) -> dict:
    """{"tr": [...], "az": [...], "en": [...]}: yalnız tanınan diller, en çok beş madde."""
    if not isinstance(veri, dict):
        return {}
    temiz = {}
    for d in ortak.DILLER:
        liste = veri.get(d)
        if isinstance(liste, list):
            maddeler = [yenilik_maddesi(m) for m in liste if isinstance(m, str) and m.strip()]
            if maddeler:
                temiz[d] = maddeler[:YENILIK_SINIRI]
    return temiz


def _son_surumler(manifest: dict) -> dict:
    bilesen = (manifest.get("icerik") or {}).get("bilesenler") or {}
    mask = manifest.get("mask_macos" if ortak.MAC else "mask") or {}
    son = {"al": manifest.get("surum"), "masa": bilesen.get("masa"), "tapu": bilesen.get("tapu"),
           "uyap": bilesen.get("uyap"), "mask": mask.get("surum")}
    return {k: str(v) for k, v in son.items() if v}


def _baglantilar() -> dict:
    baglanti = {"al": KURULUM_SAYFASI_MAC if ortak.MAC else KURULUM_SAYFASI, "mask": MASK_SAYFASI}
    return {k: v for k, v in baglanti.items() if v.startswith(GUVENLI_ONEK)}


def _surec_komutu(pid: int) -> str | None:
    """Süreç numarasının komut satırı; süreç yoksa None, emin olunamıyorsa "?"."""
    if sys.platform == "win32":
        surec = _bekci_sureci(pid)
        return surec[0] if surec else None
    try:
        r = subprocess.run(["ps", "-ww", "-p", str(pid), "-o", "command="], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=30)
    except (OSError, subprocess.SubprocessError):
        return "?"
    return (r.stdout or "").strip() or None


def guncelleyici_canli(kilit: Path) -> bool:
    """Kilidi yazan güncelleyici gerçekten çalışıyor mu (T095). Süreç öldüyse (zorla kapatma, bilgisayarın kapanması)
    ya da numarası başka bir programa geçtiyse kilit bayattır; iki saat beklenmez. Emin olunamıyorsa canlı sayılır;
    iki saatlik üst sınır her durumda geçerlidir."""
    try:
        yas = time.time() - kilit.stat().st_mtime
        metin = kilit.read_text(encoding="utf-8").strip()
    except (OSError, ValueError):
        return kilit.exists()
    if yas >= 7200:
        return False
    if not (metin.isascii() and metin.isdigit() and int(metin)):
        return yas < 60   # kilit açıldı, numara henüz yazılmadı
    if int(metin) == os.getpid():
        return True
    komut = _surec_komutu(int(metin))
    return komut is not None and (komut == "?" or "guncelle" in komut)


def _guncelleme_durumu() -> dict:
    calisiyor = guncelleyici_canli(ortak.VERI / "guncelle.kilit")
    d = ortak.durum()
    sonuc = {"calisiyor": calisiyor, "son_sonuc": str(d.get("son_sonuc") or "")}
    son = d.get("son_guncelleme")
    if isinstance(son, dict):
        sonuc["son_guncelleme"] = son
    # Yeni paket indi ama çalışan sunucu hâlâ eskisiyse: Claude Desktop yeniden açılınca devreye girer.
    calisan = d.get("calisan_surum")
    etkin = ortak.aktif()
    sonuc["yeniden_baslat"] = bool(calisan and etkin and ortak.surum_demeti(etkin) > ortak.surum_demeti(calisan))
    return sonuc


def denetle(zorla: bool = False, ayar: dict | None = None) -> dict:
    """Arayüzlerin düğmesi için sürüm karşılaştırması (bkz. sözleşme: SOZLESME ust serit). Hata da sözlük döner."""
    yol = ortak.VERI / DENETIM_DOSYASI
    kayit = ortak.json_oku(yol)
    kayit = kayit if isinstance(kayit, dict) else {}
    onbellek = (not zorla and isinstance(kayit.get("denetim"), (int, float)) and not kayit.get("hata")
                and 0 <= time.time() - kayit["denetim"] < DENETIM_ONBELLEK_SN and isinstance(kayit.get("son"), dict))
    hata = ""
    if not onbellek:
        try:
            manifest, _ = manifest_getir(ayar or ortak.ayar())
            if manifest is None:
                hata = "yayında manifest yok"
            else:
                kayit = {"denetim": time.time(), "son": _son_surumler(manifest),
                         "yenilikler": yenilikleri_temizle(manifest.get("yenilikler"))}
        except GuncellemeHatasi as e:
            hata = str(e)
        except (OSError, ValueError, KeyError) as e:
            hata = "internet yok ya da GitHub yanıt vermedi" if isinstance(e, OSError) else f"manifest okunamadı ({e})"
        if hata:
            ortak.gunluk("guncelle", f"denetim hatası: {hata}")
            kayit = {**{k: kayit[k] for k in ("son", "yenilikler") if k in kayit}, "denetim": time.time(), "hata": hata}
        try:
            ortak.json_yaz(yol, kayit)
        except OSError:
            pass
    kurulu = kurulu_surumler()
    son = kayit.get("son") if isinstance(kayit.get("son"), dict) else {}
    yeni = [m for m in MODUL_ADLARI
            if m in kurulu and son.get(m) and ortak.surum_demeti(son[m]) > ortak.surum_demeti(kurulu[m])]
    sonuc = {"durum": "hata" if hata else ("yeni" if yeni else "guncel"), "denetim": int(kayit.get("denetim") or 0),
             "onbellek": onbellek, "kurulu": kurulu, "son": son, "yeni": yeni,
             "yenilikler": kayit.get("yenilikler") or {}, "baglanti": _baglantilar(),
             "guncelleme": _guncelleme_durumu(),
             # Kurulumun dili (kısayol adları bu dildedir); masa kısayolu adıyla anarken bunu kullanır (T026, T028).
             "kurulum_dili": ortak.dil()}
    if hata:
        sonuc["hata"] = hata
    return sonuc


def kurulu_yenilikler() -> dict:
    """Kurulu paketin "Yenilikler"i (yenilikler.json; derle.py etkin sürümün maddelerini koyar)."""
    veri = ortak.json_oku(ortak.SURUM_DIZINI / "yenilikler.json")
    return {"surum": ortak.surum(), "yenilikler": yenilikleri_temizle(veri)}


def _ev_gizle(metin: str) -> str:
    ev = str(Path.home())
    return metin.replace(ev, "~").replace(ev.replace("\\", "/"), "~")


def son_hatalar(sinir: int = 5) -> list:
    """Günlükten destek için son hata satırları: yalnız güncelleyici ve sunucu, kısaltılmış, ev klasörü gizli."""
    satirlar = []
    for ad in ("guncelle", "sunucu"):
        try:
            metin = (ortak.VERI / "gunluk" / f"{ad}.log").read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for s in metin.splitlines():
            if "hata" in s.lower() or "error" in s.lower():
                satirlar.append(f"{s[:19]} {ad}: {_ev_gizle(s[20:])[:200]}")
    return sorted(satirlar)[-sinir:]


def tani() -> dict:
    """"Sistem bilgisini kopyala" için: sürümler, işletim sistemi, dil, modüller, son denetim. Belge, müvekkil ya da
    UYAP dosya bilgisi girmez."""
    import platform
    d = ortak.durum()
    if ortak.MAC:
        isletim = f"macOS {platform.mac_ver()[0]}"
    elif sys.platform == "win32":
        isletim = f"Windows {platform.release()} {platform.version()}"
    else:
        isletim = f"{platform.system()} {platform.release()}"
    son_denetim = d.get("son_denetim")
    return {"urun": ortak.urun_adi(), "surumler": kurulu_surumler(), "isletim_sistemi": isletim,
            "mimari": platform.machine(), "python": platform.python_version(), "dil": ortak.arayuz_dili(),
            "moduller": ortak.moduller(),
            "son_denetim": time.strftime("%Y-%m-%d %H:%M", time.localtime(son_denetim))
            if isinstance(son_denetim, (int, float)) else "",
            "son_sonuc": _ev_gizle(str(d.get("son_sonuc") or ""))[:300], "son_hatalar": son_hatalar()}


# --- Kimliksiz günlük kullanım sayımı (T107) ---------------------------------------------------------------------
# Kurulu uygulama günde en çok bir kez (her tür için) arthurlegal.ai'ye ayrı, küçük bir istek atar. Gövde tam olarak
# {"platform", "surum", "tur"}: kimlik, kurulum numarası, dil, profil, büro adı ya da IP yazan bir alan yok. Güncelleme
# bu istekten bağımsızdır (manifest, imza ve paket yalnız GitHub'dan); istek her şeyden sonra atılır, 5 sn'de kesilir,
# hatası yutulur ve günlüğe tek satır yazılır. Günün işareti (durum.json) yalnız 2xx yanıttan sonra yazılır: site
# düşükse o gün sonraki çalışmada yeniden denenir (eksik sayım olur, fazla değil).
#   guncelleme: güncelleyicinin günün ilk tam çalışması (o gün açılan bilgisayar)
#   asistan:    yerel sunucu açıldı (Claude Desktop ya da ChatGPT masaüstü uygulaması açıldı; arthurlegal_sunucu.py)
SAYIM_ZAMAN_SN = 5
SAYIM_ISARETLERI = {"guncelleme": "sayim_gunu", "asistan": "sayim_gunu_asistan"}
_KAPALI_DEGERLER = {"0", "false", "hayir", "hayır", "no", "off"}


class _YonlendirmeYok(urllib.request.HTTPRedirectHandler):
    """Sayım isteği yönlendirme izlemez: 3xx hata sayılır, gövde başka bir adrese taşınmaz."""
    def redirect_request(self, *a, **k):
        return None


def sayim_platformu() -> str:
    if ortak.MAC:
        return "mac"
    return "windows" if sys.platform == "win32" else ""


def _kapali_mi(deger) -> bool:
    return deger is False or str(deger).strip().lower() in _KAPALI_DEGERLER


def sayim_kapali_nedeni(ayar: dict) -> str:
    """Sayım kapalıysa nedeni, açıksa boş metin. Kapatma yolları: ARTHURLEGAL_SAYIM=0, ayar.json'da
    "kullanim_sayimi": false, boş sayim_url (yayıncı ayarı), firma dağıtımı (dagitim_deposu dolu). GitHub Actions'ta
    (CI'ın kurulum denetimleri ve testler) de gönderilmez: bizim derlemelerimiz kullanıcı sayısına karışmasın."""
    if _kapali_mi(os.environ.get("ARTHURLEGAL_SAYIM", "")):
        return "ARTHURLEGAL_SAYIM"
    if os.environ.get("GITHUB_ACTIONS") == "true":
        return "CI"
    if ayar.get("dagitim_deposu"):
        return "dagitim_deposu"
    url = str(ayar.get("sayim_url") or "").strip()
    if not url:
        return "sayim_url boş"
    if not url.startswith(("https://", "http://127.0.0.1:", "http://localhost:")):
        return "sayim_url geçersiz"
    if _kapali_mi(ayar.get("kullanim_sayimi", True)):
        return "kullanim_sayimi"
    if not sayim_platformu():
        return "platform"
    return ""


def gunluk_yoklama(tur: str, ayar: dict | None = None, gunluk_adi: str = "guncelle") -> str:
    """Günün ilk sayımı (bkz. üstteki açıklama). Kısa sonuç döner: "sayıldı", "bugün sayıldı", "kapalı: <neden>",
    "hata". Hiçbir hatayı yukarı taşımaz; çağıran güncellemeyi ya da sunucuyu bu yüzden bekletmez."""
    isaret = SAYIM_ISARETLERI[tur]
    ayar = ortak.ayar() if ayar is None else ayar
    neden = sayim_kapali_nedeni(ayar)
    if neden:
        return f"kapalı: {neden}"
    bugun = time.strftime("%Y-%m-%d")  # bilgisayarın yerel takvim günü
    if ortak.durum().get(isaret) == bugun:
        return "bugün sayıldı"
    # Claude Desktop ve ChatGPT aynı anda açılınca iki yerel sunucu aynı anda sayardı: tür başına kısa kilit.
    kilit = ortak.VERI / f"sayim-{tur}.kilit"
    try:
        kilit.parent.mkdir(parents=True, exist_ok=True)
        if kilit.exists() and time.time() - kilit.stat().st_mtime > 120:
            kilit.unlink(missing_ok=True)
        os.close(os.open(kilit, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except OSError:
        return "başka süreç sayıyor"
    try:
        if ortak.durum().get(isaret) == bugun:
            return "bugün sayıldı"
        return _yoklama_gonder(tur, ayar, isaret, bugun, gunluk_adi)
    finally:
        kilit.unlink(missing_ok=True)


def _yoklama_gonder(tur: str, ayar: dict, isaret: str, bugun: str, gunluk_adi: str) -> str:
    url = str(ayar["sayim_url"]).strip()
    # Güncelleyici kurulu (etkin) sürümü bildirir; yerel sunucu kendi çalıştığı sürümü.
    surum = ortak.surum() if tur == "asistan" else (ortak.aktif() or ortak.surum())
    govde = json.dumps({"platform": sayim_platformu(), "surum": surum, "tur": tur}).encode("utf-8")
    istek = urllib.request.Request(url, data=govde, method="POST", headers={
        "User-Agent": f"ArthurLegal-Yerel/{ortak.surum()}", "Content-Type": "application/json"})
    try:
        with urllib.request.build_opener(_YonlendirmeYok).open(istek, timeout=SAYIM_ZAMAN_SN) as yanit:
            kod = yanit.status
    except urllib.error.HTTPError as e:
        kod = e.code
        e.close()
    except (OSError, ValueError) as e:  # bağlantı yok, DNS, zaman aşımı, TLS
        ortak.gunluk(gunluk_adi, f"kullanım sayımı gönderilemedi ({tur}, {urlparse(url).netloc}): {type(e).__name__}")
        return "hata"
    if not 200 <= kod < 300:
        ortak.gunluk(gunluk_adi, f"kullanım sayımı gönderilemedi ({tur}, {urlparse(url).netloc}): HTTP {kod}")
        return "hata"
    ortak.durum_guncelle(**{isaret: bugun})
    return "sayıldı"


def _gunluk_yoklama_guvenli(tur: str, gunluk_adi: str = "guncelle") -> str:
    """gunluk_yoklama'nın beklenmedik hatası da (bozuk durum.json, yazılamayan klasör) güncellemeyi düşürmez."""
    try:
        return gunluk_yoklama(tur, gunluk_adi=gunluk_adi)
    except Exception as e:  # noqa: BLE001 — sayım hiçbir koşulda güncellemeyi etkilemez
        ortak.gunluk(gunluk_adi, f"kullanım sayımı atlandı ({tur}): {type(e).__name__}")
        return "hata"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Arthur güncelleyici")
    ap.add_argument("--sessiz", action="store_true", help="arka plan çalıştırması")
    ap.add_argument("--mask-yok", action="store_true", help="ArthurMask'e dokunma")
    ap.add_argument("--mask-bekle", action="store_true", help="bekleyen ArthurMask kurulumunun bekçisi (T027)")
    ap.add_argument("--bildir", action="store_true", help="sonucu bildirimle göster (macOS: Güncellemeleri Denetle)")
    ap.add_argument("--denetle", action="store_true", help="yalnız denetle (indirmez, kurmaz); arayüz düğmesi için")
    ap.add_argument("--zorla", action="store_true", help="--denetle: bir saatlik saklanan sonucu kullanma")
    ap.add_argument("--tani", action="store_true", help="destek için sistem bilgisi")
    ap.add_argument("--yenilikler", action="store_true", help="kurulu sürümün Yenilikler'i")
    ap.add_argument("--json", action="store_true", help="--denetle/--tani/--yenilikler: tek satır JSON")
    args = ap.parse_args(argv)
    if args.denetle or args.tani or args.yenilikler:
        veri = denetle(args.zorla) if args.denetle else (tani() if args.tani else kurulu_yenilikler())
        print(json.dumps(veri, ensure_ascii=False) if args.json else json.dumps(veri, ensure_ascii=False, indent=1))
        return 0

    if args.mask_bekle:
        mask_bekci()
        return 0

    kilit = ortak.VERI / "guncelle.kilit"
    kilit.parent.mkdir(parents=True, exist_ok=True)
    try:
        if kilit.exists() and not guncelleyici_canli(kilit):
            kilit.unlink()
            ortak.gunluk("guncelle", "önceki güncelleme yarıda kalmış (kilidi bayattı); yeniden başlıyor")
        fd = os.open(kilit, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except OSError:
        return 0  # başka bir güncelleyici çalışıyor
    try:
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
        ortak.durum_guncelle(son_denetim=time.time())
        sonuclar = []
        guncellendi = False
        if not args.mask_yok:
            try:  # önce doğrulanmış bekleyen dosya: ağ yokken de (oturum açılışı) kurulur (T027)
                bekleyen = bekleyen_mask_kur()
            except (GuncellemeHatasi, OSError, subprocess.SubprocessError) as e:
                bekleyen = f"mask: hata: {e}"
            if bekleyen:
                sonuclar.append(bekleyen)
        try:
            manifest, indirici = manifest_getir(ortak.ayar())
            if manifest is None:
                sonuclar.append("yayında manifest yok")
            else:
                onceki = ortak.aktif() or (ortak.surumler() or ["?"])[-1]
                guncellendi = paket_guncelle(manifest, indirici)
                if guncellendi:
                    # Yalnız paket doğrulanıp etkin sürüm değiştikten sonra: panel bunu "son güncelleme" diye gösterir.
                    ortak.durum_guncelle(son_guncelleme={"zaman": time.time(), "onceki": onceki,
                                                         "yeni": manifest["surum"]})
                sonuclar.append(f"paket {manifest['surum']} kuruldu" if guncellendi
                                else f"paket güncel ({ortak.aktif()})")
                if not args.mask_yok:
                    sonuclar.append(mask_guncelle(manifest))
        except (GuncellemeHatasi, OSError, ValueError, KeyError, subprocess.SubprocessError) as e:
            sonuclar.append(f"hata: {e}")
            ortak.gunluk("guncelle", f"hata: {e!r}")
        # macOS'ta ArthurMask'i bu kurulum kurar: masaüstü takma adı için kısayollar yeniden yazılır.
        mask_kuruldu = ortak.MAC and any(s.startswith("mask: ") and s.endswith(" kuruldu") for s in sonuclar)
        _claude_kaydet(guncellendi or mask_kuruldu)
        try:  # yalnız uygulama kapalıyken; açıkken bir sonraki denetime kalır
            eski_surumleri_sil()
        except OSError as e:
            ortak.gunluk("guncelle", f"eski sürüm klasörleri silinemedi: {e!r}")
        # Manifest, paket ve ArthurMask adımlarından sonra, ayrı istek (T107); sonucu son_sonuc'a girmez.
        _gunluk_yoklama_guvenli("guncelleme")
        ortak.durum_guncelle(son_sonuc="; ".join(sonuclar))
        if not args.sessiz:
            print("\n".join(sonuclar))
        if args.bildir and ortak.MAC:
            import mac
            mac.bildirim(ortak.urun_adi(), "; ".join(sonuclar))
        return 1 if any(s.startswith("hata") for s in sonuclar) else 0
    finally:
        kilit.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
