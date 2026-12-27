"""macOS'ta kısayollar, kaldırma ve oturum açılışı: Windows'taki .lnk kısayollarının, Başlat menüsünün, programlar
listesinin ve Run anahtarının karşılığı. kur.py çağırır; liste (hangi simge, hangi ad) kur._kisayol_listesi'ndedir.

- Paket ve Tapu simgeleri ~/Applications'ta küçük uygulamalardır (Launchpad'de ve Spotlight'ta görünür) ve masaüstünde
  birer takma adları (sembolik bağ) durur. ArthurMask kuruluysa onun da masaüstü takma adı yazılır; Windows'ta bunu
  ArthurMask'in kendi kurulumu yapar.
- Yardımcılar (başlangıç rehberi, proje klasörleri, güncelleme denetimi, kaldırma) ~/Applications/<ürün> klasöründedir.
- Uygulamaların adları sürüm numarası taşımaz (Mac alışkanlığı; Dock'a eklenen simge güncellemede kopmasın). Sürüm
  uygulamanın bilgisindedir (Finder: Bilgi Al) ve her güncellemede yeniden yazılır. Masaüstü takma adları ise Windows'taki
  kısayollar gibi sürümü adında taşır ("Arthur 3.7.0"); güncellemede yenisi yazılır, eskisi silinir.
  eski_surumlu_kisayol_var ikisine de bakar.
- Silme yalnız bu kurulumun yazdığı uygulamalara (paket kimliği com.arthurlegal.kisayol.*) ve masaüstündeki sembolik
  bağlara dokunur; kullanıcının başka dosyasına dokunulmaz.
- Güncelleyici oturum açılışında ve altı saatte bir LaunchAgent'la çalışır (~/Library/LaunchAgents).
"""
from __future__ import annotations

import hashlib
import os
import plistlib
import shlex
import shutil
import subprocess
import time
from pathlib import Path

import ortak

AJAN_ETIKETI = "com.arthurlegal.guncelleme"
KIMLIK_ONEKI = "com.arthurlegal.kisayol."
CALISTIRILABILIR = "arthurlegal"
LSREGISTER = Path("/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister")


def uygulamalar() -> Path:
    return Path.home() / "Applications"


def masaustu() -> Path:
    return Path.home() / "Desktop"


def ajan_yolu() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"{AJAN_ETIKETI}.plist"


def bizim_mi(app: Path) -> bool:
    """Bu kurulumun yazdığı bir uygulama mı (paket kimliğine bakılır)."""
    try:
        with open(app / "Contents" / "Info.plist", "rb") as f:
            return str(plistlib.load(f).get("CFBundleIdentifier", "")).startswith(KIMLIK_ONEKI)
    except (OSError, ValueError):
        return False


def surumu(app: Path) -> str:
    try:
        with open(app / "Contents" / "Info.plist", "rb") as f:
            return str(plistlib.load(f).get("CFBundleShortVersionString", ""))
    except (OSError, ValueError):
        return ""


