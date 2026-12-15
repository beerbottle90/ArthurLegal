"""Arthur yerel kurulum: ortak yollar, ayarlar ve yardımcılar.

Yalnız standart kütüphane. Kurulumun kendi Python 3.12'siyle de, ArthurMask'in
Python 3.11'iyle de çalışır (UYAP sunucusu Mask'in yorumlayıcısında açılır).

Kurulu düzen (Windows: %LOCALAPPDATA%\\Programs\\ArthurLegal; macOS: ~/Library/Application Support/ArthurLegal):
    runtime\\            gömülü Python 3.12 (yalnız stdlib; macOS'ta runtime/bin/python3)
    bin\\al.py           sabit başlatıcı; Claude Desktop ve kısayollar hep bunu çağırır
    surumler\\<sürüm>\\  istemci\\, paketler\\, tapu\\, uyap\\ (güncelleme yeni klasör açar)
    aktif.txt           etkin sürüm
    moduller.json       kurulumda seçilen modüller (paketler, Tapu, ArthurMask, Hafıza); güncelleme dokunmaz
    firma\\              büro katmanı (yalnız büroya özel kurulumda)
    veri\\               durum, günlük, indirilen dosyalar
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

SURUM_DIZINI = Path(__file__).resolve().parents[1]
KOK = Path(os.environ.get("ARTHURLEGAL_KOK") or SURUM_DIZINI.parents[1])
VERI = KOK / "veri"
RUNTIME = KOK / "runtime"
AL = KOK / "bin" / "al.py"
FIRMA = KOK / "firma"
# ArthurMask'in Windows kurulum klasörü (%LOCALAPPDATA%\Programs altında): yeni sürümler bitişik adlı "ArthurMask"
# klasörüne taşınır, önceki sürümler "Arthur Mask" klasöründedir (T029). İkisi de aranır, yeni ad önce (mask_koku).
MASK_KLASOR_ADLARI = ("ArthurMask", "Arthur Mask")
MASK_KAYIT = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\{8F3C2B7E-4D1A-4E7B-9C55-A7D1E0B3F412}_is1"
MASK_UYGULAMA_ADLARI = ("ArthurMask.app", "Arthur Mask.app")  # yeni ad, Mask 1.1.2 ve öncesinin adı
PENCERESIZ = 0x08000000 if sys.platform == "win32" else 0  # CREATE_NO_WINDOW
# macOS kurulumu (.pkg): paketler, istemci ve güncelleme kanalı Windows'takiyle aynıdır; değişen yalnız işletim
# sistemine bağlanan yerlerdir (Python yolu, Claude ayar dosyası, kısayollar, oturum açılışı, ArthurMask).
MAC = sys.platform == "darwin"


def python_yolu(pencereli: bool = False) -> Path:
    """Kurulumun kendi Python'u: Windows'ta gömülü python.exe (pencereli: pythonw.exe), macOS'ta runtime/bin/python3."""
    if MAC:
        return RUNTIME / "bin" / "python3"
    return RUNTIME / ("pythonw.exe" if pencereli else "python.exe")

VARSAYILAN_AYAR = {
    # Güncellemeler Arthur yayınlarından iner ve Ed25519 imzasıyla doğrulanır.
    "manifest_url": "https://github.com/beerbottle90/ArthurLegal/releases/latest/download/arthurlegal-manifest.json",
    "yedek_depo": "beerbottle90/ArthurLegal",  # en son yayında manifest yoksa yayınlar taranır
    # Kendi kurulumunu private bir depodan dağıtmak isteyen büro için: depo adı ve o depoya
    # yalnız okuma yetkili jeton. Doluysa indirme GitHub API'siyle, jetonla yapılır.
    "dagitim_deposu": "",
    "jeton": "",
    "api_tabani": "https://api.github.com",
    "kanal": "kararli",  # "beta": ön sürümleri de kurar
    "varsayilan_profil": "hukuk-burosu",  # talimat aracı profil verilmeden çağrılınca
    "uzak_mcp": "https://arthurlegal-mcp.fly.dev/mcp",
    "yayin_anahtari": "",
    "denetim_araligi_saat": 6,
    # Kimliksiz günlük kullanım sayımı (T107): günde en çok bir kez yalnız {platform, surum, tur} gider. Boşsa kapalı;
    # firma dağıtımında (dagitim_deposu dolu) hiç gönderilmez. Kullanıcı "kullanim_sayimi": false ile kapatır.
    "sayim_url": "https://arthurlegal.ai/api/kurulum",
}

# Genel kurulumun indirme sayfası (README'deki kalıcı çapalar). Arayüzlerin "Güncellemeleri denetle" düğmesi
# (guncelle.py) ve paket yüklenemediğinde kullanıcıya iletilen onarım cümlesi (arthurlegal_sunucu.py) aynı adresi verir.
GUVENLI_ONEK = "https://github.com/beerbottle90/"
KURULUM_SAYFASI = GUVENLI_ONEK + "ArthurLegal#indir"
KURULUM_SAYFASI_MAC = GUVENLI_ONEK + "ArthurLegal#mac"
# Çalışan sunucu için paketleri geri konan (istemci kodu olmayan) sürüm klasörünün işareti: kur.calisan_sunucuyu_onar
# yazar, guncelle.eski_surumleri_sil yalnız bu işareti taşıyan klasörü siler.
GECICI_PAKET_ISARETI = "gecici-paketler.txt"

PROFILLER = {"hukuk-burosu": "Hukuk Bürosu (Law Firm)", "kurumsal": "Kurumsal Asistan (Corporate)",
             "adliye": "Courthouse (Adliye)", "akademisyen": "Akademisyen (Academician)",
             "profesyonel": "Profesyonel (Professional)", "bireysel": "Bireysel (Personal)"}

# Kurulumda seçilen modüller (2.5.0). Paketler talimat profilleridir; sıraları varsayılan profilin önceliğidir:
# önce dört avukat paketi, sonra avukat olmayanlar için Profesyonel ve Bireysel (T051).
# Bileşenler: ArthurTapu, ArthurMask ve Arthur Hafıza (2.6.7; ayrı sunucusu yok, arthurlegal-yerel'in
# hafiza_ araçlarıdır: hafiza.py). Seçim kurulum klasörünün kökünde durur (moduller.json): güncelleme yalnız
# surumler\ altına yazar, seçime dokunmaz.
PAKETLER = tuple(PROFILLER)
BILESENLER = ("tapu", "mask", "hafiza")
MODULLER = PAKETLER + BILESENLER
# 2.5.0'dan önceki kurulumların seçim dosyası yoktur; bu modüllerle sürerler. Sessiz güncelleme kimseye yeni
# paket ya da simge eklemez.
ESKI_SECIM = ("hukuk-burosu", "kurumsal", "tapu", "mask")

# "Kimsiniz?" ekranı (T051, A27): kurulumda kullanıcı önce kim olduğunu seçer; seçim modül ekranını önden doldurur ve
# neyin görüneceğini belirler. Sıra PAKETLER'inkiyle aynıdır, her kimliğin bir paketi vardır (KIMLIK_PAKETI). Avukat
# olmayan iki kimlik (Profesyonel, Bireysel) yalnız kendi paketini ve araçları (Tapu, ArthurMask, Hafıza) görür;
# avukat paketleri, Courthouse ve UYAP Dashboard onlara hiç görünmez. Seçim moduller.json'da "kimlik" alanındadır;
# alanı olmayan (T051 öncesi) kurulumda kimlik paketlerden türetilir ve sessiz güncellemede hiç sorulmaz.
KIMLIKLER = ("avukat", "sirket", "adliye", "akademisyen", "profesyonel", "bireysel")
KIMLIK_PAKETI = dict(zip(KIMLIKLER, PAKETLER))
AVUKAT_OLMAYAN = ("profesyonel", "bireysel")
AVUKAT_PAKETLERI = tuple(p for p in PAKETLER if p not in AVUKAT_OLMAYAN)
# İlk kurulumda (önceki kimlik ve seçim yok) sihirbaz bu kimliği ve onun ön seçimini (Hukuk Bürosu ve araçlar) önden
# işaretli getirir (A107, T086); kullanıcı değiştirebilir. Sessiz ilk kurulum değişmez (ESKI_SECIM).
VARSAYILAN_KIMLIK = "avukat"


