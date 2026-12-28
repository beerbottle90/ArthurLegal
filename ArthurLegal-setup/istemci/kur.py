"""Kurulum sonrası adım ve kaldırma. Inno Setup, KUR.cmd ve güncelleyici çağırır.

    al.py kur --kurulum      etkin sürümü seç, Claude Desktop yoksa winget ile kur, sunucuları kaydet
                             (--moduller adliye,tapu,mask: kurulumda seçilen modüller; moduller.json'a yazılır.
                             --arayuz yeni|klasik: Arthur Masası ya da uygulamanın kendi sohbeti; durum.json'a.
                             --asistan claude|chatgpt|ikisi: ArthurLegal'in kaydedileceği uygulama(lar); durum.json'a,
                             seçimden çıkandan silinir. ChatGPT kurulu değilse Microsoft Store'dan kurmayı dener)
    al.py kur --zip-kurulum  zip'ten kurulum: modülleri konsolda sorar, içeriği %LOCALAPPDATA%\\Programs\\ArthurLegal'e
                             taşır, kısayolları ve oturum açılışı güncellemesini de kendisi yazar
    al.py kur --kaydet       yalnız Claude Desktop ve/veya ChatGPT kaydını tazele (güncelleyici kullanır)
    al.py kur --kaldir       Claude Desktop ve ChatGPT girdilerini (becerilerle), kısayolları ve Run anahtarını sil.
                             Masa geçmişi (ortak.MASA_GECMISI) kalır; --gecmisi-sor ile (KALDIR.cmd) konsolda sorulur,
                             varsayılan cevap hayırdır. Her kipte önce eski yerdeki geçmiş yeni yere taşınır (T078).
                             Taşımadan sonra kurulum klasöründe (veri/masa-gecmisi) kayıt kaldıysa hiçbir şey silmez,
                             nedenini yazar ve 3 döner: KALDIR.cmd ve KALDIR.command kurulum klasörünü de silmez.
    al.py kur --gecmisi-tasi yalnız masa geçmişini eski yerden taşır; kurulum klasöründe kayıt kaldıysa 3 döner (Inno
                             kaldırıcısı InitializeUninstall'da çağırır, öyleyse kaldırmayı durdurur)

Zip yolu, Windows 11 Akıllı Uygulama Denetimi açık bilgisayarlar içindir: imzasız kurulum motoru
(.exe içindeki .tmp) orada engellenir, PSF imzalı python.exe engellenmez. O makinelerde ArthurMask
de kurulamaz; ArthurLegal paketleri ve Tapu çalışır, UYAP çalışmaz (ArthurMask'e bağlı).
"""
from __future__ import annotations

import argparse
import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote

import claude_ayari
import hafiza
import mac
import ortak
import proje


def calisan_sunucuyu_onar(acik=None) -> str:
    """Açık uygulamanın sunucusu paketini kaybettiyse geri koyar; onarılan sürümü döndürür (onarım yoksa "").

    3.4.0'a kadarki güncelleyici, yeni sürümü kurduktan sonra "etkin + bir önceki" dışındaki sürüm klasörlerini
    siliyordu. Uygulama iki güncelleme boyunca hiç kapanmadıysa silinen klasör çalışan sunucunun klasörüdür ve sunucu
    "Bu kurulumda paket yok" der. O güncelleyici, silmeden hemen sonra bu adımı (kur --kaydet) YENİ sürümün koduyla
    çalıştırır: çalışan sunucunun sürüm klasöründe (durum.json: calisan_surum) paket kalmadıysa etkin sürümün
    paketleri oraya kopyalanır ve sunucu talimatı yeniden bulur. Klasöre istemci kodu konmaz: sürüm sayılmaz
    (ortak.surumler, bin/al.py), uygulama yeniden açılınca etkin sürüm başlar. İşaret dosyası taşıyan bu klasörü
    güncelleyici uygulama kapalıyken siler (guncelle.eski_surumleri_sil). Uygulama kapalıysa çalışan sunucu yoktur,
    dokunulmaz. ``acik`` testler içindir."""
    import re
    calisan = str(ortak.durum().get("calisan_surum") or "")
    if not re.fullmatch(r"\d+(\.\d+)*", calisan) or calisan == ortak.SURUM_DIZINI.name:
        return ""
    hedef, kaynak = ortak.KOK / "surumler" / calisan, ortak.SURUM_DIZINI / "paketler"
    if not kaynak.is_dir() or any((hedef / "paketler" / p / "SYSTEM_PROMPT.md").exists() for p in ortak.PAKETLER):
        return ""
    if not (ortak.asistan_calisiyor() if acik is None else acik):
        return ""
    shutil.copytree(kaynak, hedef / "paketler", dirs_exist_ok=True)
    if (ortak.SURUM_DIZINI / "icerik.json").exists() and not (hedef / "icerik.json").exists():
        shutil.copy2(ortak.SURUM_DIZINI / "icerik.json", hedef / "icerik.json")  # talimat başlığındaki paket sürümü
    if not (hedef / "surum.txt").exists():
        (hedef / "surum.txt").write_text(calisan, encoding="utf-8")
    (hedef / ortak.GECICI_PAKET_ISARETI).write_text(
        f"Çalışan sunucu için {ortak.SURUM_DIZINI.name} sürümünün paketleri geri kondu; uygulama kapanınca silinir.\n",
        encoding="utf-8")
    ortak.gunluk("kurulum", f"çalışan sunucunun ({calisan}) paketleri geri kondu: sürüm klasörü güncelleme sırasında "
                            f"silinmişti (etkin {ortak.SURUM_DIZINI.name})")
    return calisan


def claude_kurulu() -> bool:
    if ortak.MAC:
        return any((k / "Claude.app").exists() for k in (Path("/Applications"), Path.home() / "Applications")) \
            or any(y.parent.exists() for y in claude_ayari.yapilandirma_yollari())
    yerel = Path(os.environ.get("LOCALAPPDATA", ""))
    return (yerel / "AnthropicClaude").exists() or any((yerel / "Packages").glob("Claude_*")) \
        or any(y.parent.exists() for y in claude_ayari.yapilandirma_yollari())


def claude_kur() -> bool:
    """Claude Desktop'u kullanıcı kapsamında winget ile kurmayı dener (yönetici gerekmez). macOS'ta kurulmaz:
    başlangıç paneli kurulu olmadığını gösterir ve indirme sayfasına bağlanır."""
    if ortak.MAC:
        ortak.gunluk("kurulum", "Claude Desktop kurulu değil (macOS: claude.ai/download)")
        return False
    try:
        sonuc = subprocess.run(["winget", "install", "-e", "--id", "Anthropic.Claude", "--scope", "user", "--silent",
                                "--accept-package-agreements", "--accept-source-agreements", "--disable-interactivity"],
                               capture_output=True, creationflags=ortak.PENCERESIZ, timeout=900)
    except (OSError, subprocess.SubprocessError) as e:
        ortak.gunluk("kurulum", f"winget çalıştırılamadı: {e!r}")
        return False
    ortak.gunluk("kurulum", f"winget Anthropic.Claude çıkış kodu {sonuc.returncode}")
    return sonuc.returncode == 0 or claude_kurulu()


def chatgpt_kur() -> bool:
    """ChatGPT masaüstünü Microsoft Store'dan (9PLM9XGG6VKS, yayıncı OpenAI) winget ile kurmayı dener (K28, 16.11.2026;
    Store uygulaması kullanıcı kapsamındadır, yönetici gerekmez). Olmazsa False: başlangıç simgesi resmî indirme
    sayfasını açar (kisayol.baslat). macOS'ta kurulmaz, indirme sayfası açılır."""
    if ortak.MAC:
        ortak.gunluk("kurulum", "ChatGPT masaüstü kurulu değil (macOS: " + ortak.CHATGPT_INDIRME + ")")
        return False
    try:
        sonuc = subprocess.run(["winget", "install", "--id", ortak.CHATGPT_STORE_KIMLIGI, "--source", "msstore",
                                "--silent", "--accept-package-agreements", "--accept-source-agreements",
                                "--disable-interactivity"],
                               capture_output=True, creationflags=ortak.PENCERESIZ, timeout=900)
    except (OSError, subprocess.SubprocessError) as e:
        ortak.gunluk("kurulum", f"winget çalıştırılamadı (ChatGPT): {e!r}")
        return False
    ortak.gunluk("kurulum", f"winget {ortak.CHATGPT_STORE_KIMLIGI} (ChatGPT) çıkış kodu {sonuc.returncode}")
    return ortak.chatgpt_kurulu()


def asistan_kayitlari(secim: list | None = None, kaldir: bool = False) -> dict:
    """Seçilen uygulamalara ArthurLegal'i yazar, seçimden çıkarılanlardan siler (K30; yalnız seçim açıkça
    yapıldıysa). {uygulama: değişen dosya sayısı}. ChatGPT'de sunucularla birlikte beceriler de kurulur."""
    import codex_ayari
    secim = ortak.asistanlar() if secim is None else secim
    silinsin = set(ortak.ASISTANLAR) if kaldir else \
        (set(ortak.ASISTANLAR) - set(secim) if ortak.asistan_secildi() else set())
    sonuc = {}
    if "claude" in silinsin:
        sonuc["claude"] = len(claude_ayari.sil())
    elif "claude" in secim:
        sonuc["claude"] = len(claude_ayari.kaydet())
    try:
        if "chatgpt" in silinsin:
            sonuc["chatgpt"] = len(codex_ayari.sil()) + len(codex_ayari.beceriler_sil())
        elif "chatgpt" in secim:
            sonuc["chatgpt"] = len(codex_ayari.kaydet()) + len(codex_ayari.beceriler_kur())
    except OSError as e:
        ortak.gunluk("kurulum", f"ChatGPT kaydı yazılamadı: {e!r}")
    return sonuc


VARSAYILAN_KOK = (Path.home() / "Library" / "Application Support" / "ArthurLegal" if ortak.MAC
                  else Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "ArthurLegal")
RUN_ANAHTARI = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_ADI = "ArthurLegalGuncelleme"


def _programlar() -> Path:
    return Path(os.environ["APPDATA"]) / "Microsoft" / "Windows" / "Start Menu" / "Programs"