def uygulama_yaz(app: Path, hedef: Path, arg: str, aciklama: str, surum: str, simge: Path | None) -> None:
    """Küçük bir .app: Contents/MacOS/arthurlegal kabuk betiği hedefi argümanla çalıştırır. Kurulumun yazdığı dosya
    karantina işareti taşımaz, Gatekeeper sormaz."""
    gecici = app.with_name(app.name + ".yeni")
    shutil.rmtree(gecici, ignore_errors=True)
    (gecici / "Contents" / "MacOS").mkdir(parents=True)
    (gecici / "Contents" / "Resources").mkdir()
    ad = app.stem
    bilgi = {
        "CFBundleName": ad, "CFBundleDisplayName": ad,
        "CFBundleIdentifier": KIMLIK_ONEKI + hashlib.sha1(ad.encode("utf-8")).hexdigest()[:10],
        "CFBundleExecutable": CALISTIRILABILIR, "CFBundlePackageType": "APPL",
        "CFBundleShortVersionString": surum, "CFBundleVersion": surum, "CFBundleInfoDictionaryVersion": "6.0",
        "CFBundleGetInfoString": aciklama, "LSUIElement": True, "LSMinimumSystemVersion": "11.0",
    }
    if simge and simge.exists():
        shutil.copy2(simge, gecici / "Contents" / "Resources" / "arthurlegal.icns")
        bilgi["CFBundleIconFile"] = "arthurlegal"
    with open(gecici / "Contents" / "Info.plist", "wb") as f:
        plistlib.dump(bilgi, f)
    betik = gecici / "Contents" / "MacOS" / CALISTIRILABILIR
    betik.write_text(f"#!/bin/sh\n# {aciklama}\nexec {shlex.quote(str(hedef))} {arg} >/dev/null 2>&1\n", encoding="utf-8")
    betik.chmod(0o755)
    if app.exists() or app.is_symlink():
        if app.is_symlink() or not bizim_mi(app):  # kullanıcının aynı adlı uygulaması: dokunulmaz, yanına yazılmaz
            shutil.rmtree(gecici, ignore_errors=True)
            ortak.gunluk("kurulum", f"{app} bu kurulumun değil, üzerine yazılmadı")
            return
        shutil.rmtree(app, ignore_errors=True)
    os.replace(gecici, app)
    if LSREGISTER.exists():  # Launchpad ve Spotlight yeni uygulamayı hemen görsün
        subprocess.run([str(LSREGISTER), "-f", str(app)], capture_output=True, timeout=60)


def takma_ad_yaz(yol: Path, hedef: Path) -> None:
    """Masaüstündeki takma ad: sembolik bağ. Yerinde gerçek bir dosya ya da klasör varsa dokunulmaz."""
    if yol.is_symlink():
        if os.readlink(yol) == str(hedef):
            return
        yol.unlink()
    elif yol.exists():
        ortak.gunluk("kurulum", f"{yol} masaüstünde gerçek bir dosya, takma ad yazılmadı")
        return
    yol.parent.mkdir(parents=True, exist_ok=True)
    os.symlink(hedef, yol)