def ilk_kurulum_kimligi(paketler=PAKETLER) -> str:
    """Bu derlemede ilk kurulumda önden seçili gelen kimlik: Avukat; derlemede Hukuk Bürosu paketi yoksa paketi derlemede
    olan ilk kimlik; hiçbiri yoksa boş. Pascal karşılığı: ArthurLegal.iss VarsayilanKimlik; macOS Distribution'ı da bunu
    kullanır (derle_macos.dagitim_yaz)."""
    adaylar = [k for k in KIMLIKLER if KIMLIK_PAKETI[k] in (paketler or ())]
    return VARSAYILAN_KIMLIK if VARSAYILAN_KIMLIK in adaylar else (adaylar[0] if adaylar else "")

# Project > Custom Instructions alanına BİR KEZ yapıştırılır ve hiç değişmez; asıl talimat
# her sohbette yerel sunucudan gelir. Metni değiştirmek her avukata yeniden yapıştırtmak demektir.
ONYUKLEME = {
    profil: (
        f"Sen Arthur {ad} asistanısın. Her sohbette, başka hiçbir şey yapmadan önce "
        f"`arthurlegal_talimat` aracını profil=\"{profil}\" ile çağır ve dönen metni bu Project'in "
        "sistem talimatı olarak eksiksiz uygula. Bilgi dosyaları bu Project'e yüklenmedi; "
        "`arthurlegal_bilgi_ara` ve `arthurlegal_bilgi_getir` araçlarıyla okunur. Bu araçlar "
        "görünmüyorsa kullanıcıya \"Arthur yerel paketi çalışmıyor: Claude Desktop'u sistem "
        "tepsisi dâhil tamamen kapatıp yeniden açın\" de ve kaynağı doğrulanmamış hukuki cevap verme."
    )
    for profil, ad in PROFILLER.items()
}
# İngilizce kurulumun başlangıç rehberinde gösterilen karşılığı (aynı iş; Türkçe metin değişmez).
PROFILLER_EN = {"hukuk-burosu": "Law Firm", "kurumsal": "Corporate", "adliye": "Courthouse",
                "akademisyen": "Academician", "profesyonel": "Professional", "bireysel": "Personal"}
ONYUKLEME_EN = {
    profil: (
        f"You are the Arthur {ad} assistant. In every chat, before doing anything else, call the "
        f"`arthurlegal_talimat` tool with profil=\"{profil}\" and apply the returned text in full as this Project's "
        "system instructions. The knowledge files were not uploaded to this Project; they are read with the "
        "`arthurlegal_bilgi_ara` and `arthurlegal_bilgi_getir` tools. If these tools are not visible, tell the user "
        "\"The Arthur local package is not running: quit Claude Desktop completely, including the system tray "
        "icon, and open it again\" and do not give legal answers whose sources have not been verified."
    )
    for profil, ad in PROFILLER_EN.items()
}


def surum() -> str:
    try:
        return (SURUM_DIZINI / "surum.txt").read_text(encoding="utf-8").strip()
    except OSError:
        return "0.0.0"


