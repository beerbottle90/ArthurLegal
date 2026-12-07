"""ArthurLegal macOS kurulum paketini (ArthurLegal-Kurulum.pkg) derler. Yalnız macOS'ta çalışır (pkgbuild,
productbuild, iconutil, uv); GitHub Actions'taki macOS bilgisayarında: .github/workflows/macos-kurulum.yml.

    python yayin/derle_macos.py                  yayin/cikti/ArthurLegal-Kurulum.pkg ve derleme-macos.json
    python yayin/derle_macos.py --calisma-agaci  commitlenmemiş değişiklikler de girer

Paketler, istemci, Tapu, başlangıç rehberi, lisans ve ayar Windows derlemesiyle aynı kaynaktan ve aynı işlevlerle
hazırlanır (derle.py); güncelleme kanalı da aynıdır (releases/latest, aynı imzalı paket). Farklar:

- Python: python-build-standalone 3.12 (uv ile), Apple Silicon ve Intel için ikisi birden. Kurulumda bilgisayarın
  işlemcisine uyan kalır, öteki silinir.
- Sihirbaz: macOS Installer. Karşılama, lisans, modül seçimi (Özelleştir; her modülün başlığı ve seçilince altta
  açıklaması), kurulum, bitiş. Yalnız kullanıcının ev klasörüne kurulur, yönetici şifresi istemez:
  ~/Library/Application Support/ArthurLegal.
- Modüller: her modül küçük bir bileşen paketidir; seçilen bileşen kurulum klasörüne bir işaret dosyası bırakır
  (secim/<kod>). En son kurulan bileşenin betiği (kurulum/macos/postinstall) işaretleri kur.py'ye --moduller olarak
  geçirir. Önceki seçim onceki/ klasöründe durur; kurulum yeniden açılınca o kutular işaretli gelir.
- Modül başlıkları ve açıklamaları Windows sihirbazınınkiyle aynıdır: kurulum/ArthurLegal.iss'teki Modul*
  iletilerinden okunur.
- Arayüz (2.7.0): Windows'taki iki seçenekli sayfanın karşılığı, modüllerin altında işaretli gelen tek kutu
  "Arthur yeni arayüz" (Installer'da özel sayfa yok). İşaretliyse Arthur Masası, değilse uygulamanın kendi
  sohbeti (klasik); postinstall kur.py'ye --arayuz olarak geçirir. Klasik seçildiyse onceki/arayuz-klasik kalır.
- Yapay zekâ uygulaması (16.11.2026, K21): Windows'taki asistan sayfasının karşılığı, listenin başında iki kutu
  (Claude Desktop, ChatGPT). Önceki seçim (onceki/asistan-*) yoksa bu Mac'te kurulu olan işaretli gelir, hiçbiri
  yoksa Claude Desktop. postinstall kur.py'ye --asistan olarak geçirir; ikisi de kaldırılırsa önceki seçim sürer.
- Kimsiniz? (T051): Windows'taki kimlik sayfasının karşılığı, listenin en başında altı kutu ("Kimsiniz: Avukat" ...).
  Installer'da seçenek düğmesi yok: biri işaretliyken ötekiler soluk gelir. Avukat olmayan kimlik (Profesyonel,
  Bireysel) seçilince avukat paketleri listeden kalkar ve işaretleri düşer, kimliğin kendi paketi işaretli ve kilitli
  gelir. postinstall kutuyu (secim/kimlik-<kod>) kur.py'ye --kimlik olarak geçirir; hiçbiri işaretli değilse kimlik
  kayıtlı olandan ya da paketlerden türetilir (eski kurulum gibi). Önceki kimlik onceki/kimlik-<kod>'dan gelir.
- İlk kurulum (A107, T086): onceki/ klasöründe kimlik de paket de yoksa Avukat (ortak.ilk_kurulum_kimligi), onun paketi
  Hukuk Bürosu ve bütün araçlar (ArthurMask bu Mac uygunsa) işaretli gelir; kimlik paketsiz kalmaz.
- Ürünün görünen adı "Arthur" (A62, A108): sihirbaz, simgeler, menü. Kurulum klasörü, paket kimlikleri
  (com.arthurlegal.*) ve dosya adları teknik adlardır, değişmez.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

BURASI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BURASI / "yayin"))
import derle  # noqa: E402
from derle import CIKTI, ortak  # noqa: E402

KIMLIK = "com.arthurlegal"
KURULUM_YERI = "/Library/Application Support/ArthurLegal"  # ev klasörüne kurulumda ~/Library/... olur
MODUL_ILETISI = {"hukuk-burosu": "ModulHukuk", "kurumsal": "ModulKurumsal", "adliye": "ModulAdliye",
                 "akademisyen": "ModulAkademisyen", "profesyonel": "ModulProfesyonel", "bireysel": "ModulBireysel",
                 "tapu": "ModulTapu", "mask": "ModulMask", "hafiza": "ModulHafiza"}
# Python'un kurulumda gerekmeyen parçaları (yalnız standart kütüphane kullanılır; test, tkinter ve araçlar yok).
# lib/libpython3.12.dylib kalır: bin/python3.12 ona bağlıdır.
ATILACAK = ("lib/python3.12/test", "lib/python3.12/idlelib", "lib/python3.12/tkinter", "lib/python3.12/turtledemo",
            "lib/python3.12/ensurepip", "lib/python3.12/lib2to3", "lib/python3.12/pydoc_data", "lib/python3.12/config-*",
            "lib/python3.12/lib-dynload/_tkinter*", "lib/tcl*", "lib/tk*", "lib/itcl*", "lib/thread*", "lib/pkgconfig",
            "include", "share")


def calistir(komut, **k):
    print("  $ " + " ".join(str(x) for x in komut))
    return subprocess.run([str(x) for x in komut], check=True, **k)


# ArthurMask'in Mac sürümünün koşulu: seçenek öteki Mac'lerde soluk gelir, nedeni açıklamasında yazar.
MASK_KOSULU = {"tr": " Mac'te Apple Silicon (M1 ve sonrası) ve macOS 14 gerekir.",
               "en": " On a Mac it needs Apple Silicon (M1 or later) and macOS 14.",
               "az": " Mac-də Apple Silicon (M1 və sonrası) və macOS 14 tələb olunur."}
# Mac'te arayüz tek kutudur: işareti kaldırmak öteki seçeneği seçer.
ARAYUZ_KUTUSU = {"tr": " İşareti kaldırırsanız uygulamanın kendi sohbeti (klasik) kurulur: masa ve kartlar kapalı, sonuçlar metin.",
                 "en": " Untick it for the app's own chat (classic): no desk and no cards, results come as text.",
                 "az": " İşarəni götürsəniz, tətbiqin öz söhbəti (klassik) quraşdırılır: masa və kartlar bağlıdır, nəticələr mətn kimi gəlir."}
# Mac'te uygulamaları kurulum kurmaz (winget yok): açıklamalar Windows'takinin yerine bunları söyler.
ASISTAN_MAC = {
    "tr": {"AsistanClaudeAciklama": "Anthropic'in masaüstü uygulaması. Kurulu değilse claude.ai/download adresinden kurun.",
           "AsistanChatGPTAciklama": "OpenAI'ın masaüstü uygulaması. Kurulu değilse Arthur simgesi resmî indirme "
                                     "sayfasını açar (chatgpt.com/download)."},
    "en": {"AsistanClaudeAciklama": "Anthropic's desktop app. If it is not installed, get it from claude.ai/download.",
           "AsistanChatGPTAciklama": "OpenAI's desktop app. If it is not installed, the Arthur icon opens the official "
                                     "download page (chatgpt.com/download)."},
    "az": {"AsistanClaudeAciklama": "Anthropic-in masaüstü tətbiqi. Quraşdırılmayıbsa, claude.ai/download ünvanından "
                                    "quraşdırın.",
           "AsistanChatGPTAciklama": "OpenAI-ın masaüstü tətbiqi. Quraşdırılmayıbsa, Arthur nişanı rəsmi yükləmə "
                                     "səhifəsini açır (chatgpt.com/download)."},
}
ASISTANLAR = ("claude", "chatgpt")
# Kimsiniz? (T051): Installer'da seçenek düğmesi olmadığından tek seçim kuralı kutunun açıklamasında yazar.
KIMLIK_KUTUSU = {"tr": " Yalnız birini işaretleyin; değiştirmek için önce işaretli olanı kaldırın.",
                 "en": " Tick only one; to change it, untick the ticked one first.",
                 "az": " Yalnız birini işarələyin; dəyişmək üçün əvvəlcə işarələnmiş olanı götürün."}
ASISTAN_ILETISI = {"claude": "AsistanClaude", "chatgpt": "AsistanChatGPT"}
# Sihirbazın dilleri ve her dilin lisans dosyası (derle.lisans_yaz): <dil>.lproj klasörleri bu sırayla yazılır.
DILLER = (("tr", "LISANS.txt"), ("en", "LICENSE.txt"), ("az", "LISENZIYA.txt"))


def iletiler() -> dict:
    """Modül, arayüz ve asistan seçiminin metinleri, Windows sihirbazıyla aynı kaynaktan (ArthurLegal.iss
    [CustomMessages]); Mac'e özgü olanlar (ASISTAN_MAC, MASK_KOSULU, ARAYUZ_KUTUSU) üstüne yazılır ya da eklenir."""
    iss = (BURASI / "kurulum" / "ArthurLegal.iss").read_text(encoding="utf-8-sig")
    sonuc = {dil: {} for dil, _ in DILLER}
    for satir in iss.splitlines():
        m = re.match(r"^(tr|en|az)\.((?:Modul|Arayuz|Asistan|Kimlik)\w+)=(.*)$", satir)
        if m:
            sonuc[m.group(1)][m.group(2)] = m.group(3).replace("%n", "\n")
    for dil, ek in MASK_KOSULU.items():
        sonuc[dil]["ModulMaskAciklama"] = sonuc[dil].get("ModulMaskAciklama", "") + ek
    for dil, ek in ARAYUZ_KUTUSU.items():
        sonuc[dil]["ArayuzYeniAciklama"] = sonuc[dil].get("ArayuzYeniAciklama", "") + ek
    for dil, metinler in ASISTAN_MAC.items():
        sonuc[dil].update(metinler)
    # Mac'te kimlik kutuları paketlerle aynı listededir: başlık "Kimsiniz: Bireysel" olur ki "Bireysel" paketiyle
    # karışmasın; açıklamaya tek seçim kuralı eklenir.
    for dil, ek in KIMLIK_KUTUSU.items():
        for k in ortak.KIMLIKLER:
            sonuc[dil][f"KimlikMac_{k}"] = f"{sonuc[dil].get('KimlikOzet', '')} {sonuc[dil].get(f'Kimlik_{k}', k)}"
            sonuc[dil][f"KimlikMac_{k}Aciklama"] = sonuc[dil].get(f"Kimlik_{k}Aciklama", "") + ek
    return sonuc


