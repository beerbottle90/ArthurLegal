"""macOS kurulumunun denetimi: ArthurLegal-Kurulum.pkg kurulduktan sonra bilgisayara bakar, eksik bir şey varsa
hata verir. GitHub Actions'ta (.github/workflows/macos-kurulum.yml) çalışır; Mac'te elle de çalıştırılabilir:

    python3 tests/mac_kurulum_denetimi.py adliye,tapu,mask            kurulumu denetler
    python3 tests/mac_kurulum_denetimi.py adliye,tapu,mask --mask     ArthurMask'i kurar ve denetler (~1,2 GB indirir)
    python3 tests/mac_kurulum_denetimi.py adliye,tapu,mask --kaldir   kaldırır ve geride bir şey kalmadığını denetler;
                                                                       masa geçmişi kaldırıp yeniden kurunca durur (T078)
    python3 tests/mac_kurulum_denetimi.py --on-secim                  kurulumdan önce: ilk kurulumun ön seçimini
                                                                       Installer'ın kendisine sorar (A107, T086)

Denetlenenler: kurulum günlüğü, işlemciye uyan Python ve HTTPS, modül seçimi, Claude Desktop kaydı, uygulamalar ve
masaüstü takma adları, kaldırma betiği, oturum açılışı güncellemesi (LaunchAgent), başlangıç sayfası, Courthouse
simgesinin açtığı panel, yerel ArthurLegal sunucusu ve Tapu sunucusu (MCP el sıkışması ve araç listesi).
"""
from __future__ import annotations

import json
import os
import plistlib
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

EV = Path.home()
KOK = EV / "Library" / "Application Support" / "ArthurLegal"
PY = KOK / "runtime" / "bin" / "python3"
AL = KOK / "bin" / "al.py"
UYG = EV / "Applications"
MASA = EV / "Desktop"
CLAUDE = EV / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
AJAN = EV / "Library" / "LaunchAgents" / "com.arthurlegal.guncelleme.plist"
BURASI = Path(__file__).resolve().parents[1]
PAKETLER = ("hukuk-burosu", "kurumsal", "adliye", "akademisyen", "profesyonel", "bireysel")
KIMLIKLER = ("avukat", "sirket", "adliye", "akademisyen", "profesyonel", "bireysel")  # ortak.KIMLIKLER
HAFIZA = EV / "ArthurLegal-Hafiza" / "🔮 850-Companion"  # ArthurLegal Hafıza'nın kasası (Beyin düzeni)
GECMIS = EV / ".arthurlegal" / "masa-gecmisi"   # masa geçmişi, kurulum klasörünün dışında (ortak.MASA_GECMISI, T078)
ESKI_GECMIS = KOK / "veri" / "masa-gecmisi"     # 3.6.0 ve öncesinin yeri
PKG = BURASI / "yayin" / "cikti" / "ArthurLegal-Kurulum.pkg"

hatalar: list = []
uyarilar: list = []


def denetle(kosul, ileti: str, yalniz_uyari: bool = False) -> bool:
    print(("  tamam  " if kosul else ("  UYARI  " if yalniz_uyari else "  HATA   ")) + ileti, flush=True)
    if not kosul:
        (uyarilar if yalniz_uyari else hatalar).append(ileti)
    return bool(kosul)


def calistir(komut, zaman=120, **k) -> subprocess.CompletedProcess:
    return subprocess.run([str(x) for x in komut], capture_output=True, text=True, timeout=zaman, **k)


def kurulu_python(kod: str, zaman=120) -> str:
    """Kurulumun kendi Python'unda, kurulu istemciyle çalıştırır (kur, ortak, guncelle ...)."""
    istemci = KOK / "surumler" / (KOK / "aktif.txt").read_text(encoding="utf-8").strip() / "istemci"
    r = calistir([PY, "-B", "-c", f"import sys, json; sys.path.insert(0, {str(istemci)!r}); {kod}"], zaman=zaman)
    if r.returncode:
        raise RuntimeError(r.stdout + r.stderr)
    return r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""


def sayimi_kapat() -> None:
    """CI'ın kurulumları kullanıcı sayısına karışmasın (T107): LaunchAgent'ın ilk çalışması (RunAtLoad) GitHub Actions
    ortamını görmez, bu yüzden "kullanim_sayimi": false kurulumdan önce ayar.json'a yazılır. Kurulum (kur --kurulum,
    ortak.ayar_birlestir) kullanıcı anahtarını korur; bölüm 5 bunu denetler."""
    yol = KOK / "ayar.json"
    try:
        ayar = json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}
    except ValueError:
        ayar = {}
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps({**ayar, "kullanim_sayimi": False}, ensure_ascii=False, indent=2), encoding="utf-8")