def kaldirma_betigi(kok: Path, urun: str, dil: str, gecmis: Path | None = None) -> str:
    """KALDIR.command: onay sorar; Claude Desktop kaydını, kısayolları, oturum açılışını ve kurulum klasörünü siler.
    Proje klasörlerinde kullanıcının kendi dosyaları kalır (kur --kaldir). Masa geçmişi kurulum klasörünün dışındadır
    (ortak.MASA_GECMISI, T078): ikinci pencere "Masa geçmişi de silinsin mi?" diye sorar, varsayılan düğme "kalsın";
    yalnız açık "sil" cevabında ve yalnız o klasör silinir. kur --kaldir eski yerdeki geçmişi önce oraya taşır;
    taşınamayan kayıt kurulum klasöründe kaldıysa 3 döner ve betik hiçbir şey silmeden nedenini gösterir (T078 F4).
    kur başka bir sıfır olmayan kodla biterse (Python yok, çöktü) ya da betiğin kendi denetimi kurulum klasöründe
    eski kayıt (2*.json, Inno EskiGecmisKaldi gibi) veya okunamayan geçmiş klasörü bulursa da kurulum klasörü
    silinmez, betik ortak.KALDIRMA_YARIDA'yı gösterip 3 ile biter (T078 F6).
    Ev klasörü bulunamadıysa (ortak.MASA_GECMISI None) geçmiş sorulmaz ve silinmez."""
    gecmis = gecmis or ortak.MASA_GECMISI
    if dil == "en":
        soru = f"Remove {urun} from this Mac? Your own files in the project folders are kept."
        evet, hayir, bitti = "Uninstall", "Cancel", f"{urun} was removed."
    elif dil == "az":
        soru = f"{urun} bu Mac-dən silinsin? Layihə qovluqlarınızdakı öz fayllarınız silinmir."
        evet, hayir, bitti = "Sil", "Ləğv et", f"{urun} silindi."
    else:
        soru = f"{urun} bu Mac'ten kaldırılsın mı? Proje klasörlerinizdeki kendi dosyalarınız silinmez."
        evet, hayir, bitti = "Kaldır", "Vazgeç", f"{urun} kaldırıldı."
    d = dil if dil in ortak.GECMIS_SORUSU else "tr"
    kalsin, sil = ortak.GECMIS_DUGMELERI[d]
    soru_as = 'button returned of (display dialog {} buttons {{{}, {}}} default button {} with icon caution)'.format(
        _as(soru), _as(hayir), _as(evet), _as(hayir))
    gecmis_as = 'button returned of (display dialog {} buttons {{{}, {}}} default button {} with icon caution)'.format(
        _as(ortak.GECMIS_SORUSU[d].format(yol=gecmis)), _as(sil), _as(kalsin), _as(kalsin)) if gecmis else ""
    tamam = {"tr": "Tamam", "en": "OK", "az": "OK"}[d]
    durdu_as = 'display dialog {} buttons {{{}}} default button 1 with icon stop'.format(
        _as(ortak.GECMIS_TASINAMADI[d].format(yol=kok / "veri" / "masa-gecmisi")), _as(tamam))
    yarida_as = 'display dialog {} buttons {{{}}} default button 1 with icon stop'.format(
        _as(ortak.KALDIRMA_YARIDA[d].format(yol=kok / "veri" / "masa-gecmisi")), _as(tamam))
    soru_blogu = (
        "if [ -d \"$GECMIS\" ] || [ -d \"$KOK/veri/masa-gecmisi\" ]; then\n"
        f"  CEVAP=$(/usr/bin/osascript -e {shlex.quote(gecmis_as)} 2>/dev/null)\n"
        f"  [ \"$CEVAP\" = {shlex.quote(sil)} ] && GECMISI_SIL=1\n"
        "fi\n") if gecmis else ""
    bitti_as = "display notification {} with title {}".format(_as(bitti), _as(urun))
    return (
        "#!/bin/sh\n"
        f"# {urun}: kaldırma. Kısayolu Uygulamalar klasöründeki {urun} klasöründedir.\n"
        f"CEVAP=$(/usr/bin/osascript -e {shlex.quote(soru_as)} 2>/dev/null)\n"
        f"[ \"$CEVAP\" = {shlex.quote(evet)} ] || exit 0\n"
        f"KOK={shlex.quote(str(kok))}\n"
        f"GECMIS={shlex.quote(str(gecmis or ''))}\n"
        "# Masa geçmişi kurulum klasörünün dışındadır; yalnız açık \"sil\" cevabında silinir (pencere açılmazsa kalır).\n"
        "GECMISI_SIL=0\n"
        + soru_blogu +
        "\"$KOK/runtime/bin/python3\" -B \"$KOK/bin/al.py\" kur --kaldir\n"
        "DURUM=$?\n"
        "# 3: kurulum klasöründe taşınamayan masa kaydı var; klasör silinseydi kayıtlar da giderdi. Hiçbir şey silinmez.\n"
        "if [ $DURUM -eq 3 ]; then\n"
        f"  /usr/bin/osascript -e {shlex.quote(durdu_as)} >/dev/null 2>&1\n"
        "  exit 3\n"
        "fi\n"
        "# kur çalışmadıysa (Python yok, çöktü) ya da eski yerde kayıt kaldıysa veya klasör okunamıyorsa kurulum klasörü\n"
        "# silinmez: kayıtlar onunla giderdi. Denetim Python'a dayanmaz (Inno EskiGecmisKaldi gibi dosyaya bakar).\n"
        "ESKI=\"$KOK/veri/masa-gecmisi\"\n"
        "KALDI=0\n"
        "[ $DURUM -ne 0 ] && KALDI=1\n"
        "if [ -d \"$ESKI\" ]; then\n"
        "  /bin/ls \"$ESKI\" >/dev/null 2>&1 || KALDI=1\n"
        "  for KAYIT in \"$ESKI\"/2*.json; do [ -e \"$KAYIT\" ] && KALDI=1; break; done\n"
        "fi\n"
        "if [ $KALDI = 1 ]; then\n"
        f"  /usr/bin/osascript -e {shlex.quote(yarida_as)} >/dev/null 2>&1\n"
        "  exit 3\n"
        "fi\n"
        "rm -rf \"$KOK\"\n"
        "[ \"$GECMISI_SIL\" = 1 ] && [ -n \"$GECMIS\" ] && rm -rf \"$GECMIS\"\n"
        f"/usr/bin/osascript -e {shlex.quote(bitti_as)} 2>/dev/null\n"
        "exit 0\n"
    )