def python_hazirla(k: dict, hedef: Path) -> dict:
    """İki işlemci için Python (uv'nin python-build-standalone derlemeleri; uv indirdiğinin sha256'sını kendi
    listesiyle doğrular): runtime-arm64 ve runtime-x86_64. Öteki işlemcinin Python'u çalıştırılmadan, uv'nin kurulum
    klasöründen alınır (Intel Python'u Apple Silicon derleyicide ancak Rosetta'yla açılır)."""
    surum = k["python_macos"]["surum"]
    dizin = Path(subprocess.run(["uv", "python", "dir"], check=True, capture_output=True, text=True).stdout.strip())
    surumler = {}
    for mimari, ad in (("aarch64", "arm64"), ("x86_64", "x86_64")):
        istek = f"cpython-{surum}-macos-{mimari}-none"
        calistir(["uv", "python", "install", istek])
        kok = dizin / istek
        if not (kok / "bin" / "python3").exists():
            bulunan = ", ".join(p.name for p in dizin.iterdir()) if dizin.is_dir() else "klasör yok"
            sys.exit(f"Python bulunamadı: {kok} ({bulunan})")
        yer = hedef / f"runtime-{ad}"
        shutil.rmtree(yer, ignore_errors=True)
        shutil.copytree(kok, yer, symlinks=True)
        for desen in ATILACAK:
            for parca in yer.glob(desen):
                if parca.is_dir() and not parca.is_symlink():
                    shutil.rmtree(parca)
                else:
                    parca.unlink()
        for p in list(yer.rglob("__pycache__")):
            shutil.rmtree(p, ignore_errors=True)
        (yer / "lib" / "python3.12" / "EXTERNALLY-MANAGED").unlink(missing_ok=True)
        surumler[ad] = subprocess.run([str(yer / "bin" / "python3"), "-c", "import sys; print(sys.version.split()[0])"],
                                      capture_output=True, text=True).stdout.strip() or "?"
        print(f"  Python {ad}: {surumler[ad]} ({sum(1 for _ in yer.rglob('*'))} dosya)")
    return surumler