def _menu() -> Path:
    """Başlat menüsü klasörü: ürün adı (ortak.urun_adi). Kurulum betiğindeki {group} ile aynı olmalı. macOS'ta
    Uygulamalar'daki ürün klasörü (yardımcı uygulamalar)."""
    if ortak.MAC:
        return mac.uygulamalar() / ortak.urun_adi()
    return _programlar() / ortak.urun_adi()


def _masaustu() -> Path:
    if ortak.MAC:
        return mac.masaustu()
    return Path(os.environ["USERPROFILE"]) / "Desktop"


def _kaldir_adi(ad: str, dil: str | None = None) -> str:
    """Kaldırma kısayolunun adı, kurulumun dilinde; kurulum betiğindeki KaldirAdiTr/KaldirAdiEn/KaldirAdiAz ile aynı
    olmalı (kurulum/ArthurLegal.iss)."""
    varsayilan, ek = KALDIR_ADLARI[dil or ortak.dil()]
    return varsayilan if ad == ortak.URUN_VARSAYILAN else ad + ek


# Kaldırma kısayolunun adı: (Arthur kurulumunda, büroya özel kurulumda ürün adına eklenen).
KALDIR_ADLARI = {"tr": ("Arthur'u Kaldır", " - Kaldır"), "en": ("Uninstall Arthur", " - Uninstall"),
                 "az": ("Arthur-u Sil", " - Sil")}
# 3.7.0'dan önceki adla (ArthurLegal, ortak.ESKI_URUN_ADLARI) Inno'nun Başlat menüsüne koyduğu kaldırma kısayolları;
# güncellemede ve kaldırmada silinir (A108, T086).
ESKI_KALDIR_ADLARI = ("ArthurLegal'i Kaldır", "Uninstall ArthurLegal", "ArthurLegal-ı Sil")

# Paket simgelerinin açtığı uygulama (kurulumda seçilen asistan, ortak.asistan_anahtari) ve UYAP Dashboard'un neye
# gerek duymadığı; KISAYOL_METNI'ndeki {u}/{U} ve {y} bunlarla dolar (_metin). İkisi seçildiyse simge başlangıç
# panelini açar, masa orada seçilen uygulamada açılır (K29, 16.11.2026).
ACILIS_METNI = {
    "tr": {"claude": "Claude Desktop'ı ve başlangıç panelini açar", "chatgpt": "ChatGPT'yi ve başlangıç panelini açar",
           "ikisi": "başlangıç panelini açar; masa Claude Desktop'ta ya da ChatGPT'de açılır"},
    "en": {"claude": "opens Claude Desktop and the start panel", "chatgpt": "opens ChatGPT and the start panel",
           "ikisi": "opens the start panel; the desk opens in Claude Desktop or ChatGPT"},
    "az": {"claude": "Claude Desktop-u və başlanğıc panelini açır", "chatgpt": "ChatGPT-ni və başlanğıc panelini açır",
           "ikisi": "başlanğıc panelini açır; masa Claude Desktop-da və ya ChatGPT-də açılır"},
}
UYAP_SIZ = {
    "tr": {"claude": "Claude'suz", "chatgpt": "ChatGPT'siz", "ikisi": "Claude ve ChatGPT olmadan"},
    "en": {"claude": "works without Claude", "chatgpt": "works without ChatGPT", "ikisi": "works without Claude or ChatGPT"},
    "az": {"claude": "Claude olmadan", "chatgpt": "ChatGPT olmadan", "ikisi": "Claude və ChatGPT olmadan"},
}
# Kurulum sonu konsol mesajında simgenin açtığı ("... çift tıklayın: Claude Desktop'u açar").
UYGULAMA_ADI = {
    "tr": {"claude": "Claude Desktop'u", "chatgpt": "ChatGPT'yi", "ikisi": "başlangıç panelini"},
    "en": {"claude": "Claude Desktop", "chatgpt": "ChatGPT", "ikisi": "the start panel"},
    "az": {"claude": "Claude Desktop-u", "chatgpt": "ChatGPT-ni", "ikisi": "başlanğıc panelini"},
}


def uygulama_adi() -> dict:
    a = ortak.asistan_anahtari()
    return {dil: adlar[a] for dil, adlar in UYGULAMA_ADI.items()}


def _metin(m: dict, anahtar: str, s: str) -> str:
    """KISAYOL_METNI satırını sürüm ve seçilen asistanla doldurur."""
    dil, a = ortak.dil(), ortak.asistan_anahtari()
    u = ACILIS_METNI[dil][a]
    return m[anahtar].format(s=s, u=u, U=u[:1].upper() + u[1:], y=UYAP_SIZ[dil][a])


# Kısayol adları ve açıklamaları, kurulumun dilinde (ortak.dil). "Tapu", "Courthouse" ve "UYAP Dashboard" özel ad,
# çevrilmez. Paket simgeleri (ana, Courthouse, Akademisyen, Profesyonel, Bireysel) aynı işi yapar: seçilen uygulamayı ve
# başlangıç panelini açar; panel o paketin kartını öne çıkarır.
KISAYOL_METNI = {
    "tr": {"ana": "{U} ({s})", "tapu": "ArthurTapu arayüzü ({s})",
           "adliye": "Courthouse", "adliye_aciklama": "Courthouse (hâkim ve kalem): {u} ({s})",
           "akademisyen": "Akademisyen",
           "akademisyen_aciklama": "Akademisyen: {u} ({s})",
           "profesyonel": "Profesyonel", "profesyonel_aciklama": "Profesyonel (kendi şirketiniz ya da işiniz): {u} ({s})",
           "bireysel": "Bireysel", "bireysel_aciklama": "Bireysel (kendi gündelik işiniz): {u} ({s})",
           "rehber": "Başlangıç Rehberi", "rehber_aciklama": "Kurulum sonrası adımlar",
           "proje": "Proje Klasörleri", "proje_aciklama": "Claude'da 'Use a folder' ile seçilecek hazır proje klasörleri",
           "hafiza": "Hafıza Klasörü", "hafiza_aciklama": "Arthur Hafıza: asistanın bu bilgisayarda tuttuğu notlar",
           "guncelle": "Güncellemeleri Denetle", "guncelle_aciklama": "Güncellemeleri şimdi denetle",
           "uyap": "UYAP Dashboard: UYAP'a giriş, sabah taraması, son gün, uyuşmazlık ve takvim; {y} ({s})"},
    "en": {"ana": "{U} ({s})",
           "tapu": "ArthurTapu: Turkish land-registry parcel tool ({s})",
           "adliye": "Courthouse", "adliye_aciklama": "Courthouse (judges and court clerks): {u} ({s})",
           "akademisyen": "Academician",
           "akademisyen_aciklama": "Academician: {u} ({s})",
           "profesyonel": "Professional", "profesyonel_aciklama": "Professional (your own company or work): {u} ({s})",
           "bireysel": "Personal", "bireysel_aciklama": "Personal (your own everyday matters): {u} ({s})",
           "rehber": "Start Guide", "rehber_aciklama": "Steps after setup",
           "proje": "Project Folders", "proje_aciklama": "Ready-made project folders to choose with 'Use a folder' in Claude",
           "hafiza": "Memory Folder", "hafiza_aciklama": "Arthur Memory: the notes the assistant keeps on this computer",
           "guncelle": "Check for Updates", "guncelle_aciklama": "Check for updates now",
           "uyap": "UYAP Dashboard: UYAP sign-in, morning scan, deadlines, mismatches and calendar; {y} ({s})"},
    "az": {"ana": "{U} ({s})",
           "tapu": "ArthurTapu: Türkiyə tapu-kadastr parsel aləti ({s})",
           "adliye": "Courthouse",
           "adliye_aciklama": "Courthouse (hakim və məhkəmə dəftərxanası): {u} ({s})",
           "akademisyen": "Akademik",
           "akademisyen_aciklama": "Akademik: {u} ({s})",
           "profesyonel": "Peşəkar", "profesyonel_aciklama": "Peşəkar (öz şirkətiniz və ya işiniz): {u} ({s})",
           "bireysel": "Fərdi", "bireysel_aciklama": "Fərdi (öz gündəlik işiniz): {u} ({s})",
           "rehber": "Başlanğıc Bələdçisi", "rehber_aciklama": "Quraşdırmadan sonrakı addımlar",
           "proje": "Layihə Qovluqları", "proje_aciklama": "Claude-da 'Use a folder' ilə seçiləcək hazır layihə qovluqları",
           "hafiza": "Yaddaş Qovluğu", "hafiza_aciklama": "Arthur Yaddaş: köməkçinin bu kompüterdə saxladığı qeydlər",
           "guncelle": "Yeniləmələri Yoxla", "guncelle_aciklama": "Yeniləmələri indi yoxla",
           "uyap": "UYAP Dashboard: UYAP-a giriş, səhər yoxlaması, son gün, uyğunsuzluq və təqvim; {y} ({s})"},
}


def _simge() -> Path:
    """Kısayol simgesi. Büroya özel kurulumda simgenin adı içeriğinin özetini taşır (ayar.json → simge):
    Windows simgeleri dosya yoluna göre önbelleğe alır; aynı yol başka bir simgeyle kalsaydı eski resim
    görünmeye devam ederdi. macOS'ta uygulama simgesi .icns'tir (bin/arthurlegal.icns)."""
    if ortak.MAC:
        return ortak.KOK / "bin" / "arthurlegal.icns"
    ad = str(ortak.ayar().get("simge") or "")
    yol = ortak.KOK / "bin" / ad
    if ad and Path(ad).name == ad and yol.is_file():
        return yol
    return ortak.KOK / "bin" / "arthurlegal.ico"


def _eski_menuler(menu: Path) -> list:
    """Ürün adı değiştiyse eski adlı Başlat menüsü klasörleri: genel adın (Arthur) ve önceki adların (ArthurLegal)."""
    adlar = dict.fromkeys((ortak.URUN_VARSAYILAN, *ortak.ESKI_URUN_ADLARI))
    return [k for k in (_programlar() / a for a in adlar) if k != menu]


def _kisayol_klasorleri(menu: Path) -> list:
    """Kısayolların durduğu yerler; ürün adı değiştiyse eski adlı Başlat menüsü klasörleri de."""
    return [menu, _masaustu()] + _eski_menuler(menu)