class Sunucu:
    """Claude Desktop'un yaptığı gibi: yapılandırmadaki komutu başlatır, stdio üzerinden JSON-RPC konuşur."""

    def __init__(self, girdi: dict):
        self.p = subprocess.Popen([girdi["command"], *girdi["args"]], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, env={**os.environ, **girdi.get("env", {})}, text=True,
                                  encoding="utf-8")
        self.kuyruk: queue.Queue = queue.Queue()
        self.no = 0
        threading.Thread(target=self._oku, daemon=True).start()

    def _oku(self):
        for satir in self.p.stdout:
            try:
                self.kuyruk.put(json.loads(satir))
            except ValueError:
                pass

    def _gonder(self, ileti: dict):
        self.p.stdin.write(json.dumps(ileti) + "\n")
        self.p.stdin.flush()

    def iste(self, metod: str, params: dict | None = None, zaman: float = 60) -> dict:
        self.no += 1
        self._gonder({"jsonrpc": "2.0", "id": self.no, "method": metod, "params": params or {}})
        bitis = time.time() + zaman
        while time.time() < bitis:
            try:
                m = self.kuyruk.get(timeout=max(0.1, bitis - time.time()))
            except queue.Empty:
                break
            if m.get("id") == self.no:
                return m
        raise TimeoutError(f"{metod}: {zaman} sn içinde cevap gelmedi")

    def el_sikis(self) -> dict:
        r = self.iste("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                     "clientInfo": {"name": "mac-kurulum-denetimi", "version": "1"}})["result"]
        self._gonder({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return r

    def kapat(self) -> str:
        try:
            self.p.stdin.close()
            self.p.wait(15)
        except (OSError, subprocess.TimeoutExpired):
            self.p.kill()
        return self.p.stderr.read()[-2000:] if self.p.stderr else ""


def kurulum(secim: list, surum: str) -> None:
    print("\n1. Kurulum günlüğü ve Python")
    gunluk = KOK / "veri" / "gunluk" / "kurulum-pkg.log"
    metin = gunluk.read_text(encoding="utf-8") if gunluk.exists() else ""
    print("\n".join("    | " + s for s in metin.strip().splitlines()[-15:]))
    denetle("kur çıkış kodu 0" in metin, "kurulumun son adımı (postinstall) kur.py'yi başarıyla çalıştırdı")
    arm = calistir(["sysctl", "-n", "hw.optional.arm64"]).stdout.strip() == "1"
    denetle(PY.exists(), f"Python: {PY}")
    r = calistir([PY, "-c", "import json, platform, ssl, sys; "
                            "print(json.dumps([platform.machine(), sys.version.split()[0], ssl.OPENSSL_VERSION]))"])
    makine, surum_py, openssl = json.loads(r.stdout) if r.returncode == 0 else ("?", "?", r.stderr[-300:])
    denetle(makine == ("arm64" if arm else "x86_64"), f"işlemciye uyan Python: {makine} {surum_py} ({openssl})")
    denetle(not (KOK / "runtime-arm64").exists() and not (KOK / "runtime-x86_64").exists(), "öteki işlemcinin Python'u silindi")
    # Sertifika doğrulanırsa sunucu bir HTTP cevabı verir (GitHub'ın hız sınırı 403'ü de sayılır); doğrulanamazsa
    # urllib SSL hatası verir.
    r = calistir([PY, "-c", "import urllib.request, urllib.error\ntry:\n"
                            "    print(urllib.request.urlopen('https://github.com', timeout=30).status)\n"
                            "except urllib.error.HTTPError as e:\n    print(e.code)"])
    denetle(r.stdout.strip().isdigit(), f"HTTPS sertifika doğrulaması (güncelleyici ve uzak sunucu için): "
            f"{r.stdout.strip() or r.stderr.strip()[-300:]}")

    print("\n2. Modül seçimi ve sürüm")
    kayit = json.loads((KOK / "moduller.json").read_text(encoding="utf-8"))
    moduller = kayit.get("moduller")
    denetle(moduller == secim, f"moduller.json: {moduller}")
    # Kimsiniz? (T051): kurulum ilk paketin kimlik kutusunu da işaretler (macos-kurulum.yml); kimlik moduller.json'a,
    # işareti onceki/'ye yazılır ki kurulum yeniden açılınca aynı kutu işaretli gelsin.
    ilk_paket = next((m for m in secim if m not in ("tapu", "mask", "hafiza")), "")
    kimlik = {"hukuk-burosu": "avukat", "kurumsal": "sirket"}.get(ilk_paket, ilk_paket)
    denetle(kayit.get("kimlik") == kimlik, f"kimlik (Kimsiniz?): {kayit.get('kimlik')}")
    onceki = sorted(p.name for p in (KOK / "onceki").iterdir()) if (KOK / "onceki").is_dir() else []
    denetle([p for p in onceki if p.startswith("kimlik-")] == [f"kimlik-{kimlik}"], "önceki kimlik işareti")
    # Uygulama (K21: asistan-claude, asistan-chatgpt) ve kimlik (kimlik-<kod>) işaretleri modül değildir; ayrı denetlenir.
    onceki_modul = [p for p in onceki if not p.startswith(("asistan-", "kimlik-"))]
    denetle(onceki_modul == sorted(secim), f"önceki seçim (kurulum yeniden açılınca işaretli gelir): {onceki_modul}")
    denetle(not (KOK / "secim").exists(), "kurulumun seçim işaretleri temizlendi")
    ilk_durum = json.loads((KOK / "veri" / "durum.json").read_text(encoding="utf-8") or "{}")
    denetle(ilk_durum.get("arayuz") == "yeni", f"arayüz (kutu işaretli gelir): {ilk_durum.get('arayuz')}")
    # Bu Mac'te Claude Desktop da ChatGPT de kurulu değil: kutu Claude Desktop işaretli gelir, seçim kaydedilir.
    denetle(ilk_durum.get("asistan") == "claude" and "asistan-claude" in onceki,
            f"yapay zekâ uygulaması (Claude Desktop işaretli gelir): {ilk_durum.get('asistan')}, "
            f"önceki: {[p for p in onceki if p.startswith('asistan-')]}")
    codex = Path(os.environ.get("CODEX_HOME") or (Path.home() / ".codex"))
    denetle(not (codex / "skills" / "arthurlegal").exists() and "arthurlegal-yerel" not in (
        (codex / "config.toml").read_text(encoding="utf-8") if (codex / "config.toml").exists() else ""),
        "ChatGPT seçilmedi: ChatGPT ayarına ve becerilerine bir şey yazılmadı")
    aktif = (KOK / "aktif.txt").read_text(encoding="utf-8").strip() if (KOK / "aktif.txt").exists() else ""
    denetle(aktif == surum, f"etkin sürüm: {aktif}")

    print("\n3. Claude Desktop kaydı")
    sunucular = json.loads(CLAUDE.read_text(encoding="utf-8")).get("mcpServers", {}) if CLAUDE.exists() else {}
    yerel = sunucular.get("arthurlegal-yerel", {})
    denetle(yerel.get("command") == str(PY) and yerel.get("args") == ["-B", str(AL), "sunucu"],
            f"arthurlegal-yerel: {yerel.get('command')} {' '.join(yerel.get('args', []))}")
    denetle(("arthur-tapu" in sunucular) == ("tapu" in secim), f"arthur-tapu {'var' if 'arthur-tapu' in sunucular else 'yok'}")

    print("\n4. Uygulamalar ve masaüstü")
    liste = json.loads(kurulu_python("import kur; print(json.dumps([[str(y), str(h), a] for y, h, a, _ in "
                                     "kur._kisayol_listesi()]))"))
    for y, h, a in liste:
        y = Path(y)
        if y.parent == MASA:
            denetle(y.is_symlink() and os.readlink(y) == h, f"masaüstünde takma ad: {y.name} → {h}")
            continue
        try:
            bilgi = plistlib.loads((y / "Contents" / "Info.plist").read_bytes())
        except OSError:
            bilgi = {}
        denetle(str(bilgi.get("CFBundleIdentifier", "")).startswith("com.arthurlegal.kisayol.")
                and bilgi.get("CFBundleShortVersionString") == surum, f"uygulama: {y.relative_to(EV)} ({surum})")
        denetle(os.access(y / "Contents" / "MacOS" / "arthurlegal", os.X_OK)
                and (y / "Contents" / "Resources" / "arthurlegal.icns").exists(), "  çalıştırılabilir ve simgeli")
    adlar = {Path(y).name for y, _, _ in liste}
    # Masaüstü takma adları Windows'taki kısayollar gibi sürümü adında taşır; uygulamaların adları sürüm taşımaz.
    if "adliye" in secim:
        denetle((MASA / f"Arthur Courthouse {surum}.app").is_symlink(), f"masaüstünde Courthouse {surum} simgesi")
    if "tapu" in secim:
        denetle((MASA / f"Arthur Tapu {surum}.app").is_symlink(), f"masaüstünde Tapu {surum} simgesi")
    # Ürünün görünen adı Arthur (A62, A108, T086): önceki adla (ArthurLegal) takma ad da kalmaz.
    eski = [p.name for p in MASA.glob("Arthur*.app") if p.is_symlink() and p.name not in adlar
            and not p.name.startswith("ArthurMask")]
    denetle(not eski, f"masaüstünde sürümsüz, eski numaralı ya da eski adlı takma ad yok{': ' + ', '.join(eski) if eski else ''}")
    denetle(not list(UYG.glob("ArthurLegal*")), "Uygulamalar'da ArthurLegal adlı uygulama ya da klasör yok")
    if not {"hukuk-burosu", "kurumsal"} & set(secim):
        denetle("Arthur.app" not in adlar and f"Arthur {surum}.app" not in adlar
                and not (UYG / "Arthur.app").exists(), "Hukuk Bürosu ve Kurumsal seçilmedi: ana simge yok")
    if "hafiza" in secim:
        denetle((HAFIZA / "Core.md").exists() and (HAFIZA / "Kurallar.md").exists(), f"hafıza kasası açıldı: {HAFIZA}")
        denetle({"Hafıza Klasörü.app", "Memory Folder.app"} & adlar, "Hafıza Klasörü uygulaması")
    kaldir = KOK / "KALDIR.command"
    denetle(os.access(kaldir, os.X_OK) and calistir(["sh", "-n", kaldir]).returncode == 0, "kaldırma betiği")

    print("\n5. Oturum açılışında güncelleme")
    denetle(AJAN.exists(), f"LaunchAgent: {AJAN.name}")
    r = calistir(["launchctl", "print", f"gui/{os.getuid()}/com.arthurlegal.guncelleme"])
    denetle(r.returncode == 0, "launchctl'de yüklü" + ("" if r.returncode == 0 else f": {r.stderr.strip()[-200:]}"))
    durum_yolu = KOK / "veri" / "durum.json"
    durum: dict = {}
    # RunAtLoad: ilk denetim kurulumla başladı; seçildiyse ArthurMask'i de indirir (~1,2 GB), bitmesi beklenir (en çok
    # 15 dk). Güncelleyici yarıda öldüyse (T095) beklemeden çıkılır: kilit durur ama yazan süreç yoktur.
    kilit = KOK / "veri" / "guncelle.kilit"
    son, olu = time.time() + 900, 0
    while time.time() < son and olu < 3:
        durum = json.loads(durum_yolu.read_text(encoding="utf-8") or "{}") if durum_yolu.exists() else {}
        if not kilit.exists() and "son_sonuc" in durum:
            break
        pid = kilit.read_text(encoding="utf-8").strip() if kilit.exists() else ""
        olu = olu + 1 if pid and calistir(["ps", "-p", pid]).returncode else 0
        time.sleep(2)
    denetle(not kilit.exists(), "ilk güncelleme yarıda kalmadı (kilit bırakıldı)")
    denetle("son_sonuc" in durum, f"ilk güncelleme sonucunu yazdı: {durum.get('son_sonuc')}")
    denetle(not str(durum.get("son_sonuc")).startswith("hata"), "ilk güncelleme hatasız", yalniz_uyari=True)
    r = calistir(["launchctl", "print", f"gui/{os.getuid()}/com.arthurlegal.guncelleme"])
    denetle(r.returncode == 0, "ilk güncellemeden sonra da launchctl'de yüklü"
            + ("" if r.returncode == 0 else f": {r.returncode} {r.stderr.strip()[-200:]}"))
    if kilit.exists() or r.returncode or "son_sonuc" not in durum:   # nedeni günlükten görülsün
        for ad in ("guncelle", "guncelle-cikti", "kurulum"):
            g = KOK / "veri" / "gunluk" / f"{ad}.log"
            if g.exists():
                print(f"--- {g.name}\n" + "\n".join(g.read_text(encoding="utf-8", errors="replace").splitlines()[-15:]))
    ayar = json.loads((KOK / "ayar.json").read_text(encoding="utf-8")) if (KOK / "ayar.json").exists() else {}
    denetle(ayar.get("kullanim_sayimi") is False and "sayim_gunu" not in durum,
            "CI kurulumu kullanım sayımı göndermedi (T107: kullanim_sayimi kuruluma rağmen kaldı)")

    print("\n6. Başlangıç sayfası ve Courthouse simgesi")
    denetle(all((KOK / "rehber" / ad).exists() for ad in ("baslangic.html", "baslangic-en.html", "baslangic-az.html")),
            "başlangıç rehberi (Türkçe, İngilizce ve Azerbaycanca)")
    denetle(all((KOK / ad).exists() for ad in ("LISANS.txt", "LICENSE.txt", "LISENZIYA.txt")),
            "lisans dosyaları (üç dilin önsözüyle)")
    if "adliye" in secim:
        betik = UYG / "Arthur Courthouse.app" / "Contents" / "MacOS" / "arthurlegal"
        r = calistir([betik], env={**os.environ, "BROWSER": "/usr/bin/true"})  # tarayıcı açılmasın
        js = (KOK / "rehber" / "durum.js").read_text(encoding="utf-8")
        veri = json.loads(js.split("=", 1)[1].strip().rstrip(";"))
        denetle(r.returncode == 0 and veri.get("odak") == "adliye" and veri.get("isletim") == "mac"
                and veri.get("moduller") == secim, f"Courthouse simgesi paneli açtı: odak={veri.get('odak')}, "
                f"işletim={veri.get('isletim')}, Claude={veri.get('claude')}")

    print("\n7. Yerel ArthurLegal sunucusu (Claude Desktop'un başlattığı gibi)")
    s = Sunucu(yerel)
    try:
        r = s.el_sikis()
        denetle("arthurlegal_talimat" in r.get("instructions", ""), f"el sıkışma: {r.get('serverInfo')}")
        araclar = {t["name"]: t for t in s.iste("tools/list", zaman=90)["result"]["tools"]}
        talimat = araclar.get("arthurlegal_talimat", {})
        secenek = talimat.get("inputSchema", {}).get("properties", {}).get("profil", {}).get("enum")
        denetle(secenek == [m for m in secim if m in PAKETLER], f"yalnız seçilen paketler: {secenek}")
        uzak = [a for a in araclar if a.startswith("tr_")]
        denetle(uzak, f"uzak araçlar (arthurlegal-mcp): {len(araclar)} araç, {len(uzak)} tr_", yalniz_uyari=True)
        metin = s.iste("tools/call", {"name": "arthurlegal_talimat", "arguments": {}})["result"]["content"][0]["text"]
        denetle(metin.splitlines()[0].startswith("# Arthur: oturum talimatı, "), f"talimat: {metin.splitlines()[0]}")
        # AL Masası: araç listede ve görünüm paketin içinden okunuyor (arayuz/ yalnız .py değil, HTML ile kuruldu).
        denetle("al_masasi" in araclar, "AL Masası aracı listede")
        masa = s.iste("resources/read", {"uri": "ui://arthurlegal/masa.html"}).get("result", {}).get("contents") or [{}]
        denetle("<title>Arthur Masası</title>" in masa[0].get("text", "") and "/*AL:" not in masa[0].get("text", ""),
                "masa görünümü kurulu pakette eksiksiz")
        if "hafiza" in secim:
            denetle({"hafiza_baslangic", "hafiza_yaz", "hafiza_oturum_karti"} <= set(araclar), "hafıza araçları listede")
            r = s.iste("tools/call", {"name": "hafiza_yaz", "arguments": {"yol": "Kurallar.md", "metin": "- CI: kısa cümle",
                                                                        "kullanici_sozu": "CI denetimi: kısa cümle"}})
            denetle(not r["result"].get("isError") and "- CI: kısa cümle" in (HAFIZA / "Kurallar.md").read_text(encoding="utf-8"),
                    "hafıza kasasına yazıldı: " + r["result"]["content"][0]["text"])
            r = s.iste("tools/call", {"name": "hafiza_yaz", "arguments": {"yol": "Kurallar.md", "metin": "tel 0532 123 45 67",
                                                                        "kullanici_sozu": "CI denetimi"}})
            denetle(r["result"].get("isError"), "kişisel veri kapısı telefonu reddetti")
        if uzak:
            r = s.iste("tools/call", {"name": "status", "arguments": {}}, zaman=90).get("result", {})
            denetle(not r.get("isError"), "uzak araç çağrısı (status)", yalniz_uyari=True)
    except (TimeoutError, KeyError, IndexError, ValueError) as e:
        denetle(False, f"yerel sunucu: {e!r}")
    finally:
        hata = s.kapat()
        if hatalar and hata:
            print("    stderr: " + hata.replace("\n", "\n    "))

    if "tapu" in secim:
        print("\n8. Tapu sunucusu")
        s = Sunucu(sunucular["arthur-tapu"])
        try:
            r = s.el_sikis()
            araclar = [t["name"] for t in s.iste("tools/list")["result"]["tools"]]
            # Yerel Tapu sunucusunun araçları öneksizdir (parsel_sorgula); tkgm_ öneki uzak sunucunundur.
            denetle("parsel_sorgula" in araclar,
                    f"Tapu: {r.get('serverInfo', {}).get('name')}, {len(araclar)} araç ({', '.join(araclar[:4])} ...)")
        except (TimeoutError, KeyError, ValueError) as e:
            denetle(False, f"Tapu sunucusu: {e!r}")
        finally:
            hata = s.kapat()
            if hatalar and hata:
                print("    stderr: " + hata.replace("\n", "\n    "))


def mask(surum: str) -> None:
    """Güncelleyicinin Mac'teki ArthurMask kurulumu (guncelle.mac_mask_kur): disk görüntüsü iner, sha256'sı
    doğrulanır, uygulama Uygulamalar'a kopyalanır, ArthurMask kendini Claude Desktop'a kaydeder; kısayollar yeniden
    yazılınca masaüstünde onun da takma adı olur."""
    print("\n9. ArthurMask (macOS)")
    k = json.loads((BURASI / "kaynaklar.json").read_text(encoding="utf-8"))
    t0 = time.time()
    sonuc = kurulu_python(f"import guncelle; print(guncelle.mac_mask_kur({{'mask_macos': {k['mask_macos']!r}}}))",
                          zaman=3600)
    denetle(sonuc.endswith(" kuruldu") or sonuc.startswith("mask: kurulu"),
            f"{sonuc} ({int(time.time() - t0)} sn)")
    # Yayındaki Mask 1.1.2 paketi ayrı yazılmış eski adı taşır; 1.1.3 ve sonrası "ArthurMask.app".
    app = next((k / ad for ad in ("ArthurMask.app", "Arthur Mask.app") for k in (Path("/Applications"), UYG)
                if (k / ad).exists()), None)
    denetle(app and (app / "Contents" / "Resources" / "runtime" / "bin" / "python3").exists(), f"uygulama: {app}")
    # "mask: kurulu" dönerse ArthurMask'i oturum açılışındaki güncelleyici arka planda kurmuştur: uygulama
    # kopyalanır kopyalanmaz kurulu sayılır, Claude Desktop kaydı birkaç saniye sonra gelir. Kayıt beklenir
    # (en çok 5 dk); yarım yazılmış ayar dosyası bir sonraki okumada tamamlanır.
    son = time.time() + 300
    while True:
        try:
            sunucular = json.loads(CLAUDE.read_text(encoding="utf-8")).get("mcpServers", {})
        except (OSError, ValueError):
            sunucular = {}
        if "arthur-mask" in sunucular or time.time() > son:
            break
        time.sleep(2)
    denetle("arthur-mask" in sunucular, "ArthurMask kendini Claude Desktop'a kaydetti: "
            + json.dumps(sunucular.get("arthur-mask", {}), ensure_ascii=False)[:200])
    r = calistir([PY, "-B", AL, "kur", "--kaydet", "--kisayol"])
    # Takma ad bitişik yazılır ve ArthurMask'in sürümünü taşır ("ArthurMask 1.2.0"), uygulamanın adı eski olsa da.
    simgeler = sorted(p.name for p in MASA.glob("*Mask*.app") if p.is_symlink())
    surum = kurulu_python("import ortak; print(ortak.mask_surumu())")
    beklenen = f"ArthurMask {surum}.app"
    denetle(r.returncode == 0 and simgeler == [beklenen] and os.readlink(MASA / beklenen) == str(app),
            f"masaüstünde ArthurMask simgesi: {simgeler} (beklenen {beklenen} → {app})")
    if "arthur-mask" in sunucular:
        s = Sunucu(sunucular["arthur-mask"])
        try:
            r = s.el_sikis()
            araclar = [t["name"] for t in s.iste("tools/list", zaman=300)["result"]["tools"]]
            denetle(araclar, f"ArthurMask sunucusu: {r.get('serverInfo', {}).get('name')}, {len(araclar)} araç")
        except (TimeoutError, KeyError, ValueError) as e:
            denetle(False, f"ArthurMask sunucusu: {e!r}")
        finally:
            hata = s.kapat()
            if hatalar and hata:
                print("    stderr: " + hata.replace("\n", "\n    "))


def _eski_kayit(baslik: str) -> None:
    """3.6.0 ve öncesinin yazdığı yerde (kurulum kökü, veri/masa-gecmisi) bir masa kaydı; kurulu istemciyle yazılır."""
    kurulu_python("import os; sys.path.insert(0, os.path.join(sys.path[0], 'arayuz')); import al_arayuz, ortak; "
                  "print(al_arayuz.Gecmis(str(ortak.ESKI_MASA_GECMISI)).kaydet({'ekran': 'sohbet', 'kategori': "
                  f"'claude', 'tur': 'cevap', 'baslik': {baslik!r}}})['id'])")


def _gecmis_listesi(s: "Sunucu") -> list:
    r = s.iste("tools/call", {"name": "al_gecmis", "arguments": {"islem": "listele"}}, zaman=120)["result"]
    return sorted(k["baslik"] for k in r["structuredContent"]["kayitlar"])


def _yerel_sunucu() -> "Sunucu":
    s = Sunucu(json.loads(CLAUDE.read_text(encoding="utf-8"))["mcpServers"]["arthurlegal-yerel"])
    s.el_sikis()
    return s


def gecmis_once() -> list:
    """Kaldırmadan önce: 3.6.0'dan kalan bir kayıt, masaya teslim edilen iki cevap (al_masaya_yaz); kaldırma anında
    eski yerde bir kayıt daha (kur --kaldir taşır). Beklenen başlıklar döner."""
    print("\n10a. Masa geçmişi (T078): kaldırmadan önce")
    _eski_kayit("3.6.0'dan kalan kayıt")
    s = _yerel_sunucu()
    try:
        for soru in ("Kira artışı sınırı?", "Tahliye taahhüdü geçerli mi?"):
            s.iste("tools/call", {"name": "al_masaya_yaz", "arguments": {"soru": soru, "cevap": "Deneme cevabı."}},
                   zaman=120)
        liste = _gecmis_listesi(s)
    finally:
        hata = s.kapat()
    beklenen = sorted(["3.6.0'dan kalan kayıt", "Kira artışı sınırı?", "Tahliye taahhüdü geçerli mi?"])
    denetle(liste == beklenen, f"Geçmiş ekranı (al_gecmis): {liste}" + (f"; stderr: {hata[-300:]}" if liste != beklenen else ""))
    denetle(not ESKI_GECMIS.exists(), "ilk açılışta eski yerdeki (veri/masa-gecmisi) kayıt yeni yere taşındı")
    denetle(len(list(GECMIS.glob("2*.json"))) == 3, f"kayıtlar kurulum klasörünün dışında: {GECMIS}")
    _eski_kayit("kaldırma anında eski yerde")
    return sorted(beklenen + ["kaldırma anında eski yerde"])


def secim_xml(isaretler: list) -> bytes:
    """Kurulum sihirbazının seçimleri (installer -applyChoiceChangesXML): onceki/ işaretleri (modül, kimlik-<kod>,
    asistan-<ad>) işaretli, arayuz-klasik işareti varsa yeni arayüz kutusu işaretsiz. İş akışının ilk kurulumundaki
    secim.xml ile aynı biçim. Önce işaretsiz kalacak kimlik ve paket kutuları yazılır: ilk kurulumda Avukat ve Hukuk
    Bürosu önden işaretli gelir (A107, T086) ve önden seçili kimlik işaretliyken öteki kimlik kutuları soluktur."""
    secimler = [{"choiceIdentifier": i, "choiceAttribute": "selected", "attributeSetting": 0}
                for i in [f"kimlik-{k}" for k in KIMLIKLER] + list(PAKETLER) if i not in isaretler]
    secimler += [{"choiceIdentifier": i, "choiceAttribute": "selected", "attributeSetting": 1}
                 for i in isaretler if i != "arayuz-klasik"]
    if "arayuz-klasik" in isaretler:
        secimler.append({"choiceIdentifier": "arayuz-yeni", "choiceAttribute": "selected", "attributeSetting": 0})
    return plistlib.dumps(secimler)


def gecmis_sonra(beklenen: list) -> None:
    """KALDIR.command'ın kalanı (kurulum klasörü silinir; geçmiş sorusuna cevap verilmedi: kalır) ve yeniden kurulum:
    Geçmiş ekranı aynı kayıtları gösterir (görev T078, ölçülmüş test kalemi d).

    Yeniden kurulum, kullanıcının önceki seçimini sihirbazda yeniden işaretlemesidir. Paketler yalnız kurulum
    klasöründeki onceki/ işaretlerinden önden işaretli gelir; tam kaldırma onları da siler, yeniden kurulum ilk kurulum
    gibi seçim ister. Seçimsiz "installer -pkg" hiçbir paket seçmez, kur "en az bir paket seçilmeli" der ve kayıt
    yazmaz (iş akışının ilk kurulumu da bu yüzden secim.xml verir). Burada seçim, silinmeden önceki onceki/'den gelir."""
    print("\n10b. Masa geçmişi (T078): kaldır ve yeniden kur")
    denetle(not list(ESKI_GECMIS.glob("2*.json")), "kur --kaldir eski yerdeki kaydı kurulum klasörü silinmeden taşıdı")
    isaretler = sorted(p.name for p in (KOK / "onceki").iterdir()) if (KOK / "onceki").is_dir() else []
    denetle(any(i in PAKETLER for i in isaretler), f"önceki seçim (onceki/): {isaretler}")
    calistir(["rm", "-rf", KOK])
    denetle(not KOK.exists() and len(list(GECMIS.glob("2*.json"))) == len(beklenen),
            f"kurulum klasörü silindi, geçmiş kaldı: {len(list(GECMIS.glob('2*.json')))} kayıt")
    if not PKG.exists():
        denetle(False, f"yeniden kurulum için paket yok: {PKG}")
        return
    xml = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "secim-yeniden.xml"
    xml.write_bytes(secim_xml(isaretler))
    sayimi_kapat()  # T107: yeniden kurulumun LaunchAgent çalışması da sayılmasın
    r = calistir(["installer", "-pkg", PKG, "-target", "CurrentUserHomeDirectory", "-applyChoiceChangesXML", xml],
                 zaman=600)
    denetle(r.returncode == 0, "yeniden kurulum (önceki seçimle)"
            + ("" if r.returncode == 0 else f": {(r.stdout + r.stderr)[-300:]}"))
    if r.returncode:
        return
    sunucular = json.loads(CLAUDE.read_text(encoding="utf-8")).get("mcpServers", {}) if CLAUDE.exists() else {}
    if not denetle("arthurlegal-yerel" in sunucular, f"yeniden kurulum Claude Desktop'a kaydetti: {sorted(sunucular)}"):
        gunluk = KOK / "veri" / "gunluk" / "kurulum-pkg.log"
        if gunluk.exists():
            print("    kurulum-pkg.log: " + gunluk.read_text(encoding="utf-8", errors="replace")[-600:].replace("\n", "\n    "))
        return
    s = _yerel_sunucu()
    try:
        liste = _gecmis_listesi(s)
    finally:
        s.kapat()
    denetle(liste == beklenen, f"yeniden kurulumdan sonra Geçmiş ekranı: {liste}")


def kaldir(secim: list) -> None:
    """KALDIR.command'ın işi (onay penceresi olmadan): kayıt, uygulamalar, takma adlar ve LaunchAgent gider; kullanıcının
    verisi olan hafıza kasası ve masa geçmişi kalır; yeniden kurulumda geçmiş yerindedir (T078)."""
    beklenen = gecmis_once()
    print("\n10. Kaldırma")
    r = calistir([PY, "-B", AL, "kur", "--kaldir"])
    denetle(r.returncode == 0, "kur --kaldir" + ("" if r.returncode == 0 else f": {r.stderr[-300:]}"))
    kalan = [p.name for p in UYG.glob("Arthur*") if not p.name.startswith("ArthurMask")] + [
        p.name for p in MASA.glob("*.app") if p.is_symlink() and (Path(os.readlink(p)).parent == UYG
                                                               or p.name.startswith(("ArthurMask", "Arthur Mask")))]
    denetle(not kalan, f"uygulamalar ve masaüstü takma adları silindi{': ' + ', '.join(kalan) if kalan else ''}")
    denetle(not AJAN.exists() and calistir(["launchctl", "print", f"gui/{os.getuid()}/com.arthurlegal.guncelleme"]).returncode,
            "LaunchAgent kaldırıldı")
    sunucular = json.loads(CLAUDE.read_text(encoding="utf-8")).get("mcpServers", {})
    denetle(not {"arthurlegal-yerel", "arthur-tapu"} & set(sunucular), f"Claude Desktop kaydı silindi: {sorted(sunucular)}")
    if "hafiza" in secim:
        denetle((HAFIZA / "Kurallar.md").exists(), "hafıza kasası kaldı (kaldırma kullanıcının notlarını silmez)")
    gecmis_sonra(beklenen)


def on_secim() -> None:
    """İlk kurulumun ön seçimi (A107, T086): önceki seçim yokken Installer Distribution.xml'i kendisi değerlendirir.
    Kimsiniz? ekranında Avukat, modüllerde Hukuk Bürosu ve araçlar işaretli gelir; ArthurMask yalnız Apple Silicon ve
    macOS 14 ve üstünde. Seçimsiz "installer -pkg" de böylece paket seçer, kurulum paket yok diye durmaz."""
    import platform
    print("\nİlk kurulumun ön seçimi (installer -showChoicesXML)", flush=True)
    if not denetle(not (KOK / "onceki").exists(), "önceki seçim yok (ilk kurulum)"):
        return
    # Bu adım iş akışında kurulumdan hemen önce koşar: kurulumun LaunchAgent çalışması sayılmasın (T107).
    sayimi_kapat()
    r = calistir(["installer", "-showChoicesXML", "-pkg", PKG, "-target", "CurrentUserHomeDirectory"], zaman=300)
    if not denetle(r.returncode == 0, "installer -showChoicesXML"
                   + ("" if r.returncode == 0 else f": {(r.stdout + r.stderr)[-300:]}")):
        return
    secili: dict = {}

    def gez(ogeler):
        for o in ogeler:
            if isinstance(o, dict):
                if "choiceIdentifier" in o:
                    secili[o["choiceIdentifier"]] = bool(o.get("choiceIsSelected"))
                gez(o.get("childItems") or [])
    gez(plistlib.loads(r.stdout.encode("utf-8")))
    surum = tuple(int(x) for x in (platform.mac_ver()[0] or "0").split(".")[:2])
    mask_uygun = platform.machine() == "arm64" and surum >= (14, 0)
    beklenen = {f"kimlik-{k}": k == "avukat" for k in KIMLIKLER}
    beklenen.update({p: p == "hukuk-burosu" for p in PAKETLER})
    beklenen.update({"tapu": True, "hafiza": True, "mask": mask_uygun})
    for zorunlu in ("kimlik-avukat", "hukuk-burosu"):
        denetle(zorunlu in secili, f"Distribution'da {zorunlu} kutusu var")
    for kutu, deger in beklenen.items():
        if kutu in secili:
            denetle(secili[kutu] == deger, f"{kutu}: {'işaretli' if deger else 'işaretsiz'} (Installer: {secili[kutu]})")


def main(argv: list) -> int:
    secim = (argv[0] if argv and not argv[0].startswith("--") else "adliye,tapu,mask").split(",")
    surum = json.loads((BURASI / "kaynaklar.json").read_text(encoding="utf-8"))["surum"]
    print(f"ArthurLegal {surum} macOS kurulumu denetleniyor: {KOK} (modüller: {', '.join(secim)}; "
          f"denetimin Python'u: {sys.executable})")
    try:
        if "--on-secim" in argv:
            on_secim()
        elif "--mask" in argv:
            mask(surum)
        elif "--kaldir" in argv:
            kaldir(secim)
        else:
            kurulum(secim, surum)
    except Exception as e:  # noqa: BLE001 — denetim yarıda kalsa da özet yazılsın
        denetle(False, f"denetim yarıda kaldı: {e!r}")
    print(f"\n{len(hatalar)} hata, {len(uyarilar)} uyarı")
    for h in hatalar:
        print(f"::error::{h}")
    for u in uyarilar:
        print(f"::warning::{u}")
    return 1 if hatalar else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