def _as(metin: str) -> str:
    """AppleScript dizgesi: tırnak içinde, ters eğik çizgi ve tırnak kaçışlı."""
    return '"' + metin.replace("\\", "\\\\").replace('"', '\\"') + '"'


def kisayollar_yaz(liste: list, menu: Path, simge: Path | None, surum: str) -> None:
    """kur._kisayol_listesi'nin (yol, hedef, argüman, açıklama) satırlarını yazar: .app ile biten yol uygulamadır;
    masaüstündeki satır, hedefi bir uygulama olan takma addır."""
    menu.mkdir(parents=True, exist_ok=True)
    uygulamalar().mkdir(parents=True, exist_ok=True)
    for yol, hedef, arg, aciklama in liste:
        if yol.parent == masaustu():
            takma_ad_yaz(yol, Path(hedef))
        else:
            uygulama_yaz(yol, Path(hedef), arg, aciklama, surum, simge)


def _adlar(urun: str) -> tuple:
    """Bu kurulumun uygulamalarını tanıyan adlar: ürün adı, genel ad (Arthur) ve önceki adlar (ArthurLegal, A108)."""
    return tuple(dict.fromkeys((urun, ortak.URUN_VARSAYILAN, *ortak.ESKI_URUN_ADLARI)))


def eski_kisayollari_temizle(liste: list, menu: Path, urun: str) -> None:
    """Listede olmayan, bu kurulumun yazdığı uygulamaları ve masaüstündeki takma adları siler (seçimden çıkan modül,
    önceki ad). Ürün adı değiştiyse (ArthurLegal → Arthur) eski adlı uygulamalar ve Uygulamalar'daki eski adlı yardımcı
    klasörü de gider. ArthurMask'in kendi uygulamasına dokunulmaz, yalnız masaüstündeki takma adı; silme yalnız bu
    kurulumun yazdığı uygulamalara (bizim_mi) dokunur."""
    kalacak = {yol for yol, *_ in liste}
    adlar = _adlar(urun)
    menuler = list(dict.fromkeys([menu] + [uygulamalar() / ad for ad in adlar]))
    adaylar = [p for ad in adlar for p in uygulamalar().glob(f"{ad}*.app")]
    adaylar += [p for m in menuler if m.is_dir() and not m.is_symlink() for p in m.glob("*.app")]
    for app in dict.fromkeys(adaylar):
        if app not in kalacak and not app.is_symlink() and bizim_mi(app):
            shutil.rmtree(app, ignore_errors=True)
    for bag in masaustu().glob("*.app") if masaustu().is_dir() else []:
        if bag in kalacak or not bag.is_symlink():
            continue
        hedef = os.readlink(bag)
        # Ad tek başına yetmez (genel ad kısa: "Arthur"): hedef bu kurulumun uygulamasıdır ya da az önce silinen eski
        # uygulamadır (takma ad boşa düşmüş); kullanıcının başka bir "Arthur…" uygulamasına giden takma adı kalır.
        bizim = Path(hedef).parent == uygulamalar() and Path(hedef).name.startswith(adlar) and (
            not Path(hedef).exists() or bizim_mi(Path(hedef)))
        if hedef.endswith(tuple("/" + ad for ad in ortak.MASK_UYGULAMA_ADLARI)) or bizim:
            bag.unlink()
    for m in menuler:
        if m.is_dir() and not m.is_symlink() and not any(m.iterdir()):
            m.rmdir()