def simge_hazirla(hedef: Path) -> None:
    """Windows simgesinin (varlik/simge.py, vektör) macOS biçimi (.icns): her boyut ayrı çizilir, büyütülmez. Yalnız
    standart kütüphane ve macOS'un iconutil'i."""
    sys.path.insert(0, str(BURASI / "varlik"))
    import simge
    takim = hedef.parent / "arthurlegal.iconset"
    shutil.rmtree(takim, ignore_errors=True)
    takim.mkdir(parents=True)
    for boyut in (16, 32, 128, 256, 512):
        for kat, ek in ((1, ""), (2, "@2x")):
            (takim / f"icon_{boyut}x{boyut}{ek}.png").write_bytes(simge.simge_png(boyut * kat))
    calistir(["iconutil", "-c", "icns", takim, "-o", hedef])
    shutil.rmtree(takim, ignore_errors=True)


def strings_yaz(yol: Path, cift: dict) -> None:
    """Localizable.strings (UTF-16, Installer'ın beklediği biçim)."""
    kac = lambda s: s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")  # noqa: E731
    metin = "".join(f'"{kac(a)}" = "{kac(d)}";\n' for a, d in cift.items())
    yol.write_bytes(metin.encode("utf-16"))


SAYFA = """<!doctype html><html lang="{dil}"><head><meta charset="utf-8"><style>
body{{font:13px -apple-system,"Helvetica Neue",sans-serif;color:#1b2433;margin:0 4px}}h2{{font-size:15px;margin:4px 0 10px}}
li{{margin:4px 0}}.not{{color:#5b6576;font-size:12px}}
.onemli{{margin:10px 0;padding:8px 12px;border-left:3px solid #b08d3c;background:#fbf3e0;border-radius:0 6px 6px 0}}
</style></head><body>{govde}</body></html>"""