def _bos_eski_menuleri_sil(menu: Path) -> None:
    for eski in _eski_menuler(menu):
        if eski.is_dir() and not any(eski.iterdir()):
            eski.rmdir()


# Kısayol adı desenleri; "{}" ürün adıdır. Genel ad (Arthur) yalnız bu kurulumun yazdığı biçimlerle tanınır: başka bir
# programın "Arthur…" adlı kısayoluna (ArthurMask dahil) dokunulmaz. Önceki adlar ve büro adları eski biçimleri de taşır:
# sürümsüz (2.4.0 öncesi), " - " ayraçlı (3.5.7 öncesi, T028) ve .url rehber kısayolları.
DESENLER = ("{}.lnk", "{} [0-9]*.lnk", "{}.cmd", "{} [0-9]*.cmd", "{} · *.lnk", "{} · *.cmd", "{} · *.url")
ESKI_DESENLER = DESENLER + ("{} - *.lnk", "{} - *.cmd", "{} - *.url", "{}*.url")


def _desenler(ad: str, kisa: str = "") -> list:
    """Bu kurulumun kısayollarını tanıyan adlar: ürün adıyla ve (önceki kurulumdan kalan) ArthurLegal adıyla,
    sürümlü ("<ad> 2.4.0") ya da sürümsüz (2.4.0'dan önceki kurulumlar). Kısa ad yalnız UYAP simgesinde
    kullanılır; onunla yalnız "<kısa ad> · UYAP…" tanınır, başka kısayol değil. 3.5.7'den önceki adlar ayraç olarak
    " - " taşır (T028: artık " · "); onlar da tanınır ki güncellemede ve kaldırmada silinsin. Kaldırma kısayollarının
    hem yeni hem eski adları (ESKI_KALDIR_ADLARI) tanınır."""
    adlar = sorted({ortak.URUN_VARSAYILAN, *ortak.ESKI_URUN_ADLARI, ad})
    kisa_desen = [f"{kisa}{ayrac}UYAP*.lnk" for ayrac in (AYRAC, " - ")] if kisa and kisa not in adlar else []
    return [d.format(a) for a in adlar for d in (DESENLER if a == ortak.URUN_VARSAYILAN else ESKI_DESENLER)] \
        + kisa_desen + [varsayilan + ".lnk" for varsayilan, _ in KALDIR_ADLARI.values()] \
        + [eski + ".lnk" for eski in ESKI_KALDIR_ADLARI]


# Kısayol adlarında ürün adı ile kısayolun adı arasındaki ayraç (T028: sürüm notlarındaki gibi orta nokta; tire yok).
AYRAC = " · "

ESKI_KISAYOLLAR = ("ArthurLegal - Tapu.cmd", "ArthurLegal - UYAP Tarayıcısı.cmd",
                   "ArthurLegal - Güncellemeleri Denetle.cmd", "ArthurLegal - Başlangıç Rehberi.url")


# Kendi simgesini alan paketler (ana simge Hukuk Bürosu ve Kurumsal'ındır): "<ad> · <paket> <sürüm>".
PROFIL_SIMGELERI = ("adliye", "akademisyen", "profesyonel", "bireysel")


def _kisayol_listesi() -> list:
    """(yol, hedef, argüman, açıklama) dörtlüleri. Adlar ürün adını taşır (ortak.urun_adi): genel kurulumda
    Arthur, büroya özel kurulumda büronun ürün adı. Ana simge Claude'u açar, paneli gösterir.

    Her ad sonda çalışan kodun sürümünü taşır (ortak.surum: bu dosyanın sürüm klasöründeki surum.txt):
    "<ad> 2.4.0", "<ad> · Tapu 2.4.0". Güncelleyici adları ancak yeni sürüm doğrulanıp etkin olunca, o
    sürümün koduyla yeniden yazar; güncelleme olmadıysa ad eski numarada kalır. macOS: _mac_kisayol_listesi."""
    if ortak.MAC:
        return _mac_kisayol_listesi()
    py, pyw, al = ortak.python_yolu(), ortak.python_yolu(pencereli=True), ortak.AL
    ad, kisa, menu, masa, s = ortak.urun_adi(), ortak.kisa_ad(), _menu(), _masaustu(), ortak.surum()
    m = KISAYOL_METNI[ortak.dil()]
    secili = ortak.moduller()
    # Kurulumda seçilen modüllere göre (ortak.moduller): Hukuk Bürosu ya da Kurumsal seçildiyse ana simge "<ad> <s>";
    # Courthouse, Akademisyen, Profesyonel ve Bireysel kendi simgesini ("<ad> · Courthouse <s>"), Tapu kendi simgesini
    # alır. Seçimden çıkarılan modülün simgesi eski_kisayollari_temizle'de gider ("<ad> · *" deseni).
    simgeler = []
    if {"hukuk-burosu", "kurumsal"} & set(secili):
        simgeler.append((f"{ad} {s}.lnk", (pyw, f'-B "{al}" kisayol baslat', _metin(m, "ana", s))))
    for profil in PROFIL_SIMGELERI:
        if profil in secili:
            simgeler.append((f"{ad}{AYRAC}{m[profil]} {s}.lnk",
                             (pyw, f'-B "{al}" kisayol baslat {profil}', _metin(m, profil + "_aciklama", s))))
    if ortak.bilesen_var("tapu"):
        simgeler.append((f"{ad}{AYRAC}Tapu {s}.lnk", (pyw, f'-B "{al}" kisayol tapu', m["tapu"].format(s=s))))
    liste = [(klasor / dosya, *hedef) for klasor in (masa, menu) for dosya, hedef in simgeler] + [
        (menu / f"{ad}{AYRAC}{m['rehber']} {s}.lnk", ortak.rehber_dosyasi(), "", m["rehber_aciklama"]),
        (menu / f"{ad}{AYRAC}{m['guncelle']} {s}.lnk", py, f'-B "{al}" guncelle', m["guncelle_aciklama"]),
    ]
    if "claude" in ortak.asistanlar():  # 'Use a folder' Claude Desktop'ındır (ChatGPT'de Projects paketi yok, K22)
        liste.insert(len(liste) - 1, (menu / f"{ad}{AYRAC}{m['proje']} {s}.lnk", proje.kok(), "", m["proje_aciklama"]))
    if ortak.hafiza_acik():
        liste.append((menu / f"{ad}{AYRAC}{m['hafiza']} {s}.lnk", hafiza.kasa(), "", m["hafiza_aciklama"]))
    # UYAP için tek simge: UYAP Dashboard. UYAP'a giriş tarayıcısını Dashboard kendisi açar. Maskeleme
    # olmadan açılmaz: avukat paketi, ArthurMask ve köprü birlikteyse eklenir (ortak.uyap_acik). Ad kısa
    # addan ("<kısa ad> · UYAP Dashboard").
    if ortak.uyap_acik():
        dashboard = (pyw, f'-B "{al}" kisayol uyap-ekran', _metin(m, "uyap", s))
        liste += [(masa / f"{kisa}{AYRAC}UYAP Dashboard {s}.lnk", *dashboard),
                  (menu / f"{kisa}{AYRAC}UYAP Dashboard {s}.lnk", *dashboard)]
    return liste


def _mac_kisayol_listesi() -> list:
    """macOS: (yol, hedef, argüman, açıklama). Paket ve Tapu uygulamaları ~/Applications'ta (Launchpad), masaüstünde
    takma adları (hedefi uygulamadır); yardımcılar ~/Applications/<ürün> klasöründe; ArthurMask kuruluysa onun da
    masaüstü takma adı. Masaüstü takma adları Windows'taki gibi sonda çalışan kodun sürümünü taşır ("<ad> 3.0.12",
    "<ad> Tapu 3.0.12"); uygulamaların adları sürüm taşımaz (Dock'a eklenen simge güncellemede kopmasın), sürüm
    uygulamanın bilgisindedir (mac.py)."""
    ad, menu, s = ortak.urun_adi(), _menu(), ortak.surum()
    m = KISAYOL_METNI[ortak.dil()]
    py, al, secili = ortak.python_yolu(), shlex.quote(str(ortak.AL)), ortak.moduller()
    simgeler = []
    if {"hukuk-burosu", "kurumsal"} & set(secili):
        simgeler.append((f"{ad}.app", f"-B {al} kisayol baslat", _metin(m, "ana", s)))
    for profil in PROFIL_SIMGELERI:
        if profil in secili:
            simgeler.append((f"{ad} {m[profil]}.app", f"-B {al} kisayol baslat {profil}",
                             _metin(m, profil + "_aciklama", s)))
    if ortak.bilesen_var("tapu"):
        simgeler.append((f"{ad} Tapu.app", f"-B {al} kisayol tapu", m["tapu"].format(s=s)))
    uyg = mac.uygulamalar()
    liste = [(uyg / dosya, py, arg, aciklama) for dosya, arg, aciklama in simgeler]
    liste += [(mac.masaustu() / f"{Path(dosya).stem} {s}.app", uyg / dosya, "", aciklama)
              for dosya, _, aciklama in simgeler]
    mask = ortak.mask_uygulamasi()
    if mask and "mask" in secili:
        # Takma adın adı uygulamanın adından değil buradan gelir: eski adlı uygulamada da bitişik yazılır ve öteki
        # simgeler gibi sürüm taşır (ArthurMask'in kendi sürümü; okunamadıysa sürümsüz).
        liste.append((mac.masaustu() / (Path(_mask_masa_adi()).stem + ".app"), mask, "", "ArthurMask"))
    acici = Path("/usr/bin/open")
    liste += [
        (menu / f"{m['rehber']}.app", acici, shlex.quote(str(ortak.rehber_dosyasi())), m["rehber_aciklama"]),
        *([(menu / f"{m['proje']}.app", acici, shlex.quote(str(proje.kok())), m["proje_aciklama"])]
          if "claude" in ortak.asistanlar() else []),
        (menu / f"{m['guncelle']}.app", py, f"-B {al} guncelle --bildir", m["guncelle_aciklama"]),
        (menu / f"{_kaldir_adi(ad)}.app", Path("/bin/sh"), shlex.quote(str(ortak.KOK / "KALDIR.command")), _kaldir_adi(ad)),
    ]
    if ortak.hafiza_acik():
        liste.append((menu / f"{m['hafiza']}.app", acici, shlex.quote(str(hafiza.kasa())), m["hafiza_aciklama"]))
    return liste