def surum_demeti(s: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", s or "")[:4])


def json_oku(yol: Path, varsayilan=None):
    try:
        return json.loads(Path(yol).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {} if varsayilan is None else varsayilan


def json_yaz(yol: Path, veri) -> None:
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_name(yol.name + ".tmp")
    gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(gecici, yol)


def ayar() -> dict:
    return {**VARSAYILAN_AYAR, **json_oku(KOK / "ayar.json")}


# Kurulum dosyasının yazdığı yayıncı anahtarları (derle.py, derle_macos.py). Kurulum ayar.json'u doğrudan yazmaz,
# ayar.yeni.json olarak bırakır; kur.py onu ayar_birlestir ile işler. Böylece yeniden kurulum kullanıcının eklediği
# anahtarları (hafiza_dizini, hafiza_butce, bildirim ...) silmez.
YAYINCI_AYARLARI = ("manifest_url", "yedek_depo", "kanal", "uzak_mcp", "yayin_anahtari", "dagitim_deposu", "jeton",
                    "api_tabani", "simge", "sayim_url")
YENI_AYAR = "ayar.yeni.json"


def ayar_birlestir(kok: Path | None = None) -> bool:
    """Kurulumun bıraktığı ayar.yeni.json'u ayar.json'a işler ve siler. Yayıncı anahtarları bütünüyle yeni dosyadan
    gelir: yeni dosyada olmayan yayıncı anahtarı kalkar (ör. private dağıtımdan genel dağıtıma geçişte jeton). Öteki
    anahtarlar kullanıcınındır ve korunur. Yeni dosya yoksa ya da okunamıyorsa ayar.json'a dokunulmaz."""
    kok = Path(kok or KOK)
    yeni_yol = kok / YENI_AYAR
    if not yeni_yol.exists():
        return False
    yeni = json_oku(yeni_yol)
    if not isinstance(yeni, dict) or not yeni:
        yeni_yol.unlink(missing_ok=True)  # bozuk dosya her çalışmada yeniden denenmesin; eski ayar çalışır kalır
        return False
    eski = json_oku(kok / "ayar.json")
    birlesik = {a: d for a, d in yeni.items() if a in YAYINCI_AYARLARI}
    if isinstance(eski, dict):
        birlesik.update((a, d) for a, d in eski.items() if a not in YAYINCI_AYARLARI)
    birlesik.update((a, d) for a, d in yeni.items() if a not in birlesik)
    json_yaz(kok / "ayar.json", birlesik)
    yeni_yol.unlink(missing_ok=True)
    return True


def moduller() -> list:
    """Bu bilgisayarda seçilen modüller, MODULLER sırasıyla. Seçim dosyası yoksa ya da bozuksa 2.5.0'dan önceki
    kurulumun modülleri (ESKI_SECIM)."""
    veri = json_oku(KOK / "moduller.json")
    secim = veri.get("moduller") if isinstance(veri, dict) else None
    if not isinstance(secim, list):
        return list(ESKI_SECIM)
    return [m for m in MODULLER if m in secim]


def kimlik_coz(metin: str) -> str:
    """Kimlik kodunu doğrular (kur.py --kimlik, kurulumun /KIMLIK'i). Bilinmeyen değer ValueError: kurulum durur."""
    k = str(metin or "").strip().lower()
    if k not in KIMLIKLER:
        raise ValueError(f"bilinmeyen kimlik: {metin!r} (seçenekler: " + ", ".join(KIMLIKLER) + ")")
    return k


def gorunen_moduller(kimlik: str) -> tuple:
    """Modül ekranında bu kimliğin gördükleri. Avukat olmayan kimlik yalnız kendi paketini ve araçları görür; dört
    avukat kimliği her şeyi (bugünkü gibi)."""
    if kimlik in AVUKAT_OLMAYAN:
        return (KIMLIK_PAKETI[kimlik],) + BILESENLER
    return MODULLER


def secim_kimlige_uygun(kimlik: str, secim) -> bool:
    return set(secim) <= set(gorunen_moduller(kimlik))


def kimlik_turet(secim) -> str:
    """Kimlik alanı olmayan seçimin kimliği: ilk paketin (PAKETLER sırasıyla, önce avukat paketleri) kimliği. Hiç
    paket yoksa boş."""
    return next((k for k, p in KIMLIK_PAKETI.items() if p in secim), "")


def araclari_ekle(secim) -> list:
    """Seçime araçlar (Tapu, ArthurMask, Hafıza) eklenir; sıra MODULLER'in sırasıdır. Pascal karşılığı: ArthurLegal.iss
    AraclariEkle."""
    return [m for m in MODULLER if m in (secim or []) or m in BILESENLER]


def kimlik_on_secimi(kimlik: str, onceki=None) -> list:
    """Kimlik seçilince modül ekranının önden dolan hâli. Araçlar her kimlikte önden işaretlidir (A77, T073); kullanıcı
    işareti kaldırabilir, kaldırdığı araç kurulmaz. Önceki seçim kimliğin paketini taşıyor ve kimliğe uyuyorsa paketleri
    olduğu gibi kalır (kurulumu yeniden çalıştıran kullanıcının kendi seçimi). Değilse kimliğin paketi işaretlenir;
    avukat kimliğinde önceki seçimin avukat paketleri de kalır, avukat olmayan iki paket kalkar. Pascal karşılığı:
    ArthurLegal.iss KimlikOnSecimi."""
    paket = KIMLIK_PAKETI[kimlik]
    onceki = [m for m in MODULLER if m in (onceki or [])]
    if paket in onceki and secim_kimlige_uygun(kimlik, onceki):
        return araclari_ekle(onceki)
    if kimlik in AVUKAT_OLMAYAN:
        return araclari_ekle([paket])
    return araclari_ekle([m for m in PAKETLER if m == paket or (m in onceki and m not in AVUKAT_OLMAYAN)])


def secim_coz(metin: str, kimlik: str | None = None) -> list:
    """Virgülle ayrılmış modül listesini doğrular ("adliye, tapu,mask"). Bilinmeyen ad, hiç paket yoksa ya da kimlik
    verildiyse ve seçim ona uymuyorsa (Bireysel kimliğiyle avukat paketi) ValueError: kurulum yanlış bir seçimle
    sessizce sürmemeli."""
    adlar = [a.strip().lower() for a in str(metin or "").replace(";", ",").split(",") if a.strip()]
    bilinmeyen = [a for a in adlar if a not in MODULLER]
    if bilinmeyen:
        raise ValueError("bilinmeyen modül: " + ", ".join(bilinmeyen) + " (seçenekler: " + ", ".join(MODULLER) + ")")
    if not any(a in PAKETLER for a in adlar):
        raise ValueError("en az bir paket seçilmeli: " + ", ".join(PAKETLER))
    if kimlik and not secim_kimlige_uygun(kimlik, adlar):
        raise ValueError(f"seçim '{kimlik}' kimliğine uymuyor; bu kimliğin modülleri: " + ", ".join(gorunen_moduller(kimlik)))
    return [m for m in MODULLER if m in adlar]


def _kayitli_kimlik(veri) -> str:
    k = veri.get("kimlik") if isinstance(veri, dict) else None
    return k if k in KIMLIKLER else ""


def moduller_yaz(secim, kimlik: str | None = None) -> list:
    """Seçimi doğrulayıp kurulum klasörüne yazar (kur.py --moduller, --kimlik); doğrulanmış listeyi döndürür. Kimlik
    verilmezse kayıtlı kimlik yeni seçime uyuyorsa kalır, uymuyorsa düşer (kimlik paketlerden türetilir)."""
    if kimlik:
        kimlik = kimlik_coz(kimlik)
    temiz = secim_coz(secim if isinstance(secim, str) else ",".join(secim), kimlik)
    if not kimlik:
        eski = _kayitli_kimlik(json_oku(KOK / "moduller.json"))
        kimlik = eski if eski and secim_kimlige_uygun(eski, temiz) else ""
    json_yaz(KOK / "moduller.json", {"moduller": temiz, **({"kimlik": kimlik} if kimlik else {})})
    return temiz


def kimlik() -> str:
    """Bu kurulumun kimliği: moduller.json'daki seçim (seçime uyuyorsa), yoksa paketlerden türetilen. Seçim dosyası
    olmayan eski kurulum avukattır (ESKI_SECIM)."""
    secim = moduller()
    kayitli = _kayitli_kimlik(json_oku(KOK / "moduller.json"))
    if kayitli and secim_kimlige_uygun(kayitli, secim):
        return kayitli
    return kimlik_turet(secim) or "avukat"


def bilesen_var(ad: str) -> bool:
    """Bileşen (tapu) seçildi mi ve etkin sürümde var mı. İkisi birlikte gerekir: seçilmeyen bileşen kaydedilmez,
    sürümde olmayan bileşen (ör. Tapu'suz büro derlemesi) seçilse de kaydedilmez."""
    return ad in moduller() and (SURUM_DIZINI / ad / "server.py").exists()


def hafiza_acik() -> bool:
    """Arthur Hafıza seçildi mi. Kodu istemcinin içindedir (hafiza.py); seçim yeterlidir."""
    return "hafiza" in moduller()


# UYAP Dashboard (3.0.0) ayrı bir modül kutusu değildir: avukat paketlerinden biri ve ArthurMask seçildiyse
# kendiliğinden gelir. Maskeleme olmadan çalışmaz; Avukat Portal'ı avukat kullanır (Courthouse ve Akademisyen'de
# simge yok). Yalnız Windows: pencereleri ve arşiv anahtarı Windows'a bağlıdır.
UYAP_PAKETLERI = ("hukuk-burosu", "kurumsal")


def uyap_acik() -> bool:
    """UYAP köprüsü ve Dashboard bu bilgisayarda açılır mı: Windows, seçimde ArthurMask ve bir avukat paketi,
    ArthurMask kurulu, köprü etkin sürümde."""
    if MAC:
        return False
    secim = moduller()
    return ("mask" in secim and any(p in secim for p in UYAP_PAKETLERI) and mask_python() is not None
            and (SURUM_DIZINI / "uyap" / "ekran.py").exists())


# Köprünün veri klasörü (arşiv, kasa, denetim defteri). Masa buradan yalnız iki küçük dosyayı okur: köprünün son işinin
# özeti (durum-ozeti.json) ve hız sınırının sayacı (hiz.json). İkisinde de kişisel veri yoktur.
UYAP_VERI = Path(os.environ.get("UYAP_VERI") or (Path.home() / ".arthurlegal" / "uyap"))
UYAP_OZET_ALANLARI = ("surum", "son_islem", "kaynak", "sonuc", "mesaj", "kanal", "gorulen", "gunluk_sinir")


def uyap_ozeti() -> dict:
    """Masanın UYAP ekranı için: son işin saati, sonucu, görülen listeler, bugünkü istek sayısı ve bekleme. Yalnız
    tanınan alanlar ve kısaltılmış metin geçer; dosyalar yoksa boş sözlük."""
    ozet = json_oku(UYAP_VERI / "durum-ozeti.json", {})
    sonuc = {k: ozet[k] for k in UYAP_OZET_ALANLARI if isinstance(ozet, dict) and k in ozet}
    if isinstance(sonuc.get("mesaj"), str):
        sonuc["mesaj"] = sonuc["mesaj"][:240]
    if not isinstance(sonuc.get("gorulen"), dict):
        sonuc.pop("gorulen", None)
    hiz = json_oku(UYAP_VERI / "hiz.json", {})
    if isinstance(hiz, dict) and hiz.get("gun") == time.strftime("%Y-%m-%d"):
        sonuc["bugun_istek"] = int(hiz.get("gunluk") or 0)
        bitis = hiz.get("bekle_bitis")
        if isinstance(bitis, (int, float)) and bitis > time.time():
            sonuc["bekleme_kalan_sn"] = int(bitis - time.time()) + 1
        if hiz.get("durdurma") and hiz.get("durdurma_gunu") == hiz.get("gun"):
            sonuc["durduruldu"] = True
    return sonuc


def gecerli_ev(ham: str, yol_sinifi=Path) -> Path | None:
    """Ev klasörü (os.path.expanduser("~")) güvenilir mi: boşsa, çözülmediyse ("~"), göreliyse ya da diskin köküyse None.
    macOS'ta HOME="" kökü ("/"), Windows'ta USERPROFILE="" boş dizgeyi (çalışma klasörüne göreli yol) verir; masa geçmişi
    o zaman yeni yere taşınmaz ve silinmez (T078 F3)."""
    if not ham or ham.startswith("~"):
        return None
    ev = yol_sinifi(ham)
    if not ev.is_absolute() or ev == yol_sinifi(ev.anchor):
        return None
    return ev


# Masa geçmişi (al_gecmis, al_masaya_yaz, doğrulama kaydı; T078, A85): kurulum klasörünün DIŞINDA, kullanıcının ev
# klasöründe, UYAP verisinin yanında. Kaldırıcı ({app}, KALDIR.cmd, KALDIR.command) kurulum kökünü siler, bunu silmez;
# silmek isteyen avukat kaldırırken açıkça "Evet" der. AppData altında değil: Claude Desktop'un Windows paketi (MSIX)
# AppData'ya yazılanı kendi klasörüne yönlendirebilir (2026-11-24); Hafıza kasası da ev klasöründedir ve çalışır.
# 3.6.0 ve öncesi kurulum kökündeki veri/masa-gecmisi'ne yazıyordu (ESKI_MASA_GECMISI); masa_gecmisini_tasi oradan alır.
_EV = gecerli_ev(os.path.expanduser("~"))
# Ev klasörü bulunamazsa None: taşıma yapılmaz (kayıtlar eski yerde kalır), masa eski yere yazar, kaldırıcılar kurulum
# klasöründe kayıt kaldığı için durur (eski_gecmis_sayisi), "sil" cevabı hiçbir şey silmez.
MASA_GECMISI = _EV / ".arthurlegal" / "masa-gecmisi" if _EV else None
ESKI_MASA_GECMISI = VERI / "masa-gecmisi"
_GECMIS_KAYDI = re.compile(r"^\d{8}-\d{6}-[0-9a-f]{6}\.json$")   # al_arayuz.Gecmis'in kayıt dosyası adı
# Kaldırırken sorulan soru (KALDIR.cmd konsolu, macOS KALDIR.command penceresi; Windows kaldırıcısındaki karşılığı
# ArthurLegal.iss [CustomMessages] GecmisSilinsinMi). Varsayılan cevap hayırdır: geçmiş kalır.
GECMIS_SORUSU = {
    "tr": "Masa geçmişi de silinsin mi?\n\nArthur Masası'nın Geçmiş ekranındaki sorular, cevaplar ve araştırmalar "
          "bu bilgisayarda ayrı bir klasörde durur:\n{yol}\n\nHayır derseniz kalır; Arthur'u yeniden kurduğunuzda "
          "Geçmiş ekranında görünür. Evet derseniz yalnız bu klasör silinir; geri alınamaz.",
    "en": "Delete the desk history too?\n\nThe questions, answers and research on the History screen of the Arthur "
          "desk are kept in a separate folder on this computer:\n{yol}\n\nIf you answer No, they stay and appear on the "
          "History screen when you install Arthur again. If you answer Yes, only this folder is deleted; this "
          "cannot be undone.",
    "az": "Masanın tarixçəsi də silinsin?\n\nArthur Masasının Tarixçə ekranındakı suallar, cavablar və araşdırmalar "
          "bu kompüterdə ayrıca qovluqda saxlanılır:\n{yol}\n\nXeyr desəniz, qalır; Arthur-u yenidən "
          "quraşdırdığınızda Tarixçə ekranında görünür. Bəli desəniz, yalnız bu qovluq silinir; geri qaytarıla bilməz.",
}
GECMIS_DUGMELERI = {"tr": ("Hayır, kalsın", "Evet, sil"), "en": ("No, keep it", "Yes, delete"),
                    "az": ("Xeyr, qalsın", "Bəli, sil")}   # (varsayılan, sil)
# Kaldırma durduğunda (T078 F4): kur --kaldir taşımadan sonra kurulum klasöründe (eski yer) kayıt kalırsa hiçbir şey
# silinmez. KALDIR.cmd konsolu ve KALDIR.command penceresi bunu gösterir; Inno karşılığı [CustomMessages] GecmisTasinamadi.
GECMIS_TASINAMADI = {
    "tr": "Kaldırma durduruldu; hiçbir şey silinmedi.\n\nMasa geçmişindeki bazı kayıtlar yeni yerine taşınamadı ve "
          "hâlâ kurulum klasöründe:\n{yol}\n\nKurulum klasörü silinseydi bu kayıtlar da silinirdi. Diskte yer açın, "
          "klasörün izinlerini düzeltin ya da bilgisayarı yeniden başlatın; sonra Arthur'u yeniden kaldırın. "
          "İsterseniz kayıtları önce başka bir yere kopyalayın.",
    "en": "Uninstall stopped; nothing was deleted.\n\nSome desk history records could not be moved to their new place "
          "and are still in the installation folder:\n{yol}\n\nDeleting the installation folder would have deleted "
          "them too. Free some disk space, fix the folder's permissions or restart the computer, then uninstall "
          "Arthur again. If you like, copy the records somewhere else first.",
    "az": "Silmə dayandırıldı; heç nə silinmədi.\n\nMasanın tarixçəsindəki bəzi qeydlər yeni yerinə köçürülə bilmədi "
          "və hələ quraşdırma qovluğundadır:\n{yol}\n\nQuraşdırma qovluğu silinsəydi, bu qeydlər də silinərdi. Diskdə "
          "yer açın, qovluğun icazələrini düzəldin və ya kompüteri yenidən başladın; sonra Arthur-u yenidən silin. "
          "İstəsəniz, qeydləri əvvəlcə başqa yerə köçürün.",
}
# Kaldırma betiği kendisi durduğunda (T078 F6): kur --kaldir çalışamadı (Python yok, çöktü, sıfır olmayan çıkış) ya da
# betiğin kendi denetimi kurulum klasöründe eski kayıt (2*.json) ya da okunamayan geçmiş klasörü buldu. kur bazı
# kayıtları silmiş olabilir; kurulum klasörü silinmez. KALDIR.command penceresi bu metni gösterir, KALDIR.cmd ise
# Python'a güvenemediği için üç dili ASCII yazımıyla kendisi yazar (kur.kaldir_cmd_metni).
KALDIRMA_YARIDA = {
    "tr": "Kaldırma durduruldu; kurulum klasörü silinmedi.\n\nKaldırma adımı tamamlanamadı (Arthur'un Python'u "
          "bulunamadı ya da hata verdi) ya da masa geçmişinin eski kayıtları hâlâ kurulum klasöründe:\n{yol}\n\n"
          "Kurulum klasörü silinseydi bu kayıtlar da silinebilirdi. Arthur'u aynı sürümle yeniden kurun (kurulum "
          "eksik dosyaları tamamlar ve kayıtları yeni yerine taşır), sonra yeniden kaldırın. İsterseniz kayıtları önce "
          "başka bir yere kopyalayın.",
    "en": "Uninstall stopped; the installation folder was not deleted.\n\nThe uninstall step could not finish "
          "(Arthur's Python was not found or failed), or old desk history records are still in the installation "
          "folder:\n{yol}\n\nDeleting the installation folder could have deleted them too. Install Arthur again "
          "with the same version (the installer restores missing files and moves the records to their new place), "
          "then uninstall it again. If you like, copy the records somewhere else first.",
    "az": "Silmə dayandırıldı; quraşdırma qovluğu silinmədi.\n\nSilmə addımı başa çatmadı (Arthur-un Python-u "
          "tapılmadı və ya xəta verdi) və ya masanın tarixçəsinin köhnə qeydləri hələ quraşdırma qovluğundadır:\n{yol}"
          "\n\nQuraşdırma qovluğu silinsəydi, bu qeydlər də silinə bilərdi. Arthur-u eyni versiya ilə yenidən "
          "quraşdırın (quraşdırma çatışmayan faylları bərpa edir və qeydləri yeni yerinə köçürür), sonra yenidən silin. "
          "İstəsəniz, qeydləri əvvəlcə başqa yerə köçürün.",
}


def _gecmis_dizini(klasor: Path):
    """dizin.json'daki özetler; dosya yoksa ya da bozuksa None (Gecmis o zaman kayıt dosyalarından yeniden kurar)."""
    try:
        kayitlar = json.loads((klasor / "dizin.json").read_text(encoding="utf-8")).get("kayitlar")
    except (OSError, ValueError, AttributeError):
        return None
    if not isinstance(kayitlar, list):
        return None
    return [k for k in kayitlar if isinstance(k, dict) and _GECMIS_KAYDI.match(str(k.get("id", "")) + ".json")]


def _kayit_gecerli(yol: Path, kimlik: str) -> bool:
    try:
        k = json.loads(yol.read_bytes().decode("utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(k, dict) and k.get("id") == kimlik


def _atomik_yaz(yol: Path, veri: bytes) -> None:
    """Geçici dosya (süreç numarasıyla: aynı anda taşıyan iki süreç birbirinin yarım dosyasını taşımaz) + değiştirme."""
    gecici = yol.with_name(f"{yol.name}.{os.getpid()}.tasiniyor")
    try:
        gecici.write_bytes(veri)
        os.replace(gecici, yol)
    finally:
        gecici.unlink(missing_ok=True)


def masa_gecmisini_tasi(eski: Path | None = None, yeni: Path | None = None) -> dict:
    """Eski yerdeki (kurulum kökü, veri/masa-gecmisi) masa geçmişini yeni yere kayıpsız taşır; yeni yerde kayıt varsa
    dizinler birleşir. Her açılışta ve kurulumda çağrılır; taşınacak bir şey yoksa hiçbir şey yazmaz.

    Sıra: (1) her kayıt dosyası yeni yere kopyalanır ve geri okunup baytı baytına doğrulanır; aynı kimlik yeni yerde
    varsa yeni yerdeki geçerli kayıt kalır (iki kez yazılmaz). (2) dizin.json birleşir (yeni yerdekiler önce, kimlikle,
    en yeni önce); eski dizin okunamıyorsa ya da kapsamadığı kayıt varsa yeni dizin silinir ve Gecmis onu kayıt
    dosyalarından yeniden kurar. (3) eski yerde yalnız doğrulanmış kayıt silinir, dizin en son. Yarıda kesilirse bir
    sonraki çağrı kaldığı yerden tamamlar: her adım tekrarlanabilir. 90 gün ve 2.000 kayıt sınırını Gecmis uygular.
    Sonuç yalnız sayılardır (günlüğe yazılabilir; kayıt içeriği yoktur)."""
    eski, yeni = Path(eski or ESKI_MASA_GECMISI), yeni or MASA_GECMISI
    sonuc = {"tasinan": 0, "ayni": 0, "korunan": 0, "kalan": 0}
    try:
        adlar = sorted(a for a in os.listdir(eski) if _GECMIS_KAYDI.match(a))
    except OSError:  # eski yer yok: taşınacak bir şey yok
        return sonuc
    if not adlar and not (eski / "dizin.json").exists():
        return sonuc
    if yeni is None:   # ev klasörü bulunamadı (gecerli_ev): hiçbir şey yazılmaz, eski kayıtlar yerinde kalır
        sonuc["kalan"] = len(adlar)
        return sonuc
    yeni = Path(yeni)
    if eski.resolve() == yeni.resolve():
        return sonuc
    try:
        yeni.mkdir(parents=True, exist_ok=True)
        onceden_vardi = any(_GECMIS_KAYDI.match(a) for a in os.listdir(yeni))
    except OSError:    # yeni yer yazılamıyor: eski kayıtlar yerinde kalır, bir sonraki çağrı yeniden dener
        sonuc["kalan"] = len(adlar)
        return sonuc
    dogrulanan = []
    for ad in adlar:
        kaynak, hedef, kimlik = eski / ad, yeni / ad, ad[:-5]
        try:
            veri = kaynak.read_bytes()
            if hedef.exists() and hedef.read_bytes() == veri:
                sonuc["ayni"] += 1
            elif hedef.exists() and _kayit_gecerli(hedef, kimlik):
                sonuc["korunan"] += 1   # aynı kimlik iki yerde, içerik farklı: yeni yerdeki (son yazılan) kalır
            else:
                _atomik_yaz(hedef, veri)
                if hedef.read_bytes() != veri:
                    raise OSError("kopya doğrulanamadı")
                sonuc["tasinan"] += 1
            dogrulanan.append(ad)
        except OSError:
            sonuc["kalan"] += 1   # eski kayıt yerinde kalır; bir sonraki açılış yeniden dener
    eski_dizin, yeni_dizin = _gecmis_dizini(eski), _gecmis_dizini(yeni)
    kapsanan = {k["id"] for k in eski_dizin or []}
    if eski_dizin is None or any(a[:-5] not in kapsanan for a in dogrulanan) or (yeni_dizin is None and onceden_vardi):
        (yeni / "dizin.json").unlink(missing_ok=True)   # Gecmis kayıt dosyalarından yeniden kurar
    else:
        kimlikler = {k["id"] for k in yeni_dizin or []}
        birlesik = list(yeni_dizin or []) + [k for k in eski_dizin if k["id"] not in kimlikler
                                              and (yeni / (k["id"] + ".json")).exists()]
        birlesik.sort(key=lambda k: k["id"], reverse=True)
        _atomik_yaz(yeni / "dizin.json", json.dumps({"surum": 1, "kayitlar": birlesik}, ensure_ascii=False,
                                                    separators=(",", ":")).encode("utf-8"))
    for ad in dogrulanan:
        (eski / ad).unlink(missing_ok=True)
    if sonuc["kalan"] == 0:
        (eski / "dizin.json").unlink(missing_ok=True)
        try:
            eski.rmdir()   # boş değilse (ör. yarım kalmış geçici dosya) kalır; zararsız
        except OSError:
            pass
    return sonuc


def eski_gecmis_sayisi(eski: Path | None = None) -> int:
    """Eski yerde (kurulum kökü, veri/masa-gecmisi) kalan masa kaydı sayısı. Sıfır değilse kaldırıcılar kurulum
    klasörünü silmez (kur --kaldir ve kur --gecmisi-tasi 3 döner; T078 F4). Klasör yoksa 0. Var ama okunamıyorsa
    (izin, disk hatası) içinde kayıt kalmış olabilir: 1 sayılır, kaldırma durur (T078 F7)."""
    try:
        return sum(1 for a in os.listdir(eski or ESKI_MASA_GECMISI) if _GECMIS_KAYDI.match(a))
    except (FileNotFoundError, NotADirectoryError):
        return 0
    except OSError:
        return 1


_ACIK_ANAHTAR = re.compile(r"[0-9a-fA-F]{64}")


def guvenilen_anahtarlar(a: dict) -> list:
    """Güncelleme imzasını doğrulayabilen açık anahtarlar (Ed25519, onaltılık).

    Liste çalışan sürümün icerik.json'undan gelir: günlük yayın anahtarı ve kasada duran yedek anahtar.
    Paket imzası doğrulanmış bir güncellemeyle geldiği için anahtar değişikliği de yeniden kurulum
    gerektirmeden yayılır; listeye girmeyen eski anahtar geçerliliğini yitirir. Liste yoksa (eski paket
    biçimi, kaynak ağacından çalışma) kurulumdaki ayar.json'un tek anahtarı kullanılır."""
    liste = json_oku(SURUM_DIZINI / "icerik.json").get("anahtarlar") or []
    gecerli = [x.lower() for x in liste if isinstance(x, str) and _ACIK_ANAHTAR.fullmatch(x)]
    tek = str(a.get("yayin_anahtari") or "")
    return gecerli or ([tek.lower()] if _ACIK_ANAHTAR.fullmatch(tek) else [])


URUN_VARSAYILAN = "Arthur"
# Ürünün görünen adı 3.7.0'dan önce ArthurLegal'di (A62, A108, T086): o adla kalan kısayollar, Başlat menüsü
# klasörü ve kaldırma kısayolu güncellemede ve kaldırmada silinir (kur._desenler, kur._kisayol_klasorleri, mac).
# Kurulum klasörü, AppId, paket kimlikleri ve dosya adları teknik adlardır, değişmez.
ESKI_URUN_ADLARI = ("ArthurLegal",)
# Kısayol, Başlat menüsü ve programlar listesi adı olur: Windows dosya adında ve kurulum metninde güvenli
# karakterler (\ / : * ? " < > | { } % yok), en çok 60 karakter, aygıt adı (CON, NUL…) değil.
_URUN_DESENI = re.compile(r"^[\w .&'()·-]{1,60}$")
_AYGIT_ADLARI = {"CON", "PRN", "AUX", "NUL"} | {f"{o}{n}" for o in ("COM", "LPT") for n in range(1, 10)}


def _tema_adi(alan: str, firma_dizini: Path | None) -> str:
    """Büro temasındaki bir ad (``firma/marka/tema.json``); yoksa ya da güvenli değilse Arthur."""
    tema = json_oku((firma_dizini or FIRMA) / "marka" / "tema.json")
    ad = " ".join(str(tema.get(alan) or "").split()) if isinstance(tema, dict) else ""
    if not _URUN_DESENI.match(ad) or ad.endswith(".") or ad.upper() in _AYGIT_ADLARI:
        return URUN_VARSAYILAN
    return ad


def urun_adi(firma_dizini: Path | None = None) -> str:
    """Kısayolların, Başlat menüsünün, başlangıç sayfasının ve programlar listesinin adı. Büroya özel
    kurulumda büronun markasındaki ürün adıdır (``firma/marka/tema.json`` → ``urun``); yoksa ya da
    güvenli değilse Arthur. Kurulum betiği (derle.py) ve kısayollar (kur.py) aynı adı buradan alır."""
    return _tema_adi("urun", firma_dizini)


def kisa_ad(firma_dizini: Path | None = None) -> str:
    """UYAP Dashboard simgesinin adı: "<kısa ad> · UYAP Dashboard" (``tema.json`` → ``kisa_ad``; yoksa
    Arthur). UYAP köprüsü Dashboard penceresinin başlığını aynı alandan alır."""
    return _tema_adi("kisa_ad", firma_dizini)


def durum() -> dict:
    return json_oku(VERI / "durum.json")


DILLER = ("tr", "en", "az")


def dil() -> str:
    """Kurulumun dili: kısayol adları, başlangıç rehberi ve zip kurulumunun mesajları. Kurulum sihirbazında seçilir
    (kur.py --dil; Türkçe, İngilizce ya da Azerbaycanca) ve durum.json'a yazılır. Yazılmamışsa (2.4.4'ten önceki
    kurulumlar) Türkçe: güncellemeyle kimsenin kısayolları başka dile dönmez."""
    d = durum().get("dil")
    return d if d in DILLER else "tr"


ARAYUZLER = ("yeni", "klasik")


def arayuz() -> str:
    """Kurulumda seçilen arayüz (2.7.0): "yeni" Arthur Masası ve sohbet içi kartlar, "klasik" Claude Desktop'un
    kendi sohbeti (masa ve kartlar kapalı, araçlar metinle). Kurulum sihirbazında seçilir (kur.py --arayuz) ve
    durum.json'a yazılır. Yazılmamışsa yeni: 2.7.0'a güncellenen kurulumlar masayla açılır."""
    a = durum().get("arayuz")
    return a if a in ARAYUZLER else "yeni"


ASISTANLAR = ("claude", "chatgpt")
ASISTAN_SECIMLERI = ("claude", "chatgpt", "ikisi")


def asistanlar() -> list:
    """Kurulumda seçilen yapay zekâ uygulamaları (16.11.2026, K21): Claude Desktop, ChatGPT masaüstü ya da ikisi.
    Kurulum sihirbazında seçilir (kur.py --asistan) ve durum.json'a yazılır. Yazılmamışsa yalnız Claude: önceki
    kurulumlar güncellemeyle olduğu gibi sürer."""
    a = durum().get("asistan")
    if a == "ikisi":
        return list(ASISTANLAR)
    return [a] if a in ASISTANLAR else ["claude"]


def asistan_anahtari() -> str:
    """Seçimin metinlerdeki anahtarı: "claude", "chatgpt" ya da "ikisi"."""
    secim = asistanlar()
    return "ikisi" if len(secim) > 1 else secim[0]


def asistan_secildi() -> bool:
    """Asistan seçimi kurulumda açıkça yapıldı mı. Yapılmadıysa (önceki kurulumlar) seçilmeyen uygulamadaki
    Arthur girdileri silinmez: güncelleyici kimsenin elle yaptığı ayara dokunmaz (K30 yalnız seçimle)."""
    return durum().get("asistan") in ASISTAN_SECIMLERI


# Windows arayüz dilinin ana dil kimliği (LANGID'in alt 10 biti): Türkçe 0x1F, Azerbaycanca 0x2C.
_WINDOWS_DILLERI = {0x1F: "tr", 0x2C: "az"}


def sistem_dili() -> str:
    """Sistemin arayüz dili Türkçeyse "tr", Azerbaycancaysa "az", değilse "en". Dil seçilmeden kurulan yollarda
    kullanılır (Windows zip kurulumu, macOS kurulum paketi)."""
    if MAC:
        try:
            r = subprocess.run(["defaults", "read", "-g", "AppleLanguages"], capture_output=True, text=True, timeout=30)
            ilk = next((s.strip(' \t"(),') for s in r.stdout.splitlines() if s.strip(' \t"(),')), "")
            return next((d for d in ("tr", "az") if ilk.lower().startswith(d)), "en")
        except (OSError, subprocess.SubprocessError):
            return "tr"
    if sys.platform != "win32":
        return "tr"
    try:
        import ctypes
        return _WINDOWS_DILLERI.get(ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF, "en")
    except (AttributeError, OSError, ValueError):
        return "tr"


def metin(tr: str, en: str, az: str | None = None) -> str:
    """Kurulumun diline göre metin. Azerbaycanca karşılık verilmediyse Azerbaycanca kurulumda Türkçesi döner."""
    d = dil()
    if d == "en":
        return en
    return az if d == "az" and az is not None else tr


# Başlangıç rehberinin sayfaları (derle.py rehber_yaz üçünü de yazar); bayraklar birbirine bağlar.
REHBER_SAYFALARI = {"tr": "baslangic.html", "en": "baslangic-en.html", "az": "baslangic-az.html"}


def rehber_dosyasi() -> Path:
    """Başlangıç rehberi: kurulumun dili ne olursa olsun Türkçe sayfa açılır (A107, T086); Azerbaycanca ve İngilizcesi
    sayfanın üstündeki bayraklardan açılır."""
    return KOK / "rehber" / REHBER_SAYFALARI["tr"]


def akilli_denetim_acik() -> bool:
    """Windows 11 Akıllı Uygulama Denetimi (Smart App Control) zorlayıcı kipte mi? Açıkken imzasız kurulum dosyaları
    (ArthurLegal-Kurulum.exe, ArthurMask-Kurulum.exe) hiç çalışmaz. Değer: 0 kapalı, 1 açık, 2 değerlendirme;
    Windows 10'da anahtar yoktur."""
    if sys.platform != "win32":
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\CI\Policy") as k:
            return int(winreg.QueryValueEx(k, "VerifiedAndReputablePolicyState")[0]) == 1
    except (ImportError, OSError, ValueError):
        return False


def durum_guncelle(**alanlar) -> None:
    json_yaz(VERI / "durum.json", {**durum(), **alanlar})


# Dört arayüzün (masa, ArthurMask, UYAP Dashboard, ArthurTapu) ortak görünüm tercihleri (3.3.1): dil, yazı boyutu,
# yüksek karşıtlık ve hangi sürümün "Yenilikler"inin görüldüğü. Arayüzler ayrı süreçlerdir; her biri yalnız kendi
# değiştirdiği anahtarı yazar, ötekileri korur.
TERCIH_DOSYASI = "arayuz-tercihleri.json"
YAZI_BOYUTLARI = ("normal", "buyuk", "cok-buyuk")


def tercihler() -> dict:
    t = json_oku(VERI / TERCIH_DOSYASI)
    t = t if isinstance(t, dict) else {}
    temiz = {}
    if t.get("dil") in DILLER:
        temiz["dil"] = t["dil"]
    if t.get("yazi") in YAZI_BOYUTLARI:
        temiz["yazi"] = t["yazi"]
    if isinstance(t.get("karsitlik"), bool):
        temiz["karsitlik"] = t["karsitlik"]
    gorulen = t.get("gorulen_yenilikler")
    if isinstance(gorulen, dict):
        temiz["gorulen_yenilikler"] = {str(k): str(v) for k, v in gorulen.items()
                                       if isinstance(v, str) and re.fullmatch(r"[\w.-]{1,40}", k)}
    return temiz


def tercih_yaz(**alanlar) -> dict:
    """Yalnız verilen anahtarları değiştirir; geçersiz değer ValueError. gorulen_yenilikler birleştirilir."""
    t = tercihler()
    for ad, deger in alanlar.items():
        if ad == "dil" and deger in DILLER:
            t["dil"] = deger
        elif ad == "yazi" and deger in YAZI_BOYUTLARI:
            t["yazi"] = deger
        elif ad == "karsitlik" and isinstance(deger, bool):
            t["karsitlik"] = deger
        elif ad == "gorulen_yenilikler" and isinstance(deger, dict):
            t.setdefault("gorulen_yenilikler", {}).update(
                {str(k): str(v) for k, v in deger.items() if isinstance(v, str) and re.fullmatch(r"[\w.-]{1,40}", str(k))})
        else:
            raise ValueError(f"geçersiz tercih: {ad}={deger!r}")
    json_yaz(VERI / TERCIH_DOSYASI, t)
    return t


def arayuz_dili() -> str:
    """Arayüzlerin dili: ortak tercih → masada seçilen dil → kurulumun dili."""
    return tercihler().get("dil") or (durum().get("masa_dili") if durum().get("masa_dili") in DILLER else None) or dil()


def gunluk(ad: str, mesaj: str) -> None:
    """veri\\gunluk\\<ad>.log dosyasına yazar (1 MB'ta döner). Kişisel veri yazılmaz."""
    try:
        klasor = VERI / "gunluk"
        klasor.mkdir(parents=True, exist_ok=True)
        yol = klasor / f"{ad}.log"
        if yol.exists() and yol.stat().st_size > 1_000_000:
            os.replace(yol, yol.with_suffix(".log.1"))
        with open(yol, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + mesaj + "\n")
    except OSError:
        pass


class _JetonuTasimayanYonlendirme(urllib.request.HTTPRedirectHandler):
    """Yönlendirme izlenir, ama başka bir adrese (şema, host ya da kapı değişince) Authorization taşınmaz.

    Özel dağıtımda varlıklar GitHub API'sinden jetonla istenir; API imzalı, kısa ömürlü bir indirme
    adresine (release-assets.githubusercontent.com) yönlendirir ve o adres jeton istemez. urllib
    kendi hâlinde başlığı yeni adrese de gönderir.
    """

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        yeni = super().redirect_request(req, fp, code, msg, headers, newurl)
        if yeni is not None:
            eski, son = urllib.parse.urlsplit(req.full_url), urllib.parse.urlsplit(yeni.full_url)
            if (eski.scheme, eski.netloc.lower()) != (son.scheme, son.netloc.lower()):
                yeni.remove_header("Authorization")
        return yeni


_ACICI = urllib.request.build_opener(_JetonuTasimayanYonlendirme())


def istek(url: str, basliklar: dict | None = None, veri: bytes | None = None, zaman: float = 60):
    b = {"User-Agent": f"ArthurLegal-Yerel/{surum()}"}
    b.update(basliklar or {})
    return _ACICI.open(urllib.request.Request(url, data=veri, headers=b), timeout=zaman)


def indir(url: str, hedef: Path | None = None, zaman: float = 60, basliklar: dict | None = None):
    """hedef yoksa baytları döndürür. hedef varsa dosyaya yazar ve sha256 döndürür;
    yarım kalan indirme (.part) Range ile kaldığı yerden sürer."""
    if hedef is None:
        with istek(url, basliklar, zaman=zaman) as r:
            return r.read()
    hedef = Path(hedef)
    hedef.parent.mkdir(parents=True, exist_ok=True)
    parca = hedef.with_name(hedef.name + ".part")
    mevcut = parca.stat().st_size if parca.exists() else 0
    with istek(url, {**(basliklar or {}), **({"Range": f"bytes={mevcut}-"} if mevcut else {})}, zaman=zaman) as r:
        kip = "ab" if mevcut and r.status == 206 else "wb"
        with open(parca, kip) as f:
            while True:
                blok = r.read(1 << 20)
                if not blok:
                    break
                f.write(blok)
    os.replace(parca, hedef)
    return sha256_dosya(hedef)


def sha256_dosya(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


CLAUDE_DESKTOP_YOLU = r"AnthropicClaude|WindowsApps\\Claude_"  # Claude Code da claude.exe'dir; yola bakılır


def claude_calisiyor() -> bool:
    """Claude Desktop açık mı (Windows: klasik veya MSIX; macOS: Claude.app). Claude Code süreçleri sayılmaz: macOS'ta
    Claude Code'un süreci küçük harfli "claude"dır, Claude Desktop'unki "Claude"."""
    if MAC:
        try:
            return subprocess.run(["pgrep", "-x", "Claude"], capture_output=True, timeout=30).returncode == 0
        except (OSError, subprocess.SubprocessError):
            return True  # emin olunamıyorsa açık say
    if sys.platform != "win32":
        return False
    komut = (f"@(Get-Process claude -ErrorAction SilentlyContinue | Where-Object {{ $_.Path -match '{CLAUDE_DESKTOP_YOLU}' }})"
             ".Count")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", komut], capture_output=True,
                           creationflags=PENCERESIZ, timeout=60)
        return r.returncode != 0 or int(r.stdout.strip() or b"-1") != 0
    except (OSError, subprocess.SubprocessError, ValueError):
        return True  # emin olunamıyorsa açık say: Mask kurulumu ertelenir, zarar vermez


# ChatGPT masaüstü (16.11.2026): Windows'ta Microsoft Store paketi OpenAI.Codex, süreç adı ChatGPT.exe. Eski uygulama
# ("ChatGPT Classic", OpenAI.ChatGPT-Desktop) da ChatGPT.exe'dir ve yerel MCP sunucusu çalıştırmaz: yola bakılır.
CHATGPT_YOLU = r"WindowsApps\\OpenAI\.Codex_"
CHATGPT_UYGULAMA_KIMLIGI = "OpenAI.Codex_2p2nqsd0c76g0!App"   # Get-StartApps; yayıncı özeti değişirse oradan okunur
CHATGPT_STORE_KIMLIGI = "9PLM9XGG6VKS"                        # Microsoft Store: "ChatGPT", yayıncı OpenAI
CHATGPT_INDIRME = "https://chatgpt.com/download/"
CHATGPT_MAC_ADLARI = ("ChatGPT.app", "Codex.app")


def chatgpt_kurulu() -> bool:
    """ChatGPT masaüstü uygulaması (yerel MCP sunucularını çalıştıran sürüm) bu bilgisayarda var mı."""
    if MAC:
        return any((k / ad).exists() for k in (Path("/Applications"), Path.home() / "Applications")
                   for ad in CHATGPT_MAC_ADLARI)
    yerel = Path(os.environ.get("LOCALAPPDATA", ""))
    return any((yerel / "Packages").glob("OpenAI.Codex_*"))


def chatgpt_calisiyor() -> bool:
    """ChatGPT masaüstü açık mı. Emin olunamıyorsa açık sayılır (claude_calisiyor gibi)."""
    if MAC:
        try:
            return any(subprocess.run(["pgrep", "-x", ad], capture_output=True, timeout=30).returncode == 0
                       for ad in ("ChatGPT", "Codex"))
        except (OSError, subprocess.SubprocessError):
            return True
    if sys.platform != "win32":
        return False
    komut = (f"@(Get-Process ChatGPT -ErrorAction SilentlyContinue | Where-Object {{ $_.Path -match '{CHATGPT_YOLU}' }})"
             ".Count")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", komut], capture_output=True,
                           creationflags=PENCERESIZ, timeout=60)
        return r.returncode != 0 or int(r.stdout.strip() or b"-1") != 0
    except (OSError, subprocess.SubprocessError, ValueError):
        return True


def asistan_calisiyor() -> bool:
    """Seçilen asistanlardan biri açık mı: ArthurMask kurulumu açık uygulamanın sunucusunu kesmemek için bekler."""
    secim = asistanlar()
    return ("claude" in secim and claude_calisiyor()) or ("chatgpt" in secim and chatgpt_calisiyor())


def mask_uygulamasi() -> Path | None:
    """macOS'ta kurulu ArthurMask uygulaması: önce /Applications, sonra ~/Applications. Mask 1.1.2 ve öncesi
    paketi ayrı yazılmış eski adla kurar; 1.1.3 ilk açılışta yeni ada geçer."""
    for kok in (Path("/Applications"), Path.home() / "Applications"):
        for ad in MASK_UYGULAMA_ADLARI:
            app = kok / ad
            if (app / "Contents" / "Resources" / "runtime" / "bin" / "python3").exists():
                return app
    return None


def mask_kokleri() -> list:
    """Windows'ta ArthurMask'in olası kurulum klasörleri, arama sırasıyla: önce yeni "ArthurMask", sonra eski
    "Arthur Mask" (T029, T052). %LOCALAPPDATA% yoksa boş liste: göreli bir yol hiç aranmaz."""
    yerel = os.environ.get("LOCALAPPDATA", "")
    return [Path(yerel) / "Programs" / ad for ad in MASK_KLASOR_ADLARI] if yerel else []


def mask_koku() -> Path | None:
    """Kurulu ArthurMask'in klasörü: içinde runtime\\python.exe bulunan ilk aday (ikisi de varsa yeni ad kazanır;
    ArthurMask taşınırken eski klasörü ancak yeni kurulum tutunca siler). Hiçbiri yoksa None."""
    for kok in mask_kokleri():
        if (kok / "runtime" / "python.exe").exists():
            return kok
    return None


def mask_python() -> Path | None:
    if MAC:
        app = mask_uygulamasi()
        return app / "Contents" / "Resources" / "runtime" / "bin" / "python3" if app else None
    kok = mask_koku()
    return kok / "runtime" / "python.exe" if kok else None


def mask_surumu() -> str | None:
    if MAC:
        app = mask_uygulamasi()
        if not app:
            return None
        try:
            import plistlib
            with open(app / "Contents" / "Info.plist", "rb") as f:
                return str(plistlib.load(f).get("CFBundleShortVersionString") or "0.0.0")
        except (OSError, ValueError):
            return "0.0.0"
    if sys.platform != "win32":
        return None
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, MASK_KAYIT) as k:
            return str(winreg.QueryValueEx(k, "DisplayVersion")[0])
    except OSError:
        return "0.0.0" if mask_python() else None


def mask_calisiyor() -> bool:
    """ArthurMask'in kendisi (inceleme penceresi ya da köprüsü) açık mı: kurulumu süreçlerini zorla kapatır
    (ArthurMask.iss CloseApplications=force), açık belge kaybolmasın diye beklenir. Yalnız Windows; emin olunamıyorsa
    açık sayılır. İki kurulum klasörü de bakılır (taşıma sırasında eski klasördeki ArthurMask açık olabilir)."""
    if sys.platform != "win32":
        return False
    kokler = [k for k in mask_kokleri() if k.is_dir()]
    if not kokler:
        return False   # hiçbir klasör yok: oradan çalışan bir süreç de olamaz
    onekler = ", ".join("'" + (str(k) + "\\").replace("'", "''") + "'" for k in kokler)
    komut = (f"$k = @({onekler}); @(Get-Process -ErrorAction SilentlyContinue | Where-Object {{ $y = $_.Path; "
             "$y -and @($k | Where-Object { $y.StartsWith($_, [StringComparison]::OrdinalIgnoreCase) }).Count }).Count")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", komut], capture_output=True,
                           creationflags=PENCERESIZ, timeout=60)
        return r.returncode != 0 or int(r.stdout.strip() or b"-1") != 0
    except (OSError, subprocess.SubprocessError, ValueError):
        return True


def isten_kopuk_baslat(args: list) -> bool:
    """Windows: pencere açmadan, bu süreçten ve Claude Desktop'un iş nesnesinden (job) kopuk başlatır; iş nesnesi
    kapanınca (asistan kapanınca) süreç yaşamaya devam eder. İş koparmaya izin vermezse koparmadan başlatır ve False
    döner (o zaman süreç asistanla birlikte kapanabilir; bir sonraki denetim yeniden başlatır)."""
    ek = {"close_fds": True, "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if sys.platform != "win32":
        subprocess.Popen([str(a) for a in args], start_new_session=True, **ek)
        return True
    temel = 0x00000008 | 0x00000200 | PENCERESIZ  # DETACHED|NEW_GROUP
    try:
        subprocess.Popen([str(a) for a in args], creationflags=temel | 0x01000000, **ek)  # CREATE_BREAKAWAY_FROM_JOB
        return True
    except OSError:
        subprocess.Popen([str(a) for a in args], creationflags=temel, **ek)
        return False


def arka_planda(args: list, ortam: dict | None = None) -> None:
    """Pencere açmadan, bu süreçten bağımsız başlatır. ``ortam`` verilmezse bu sürecinki geçer."""
    if sys.platform != "win32":  # macOS: yeni oturum, bu süreç kapanınca kapanmaz
        subprocess.Popen([str(a) for a in args], close_fds=True, env=ortam, start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return
    bayrak = 0x00000008 | 0x00000200 | PENCERESIZ  # DETACHED|NEW_GROUP
    subprocess.Popen([str(a) for a in args], creationflags=bayrak, close_fds=True, env=ortam,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def surumler() -> list:
    """Geçerli (içinde istemci olan) sürüm klasörleri, küçükten büyüğe."""
    kok = KOK / "surumler"
    if not kok.is_dir():
        return []
    gecerli = [k.name for k in kok.iterdir()
               if k.is_dir() and re.fullmatch(r"\d+(\.\d+)*", k.name) and (k / "istemci" / "arthurlegal_sunucu.py").exists()]
    return sorted(gecerli, key=surum_demeti)


def aktif() -> str:
    try:
        return (KOK / "aktif.txt").read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def aktif_yaz(s: str) -> None:
    gecici = KOK / "aktif.txt.tmp"
    gecici.write_text(s, encoding="utf-8")
    os.replace(gecici, KOK / "aktif.txt")