METIN = {
    "tr": {
        "baslik": "Arthur",
        "karsilama": """<h2>Arthur kurulumu</h2>
<p>Bu kurulum, seçtiğiniz hukuk asistanı paketlerini ve araçları Claude Desktop'a ya da ChatGPT'ye bağlar.</p>
<ul><li>Listenin en başında <b>Kimsiniz?</b> kutularından birini işaretleyin: Avukat, Şirket hukukçusu, Hâkim ve
kalem, Akademisyen, Profesyonel ya da Bireysel. Profesyonel ve Bireysel avukat olmayanlar içindir; seçilince
yalnız kendi paketleri ve araçlar kalır.</li>
<li>Ardından <b>yapay zekâ uygulamanızı</b> seçin: Claude Desktop, ChatGPT ya da ikisi. Bu Mac'te kurulu
olan işaretli gelir.</li>
<li>Bir sonraki ekranlardan birinde <b>kurmak istediğiniz modülleri işaretleyin</b>. Bir modülü seçince ne işe
yaradığı altta yazar. İlk kurulumda <b>Avukat</b>, <b>Hukuk Bürosu</b> paketi ve bütün araçlar işaretli gelir
(ArthurMask bu Mac uygunsa); dilediğinizi değiştirebilirsiniz. <b>En az bir paket</b> gerekir: Hukuk Bürosu,
Kurumsal Asistan, Courthouse, Akademisyen, Profesyonel ya da Bireysel.</li>
<li>Aynı ekranda <b>Arthur yeni arayüz</b> işaretli gelir: Arthur simgesi Arthur Masası'nı seçtiğiniz
uygulamanın içinde açar. İşareti kaldırırsanız <b>uygulamanın kendi sohbeti (klasik)</b> kurulur.</li>
<li>Kurulum yalnız sizin kullanıcı hesabınıza yapılır, yönetici şifresi istemez.</li>
<li><b>Seçtiğiniz uygulama açıksa kurulum sırasında kapatılır</b> ve sonunda yeniden açılır; yazdığınız bir mesaj
varsa önce gönderin.</li>
<li>ArthurMask'i seçtiyseniz kurulumdan sonra arka planda iner (yaklaşık 1,2 GB) ve hazır olunca bildirim gelir.
ArthurMask Mac'te Apple Silicon (M1 ve sonrası) ve macOS 14 (Sonoma) ya da sonrasını ister.</li>
<li>Güncellemeler bundan sonra arka planda, imzaları doğrulanarak kendiliğinden kurulur.</li></ul>""",
        "bitis": """<h2>Arthur kuruldu</h2>
<p>Seçtiğiniz modüllerin simgeleri Uygulamalar klasöründe ve masaüstünde. Başlangıç rehberi tarayıcıda açılır.</p>
<p class="onemli"><b>Önemli: yeni arayüzde Arthur simgesine tıkladığınızda seçtiğiniz uygulama (Claude Desktop
ya da ChatGPT), yazma kutusunda <i>Arthur Masası'nı aç</i> yazılı açılır. Masanın açılması için Enter'a basın;
mesaj kendiliğinden gönderilmez. İkisini de seçtiyseniz simge başlangıç panelini açar; masayı oradaki düğmeyle
istediğiniz uygulamada açarsınız.</b></p>
<ul><li>Kurulum uygulamayı yeniden açtı ve mesajı yazma kutusuna yazdı: <b>Enter</b>'a basın. Masa bulunamazsa
uygulamadan <b>Cmd+Q</b> ile tamamen çıkıp yeniden açın; sonra <b>Arthur</b> simgesine tıklayın ve Enter'a basın.
Yeni bir sohbet açıp sorunuzu doğrudan da yazabilirsiniz. Uygulama bir aracı ilk kez kullanırken izin sorarsa izin
verin (Claude Desktop'ta <b>Always allow</b>).</li>
<li>Claude Desktop kurulu değilse <b>claude.ai/download</b>, ChatGPT kurulu değilse <b>chatgpt.com/download</b>
adresinden kurun.</li>
<li>Modül eklemek, çıkarmak, uygulamayı ya da arayüzü değiştirmek için bu kurulumu yeniden çalıştırın; son seçiminiz
işaretli gelir.</li></ul>
<p class="not">Kaldırmak için: Uygulamalar &gt; Arthur &gt; Arthur'u Kaldır.</p>""",
        "paket_yok": "En az bir paket seçin: Hukuk Bürosu, Kurumsal Asistan, Courthouse, Akademisyen, Profesyonel ya da Bireysel. "
                     "Kurulum tamamlanmadı; kurulum dosyasını yeniden açıp bir paket işaretleyin.",
    },
    "en": {
        "baslik": "Arthur",
        "karsilama": """<h2>Arthur setup</h2>
<p>This setup connects the legal assistant packages and tools you choose to Claude Desktop or ChatGPT.</p>
<ul><li>At the very top of the list, tick one of the <b>Who are you?</b> boxes: Lawyer, In-house lawyer, Judge or
court clerk, Academician, Professional or Personal. Professional and Personal are for people who are not lawyers;
they keep only their own package and the tools.</li>
<li>Then <b>choose your AI app</b>: Claude Desktop, ChatGPT or both. The one installed on this
Mac comes ticked.</li>
<li>On one of the next screens, <b>tick the modules you want to install</b>. Select a module to see what it does
below the list. On a first installation <b>Lawyer</b>, the <b>Law Firm</b> package and all tools come ticked
(ArthurMask if this Mac suits it); change them as you like. <b>At least one package</b> is needed: Law Firm,
Corporate Assistant, Courthouse, Academician, Professional or Personal.</li>
<li>On the same screen <b>Arthur new interface</b> comes ticked: the Arthur icon opens Arthur Masası (the
Arthur desk) inside the app you chose. Untick it for <b>the app's own chat (classic)</b>.</li>
<li>Setup installs for your user account only and does not ask for an administrator password.</li>
<li><b>If the app you chose is open, setup quits it</b> and opens it again at the end; send any message you are
typing first.</li>
<li>If you choose ArthurMask, it downloads in the background after setup (about 1.2 GB) and a notification tells you
when it is ready. On a Mac, ArthurMask needs Apple Silicon (M1 or later) and macOS 14 (Sonoma) or later.</li>
<li>From now on, updates install themselves in the background after their signatures are verified.</li></ul>""",
        "bitis": """<h2>Arthur is installed</h2>
<p>The icons of the modules you chose are in the Applications folder and on the desktop. The start guide opens in
your browser.</p>
<p class="onemli"><b>Important: with the new interface, clicking the Arthur icon opens the app you chose (Claude
Desktop or ChatGPT) with <i>Arthur Masası'nı aç</i> already typed in the message box. Press Enter to open the
desk; the message is not sent by itself. If you chose both, the icon opens the start panel; its buttons open the desk in
the app you want.</b></p>
<ul><li>Setup has reopened the app with the message typed in the message box: press <b>Enter</b>. If the desk cannot be
found, quit the app completely with <b>Cmd+Q</b> and open it again; then click the <b>Arthur</b> icon and press
Enter. You can also open a new chat and type your question. If the app asks for permission the first time it uses a
tool, allow it (<b>Always allow</b> in Claude Desktop).</li>
<li>If Claude Desktop is not installed, get it from <b>claude.ai/download</b>; for ChatGPT, <b>chatgpt.com/download</b>.</li>
<li>To add or remove modules, or to change the app or the interface, run this setup again; your last choice comes
pre-ticked.</li></ul>
<p class="not">To uninstall: Applications &gt; Arthur &gt; Uninstall Arthur.</p>""",
        "paket_yok": "Choose at least one package: Law Firm, Corporate Assistant, Courthouse, Academician, Professional or Personal. Setup did "
                     "not finish; open the installer again and tick a package.",
    },
    # macOS'un kendi arayüzü Azerbaycanca değildir: klasör ve düğme adları İngilizce yazılır, karşılığı ayraç içinde.
    "az": {
        "baslik": "Arthur",
        "karsilama": """<h2>Arthur quraşdırması</h2>
<p>Bu quraşdırma seçdiyiniz hüquq köməkçisi paketlərini və alətləri Claude Desktop-a və ya ChatGPT-yə qoşur.</p>
<ul><li>Siyahının ən əvvəlində <b>Siz kimsiniz?</b> xanalarından birini işarələyin: Vəkil, Şirkət hüquqşünası, Hakim
və dəftərxana, Akademik, Peşəkar və ya Fərdi. Peşəkar və Fərdi vəkil olmayanlar üçündür; seçiləndə yalnız öz
paketləri və alətlər qalır.</li>
<li>Sonra <b>süni intellekt tətbiqinizi</b> seçin: Claude Desktop, ChatGPT və ya hər ikisi. Bu Mac-də
quraşdırılmış olan işarələnmiş gəlir.</li>
<li>Növbəti ekranlardan birində <b>quraşdırmaq istədiyiniz modulları işarələyin</b>. Modulu seçəndə nə işə
yaradığı aşağıda yazılır. İlk quraşdırmada <b>Vəkil</b>, <b>Hüquq Bürosu</b> paketi və bütün alətlər işarələnmiş
gəlir (ArthurMask bu Mac uyğundursa); istədiyinizi dəyişə bilərsiniz. <b>Ən azı bir paket</b> lazımdır: Hüquq
Bürosu, Korporativ Köməkçi, Courthouse, Akademik, Peşəkar və ya Fərdi.</li>
<li>Həmin ekranda <b>Arthur yeni interfeys</b> işarələnmiş gəlir: Arthur nişanı Arthur Masasını
seçdiyiniz tətbiqin içində açır. İşarəni götürsəniz, <b>tətbiqin öz söhbəti (klassik)</b> quraşdırılır.</li>
<li>Quraşdırma yalnız sizin istifadəçi hesabınız üçün aparılır, administrator parolu tələb etmir.</li>
<li><b>Seçdiyiniz tətbiq açıqdırsa, quraşdırma zamanı bağlanır</b> və sonda yenidən açılır; yazdığınız mesaj
varsa, əvvəlcə göndərin.</li>
<li>ArthurMask-ı seçmisinizsə, quraşdırmadan sonra arxa planda yüklənir (təxminən 1,2 GB) və hazır olanda bildiriş
gəlir. ArthurMask Mac-də Apple Silicon (M1 və sonrası) və macOS 14 (Sonoma) və ya daha yenisini tələb edir.</li>
<li>Bundan sonra yeniləmələr arxa planda, imzaları yoxlanılaraq özü quraşdırılır.</li></ul>""",
        "bitis": """<h2>Arthur quraşdırıldı</h2>
<p>Seçdiyiniz modulların nişanları Applications (Proqramlar) qovluğunda və iş masasındadır. Başlanğıc bələdçisi
brauzerdə açılır.</p>
<p class="onemli"><b>Vacib: yeni interfeysdə Arthur nişanına klikləyəndə seçdiyiniz tətbiq (Claude Desktop və
ya ChatGPT) mesaj qutusunda <i>Arthur Masası'nı aç</i> (Arthur Masasını aç) yazılmış halda açılır. Masanın
açılması üçün Enter düyməsini basın; mesaj öz-özünə göndərilmir. Hər ikisini seçmisinizsə, nişan başlanğıc panelini
açır; masanı oradakı düymə ilə istədiyiniz tətbiqdə açırsınız.</b></p>
<ul><li>Quraşdırma tətbiqi yenidən açdı və mesajı mesaj qutusuna yazdı: <b>Enter</b> düyməsini basın. Masa tapılmasa,
tətbiqdən <b>Cmd+Q</b> ilə tamamilə çıxıb yenidən açın; sonra <b>Arthur</b> nişanına klikləyib Enter düyməsini
basın. Yeni söhbət açıb sualınızı birbaşa da yaza bilərsiniz. Tətbiq hər hansı aləti ilk dəfə istifadə edərkən icazə
soruşsa, icazə verin (Claude Desktop-da <b>Always allow</b>, Həmişə icazə ver).</li>
<li>Claude Desktop quraşdırılmayıbsa, <b>claude.ai/download</b>, ChatGPT quraşdırılmayıbsa, <b>chatgpt.com/download</b>
ünvanından quraşdırın.</li>
<li>Modul əlavə etmək, çıxarmaq, tətbiqi və ya interfeysi dəyişmək üçün bu quraşdırmanı yenidən işə salın; son
seçiminiz işarələnmiş gəlir.</li></ul>
<p class="not">Silmək üçün: Applications &gt; Arthur &gt; Arthur-u Sil.</p>""",
        "paket_yok": "Ən azı bir paket seçin: Hüquq Bürosu, Korporativ Köməkçi, Courthouse, Akademik, Peşəkar və ya Fərdi. "
                     "Quraşdırma "
                     "tamamlanmadı; quraşdırma faylını yenidən açıb bir paketi işarələyin.",
    },
}