# ArthurMask'in masaüstü simgesi. Windows'ta simgeyi ArthurMask'in kendi kurulumu koyar: sürümsüz ("ArthurMask"),
# 1.1.2 ve öncesinde ayrı yazılmış eski adla. Bu kurulum onu öteki simgeler gibi adlandırır: "ArthurMask <sürüm>"
# (ArthurMask'in kendi sürümü). Kısayolun içeriğine dokunulmaz: hedef ve simge ArthurMask'in kısayolundan kopyalanır,
# yalnız ad değişir.
# Başlat menüsü (T050, karar A23 "sürümlü olsun"): ArthurMask 1.5.1 kurulumundan beri kendi iki kısayolunu sürümlü yazar
# ("ArthurMask <sürüm>", "ArthurMask Kullanım Notları <sürüm>"; arthur-mask T049). 1.5.0 ve öncesi sürümsüz ya da ayrı
# yazılmış eski adla yazar: bu kurulum onları kurulu sürümün adına çevirir, öteki adlarını siler. Sürümsüz ad hiç yazılmaz.
MASK_KURULUM_ADLARI = ("Arthur Mask.lnk", "ArthurMask.lnk")  # 1.5.0 ve öncesi kurulumun masaüstüne koyduğu adlar
MASK_MENU_KISAYOLLARI = (("ArthurMask", "Arthur Mask"),  # (bugünkü kök ad, 1.1.2 ve öncesindeki ayrı yazılmış ad)
                         ("ArthurMask Kullanım Notları", "Arthur Mask Kullanım Notları"))


def _mask_adi_surumu() -> str | None:
    """Kısayol adına yazılacak ArthurMask sürümü; okunamıyorsa None (ad uydurulmaz)."""
    s = ortak.mask_surumu()
    return s if s and s != "0.0.0" else None


def _mask_masa_adi() -> str:
    """Masaüstü simgesinin adı: "ArthurMask <sürüm>.lnk"; sürüm okunamadıysa sürümsüz."""
    s = _mask_adi_surumu()
    return f"ArthurMask {s}.lnk" if s else "ArthurMask.lnk"


def _mask_menu_adlari(kok: str, eski: str) -> list:
    """Başlat menüsünde tek bir ArthurMask kısayolunun bulunan bütün adları: sürümlü, sürümsüz ve eski ayrı yazılmış."""
    programlar = _programlar()
    if not programlar.is_dir():
        return []
    return sorted({y for desen in (f"{kok}.lnk", f"{eski}.lnk", f"{kok} [0-9]*.lnk") for y in programlar.glob(desen)},
                  key=lambda y: (ortak.surum_demeti(y.stem[len(kok):]), y.name))


def _mask_menu_plani() -> list:
    """Başlat menüsünde yapılacaklar: [(kaynak, hedef, silinecekler)], yalnız değişecek kısayollar. Sürüm okunuyorsa
    hedef "<ad> <sürüm>.lnk"; kaynak önce o ad, sonra sürümsüz ad, eski ayrı yazılmış ad, en yeni sürümlü ad.
    Sürüm okunamıyorsa yeni ad yazılmaz: bulunan bugünkü adlardan biri kalır, eski ayrı yazılmış ad silinir."""
    s = _mask_adi_surumu()
    programlar = _programlar()
    plan = []
    for kok, eski in MASK_MENU_KISAYOLLARI:
        mevcut = _mask_menu_adlari(kok, eski)
        if not mevcut:
            continue
        if s:
            hedef = programlar / f"{kok} {s}.lnk"
            sira = (hedef, programlar / f"{kok}.lnk", programlar / f"{eski}.lnk", *reversed(mevcut))
            kaynak = next(p for p in sira if p in mevcut)
        else:
            hedef = kaynak = next((p for p in reversed(mevcut) if p.name != f"{eski}.lnk"), mevcut[0])
        sil = [p for p in mevcut if p not in (kaynak, hedef)]
        if kaynak != hedef or sil:
            plan.append((kaynak, hedef, sil))
    return plan


def _mask_masa_kisayollari() -> list:
    """Masaüstündeki ArthurMask kısayolları, hangi adla olursa olsun (eski ad, sürümsüz, sürümlü)."""
    masa = _masaustu()
    if not masa.is_dir():
        return []
    return sorted({y for desen in (*MASK_KURULUM_ADLARI, "ArthurMask [0-9]*.lnk") for y in masa.glob(desen)})


def mask_kisayolu_eski_mi() -> bool:
    """Masaüstündeki ya da Başlat menüsündeki ArthurMask kısayolu beklenen addan başka bir ad mı taşıyor (eski ad,
    sürümsüz, önceki sürüm)? Kullanıcının sildiği simge eksik sayılmaz. ArthurMask kaldırıldıysa bizim yazdığımız ya
    da adını çevirdiğimiz sürümlü kısayollar artıktır."""
    if ortak.MAC:
        return False
    mevcut = _mask_masa_kisayollari()
    if not ortak.mask_python():
        return any(y.name not in MASK_KURULUM_ADLARI for y in mevcut) or bool(_mask_menu_surumluler())
    beklenen = _mask_masa_adi()
    return any(y.name != beklenen for y in mevcut) or bool(_mask_menu_plani())


def _mask_menu_surumluler() -> list:
    programlar = _programlar()
    if not programlar.is_dir():
        return []
    return [y for kok, _ in MASK_MENU_KISAYOLLARI for y in programlar.glob(f"{kok} [0-9]*.lnk")]


def mask_kisayolu_esitle() -> None:
    """Windows: Başlat menüsündeki iki ArthurMask kısayolunu kurulu sürümün adına çevirir ("ArthurMask <sürüm>",
    "ArthurMask Kullanım Notları <sürüm>"), öteki adlarını siler; masaüstündeki simgeyi de "ArthurMask <sürüm>" yapar,
    eski adlıları siler. Masaüstünde hiç simge yoksa yalnız ArthurMask bu kurulumda seçildiyse ekler. ArthurMask
    kaldırıldıysa bizim yazdığımız sürümlü kısayolları siler. Sürümsüz Başlat menüsü kısayolu hiç yazılmaz."""
    if ortak.MAC:
        return
    masa, programlar = _masaustu(), _programlar()
    mevcut = _mask_masa_kisayollari()
    try:
        if not ortak.mask_python():
            for y in mevcut:
                if y.name not in MASK_KURULUM_ADLARI:
                    y.unlink(missing_ok=True)
            for y in _mask_menu_surumluler():
                y.unlink(missing_ok=True)
            return
        for kaynak, hedef, sil in _mask_menu_plani():
            if kaynak != hedef:
                kaynak.rename(hedef)
            for y in sil:
                y.unlink(missing_ok=True)
        if not mevcut and "mask" not in ortak.moduller():
            return
        hedef = masa / _mask_masa_adi()
        # Kaynak önce Başlat menüsündeki kısayol: ArthurMask her kurulumunda onu yeniden yazar.
        s = _mask_adi_surumu()
        menu = ((programlar / f"ArthurMask {s}.lnk",) if s else ()) + (programlar / "ArthurMask.lnk",)
        kaynak = next((p for p in (*menu, *mevcut) if p.exists()), None)
        if kaynak is None:
            return
        if kaynak != hedef:
            shutil.copy2(kaynak, hedef)
        for y in mevcut:
            if y.name != hedef.name:
                y.unlink(missing_ok=True)
    except OSError as e:
        ortak.gunluk("kurulum", f"ArthurMask kısayolu eşitlenemedi: {e!r}")


def eski_surumlu_kisayol_var() -> bool:
    """Bu kurulumun kısayollarından biri çalışan sürümden başka bir numara (ya da hiç numara) taşıyor mu?
    Güncelleme yarıda kaldıysa ya da ad yazılamadıysa güncelleyici bir sonraki denetimde düzeltir."""
    if ortak.MAC:
        return mac.eski_surumlu_kisayol_var(_kisayol_listesi(), ortak.surum())
    s, menu = ortak.surum(), _menu()
    kaldir = _kaldir_adi(ortak.urun_adi()) + ".lnk"
    for klasor in _kisayol_klasorleri(menu):
        for desen in _desenler(ortak.urun_adi(), ortak.kisa_ad()):
            for y in klasor.glob(desen):
                if y.suffix.lower() == ".lnk" and y.name != kaldir and not y.stem.endswith(" " + s):
                    return True
    return mask_kisayolu_eski_mi()


# Kurulum betiğindeki AppId (kurulum/ArthurLegal.iss) ile aynı olmalı; test karşılaştırır.
KALDIRMA_ANAHTARI = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\{5B7A1E2C-9D4F-4C8B-A6E3-2F1D0C9B8A71}_is1"


def programlar_listesi_yaz() -> bool:
    """Windows programlar listesindeki ad ve sürüm, çalışan kodun sürümüyle: kurulum betiği bunları yalnız
    kurulumda yazar, sessiz güncellemeden sonra eski numara kalırdı. Girdi yoksa (zip kurulumu) bir şey yapmaz.
    macOS'ta programlar listesi yoktur (sürüm uygulamaların bilgisindedir)."""
    if ortak.MAC:
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KALDIRMA_ANAHTARI, 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, "DisplayName", 0, winreg.REG_SZ, f"{ortak.urun_adi()} {ortak.surum()}")
            winreg.SetValueEx(k, "DisplayVersion", 0, winreg.REG_SZ, ortak.surum())
        return True
    except (ImportError, OSError):
        return False