def eski_surumlu_kisayol_var(liste: list, surum: str) -> bool:
    """Bu kurulumun uygulamalarından biri çalışan sürümden başka bir sürüm taşıyor mu ya da eksik mi? Masaüstünde
    uygulamalarımızdan birine giden ama adı listede olmayan (önceki sürümün numarasını ya da hiç numara taşımayan)
    takma ad var mı? Kullanıcının sildiği takma ad eksik sayılmaz (Windows'taki gibi)."""
    for yol, *_ in liste:
        if yol.parent != masaustu() and (not yol.exists() or surumu(yol) != surum):
            return True
    kalacak = {yol for yol, *_ in liste}
    hedefler = {str(hedef) for yol, hedef, *_ in liste if yol.parent == masaustu()}
    bagler = masaustu().glob("*.app") if masaustu().is_dir() else []
    return any(bag.is_symlink() and bag not in kalacak and os.readlink(bag) in hedefler for bag in bagler)


def kisayollar_sil(urun: str, menu: Path) -> None:
    eski_kisayollari_temizle([], menu, urun)
    if menu.is_dir():
        for app in menu.glob("*.app"):
            if bizim_mi(app):
                shutil.rmtree(app, ignore_errors=True)
        if not any(menu.iterdir()):
            menu.rmdir()


def ajan(yaz: bool, python: Path, al: Path) -> None:
    """Oturum açılışında ve altı saatte bir sessiz güncelleme (Windows'taki Run anahtarının karşılığı).

    Güncelleyici paketi ya da ArthurMask'i kurunca kısayollarla birlikte burayı da çağırır; o sırada çoğu kez ajanın
    kendi işinin içindeyizdir. bootout o işi, yani güncelleyiciyi ve bu süreci öldürür: kilit kalır, sonuç yazılmaz,
    ajan yüklenmemiş olur (T095). Bu yüzden çalışan ya da değişmemiş yüklü ajan kapatılmaz; dosyadaki değişiklik bir
    sonraki oturum açılışında geçerli olur."""
    yol = ajan_yolu()
    alan = f"gui/{os.getuid()}"
    hedef = f"{alan}/{AJAN_ETIKETI}"

    def launchctl(*a) -> subprocess.CompletedProcess:
        return subprocess.run(["launchctl", *a], capture_output=True, text=True, errors="replace", timeout=60)

    if not yaz:
        launchctl("bootout", hedef)
        yol.unlink(missing_ok=True)
        return
    icerik = plistlib.dumps({
        "Label": AJAN_ETIKETI, "ProgramArguments": [str(python), "-B", str(al), "guncelle", "--sessiz"],
        "RunAtLoad": True, "StartInterval": 6 * 3600, "ProcessType": "Background",
        "StandardOutPath": "/dev/null", "StandardErrorPath": "/dev/null"})
    ayni = yol.exists() and yol.read_bytes() == icerik
    if not ayni:
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_bytes(icerik)
    bilgi = launchctl("print", hedef)
    if bilgi.returncode == 0:
        if any(satir.strip().startswith("pid = ") for satir in bilgi.stdout.splitlines()):
            return
        if ayni:
            launchctl("kickstart", hedef)   # RunAtLoad'un yaptığı gibi hemen bir kez denetler
            return
        launchctl("bootout", hedef)
    for deneme in range(5):   # bootout eski iş kapanmadan dönebilir; o arada bootstrap geçici hata verir
        if deneme:
            time.sleep(2)
        sonuc = launchctl("bootstrap", alan, str(yol))
        if not sonuc.returncode:
            return
        ortak.gunluk("kurulum", f"launchctl bootstrap {sonuc.returncode}: {sonuc.stderr.strip()[-200:]}")


def bildirim(baslik: str, metin: str) -> None:
    subprocess.run(["osascript", "-e", f"display notification {_as(metin)} with title {_as(baslik)}"],
                   capture_output=True, timeout=30)