def dagitim_yaz(yol: Path, surum: str, moduller: list, kimlikler: list | None = None) -> None:
    """Distribution.xml: modül seçimi (Özelleştir her zaman açılır), yalnız ev klasörüne kurulum, ArthurMask'in koşulu
    (Apple Silicon, macOS 14) ve önceki seçim için Installer JavaScript'i. Bileşenler seçim sırasıyla kurulur: önce çekirdek, sonra işaretler, en son
    postinstall'u çalışan 'son' bileşeni. kimlikler: "Kimsiniz?" kutuları (T051), paketi bu derlemede olanlar; listenin
    en başında, birbirini dışlar (biri işaretliyken ötekiler soluk)."""
    kimlikler = list(ortak.KIMLIKLER if kimlikler is None else kimlikler)
    satirlar = "\n".join(f'    <line choice="{m}"/>' for m in [f"kimlik-{k}" for k in kimlikler]
                         + [f"asistan-{a}" for a in ASISTANLAR] + moduller + ["arayuz-yeni"])
    # Kimsiniz? Seçenek düğmesi yok: başka bir kimlik işaretliyken kutu soluk ve işaretsiz.
    secimler = [f'  <choice id="kimlik-{k}" title="KimlikMac_{k}" description="KimlikMac_{k}Aciklama" '
                f'start_selected="kimlik_on(\'{k}\')" enabled="!baska_kimlik(\'{k}\')" '
                f'selected="my.choice.selected &amp;&amp; !baska_kimlik(\'{k}\')">\n'
                f'    <pkg-ref id="{KIMLIK}.kimlik.{k}"/>\n  </choice>' for k in kimlikler]
    # Yapay zekâ uygulaması (K21): önceki seçim, yoksa bu Mac'te kurulu olan, hiçbiri yoksa Claude Desktop.
    secimler += [f'  <choice id="asistan-{a}" title="{ASISTAN_ILETISI[a]}" description="{ASISTAN_ILETISI[a]}Aciklama" '
                 f'start_selected="asistan_sec(\'{a}\')">\n    <pkg-ref id="{KIMLIK}.asistan.{a}"/>\n  </choice>'
                 for a in ASISTANLAR]
    for m in moduller:
        ek = ' start_enabled="mask_uygun()"' if m == "mask" else ""
        if m in ortak.PAKETLER:
            # Avukat olmayan kimlikte yalnız kendi paketi görünür (işaretli, kilitli); öteki paketler listeden kalkar ve
            # işaretleri düşer (ortak.gorunen_moduller).
            ek += (f' visible="gorunur(\'{m}\')" enabled="!zorunlu(\'{m}\')"'
                   f' selected="(my.choice.selected &amp;&amp; gorunur(\'{m}\')) || zorunlu(\'{m}\')"')
        # Araçlar (Tapu, ArthurMask, Hafıza) her kimlikte ve her açılışta önden işaretli gelir (A77, T073); kullanıcı
        # kaldırabilir. ArthurMask yalnız bu Mac'e uygunsa (Apple Silicon, macOS 14). Paketler önceki seçimden gelir.
        # İlk kurulumda (önceki seçim yok) önden seçili kimliğin paketi de işaretli gelir (A107, T086): kimlik paketsiz
        # kalmaz, kurulum paket_yok ile durmaz.
        if m in ortak.BILESENLER:
            secili = "mask_uygun()" if m == "mask" else "true"
        else:
            secili = f"onceki('{m}') || ilk_paket('{m}')"
        secimler.append(f'  <choice id="{m}" title="{MODUL_ILETISI[m]}" description="{MODUL_ILETISI[m]}Aciklama" '
                        f'start_selected="{secili}"{ek}>\n    <pkg-ref id="{KIMLIK}.modul.{m}"/>\n  </choice>')
    # Arayüz kutusu ilk kurulumda işaretli gelir; önceki kurulumda klasik seçildiyse işaretsiz.
    secimler.append(f'  <choice id="arayuz-yeni" title="ArayuzYeni" description="ArayuzYeniAciklama" '
                    f'start_selected="!onceki(\'arayuz-klasik\')">\n    <pkg-ref id="{KIMLIK}.arayuz.yeni"/>\n  </choice>')
    paketler = "\n".join(f'  <pkg-ref id="{KIMLIK}.{ad}" version="{surum}" auth="none">{ad}.pkg</pkg-ref>'
                         for ad in ["cekirdek", "son"] + [f"modul.{m}" for m in moduller] + ["arayuz.yeni"]
                         + [f"asistan.{a}" for a in ASISTANLAR] + [f"kimlik.{k}" for k in kimlikler])
    kimlik_paketi = ", ".join(f"'{k}': '{ortak.KIMLIK_PAKETI[k]}'" for k in kimlikler)
    tum_kimlikler = ", ".join(f"'{k}'" for k in ortak.KIMLIKLER)
    ilk_kimlik = ortak.ilk_kurulum_kimligi([ortak.KIMLIK_PAKETI[k] for k in kimlikler])
    avukat_olmayan = ", ".join(f"'{k}'" for k in ortak.AVUKAT_OLMAYAN)
    paket_sirasi = ", ".join(f"'{p}'" for p in ortak.PAKETLER)
    yol.write_text(f"""<?xml version="1.0" encoding="utf-8"?>
<installer-gui-script minSpecVersion="2">
  <title>KurulumBasligi</title>
  <welcome file="Welcome.html" mime-type="text/html"/>
  <license file="License.txt" mime-type="text/plain"/>
  <conclusion file="Conclusion.html" mime-type="text/html"/>
  <options customize="always" require-scripts="false" hostArchitectures="arm64,x86_64"/>
  <domains enable_anywhere="false" enable_currentUserHome="true" enable_localSystem="false"/>
  <volume-check>
    <allowed-os-versions><os-version min="11.0"/></allowed-os-versions>
  </volume-check>
  <script><![CDATA[
function onceki(kod) {{
  try {{ return system.files.fileExistsAtPath(system.env.HOME + '/Library/Application Support/ArthurLegal/onceki/' + kod); }}
  catch (e) {{ return false; }}
}}
function kurulu(ad) {{
  var adlar = ad == 'claude' ? ['Claude.app'] : ['ChatGPT.app', 'Codex.app'];
  var kokler = ['/Applications/', system.env.HOME + '/Applications/'];
  for (var i = 0; i < kokler.length; i++)
    for (var j = 0; j < adlar.length; j++)
      try {{ if (system.files.fileExistsAtPath(kokler[i] + adlar[j])) return true; }} catch (e) {{}}
  return false;
}}
function asistan_sec(ad) {{
  var c = onceki('asistan-claude'), g = onceki('asistan-chatgpt');
  if (c || g) return ad == 'claude' ? c : g;
  var kc = kurulu('claude'), kg = kurulu('chatgpt');
  if (!kc && !kg) return ad == 'claude';
  return ad == 'claude' ? kc : kg;
}}
var KIMLIK_PAKETI = {{{kimlik_paketi}}};
var AVUKAT_OLMAYAN = [{avukat_olmayan}];
var PAKET_SIRASI = [{paket_sirasi}];
var TUM_KIMLIKLER = [{tum_kimlikler}];
var ILK_KIMLIK = '{ilk_kimlik}';
// İlk kurulum: önceki kimlik de paket de yok (postinstall her kurulumda ikisini onceki/ altına yazar).
function ilk() {{
  for (var i = 0; i < TUM_KIMLIKLER.length; i++) if (onceki('kimlik-' + TUM_KIMLIKLER[i])) return false;
  for (var j = 0; j < PAKET_SIRASI.length; j++) if (onceki(PAKET_SIRASI[j])) return false;
  return true;
}}
// İlk kurulumda önden seçili kimliğin paketi (A107, T086; ortak.ilk_kurulum_kimligi).
function ilk_paket(paket) {{
  return ILK_KIMLIK != '' && KIMLIK_PAKETI[ILK_KIMLIK] == paket && ilk();
}}
// Seçili kimlik. Betikli kurulumda (installer -applyChoiceChangesXML) önden seçili kimlikle birlikte başka bir kimlik
// de işaretlenebilir: açıkça işaretlenen üstün gelir, önden seçili kutu kendiliğinden düşer (T086). Sihirbazda ikisi
// birlikte işaretlenemez (öteki kutular soluk).
function secili_kimlik() {{
  var bas = '';
  for (var k in KIMLIK_PAKETI)
    try {{
      if (!choices['kimlik-' + k].selected) continue;
      if (!kimlik_on(k)) return k;
      if (bas == '') bas = k;
    }} catch (e) {{}}
  return bas;
}}
function baska_kimlik(k) {{
  var s = secili_kimlik();
  return s != '' && s != k;
}}
function avukat_olmayan(k) {{
  for (var i = 0; i < AVUKAT_OLMAYAN.length; i++) if (AVUKAT_OLMAYAN[i] == k) return true;
  return false;
}}
function gorunur(paket) {{
  var s = secili_kimlik();
  return !avukat_olmayan(s) || KIMLIK_PAKETI[s] == paket;
}}
function zorunlu(paket) {{
  var s = secili_kimlik();
  return avukat_olmayan(s) && KIMLIK_PAKETI[s] == paket;
}}
function kimlik_on(k) {{
  for (var o in KIMLIK_PAKETI) if (onceki('kimlik-' + o)) return o == k;
  // Kimliği kaydedilmemiş eski kurulum: ilk önceki paketin kimliği (ortak.kimlik_turet).
  for (var i = 0; i < PAKET_SIRASI.length; i++)
    if (onceki(PAKET_SIRASI[i])) {{
      for (var t in KIMLIK_PAKETI) if (KIMLIK_PAKETI[t] == PAKET_SIRASI[i]) return t == k;
      return false;
    }}
  // İlk kurulum: Avukat önden seçili gelir (A107, T086); kullanıcı değiştirebilir.
  return ilk() && k == ILK_KIMLIK;
}}
function mask_uygun() {{
  var arm = true, surum = true;
  try {{ arm = system.sysctl('hw.optional.arm64') == 1; }} catch (e) {{}}
  try {{ surum = system.compareVersions(system.version.ProductVersion, '14.0') >= 0; }} catch (e) {{}}
  return arm && surum;
}}
  ]]></script>
  <choices-outline>
    <line choice="cekirdek"/>
{satirlar}
    <line choice="son"/>
  </choices-outline>
  <choice id="cekirdek" visible="false" selected="true" enabled="false">
    <pkg-ref id="{KIMLIK}.cekirdek"/>
  </choice>
{chr(10).join(secimler)}
  <choice id="son" visible="false" selected="true" enabled="false">
    <pkg-ref id="{KIMLIK}.son"/>
  </choice>
{paketler}
</installer-gui-script>
""", encoding="utf-8")