# WScript.Shell .lnk dosya adını ANSI kod sayfasına çevirir: Türkçe olmayan Windows'ta "ş", "ı", "ğ"
# bozulur ("Başlangıç" -> "Baslangiç") ve kullanıcı adında bu harfler varsa hedef yol da bozulabilir.
# IShellLinkW + IPersistFile Unicode'dur; Add-Type ile derlenir (Akıllı Uygulama Denetimi açıkken denendi).
_KISAYOL_CS = r"""
using System;
using System.Runtime.InteropServices;
using System.Runtime.InteropServices.ComTypes;
using System.Text;
[ComImport, Guid("00021401-0000-0000-C000-000000000046")] class ArthurShellLink {}
[ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("000214F9-0000-0000-C000-000000000046")]
interface IArthurShellLinkW {
  void GetPath([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder f, int c, IntPtr d, uint fl);
  void GetIDList(out IntPtr p); void SetIDList(IntPtr p);
  void GetDescription([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder n, int c);
  void SetDescription([MarshalAs(UnmanagedType.LPWStr)] string n);
  void GetWorkingDirectory([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder d, int c);
  void SetWorkingDirectory([MarshalAs(UnmanagedType.LPWStr)] string d);
  void GetArguments([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder a, int c);
  void SetArguments([MarshalAs(UnmanagedType.LPWStr)] string a);
  void GetHotkey(out short h); void SetHotkey(short h);
  void GetShowCmd(out int s); void SetShowCmd(int s);
  void GetIconLocation([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder p, int c, out int i);
  void SetIconLocation([MarshalAs(UnmanagedType.LPWStr)] string p, int i);
  void SetRelativePath([MarshalAs(UnmanagedType.LPWStr)] string p, uint r);
  void Resolve(IntPtr h, uint f);
  void SetPath([MarshalAs(UnmanagedType.LPWStr)] string f);
}
public static class ArthurKisayol {
  public static void Yaz(string yol, string hedef, string arg, string calisma, string aciklama, string ikon) {
    var l = (IArthurShellLinkW)new ArthurShellLink();
    l.SetPath(hedef); if (arg.Length > 0) l.SetArguments(arg); l.SetWorkingDirectory(calisma);
    l.SetDescription(aciklama); if (ikon.Length > 0) l.SetIconLocation(ikon, 0);
    ((IPersistFile)l).Save(yol, true);
  }
}
"""


def kisayollar_yaz() -> None:
    """Simgeli .lnk kısayolları (IShellLinkW, Unicode). Add-Type engellenirse .cmd yedeğine düşer. macOS'ta
    uygulamalar, masaüstü takma adları ve kaldırma betiği (mac.py)."""
    if ortak.MAC:
        liste, kaldir = _kisayol_listesi(), ortak.KOK / "KALDIR.command"
        kaldir.write_text(mac.kaldirma_betigi(ortak.KOK, ortak.urun_adi(), ortak.dil()), encoding="utf-8")
        kaldir.chmod(0o755)
        mac.kisayollar_yaz(liste, _menu(), _simge(), ortak.surum())
        mac.eski_kisayollari_temizle(liste, _menu(), ortak.urun_adi())
        return
    menu = _menu()
    menu.mkdir(parents=True, exist_ok=True)
    ikon = _simge()
    tirnak = lambda s: str(s).replace("'", "''")  # noqa: E731
    satirlar = ["$ErrorActionPreference = 'Stop'", "Add-Type -TypeDefinition @'", _KISAYOL_CS.strip(), "'@"]
    for yol, hedef, arg, aciklama in _kisayol_listesi():
        satirlar.append(f"[ArthurKisayol]::Yaz('{tirnak(yol)}', '{tirnak(hedef)}', '{tirnak(arg)}', "
                        f"'{tirnak(ortak.KOK)}', '{tirnak(aciklama)}', '{tirnak(ikon) if ikon.exists() else ''}')")
    betik = ortak.VERI / "kisayollar.ps1"
    betik.parent.mkdir(parents=True, exist_ok=True)
    betik.write_text("\n".join(satirlar) + "\n", encoding="utf-8-sig")
    try:
        sonuc = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(betik)],
                               capture_output=True, creationflags=ortak.PENCERESIZ, timeout=180)
        tamam = sonuc.returncode == 0 and all(y.exists() for y, *_ in _kisayol_listesi())
        if not tamam:
            ortak.gunluk("kurulum", "kısayol betiği: " + sonuc.stderr.decode("utf-8", "replace")[-400:])
    except (OSError, subprocess.SubprocessError) as e:
        ortak.gunluk("kurulum", f"kısayol betiği çalışmadı: {e!r}")
        tamam = False
    finally:
        betik.unlink(missing_ok=True)
    kalacak = {y for y, *_ in _kisayol_listesi()} | {menu / (_kaldir_adi(ortak.urun_adi()) + ".lnk")}
    if not tamam:
        ortak.gunluk("kurulum", "kısayollar .cmd yedeğiyle yazıldı (COM kullanılamadı)")
        kalacak |= _kisayol_cmd_yedegi()  # yedek de kalır; yoksa aşağıdaki temizlik onu eski kısayol sayıp siler
    eski_kisayollari_temizle(menu, kalacak)
    mask_kisayolu_esitle()
    (ortak.KOK / "KALDIR.cmd").write_text(kaldir_cmd_metni(), encoding="ascii")


def kaldir_cmd_metni() -> str:
    """KALDIR.cmd: kayıtları siler (kur --kaldir; masa geçmişini sorar, varsayılan kalır), sonra kurulum klasörünü
    siler. Masa geçmişi kurulum klasörünün dışındadır (ortak.MASA_GECMISI): rmdir ona dokunmaz (T078).
    Kurulum klasörü yalnız kur 0 döndüyse ve eski yerde (veri\\masa-gecmisi) 2*.json kalmadıysa silinir (T078 F4, F6)."""
    kok = "%LOCALAPPDATA%\\Programs\\ArthurLegal"
    # 3: kurulum klasöründe taşınamayan masa kaydı var (T078 F4); kur nedenini konsola kendi dilinde yazdı, hiçbir şey
    # silmedi. Python yoksa, başka bir kodla bittiyse (çöktü) ya da eski yerde yine kayıt varsa (Inno EskiGecmisKaldi
    # gibi dosyaya bakılır) klasör silinmez; Python'a güvenilemediği için neden .cmd'nin kendisinden, üç dilde ASCII
    # yazımıyla gelir (F6). %errorlevel% her satırda ayrı açılır; eksi çıkış kodları (Windows çökmesi) da yakalanır.
    return ("@echo off\r\nchcp 65001 >nul\r\n"
            f'if not exist "{kok}\\runtime\\python.exe" goto durdu\r\n'
            f'"{kok}\\runtime\\python.exe" -B "{kok}\\bin\\al.py" kur --kaldir --gecmisi-sor\r\n'
            "if %errorlevel% equ 3 (pause & exit /b 3)\r\n"
            "if %errorlevel% neq 0 goto durdu\r\n"
            f'if exist "{kok}\\veri\\masa-gecmisi\\2*.json" goto durdu\r\n'
            f'start "" cmd /c "timeout /t 3 >nul & rmdir /s /q "{kok}""\r\n'
            "exit /b 0\r\n"
            ":durdu\r\n"
            + "".join(_echo_satirlari(ortak.KALDIRMA_YARIDA[d].format(yol=f"{kok}\\veri\\masa-gecmisi")) + "echo.\r\n"
                      for d in ("tr", "az", "en"))
            + "pause\r\nexit /b 3\r\n")


# KALDIR.cmd ASCII yazılır (cmd.exe dosyayı açılıştaki kod sayfasıyla okur; chcp 65001 satırı ondan sonra gelir).
# Türkçe ve Azerbaycanca harfler en yakın Latin harfine iner: ı i, ş s, ğ g, ç c, ö o, ü u, ə e, â a (T078 F6).
_ASCII_YAZIM = str.maketrans("ıİşŞğĞçÇöÖüÜəƏâÂîÎûÛ", "iIsSgGcCoOuUeEaAiIuU")


def ascii_yazim(metin: str) -> str:
    """Metni KALDIR.cmd'ye yazılabilir ASCII'ye indirir; eşlenmeyen bir harf kalırsa UnicodeEncodeError (test yakalar)."""
    sonuc = metin.translate(_ASCII_YAZIM)
    sonuc.encode("ascii")
    return sonuc


def _echo_satirlari(metin: str) -> str:
    """Çok satırlı metni cmd echo satırlarına çevirir: boş satır echo., cmd'nin özel karakterleri ^ ile kaçışlı."""
    satirlar = []
    for satir in ascii_yazim(metin).split("\n"):
        for c in "^&|<>":
            satir = satir.replace(c, "^" + c)
        satirlar.append(f"echo {satir}\r\n" if satir else "echo.\r\n")
    return "".join(satirlar)


GECMIS_EVET = {"tr": ("e", "evet"), "en": ("y", "yes"), "az": ("b", "bəli", "beli")}
GECMIS_ISTEMI = {"tr": "Silinsin mi? (e = evet, sil; Enter = hayır, kalsın): ",
                 "en": "Delete it? (y = yes, delete; Enter = no, keep it): ",
                 "az": "Silinsin? (b = bəli, sil; Enter = xeyr, qalsın): "}


def gecmisi_sor(girdi=input, cikti=print) -> bool:
    """KALDIR.cmd'nin konsolunda masa geçmişinin de silinip silinmeyeceğini kurulumun dilinde sorar. Yalnız açık
    "evet" siler; boş cevap, başka her cevap, konsol yokluğu (sessiz kaldırma) ya da okuma hatası geçmişi bırakır.
    Silinen yalnız masa geçmişi klasörüdür. Silindiyse True."""
    d = ortak.dil()
    yol = ortak.MASA_GECMISI
    if yol is None or not yol.exists():   # ev klasörü bulunamadı (ortak.gecerli_ev): sorulmaz, silinmez
        return False
    try:
        if girdi is input and not sys.stdin.isatty():
            return False
        cikti("\n" + ortak.GECMIS_SORUSU[d].format(yol=yol) + "\n")
        cevap = girdi(GECMIS_ISTEMI[d]).strip().casefold()
    except (EOFError, OSError, KeyboardInterrupt):
        return False
    if cevap not in GECMIS_EVET[d]:
        ortak.gunluk("kurulum", "kaldırma: masa geçmişi kaldı")
        return False
    shutil.rmtree(yol, ignore_errors=True)
    silindi = not yol.exists()
    ortak.gunluk("kurulum", f"kaldırma: masa geçmişi {'silindi' if silindi else 'silinemedi'} (kullanıcı istedi)")
    return silindi


