"""Windows kurulumunun denetimi: ArthurLegal-Kurulum.exe'yi sessiz kurar, bilgisayara bakar, sessiz kaldırır, yeniden
kurar ve yeniden kaldırır. Eksik bir şey varsa hata verir. GitHub Actions'ta (.github/workflows/windows-kurulum.yml)
çalışır; Windows'ta elle de çalıştırılabilir (kurulu bir ArthurLegal'i kaldırır):

    python tests/win_kurulum_denetimi.py yayin/cikti/ArthurLegal-Kurulum.exe adliye,tapu,hafiza
    python tests/win_kurulum_denetimi.py yayin/cikti/ArthurLegal-Kurulum.exe adliye,tapu,hafiza --uyap-var

Denetlenenler: kurulumun çıkış kodu ve günlüğü, kurulum klasörü, gömülü Python ve HTTPS, sürüm klasörü ve seçilen
paketler, UYAP köprüsünün derlemede olup olmadığı, kaldırma girdisi ve oturum açılışı güncellemesi (HKCU), yerel
ArthurLegal sunucusu ve Tapu sunucusu (MCP el sıkışması ve araç listesi), kaldırmanın kurulum klasörünü ve kayıt
girdilerini silmesi, ev klasöründeki masa geçmişinin kaldırma ve yeniden kurulumdan sonra yerinde kalması,
başlangıç sayfası (Türkçe, Arthur logosu, yerel Inter yazı tipi) ve simge adları (Arthur var, ArthurLegal yok;
kaldırmadan sonra hiçbiri kalmaz; T086).
"""
from __future__ import annotations

import argparse
import json
import os
import queue
import subprocess
import sys
import threading
import time
import winreg
from pathlib import Path

KOK = Path(os.environ["LOCALAPPDATA"]) / "Programs" / "ArthurLegal"
PY = KOK / "runtime" / "python.exe"
AL = KOK / "bin" / "al.py"
KALDIRICI = KOK / "unins000.exe"
KALDIRMA_ANAHTARI = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\{5B7A1E2C-9D4F-4C8B-A6E3-2F1D0C9B8A71}_is1"
RUN_ANAHTARI = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_DEGERI = "ArthurLegalGuncelleme"
# Masa geçmişinin kullanıcıya özel yeri (T078): kaldırıcının dokunmaması gereken klasör.
GECMIS = Path.home() / ".arthurlegal" / "masa-gecmisi"
ISARET = GECMIS / "ci-denetim-isareti.json"
PAKETLER = ("hukuk-burosu", "kurumsal", "adliye", "akademisyen", "profesyonel", "bireysel")
GUNLUK = Path(os.environ.get("RUNNER_TEMP") or os.environ["TEMP"]) / "al-kurulum-gunlukleri"
# Görünen ad Arthur (A62, A108, T086): simgeler ve Başlat menüsü bu adla; teknik adlar (kurulum klasörü, Run değeri)
# ArthurLegal kalır.
MASAUSTU = Path(os.environ["USERPROFILE"]) / "Desktop"
PROGRAMLAR = Path(os.environ["APPDATA"]) / "Microsoft" / "Windows" / "Start Menu" / "Programs"

hatalar: list = []
uyarilar: list = []


def denetle(kosul, ileti: str, yalniz_uyari: bool = False) -> bool:
    print(("  tamam  " if kosul else ("  UYARI  " if yalniz_uyari else "  HATA   ")) + ileti, flush=True)
    if not kosul:
        (uyarilar if yalniz_uyari else hatalar).append(ileti)
    return bool(kosul)


def calistir(komut, zaman=120, **k) -> subprocess.CompletedProcess:
    return subprocess.run([str(x) for x in komut], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=zaman, **k)


def hkcu_deger(anahtar: str, ad: str):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, anahtar) as a:
            return winreg.QueryValueEx(a, ad)[0]
    except OSError:
        return None