def betik_yaz(klasor: Path, ad: str, metin: str) -> None:
    klasor.mkdir(parents=True, exist_ok=True)
    (klasor / ad).write_text(metin, encoding="utf-8", newline="\n")
    (klasor / ad).chmod(0o755)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="ArthurLegal macOS kurulum paketi")
    ap.add_argument("--calisma-agaci", action="store_true", help="commitlenmemiş değişiklikleri de al")
    args = ap.parse_args(argv)
    if sys.platform != "darwin":
        sys.exit("macOS kurulum paketi yalnız macOS'ta derlenir (GitHub Actions: macos-kurulum.yml).")
    for arac in ("pkgbuild", "productbuild", "iconutil", "uv"):
        if not shutil.which(arac):
            sys.exit(f"{arac} bulunamadı")
    derle.CALISMA_AGACI = args.calisma_agaci
    k = derle.kaynaklar()
    surum = k["surum"]
    hazirlik = CIKTI / "hazirlik-macos"
    shutil.rmtree(hazirlik, ignore_errors=True)
    kok = hazirlik / "kok"
    kok.mkdir(parents=True)
    print(f"ArthurLegal macOS kurulumu {surum} derleniyor → ArthurLegal-Kurulum.pkg")

    # 1) Windows derlemesiyle ortak olanlar: sürüm klasörü (istemci, paketler, Tapu), başlatıcı, rehber, lisans, ayar.
    icerik = derle.paket_hazirla(k, kok / "surumler" / surum, uyap=False)  # UYAP yalnız Windows'ta
    derle.kopyala(BURASI / "bin", kok / "bin", lambda g: g.endswith(".py"))
    derle.varlik_uret()
    simge_hazirla(kok / "bin" / "arthurlegal.icns")
    derle.rehber_yaz(kok, "", icerik)
    shutil.copy2(BURASI / "varlik" / "rehber-masa.png", kok / "rehber" / "masa.png")
    derle.lisans_yaz(k, kok)
    # Paket ayar.json'u doğrudan yazmaz (yeniden kurulum kullanıcının anahtarlarını silerdi): postinstall'daki
    # kur --kurulum ayar.yeni.json'u ayar.json'a işler (ortak.ayar_birlestir).
    ortak.json_yaz(kok / ortak.YENI_AYAR, {
        "manifest_url": f"https://github.com/{k['yayin_deposu']}/releases/latest/download/arthurlegal-manifest.json",
        "yedek_depo": k["yayin_deposu"], "kanal": k.get("kanal", "kararli"),
        "uzak_mcp": k["uzak_mcp"], "yayin_anahtari": k["yayin_anahtari"]})
    python_surumleri = python_hazirla(k, kok)

    # 2) Bileşen paketleri: çekirdek (bütün dosyalar), her modül için işaret, en son kur.py'yi çağıran 'son'.
    paket_dizini = hazirlik / "paketler"
    paket_dizini.mkdir()
    betik_yaz(hazirlik / "betik-cekirdek", "preinstall",
              '#!/bin/bash\n# Yarım kalmış bir önceki kurulumdan kalan seçim işaretleri silinir ($2: kurulum klasörü).\n'
              'for d in "$2" "$HOME/Library/Application Support/ArthurLegal"; do\n'
              '  [ -n "$d" ] && [ -d "$d/secim" ] && rm -rf "$d/secim"\n'
              'done\nexit 0\n')
    calistir(["pkgbuild", "--root", kok, "--identifier", f"{KIMLIK}.cekirdek", "--version", surum,
              "--install-location", KURULUM_YERI, "--scripts", hazirlik / "betik-cekirdek",
              paket_dizini / "cekirdek.pkg"])
    moduller = [m for m in ortak.MODULLER if m in ortak.BILESENLER or m in icerik["paketler"]]
    if not icerik["bilesenler"].get("tapu"):
        moduller.remove("tapu")
    for m in moduller:
        isaret = hazirlik / f"isaret-{m}" / "secim"
        isaret.mkdir(parents=True)
        (isaret / m).write_text("", encoding="utf-8")
        calistir(["pkgbuild", "--root", isaret.parent, "--identifier", f"{KIMLIK}.modul.{m}", "--version", surum,
                  "--install-location", KURULUM_YERI, paket_dizini / f"modul.{m}.pkg"])
    for a in ASISTANLAR:  # yapay zekâ uygulaması kutuları (K21); postinstall --asistan'a çevirir
        isaret = hazirlik / f"isaret-asistan-{a}" / "secim"
        isaret.mkdir(parents=True)
        (isaret / f"asistan-{a}").write_text("", encoding="utf-8")
        calistir(["pkgbuild", "--root", isaret.parent, "--identifier", f"{KIMLIK}.asistan.{a}", "--version", surum,
                  "--install-location", KURULUM_YERI, paket_dizini / f"asistan.{a}.pkg"])
    kimlikler = [k for k in ortak.KIMLIKLER if ortak.KIMLIK_PAKETI[k] in moduller]
    for k in kimlikler:  # Kimsiniz? kutuları (T051); postinstall --kimlik'e çevirir
        isaret = hazirlik / f"isaret-kimlik-{k}" / "secim"
        isaret.mkdir(parents=True)
        (isaret / f"kimlik-{k}").write_text("", encoding="utf-8")
        calistir(["pkgbuild", "--root", isaret.parent, "--identifier", f"{KIMLIK}.kimlik.{k}", "--version", surum,
                  "--install-location", KURULUM_YERI, paket_dizini / f"kimlik.{k}.pkg"])
    isaret = hazirlik / "isaret-arayuz-yeni" / "secim"
    isaret.mkdir(parents=True)
    (isaret / "arayuz-yeni").write_text("", encoding="utf-8")
    calistir(["pkgbuild", "--root", isaret.parent, "--identifier", f"{KIMLIK}.arayuz.yeni", "--version", surum,
              "--install-location", KURULUM_YERI, paket_dizini / "arayuz.yeni.pkg"])
    son = (BURASI / "kurulum" / "macos" / "postinstall").read_text(encoding="utf-8").replace("\r\n", "\n")
    for dil, _ in DILLER:  # {{PAKET_YOK_TR}}, {{PAKET_YOK_EN}}, {{PAKET_YOK_AZ}}
        son = son.replace("{{PAKET_YOK_%s}}" % dil.upper(), METIN[dil]["paket_yok"])
    betik_yaz(hazirlik / "betik-son", "postinstall", son)
    calistir(["pkgbuild", "--nopayload", "--identifier", f"{KIMLIK}.son", "--version", surum,
              "--scripts", hazirlik / "betik-son", paket_dizini / "son.pkg"])

    # 3) Sihirbaz: karşılama, lisans, modül seçimi, bitiş; Türkçe, İngilizce ve Azerbaycanca (tr.lproj, en.lproj,
    #    az.lproj). Installer, Mac'in dil sırasına uyan klasörü kendisi seçer.
    kaynak = hazirlik / "kaynak"
    ileti = iletiler()
    for dil, lisans in DILLER:
        d = kaynak / f"{dil}.lproj"
        d.mkdir(parents=True)
        (d / "License.txt").write_bytes((kok / lisans).read_bytes().removeprefix(b"\xef\xbb\xbf"))
        (d / "Welcome.html").write_text(SAYFA.format(dil=dil, govde=METIN[dil]["karsilama"]), encoding="utf-8")
        (d / "Conclusion.html").write_text(SAYFA.format(dil=dil, govde=METIN[dil]["bitis"]), encoding="utf-8")
        strings_yaz(d / "Localizable.strings", {"KurulumBasligi": f"{METIN[dil]['baslik']} {surum}",
                                                **{a: html.unescape(v) for a, v in ileti[dil].items()}})
    dagitim_yaz(hazirlik / "Distribution.xml", surum, moduller, kimlikler)
    pkg = CIKTI / "ArthurLegal-Kurulum.pkg"
    pkg.unlink(missing_ok=True)
    calistir(["productbuild", "--distribution", hazirlik / "Distribution.xml", "--resources", kaynak,
              "--package-path", paket_dizini, pkg])
    ozet = hashlib.sha256(pkg.read_bytes()).hexdigest()
    ortak.json_yaz(CIKTI / "derleme-macos.json", {
        "surum": surum, "icerik": {"paketler": icerik["paketler"], "bilesenler": icerik["bilesenler"]},
        "yenilikler": icerik.get("yenilikler") or {},
        "kaynak": icerik["kaynak"], "python": python_surumleri, "moduller": moduller, "kimlikler": kimlikler,
        "kurulum": {pkg.name: ozet}})
    print(f"  kurulum: {pkg} ({pkg.stat().st_size // (1024 * 1024)} MB, sha256 {ozet[:16]}…)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