def eski_kisayollari_temizle(menu: Path, kalacak: set) -> None:
    """Önceki sürümlerden (UYAP, .cmd, .url) ve ürün adı değiştiyse önceki adla (ArthurLegal, büro adı) kalan
    kısayolları siler; boş kalan eski Başlat menüsü klasörleri de gider."""
    if ortak.MAC:
        mac.eski_kisayollari_temizle([(y,) for y in kalacak], menu, ortak.urun_adi())
        return
    for klasor in _kisayol_klasorleri(menu):
        for desen in _desenler(ortak.urun_adi(), ortak.kisa_ad()):
            for y in klasor.glob(desen):
                if y not in kalacak:
                    y.unlink(missing_ok=True)
    _bos_eski_menuleri_sil(menu)


def _kisayol_cmd_yedegi() -> set:
    """COM yoksa: .cmd ve .url kısayolları; yazılan yolları döner. İçerik saf ASCII (yol %LOCALAPPDATA% ile çözülür)."""
    yazilan = set()
    kok = "%LOCALAPPDATA%\\Programs\\ArthurLegal"
    urun, s = ortak.urun_adi(), ortak.surum()
    for yol, hedef, arg, _ in _kisayol_listesi():  # paket ve Tapu simgeleri, seçilen modüllere göre
        if Path(hedef).name != "pythonw.exe":
            continue
        komut = f'"{kok}\\runtime\\pythonw.exe" ' + arg.replace(f'"{ortak.AL}"', f'"{kok}\\bin\\al.py"')
        yol.parent.mkdir(parents=True, exist_ok=True)
        cmd = yol.with_suffix(".cmd")
        cmd.write_text(f'@echo off\r\nstart "" {komut}\r\n', encoding="ascii")
        yazilan.add(cmd)
    adres = quote(str(ortak.rehber_dosyasi()).replace(chr(92), "/"), safe=":/")
    rehber = _menu() / f"{urun}{AYRAC}{KISAYOL_METNI[ortak.dil()]['rehber']} {s}.url"
    rehber.write_text(f"[InternetShortcut]\r\nURL=file:///{adres}\r\n", encoding="ascii")
    return yazilan | {rehber}


def kisayollar_sil() -> None:
    if ortak.MAC:
        mac.kisayollar_sil(ortak.urun_adi(), _menu())
        return
    menu = _menu()
    for klasor in _kisayol_klasorleri(menu):
        for desen in _desenler(ortak.urun_adi(), ortak.kisa_ad()):
            for y in klasor.glob(desen):
                y.unlink(missing_ok=True)
    if menu.is_dir() and not any(menu.iterdir()):
        menu.rmdir()
    _bos_eski_menuleri_sil(menu)


def run_anahtari(yaz: bool) -> None:
    """Oturum açılışında sessiz güncelleme: Windows'ta Run anahtarı, macOS'ta LaunchAgent."""
    if ortak.MAC:
        mac.ajan(yaz, ortak.python_yolu(), ortak.AL)
        return
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_ANAHTARI, 0, winreg.KEY_SET_VALUE) as k:
            if yaz:
                winreg.SetValueEx(k, RUN_ADI, 0, winreg.REG_SZ,
                                  f'"{ortak.RUNTIME / "pythonw.exe"}" -B "{ortak.AL}" guncelle --sessiz')
            else:
                winreg.DeleteValue(k, RUN_ADI)
    except (ImportError, OSError):
        pass


# Modül adları ve kısa açıklamaları; zip kurulumunun konsol sorusunda. Kurulum sihirbazındaki metinler
# kurulum/ArthurLegal.iss'tedir ([CustomMessages] Modul*), iki yer aynı tutulur.
MODUL_METNI = {
    "tr": {"hukuk-burosu": ("Hukuk Bürosu", "avukatlar için dilekçe, sözleşme, içtihat ve mevzuat araştırması"),
           "kurumsal": ("Kurumsal Asistan", "şirket hukuk birimleri için sözleşme, uyum ve KVKK işleri"),
           "adliye": ("Courthouse", "hâkim ve kalem için tarafsız taslak: gerekçe, tensip, müzekkere, tebligat"),
           "akademisyen": ("Akademisyen", "hukuk akademisyenleri için literatür, atıf, dergi seçimi, yayın etiği"),
           "profesyonel": ("Profesyonel", "avukat olmayanlar için kendi şirketi ya da işi: İSG, kamu ilişkileri, startup, yazılım; şimdilik ücretsiz"),
           "bireysel": ("Bireysel", "avukat olmayanlar için kendi gündelik işi: kira, tüketici, iş, aile, miras, icra"),
           "tapu": ("ArthurTapu", "ada/parsel ya da yer adıyla TKGM'den canlı parsel, kroki ve harç"),
           "mask": ("ArthurMask", "belgeleri yapay zekâya vermeden önce bu bilgisayarda maskeler"),
           "hafiza": ("Arthur Hafıza", "tercihleri, düzeltmeleri ve son oturumu sohbetler arasında bu bilgisayarda tutar")},
    "en": {"hukuk-burosu": ("Law Firm", "for lawyers: petitions, contracts, case-law and legislation research"),
           "kurumsal": ("Corporate Assistant", "for in-house legal teams: contracts, compliance, data protection"),
           "adliye": ("Courthouse", "for judges and court clerks: neutral drafts of reasoning, orders, writs, service"),
           "akademisyen": ("Academician", "for legal academics: literature, citations, journal choice, ethics"),
           "profesyonel": ("Professional", "for non lawyers, their own company or work: safety, public affairs, startups, software; free for now"),
           "bireysel": ("Personal", "for non lawyers, their own everyday matters: rent, consumer, work, family, inheritance"),
           "tapu": ("ArthurTapu", "live Turkish land-registry parcels (TKGM) with sketch and fees"),
           "mask": ("ArthurMask", "masks documents on this computer before the AI sees them"),
           "hafiza": ("Arthur Memory", "keeps preferences, corrections and the last session on this computer, across chats")},
    "az": {"hukuk-burosu": ("Hüquq Bürosu", "vəkillər üçün ərizə, müqavilə, məhkəmə təcrübəsi və qanunvericilik araşdırması"),
           "kurumsal": ("Korporativ Köməkçi", "şirkətlərin hüquq şöbələri üçün müqavilə, uyğunluq və KVKK işləri"),
           "adliye": ("Courthouse", "hakim və məhkəmə dəftərxanası üçün neytral qaralamalar: əsaslandırma, qərardadlar, "
                                    "rəsmi sorğular, bildirişlər"),
           "akademisyen": ("Akademik", "hüquqşünas akademiklər üçün ədəbiyyat, istinad, jurnal seçimi, nəşr etikası"),
           "profesyonel": ("Peşəkar", "vəkil olmayanlar üçün öz şirkəti ya da işi: əməyin mühafizəsi, dövlət əlaqələri, startap, proqram; hələlik pulsuz"),
           "bireysel": ("Fərdi", "vəkil olmayanlar üçün öz gündəlik işi: kirayə, istehlakçı, əmək, ailə, miras, icra"),
           "tapu": ("ArthurTapu", "ada/parsel və ya yer adı ilə TKGM-dən canlı parsel, kroki və rüsum"),
           "mask": ("ArthurMask", "sənədləri süni intellektə verməzdən əvvəl bu kompüterdə maskalayır"),
           "hafiza": ("Arthur Yaddaş", "seçimləri, düzəlişləri və son sessiyanı söhbətlər arasında bu kompüterdə saxlayır")},
}

# Zip kurulumunun konsol metinleri (dil sorulmaz: önceki kurulumun dili, yoksa sistemin dili).
ZIP_METNI = {
    "tr": {"soru": "Hangi modüller kurulsun? Listenin başındaki paketlerden en az biri gerekir.",
           "mask": "ArthurMask bu yolla kurulamaz.",
           "numara": "Numaraları virgülle yazın (ör. 3,7)",
           "hata": "Listedeki numaraları yazın; paketlerden en az biri olmalı.",
           "kuruluyor": "Arthur {s} kuruluyor: {kok}"},
    "en": {"soru": "Which modules should be installed? At least one of the packages at the top of the list is needed.",
           "mask": "ArthurMask cannot be installed this way.",
           "numara": "Type the numbers separated by commas (e.g. 3,7)",
           "hata": "Please type the numbers from the list, including at least one package.",
           "kuruluyor": "Arthur {s} is being installed: {kok}"},
    "az": {"soru": "Hansı modullar quraşdırılsın? Siyahının əvvəlindəki paketlərdən ən azı biri lazımdır.",
           "mask": "ArthurMask bu yolla quraşdırıla bilməz.",
           "numara": "Nömrələri vergüllə yazın (məs. 3,7)",
           "hata": "Siyahıdakı nömrələri yazın; paketlərdən ən azı biri olmalıdır.",
           "kuruluyor": "Arthur {s} quraşdırılır: {kok}"},
}


def zip_secimi(dil: str, onceki: list | None = None, girdi=input, kimlik: str | None = None) -> list:
    """Zip kurulumunda modül seçimi, konsolda numarayla. ArthurMask bu yolla kurulamaz (Akıllı Uygulama Denetimi imzasız
    kurulumu engeller), sorulmaz. Enter: önceki seçim. Konsol yoksa (girdi okunamıyorsa) önceki seçim, o da yoksa 2.5.0
    öncesinin modülleri; kurulum yarıda kalmaz. Kimlik verildiyse ("Kimsiniz?" sorusu, zip_kimlik) liste o kimliğin
    gördükleridir (ortak.gorunen_moduller) ve Enter'ın seçimi kimliğin ön seçimidir (ortak.kimlik_on_secimi; araçlar,
    Tapu ve Hafıza, her kimlikte içindedir, A77)."""
    secenekler = [m for m in (ortak.gorunen_moduller(kimlik) if kimlik else ortak.MODULLER) if m != "mask"]
    if kimlik:
        onceki = ortak.kimlik_on_secimi(kimlik, onceki)
    onceki = [m for m in (onceki or []) if m in secenekler]
    metin, z = MODUL_METNI[dil], ZIP_METNI[dil]
    print(z["soru"])
    for no, m in enumerate(secenekler, 1):
        print(f"  {no}  {metin[m][0]} - {metin[m][1]}")
    print(z["mask"])
    soru = z["numara"]
    if onceki:
        soru += " [Enter: " + ", ".join(metin[m][0] for m in onceki) + "]"
    soru += ": "
    for _ in range(20):
        try:
            cevap = girdi(soru).strip()
        except (EOFError, OSError):
            return onceki or [m for m in ortak.ESKI_SECIM if m != "mask"]
        if not cevap and onceki:
            return onceki
        try:
            nolar = [int(x) for x in cevap.replace(" ", "").split(",") if x]
            if not nolar or any(not 1 <= n <= len(secenekler) for n in nolar):
                raise ValueError(cevap)
            return ortak.secim_coz(",".join(secenekler[n - 1] for n in nolar), kimlik)
        except ValueError:
            print(z["hata"])
    return onceki or [m for m in ortak.ESKI_SECIM if m != "mask"]