class Sunucu:
    """Claude Desktop'un yaptığı gibi: komutu başlatır, stdio üzerinden JSON-RPC konuşur."""

    def __init__(self, komut: list):
        env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}
        self.p = subprocess.Popen([str(x) for x in komut], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, env=env, text=True, encoding="utf-8")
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
                                     "clientInfo": {"name": "win-kurulum-denetimi", "version": "1"}})["result"]
        self._gonder({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return r

    def kapat(self) -> str:
        try:
            self.p.stdin.close()
            self.p.wait(15)
        except (OSError, subprocess.TimeoutExpired):
            self.p.kill()
        return self.p.stderr.read()[-2000:] if self.p.stderr else ""


def kur(exe: Path, secim: list, tur: int) -> None:
    print(f"\n{tur}. Sessiz kurulum: /MODULLER={','.join(secim)}", flush=True)
    GUNLUK.mkdir(parents=True, exist_ok=True)
    gunluk = GUNLUK / f"kurulum-{tur}.log"
    r = calistir([exe, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-", "/KIMLIK=adliye",
                  f"/MODULLER={','.join(secim)}", "/ASISTAN=claude", f"/LOG={gunluk}"], zaman=900)
    denetle(r.returncode == 0, f"kurulum çıkış kodu {r.returncode}")
    metin = gunluk.read_text(encoding="utf-8", errors="replace") if gunluk.exists() else ""
    denetle("Installation process succeeded" in metin, f"kurulum günlüğü başarı satırı ({gunluk.name})")


def kurulumu_denetle(secim: list, surum: str, uyap_var: bool) -> None:
    denetle(KOK.is_dir(), f"kurulum klasörü: {KOK}")
    denetle(PY.exists() and AL.exists(), "gömülü Python ve bin/al.py")
    r = calistir([PY, "-c", "import json, platform, ssl, sys; "
                            "print(json.dumps([platform.machine(), sys.version.split()[0], ssl.OPENSSL_VERSION]))"])
    denetle(r.returncode == 0, f"gömülü Python çalışıyor: {r.stdout.strip() or r.stderr.strip()[-300:]}")
    r = calistir([PY, "-c", "import urllib.request, urllib.error\ntry:\n"
                            "    print(urllib.request.urlopen('https://github.com', timeout=30).status)\n"
                            "except urllib.error.HTTPError as e:\n    print(e.code)"])
    denetle(r.stdout.strip().isdigit(), f"HTTPS sertifika doğrulaması: {r.stdout.strip() or r.stderr.strip()[-300:]}")
    surum_dizini = KOK / "surumler" / surum
    denetle((surum_dizini / "surum.txt").is_file()
            and (surum_dizini / "surum.txt").read_text(encoding="utf-8").strip() == surum, f"sürüm klasörü {surum}")
    for paket in secim:
        if paket in PAKETLER:
            denetle((surum_dizini / "paketler" / paket).is_dir(), f"paket kurulu: {paket}")
    # Kurulum dosyası derlemedeki bütün paketleri taşır; seçilmeyenler kurulumda da yerinde durur, modül seçimi
    # sunucunun araç listesinde görünür (aşağıda).
    durum = "derlemede var" if uyap_var else "derlemede yok (UYAP'sız deneme)"
    denetle((surum_dizini / "uyap").is_dir() == uyap_var, f"UYAP köprüsü {durum}")
    denetle(KALDIRICI.exists(), "kaldırıcı: unins000.exe")
    denetle(hkcu_deger(KALDIRMA_ANAHTARI, "DisplayVersion") == surum,
            f"programlar listesi girdisi, sürüm {hkcu_deger(KALDIRMA_ANAHTARI, 'DisplayVersion')}")
    denetle(bool(hkcu_deger(RUN_ANAHTARI, RUN_DEGERI)), "oturum açılışında güncelleme (HKCU Run)")

    baslangic_ve_simgeleri_denetle()

    print("  yerel ArthurLegal sunucusu", flush=True)
    s = Sunucu([PY, "-B", AL, "sunucu"])
    try:
        r = s.el_sikis()
        denetle("arthurlegal_talimat" in r.get("instructions", ""), f"el sıkışma: {r.get('serverInfo')}")
        araclar = {t["name"]: t for t in s.iste("tools/list", zaman=90)["result"]["tools"]}
        secenek = (araclar.get("arthurlegal_talimat", {}).get("inputSchema", {}).get("properties", {})
                   .get("profil", {}).get("enum"))
        denetle(secenek == [m for m in secim if m in PAKETLER], f"yalnız seçilen paketler: {secenek}")
        denetle("al_masasi" in araclar, "AL Masası aracı listede")
        uzak = [a for a in araclar if a.startswith("tr_")]
        denetle(uzak, f"uzak araçlar (arthurlegal-mcp): {len(araclar)} araç, {len(uzak)} tr_", yalniz_uyari=True)
    except (TimeoutError, KeyError, IndexError, ValueError) as e:
        denetle(False, f"yerel sunucu: {e!r}")
    finally:
        hata = s.kapat()
        if hatalar and hata:
            print("    stderr: " + hata.replace("\n", "\n    "))

    if "tapu" in secim:
        print("  Tapu sunucusu", flush=True)
        s = Sunucu([PY, "-B", AL, "tapu", "--ui-ile"])
        try:
            r = s.el_sikis()
            araclar = [t["name"] for t in s.iste("tools/list")["result"]["tools"]]
            denetle("parsel_sorgula" in araclar, f"Tapu: {r.get('serverInfo', {}).get('name')}, {len(araclar)} araç")
        except (TimeoutError, KeyError, ValueError) as e:
            denetle(False, f"Tapu sunucusu: {e!r}")
        finally:
            hata = s.kapat()
            if hatalar and hata:
                print("    stderr: " + hata.replace("\n", "\n    "))


def _bizim_simgeler(klasor: Path) -> list:
    """Bu kurulumun simgeleri: "Arthur…" adlı kısayollar; ArthurMask ayrı üründür, sayılmaz."""
    return sorted(y.name for y in klasor.glob("Arthur*.lnk") if not y.name.startswith("ArthurMask")) \
        if klasor.is_dir() else []


def baslangic_ve_simgeleri_denetle() -> None:
    """T086: başlangıç sayfası her dilde Türkçe açılır, site görünümünde ve çevrimdışı; simgeler Arthur adıyla."""
    sayfa = KOK / "rehber" / "baslangic.html"
    metin = sayfa.read_text(encoding="utf-8") if sayfa.is_file() else ""
    denetle('<html lang="tr">' in metin[:100], f"başlangıç sayfası Türkçe: {sayfa.name}")
    denetle('<div class="logo"><svg' in metin and "{{" not in metin, "başlangıç sayfasında Arthur logosu, boş yer tutucu yok")
    denetle("url(inter-latin.woff2)" in metin and "fonts.googleapis" not in metin and "fonts.gstatic" not in metin,
            "yazı tipi yerel (Inter), uzak yazı tipi yok")
    denetle(all((KOK / "rehber" / d).is_file() for d in ("inter-latin.woff2", "inter-latin-ext.woff2", "INTER-OFL.txt",
                                                        "baslangic-en.html", "baslangic-az.html")),
            "Inter dosyaları, OFL lisansı ve AZ, EN sayfaları yerinde")
    masa = _bizim_simgeler(MASAUSTU)
    # Ana simgenin adı pakete göre: Hukuk Bürosu ve Kurumsal "Arthur <sürüm>", Hâkim ve kalem "Arthur · Courthouse".
    denetle(bool(masa) and all(a.startswith("Arthur ") for a in masa),
            f"masaüstünde Arthur adlı simgeler: {masa}")
    denetle(not [a for a in masa if a.startswith("ArthurLegal")], "masaüstünde ArthurLegal adlı simge yok")
    denetle(_bizim_simgeler(PROGRAMLAR / "Arthur"), f"Başlat menüsü klasörü: {PROGRAMLAR / 'Arthur'}")
    denetle(not (PROGRAMLAR / "ArthurLegal").exists(), "ArthurLegal adlı Başlat menüsü klasörü yok")


def kaldir(tur: int) -> None:
    print(f"\n{tur}. Sessiz kaldırma", flush=True)
    if not denetle(KALDIRICI.exists(), "kaldırıcı yerinde"):
        return
    gunluk = GUNLUK / f"kaldirma-{tur}.log"
    r = calistir([KALDIRICI, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", f"/LOG={gunluk}"], zaman=300)
    denetle(r.returncode == 0, f"kaldırıcı çıkış kodu {r.returncode}")
    # Inno kaldırıcısı kendini geçici klasöre kopyalayıp oradan sürer; ilk süreç hemen döner. Klasör gidene kadar beklenir.
    bitis = time.time() + 300
    while time.time() < bitis and (KOK.exists() or hkcu_deger(KALDIRMA_ANAHTARI, "DisplayVersion")):
        time.sleep(2)
    denetle(not KOK.exists(), "kurulum klasörü silindi")
    denetle(hkcu_deger(KALDIRMA_ANAHTARI, "DisplayVersion") is None, "programlar listesi girdisi silindi")
    denetle(hkcu_deger(RUN_ANAHTARI, RUN_DEGERI) is None, "oturum açılışı girdisi silindi")
    denetle(not _bizim_simgeler(MASAUSTU) and not (PROGRAMLAR / "Arthur").exists(),
            f"masaüstü simgeleri ve Başlat menüsü klasörü silindi: {_bizim_simgeler(MASAUSTU)}")
    denetle(ISARET.is_file(), f"ev klasöründeki masa geçmişi yerinde: {ISARET}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("exe", type=Path)
    ap.add_argument("moduller", help="virgülle: adliye,tapu,hafiza")
    ap.add_argument("--uyap-var", action="store_true", help="derlemede UYAP köprüsü olmalı")
    args = ap.parse_args(argv)
    secim = [m.strip() for m in args.moduller.split(",") if m.strip()]
    surum = json.loads((Path(__file__).resolve().parents[1] / "kaynaklar.json").read_text(encoding="utf-8"))["surum"]
    exe = args.exe.resolve()
    if KOK.exists():
        sys.exit(f"{KOK} zaten var: bu denetim temiz bir bilgisayar içindir (kurulu ArthurLegal'i kaldırır).")

    kur(exe, secim, 1)
    kurulumu_denetle(secim, surum, args.uyap_var)
    # Kaldırmaya dayanıklılık: ev klasöründeki masa geçmişine bir kayıt bırakılır; kaldırma ve yeniden kurulumdan
    # sonra yerinde olmalı (T078). Kayıt yalnız bu denetimindir, kullanıcı verisi değildir.
    GECMIS.mkdir(parents=True, exist_ok=True)
    ISARET.write_text(json.dumps({"ci": True, "surum": surum}), encoding="utf-8")
    kaldir(2)
    kur(exe, secim, 3)
    kurulumu_denetle(secim, surum, args.uyap_var)
    denetle(ISARET.is_file(), "yeniden kurulumdan sonra masa geçmişi yerinde")
    kaldir(4)
    ISARET.unlink(missing_ok=True)

    print(f"\nSonuç: {len(hatalar)} hata, {len(uyarilar)} uyarı", flush=True)
    for h in hatalar:
        print(f"  HATA  {h}")
    return 1 if hatalar else 0


if __name__ == "__main__":
    sys.exit(main())