# "Kimsiniz?" sorusu (T051, A27): kurulum sihirbazındaki kimlik ekranının konsol karşılığı. Metinler
# kurulum/ArthurLegal.iss'teki Kimlik_* iletileriyle aynı tutulur. Sıra ortak.KIMLIKLER'inkidir.
KIMLIK_METNI = {
    "tr": {"soru": "Kimsiniz? Arthur seçiminize göre kurulur.",
           "secenekler": {"avukat": ("Avukat", "baroya kayıtlı avukat ve stajyer"),
                          "sirket": ("Şirket hukukçusu", "şirket ya da kurum hukuk biriminde avukat ve hukukçu"),
                          "adliye": ("Hâkim ve kalem", "hâkim, savcı ve mahkeme kalemi"),
                          "akademisyen": ("Akademisyen", "hukuk akademisyeni ve araştırmacı"),
                          "profesyonel": ("Profesyonel", "avukat değilim; kendi şirketim ya da işim için bilgi arıyorum"),
                          "bireysel": ("Bireysel", "avukat değilim; kendi gündelik işim için bilgi arıyorum")},
           "numara": "Numarayı yazın", "hata": "1 ile 6 arasında bir numara yazın."},
    "en": {"soru": "Who are you? Arthur is installed for your choice.",
           "secenekler": {"avukat": ("Lawyer", "lawyer or trainee registered with a bar"),
                          "sirket": ("In-house lawyer", "lawyer or legal counsel in a company or institution"),
                          "adliye": ("Judge or court clerk", "judge, prosecutor or court registry"),
                          "akademisyen": ("Academician", "legal academic or researcher"),
                          "profesyonel": ("Professional", "not a lawyer; I need information for my own company or work"),
                          "bireysel": ("Personal", "not a lawyer; I need information for my own everyday matter")},
           "numara": "Type the number", "hata": "Type a number from 1 to 6."},
    "az": {"soru": "Siz kimsiniz? Arthur seçiminizə görə quraşdırılır.",
           "secenekler": {"avukat": ("Vəkil", "vəkillər kollegiyasına üzv vəkil və stajçı"),
                          "sirket": ("Şirkət hüquqşünası", "şirkətin və ya qurumun hüquq şöbəsində vəkil və hüquqşünas"),
                          "adliye": ("Hakim və dəftərxana", "hakim, prokuror və məhkəmə dəftərxanası"),
                          "akademisyen": ("Akademik", "hüquq akademiki və tədqiqatçı"),
                          "profesyonel": ("Peşəkar", "vəkil deyiləm; öz şirkətim və ya işim üçün məlumat axtarıram"),
                          "bireysel": ("Fərdi", "vəkil deyiləm; öz gündəlik işim üçün məlumat axtarıram")},
           "numara": "Nömrəni yazın", "hata": "1 ilə 6 arasında bir nömrə yazın."},
}


def zip_kimlik(dil: str, onceki: str | None = None, girdi=input) -> str:
    """Zip kurulumunda "Kimsiniz?" sorusu, konsolda numarayla. Enter: önceki kimlik (kayıtlı ya da önceki seçimden
    türetilen). İlk kurulumda varsayılan yoktur, cevap beklenir. Konsol yoksa önceki kimlik, o da yoksa avukat (seçimsiz
    sessiz kurulumun 2.5.0 öncesi modülleri gibi); kurulum yarıda kalmaz."""
    kodlar, m = ortak.KIMLIKLER, KIMLIK_METNI[dil]
    print(m["soru"])
    for no, k in enumerate(kodlar, 1):
        ad, aciklama = m["secenekler"][k]
        print(f"  {no}  {ad}: {aciklama}")
    soru = m["numara"] + (f" [Enter: {m['secenekler'][onceki][0]}]" if onceki in kodlar else "") + ": "
    for _ in range(20):
        try:
            cevap = girdi(soru).strip()
        except (EOFError, OSError):
            return onceki if onceki in kodlar else "avukat"
        if not cevap and onceki in kodlar:
            return onceki
        if cevap.isdigit() and 1 <= int(cevap) <= len(kodlar):
            return kodlar[int(cevap) - 1]
        print(m["hata"])
    return onceki if onceki in kodlar else "avukat"


# Zip kurulumunun yapay zekâ uygulaması sorusu (K21; kurulum sihirbazındaki asistan ekranının konsol karşılığı).
ASISTAN_METNI = {
    "tr": {"soru": "Arthur hangi yapay zekâ uygulamasında çalışsın?",
           "secenekler": ("Claude Desktop", "ChatGPT", "İkisi"), "numara": "Numarayı yazın", "hata": "1, 2 ya da 3 yazın."},
    "en": {"soru": "Which AI app should Arthur work in?",
           "secenekler": ("Claude Desktop", "ChatGPT", "Both"), "numara": "Type the number", "hata": "Type 1, 2 or 3."},
    "az": {"soru": "Arthur hansı süni intellekt tətbiqində işləsin?",
           "secenekler": ("Claude Desktop", "ChatGPT", "Hər ikisi"), "numara": "Nömrəni yazın", "hata": "1, 2 və ya 3 yazın."},
}


def zip_asistan(dil: str, onceki: str | None = None, girdi=input) -> str:
    """Zip kurulumunda uygulama seçimi, konsolda numarayla. Enter: önceki seçim; yoksa bu bilgisayarda kurulu olan(lar),
    hiçbiri yoksa Claude Desktop (sihirbazdaki ön işaretle aynı). Konsol yoksa Enter gibi."""
    kodlar = ortak.ASISTAN_SECIMLERI
    if onceki in kodlar:
        varsayilan = onceki
    else:
        c, g = claude_kurulu(), ortak.chatgpt_kurulu()
        varsayilan = "ikisi" if c and g else ("chatgpt" if g else "claude")
    m = ASISTAN_METNI[dil]
    print(m["soru"])
    for no, ad in enumerate(m["secenekler"], 1):
        print(f"  {no}  {ad}")
    soru = f"{m['numara']} [Enter: {m['secenekler'][kodlar.index(varsayilan)]}]: "
    for _ in range(20):
        try:
            cevap = girdi(soru).strip()
        except (EOFError, OSError):
            return varsayilan
        if not cevap:
            return varsayilan
        if cevap in ("1", "2", "3"):
            return kodlar[int(cevap) - 1]
        print(m["hata"])
    return varsayilan


def zip_kurulum() -> int:
    """Zip'ten çalıştırılınca içeriği kurulum klasörüne taşır ve kurulumu oradan sürdürür. Dil sorulmaz: önceki
    kurulumun dili, yoksa Windows'un arayüz dili (ortak.sistem_dili). Modüller konsolda sorulur (zip_secimi)."""
    kaynak = ortak.KOK
    dil = ortak.json_oku(VARSAYILAN_KOK / "veri" / "durum.json").get("dil")
    dil = dil if dil in ortak.DILLER else ortak.sistem_dili()
    kayit = ortak.json_oku(VARSAYILAN_KOK / "moduller.json")
    onceki = kayit.get("moduller") if isinstance(kayit.get("moduller"), list) else None
    # Önceki kimlik: kayıtlı (seçime uyuyorsa), yoksa önceki seçimin paketlerinden türetilen (T051 öncesi kurulum).
    onceki_kimlik = ortak._kayitli_kimlik(kayit)
    if not (onceki_kimlik and onceki and ortak.secim_kimlige_uygun(onceki_kimlik, onceki)):
        onceki_kimlik = ortak.kimlik_turet(onceki or [])
    kimlik = zip_kimlik(dil, onceki_kimlik or None)
    secim = ",".join(zip_secimi(dil, onceki, kimlik=kimlik))
    asistan = zip_asistan(dil, ortak.json_oku(VARSAYILAN_KOK / "veri" / "durum.json").get("asistan"))
    if kaynak.resolve() == VARSAYILAN_KOK.resolve():
        return main(["--kurulum", "--kisayol", "--dil", dil, "--moduller", secim, "--kimlik", kimlik,
                     "--asistan", asistan])
    print(ZIP_METNI[dil]["kuruluyor"].format(s=ortak.surum(), kok=VARSAYILAN_KOK))
    for y in sorted(kaynak.rglob("*")):
        goreli = y.relative_to(kaynak)
        if goreli.parts and goreli.parts[0] == "veri":
            continue
        hedef = VARSAYILAN_KOK / goreli
        if goreli == Path("ayar.json"):  # kullanıcının ayarları ezilmez: kur --kurulum birleştirir (ortak.ayar_birlestir)
            hedef = VARSAYILAN_KOK / ortak.YENI_AYAR
        if y.is_dir():
            hedef.mkdir(parents=True, exist_ok=True)
        else:
            hedef.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(y, hedef)
    # al.py aktif.txt'deki sürümü seçer; üzerine kurulumda o hâlâ önceki sürümdür ve kısayollar önceki sürümün
    # koduyla yazılırdı. aktif.txt yoksa en yeni sürüm seçilir; kur.py onu yeniden yazar (kurulum betiği de aynı).
    (VARSAYILAN_KOK / "aktif.txt").unlink(missing_ok=True)
    sonuc = subprocess.run([str(VARSAYILAN_KOK / "runtime" / "python.exe"), "-B",
                            str(VARSAYILAN_KOK / "bin" / "al.py"), "kur", "--kurulum", "--kisayol", "--dil", dil,
                            "--moduller", secim, "--kimlik", kimlik, "--asistan", asistan])
    return sonuc.returncode


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="ArthurLegal kurulum adımı")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--kurulum", action="store_true")
    g.add_argument("--zip-kurulum", action="store_true")
    g.add_argument("--kaydet", action="store_true")
    g.add_argument("--kaldir", action="store_true")
    g.add_argument("--gecmisi-tasi", action="store_true",
                   help="yalnız masa geçmişini eski yerden taşı; kurulum klasöründe kayıt kaldıysa 3 dön (Inno kaldırıcısı)")
    ap.add_argument("--gecmisi-sor", action="store_true",
                    help="--kaldir ile: masa geçmişi de silinsin mi diye konsolda sor (KALDIR.cmd; varsayılan: kalır)")
    ap.add_argument("--kisayol", action="store_true", help="kısayolları ve oturum açılışı güncellemesini de yaz")
    ap.add_argument("--kisayol-esitle", action="store_true",
                    help="kısayollar çalışan sürümden başka bir numara taşıyorsa yeniden yaz (güncelleyici)")
    ap.add_argument("--dil", choices=ortak.DILLER, help="kurulumun dili (kurulum sihirbazında seçilen)")
    ap.add_argument("--moduller", help="kurulumda seçilen modüller, virgülle: " + ",".join(ortak.MODULLER))
    ap.add_argument("--kimlik", choices=ortak.KIMLIKLER,
                    help="'Kimsiniz?' ekranındaki seçim; moduller.json'a yazılır, modüller ona uymalıdır")
    ap.add_argument("--arayuz", choices=ortak.ARAYUZLER,
                    help="kurulumda seçilen arayüz: yeni (Arthur Masası) ya da klasik (Claude Desktop)")
    ap.add_argument("--asistan", choices=ortak.ASISTAN_SECIMLERI,
                    help="kurulumda seçilen yapay zekâ uygulaması: claude, chatgpt ya da ikisi")
    args = ap.parse_args(argv)
    # Masa geçmişi kurulum klasörünün dışına (T078): kurulum, güncelleme ve kaldırma da taşır; kaldırıcı kurulum
    # klasörünü silmeden önce (Inno [UninstallRun], KALDIR.cmd, KALDIR.command) eski yerdeki kayıtlar kurtulur.
    try:
        sonuc = ortak.masa_gecmisini_tasi()
        if any(sonuc.values()):
            ortak.gunluk("gecmis", f"eski yerden taşındı (kur): {sonuc}")
    except OSError as e:
        ortak.gunluk("gecmis", f"eski yerden taşınamadı (kur): {e!r}")
    # Taşınamayan kayıt kurulum klasöründe kaldıysa kaldırma hiçbir şeyi silmez (T078 F4): klasörle birlikte giderdi.
    kalan = ortak.eski_gecmis_sayisi() if (args.kaldir or args.gecmisi_tasi) else 0
    if kalan:
        ortak.gunluk("gecmis", f"kaldırma durdu: kurulum klasöründe {kalan} masa kaydı taşınamadı")
        if args.kaldir:
            try:   # KALDIR.cmd konsolunda okunur; konsolsuz çalışmada (Inno runhidden) yazılamasa da 3 döner
                print(ortak.GECMIS_TASINAMADI[ortak.dil()].format(yol=ortak.ESKI_MASA_GECMISI))
            except (OSError, UnicodeError):
                pass
        return 3
    if args.gecmisi_tasi:
        return 0
    if not args.zip_kurulum:  # kurulum dosyası ayar.json'u ayar.yeni.json olarak bırakır; yayıncı anahtarları işlenir
        try:
            if ortak.ayar_birlestir():
                ortak.gunluk("kurulum", "ayar.json: kurulumun yayıncı ayarları işlendi, kullanıcı ayarları korundu")
        except OSError as e:
            ortak.gunluk("kurulum", f"ayar.json birleştirilemedi: {e!r}")
    if args.dil and not args.zip_kurulum:
        ortak.durum_guncelle(dil=args.dil)
    if args.arayuz and not args.zip_kurulum:
        ortak.durum_guncelle(arayuz=args.arayuz)
    if args.asistan and not args.zip_kurulum:
        ortak.durum_guncelle(asistan=args.asistan)
    if (args.moduller or args.kimlik) and not args.zip_kurulum:
        try:
            ortak.moduller_yaz(args.moduller or ortak.moduller(), args.kimlik)
        except ValueError as e:
            ortak.gunluk("kurulum", f"geçersiz modül seçimi: {e}")
            print(f"Geçersiz modül seçimi / invalid module selection / yanlış modul seçimi: {e}")
            return 2

    if args.zip_kurulum:
        return zip_kurulum()
    if args.kaldir:
        silinen = asistan_kayitlari(kaldir=True)
        kisayollar_sil()
        run_anahtari(False)
        if sys.platform == "win32":   # bekleyen ArthurMask bekçisi (T027): klasör silinebilsin, kaldırmadan sonra kurmasın
            import guncelle
            ortak.gunluk("kurulum", f"kaldırma: {guncelle.bekci_durdur()}")
        if sys.platform == "win32":   # cevap bildiriminin uygulama kimliği (bildirim.py)
            import bildirim
            bildirim.windows_kimligini_sil()
        proje.kaldir()
        ortak.gunluk("kurulum", f"kaldırma: {sum(silinen.values())} yapılandırmadan silindi")
        if args.gecmisi_sor:
            gecmisi_sor()
        return 0
    if args.kurulum:
        mevcut = ortak.surumler()
        if mevcut:  # eski bir kurulum dosyası yeniden çalıştırılsa da daha yeni sürüme geri dönülmez
            ortak.aktif_yaz(mevcut[-1])
        secim = ortak.asistanlar()
        if "claude" in secim and not claude_kurulu():
            ortak.durum_guncelle(claude_winget=claude_kur())
        if "chatgpt" in secim and not ortak.chatgpt_kurulu():
            ortak.durum_guncelle(chatgpt_winget=chatgpt_kur())
        ortak.durum_guncelle(kurulum_zamani=time.time(), kurulum_surumu=ortak.surum())
    try:  # güncelleyici her çalışmasında bu adımı çağırır: açık sunucunun paketi kaybolduysa geri konur
        calisan_sunucuyu_onar()
    except OSError as e:
        ortak.gunluk("kurulum", f"çalışan sunucunun paketleri geri konamadı: {e!r}")
    if ortak.hafiza_acik():
        try:  # kasa kullanıcının verisidir: yalnız eksik başlangıç notları yazılır; kaldırma kasayı silmez
            hafiza.hazirla()
        except (OSError, ValueError) as e:
            ortak.gunluk("kurulum", f"hafıza kasası açılamadı: {e!r}")
    if args.kisayol or (args.kisayol_esitle and eski_surumlu_kisayol_var()):
        kisayollar_yaz()
        run_anahtari(True)
        programlar_listesi_yaz()
        import kisayol  # başlangıç panelinin durum kartı ilk açılışta dolu gelsin
        kisayol.durum_yaz()
    degisen = asistan_kayitlari()
    try:  # "Use a folder" proje klasörleri; güncelleyici her sürümde buradan tazeler
        proje.esitle()
    except OSError as e:
        ortak.gunluk("kurulum", f"proje klasörleri yazılamadı: {e!r}")
    ortak.gunluk("kurulum", f"asistan kaydı ({','.join(ortak.asistanlar())}): {degisen} dosya güncellendi; modüller "
                            f"{','.join(ortak.moduller())}; Mask {'var' if ortak.mask_python() else 'yok'}")
    if args.kurulum and args.kisayol:  # zip yolu: kullanıcı konsolda okuyor
        # macOS'ta masaüstündeki takma adın adı uygulamanın adı ve sürüm ("<ad> 3.0.12"; _mac_kisayol_listesi).
        paket = next((f"{y.stem} {ortak.surum()}" if ortak.MAC else y.stem for y, _, a, _ in _kisayol_listesi()
                      if (ortak.MAC or y.parent == _masaustu()) and "kisayol baslat" in a),
                     f"{ortak.urun_adi()} {ortak.surum()}")
        sayi, simge = len(claude_ayari.istenen_girdiler()), paket
        if "claude" in ortak.asistanlar():
            print(ortak.metin(f"Kuruldu. Claude Desktop'a {sayi} sunucu eklendi.",
                              f"Installed. {sayi} servers were added to Claude Desktop.",
                              f"Quraşdırıldı. Claude Desktop-a {sayi} server əlavə olundu."))
        if "chatgpt" in ortak.asistanlar():
            import codex_ayari
            c = len(codex_ayari.istenen_girdiler())
            print(ortak.metin(f"Kuruldu. ChatGPT masaüstüne {c} sunucu ve Arthur becerileri eklendi.",
                              f"Installed. {c} servers and the Arthur skills were added to the ChatGPT desktop app.",
                              f"Quraşdırıldı. ChatGPT masaüstünə {c} server və Arthur bacarıqları əlavə olundu."))
            if not ortak.chatgpt_kurulu():
                print(ortak.metin("ChatGPT masaüstü kurulamadı; simge resmî indirme sayfasını açar: " + ortak.CHATGPT_INDIRME,
                                  "The ChatGPT desktop app could not be installed; the icon opens the official download "
                                  "page: " + ortak.CHATGPT_INDIRME,
                                  "ChatGPT masaüstü quraşdırıla bilmədi; nişan rəsmi yükləmə səhifəsini açır: "
                                  + ortak.CHATGPT_INDIRME))
        # Avukat olmayan kimlikte ArthurMask önden seçilmez; seçilmediyse müvekkil belgesi uyarısı da yazılmaz.
        if not ortak.mask_python() and ("mask" in ortak.moduller() or ortak.kimlik() not in ortak.AVUKAT_OLMAYAN):
            print(ortak.metin("ArthurMask kurulu değil: müvekkil belgelerini maskeleyen kapı bu bilgisayarda çalışmaz.",
                              "ArthurMask is not installed: the gate that masks client documents does not work on "
                              "this computer.",
                              "ArthurMask quraşdırılmayıb: müvəkkil sənədlərini maskalayan qapı bu kompüterdə işləmir."))
        u = uygulama_adi()
        print(ortak.metin(f"Masaüstündeki '{simge}' simgesine çift tıklayın: {u['tr']} açar ve son adımı gösterir.",
                          f"Double-click the '{simge}' icon on the desktop: it opens {u['en']} and shows the last step.",
                          f"İş masasındakı '{simge}' nişanına iki dəfə klikləyin: {u['az']} açır və son addımı "
                          "göstərir."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
