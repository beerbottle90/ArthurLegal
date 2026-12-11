"""T107: kimliksiz günlük kullanım sayımı (istemci tarafı).

Kurulu uygulama günde en çok bir kez (tür başına) arthurlegal.ai/api/kurulum'a ayrı bir istek atar; gövde tam olarak
{"platform", "surum", "tur"}. Güncelleme bu istekten bağımsızdır; işaret yalnız 2xx'ten sonra yazılır; dört kapatma
yolunda hiç istek gitmez. Ağa çıkmaz: sayım ucu ve manifest 127.0.0.1'de sahte sunuculardır.

    python -m unittest tests.test_kullanim_sayimi
"""
from __future__ import annotations

import http.server
import json
import os
import queue
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

BURASI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BURASI / "istemci"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import guncelle  # noqa: E402
import ortak  # noqa: E402
import test_istemci  # noqa: E402  (GuncelleyiciTesti modül adıyla: buraya alınırsa testleri iki kez koşar)
from test_istemci import ENV, SahteUzak, sahte_kok, sunucu_baslat  # noqa: E402

GOVDE_ANAHTARLARI = {"platform", "surum", "tur"}
# Sayım isteğinde olabilecek başlıklar: urllib'in kendi başlıkları ve bizim iki başlığımız. Kimlik taşıyan başlık yok.
IZINLI_BASLIKLAR = {"host", "user-agent", "content-type", "content-length", "accept-encoding", "connection"}
ISLETIM = {"darwin": "mac", "win32": "windows"}.get(sys.platform, "")
GERCEK_ISLETIM = unittest.skipUnless(ISLETIM, "sayım yalnız Windows ve macOS'ta gönderilir")


def sayac_ucu(kod: int = 204, bekle: float = 0.0, yonlendir: str = ""):
    """Sahte /api/kurulum: gelen her isteği (yöntem, yol, başlıklar, ham gövde) kaydeder."""
    gelen: list = []

    class Uc(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _isle(self):
            ham = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            gelen.append({"yontem": self.command, "yol": self.path,
                          "basliklar": {k.lower(): v for k, v in self.headers.items()}, "ham": ham})
            if bekle:
                time.sleep(bekle)
            self.send_response(kod)
            if yonlendir:
                self.send_header("Location", yonlendir)
            self.send_header("Content-Length", "0")
            self.end_headers()

        do_POST = do_GET = _isle

    httpd, url = sunucu_baslat(Uc)
    return httpd, url + "/api/kurulum", gelen


def kapali_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class SayimBirimTesti(unittest.TestCase):
    """gunluk_yoklama süreç içinde: gövde, günde bir, işaret yalnız 2xx'ten sonra, kapatma yolları."""

    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory()
        self.addCleanup(self.gecici.cleanup)
        self.veri = Path(self.gecici.name) / "veri"
        yamalar = [mock.patch.object(ortak, "VERI", self.veri),
                   mock.patch.object(ortak, "surum", lambda: "3.8.0"),
                   mock.patch.object(ortak, "aktif", lambda: "3.8.1"),
                   mock.patch.object(guncelle, "sayim_platformu", lambda: "windows"),
                   mock.patch.dict(os.environ, {"ARTHURLEGAL_SAYIM": "", "GITHUB_ACTIONS": ""})]
        for y in yamalar:
            y.start()
            self.addCleanup(y.stop)

    def uc(self, **k):
        httpd, url, gelen = sayac_ucu(**k)
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        return url, gelen

    def ayar(self, url, **ek):
        return {**ortak.VARSAYILAN_AYAR, "sayim_url": url, **ek}

    def durum(self) -> dict:
        return ortak.json_oku(self.veri / "durum.json")

    def gunluk(self) -> str:
        yol = self.veri / "gunluk" / "guncelle.log"
        return yol.read_text(encoding="utf-8") if yol.exists() else ""

    def test_govde_tam_olarak_platform_surum_tur(self):
        url, gelen = self.uc()
        self.assertEqual(guncelle.gunluk_yoklama("guncelleme", self.ayar(url)), "sayıldı")
        self.assertEqual(len(gelen), 1)
        istek = gelen[0]
        self.assertEqual((istek["yontem"], istek["yol"]), ("POST", "/api/kurulum"))
        govde = json.loads(istek["ham"])
        self.assertEqual(set(govde), GOVDE_ANAHTARLARI, "gövdede bu üç alandan başka hiçbir şey olmamalı")
        self.assertEqual(govde, {"platform": "windows", "surum": "3.8.1", "tur": "guncelleme"},
                         "güncelleyici kurulu (etkin) sürümü bildirir")
        self.assertEqual(istek["ham"], json.dumps(govde).encode(), "ham gövde de yalnız bu nesne")
        self.assertLessEqual(set(istek["basliklar"]), IZINLI_BASLIKLAR, f"başlıklar: {sorted(istek['basliklar'])}")
        self.assertEqual(istek["basliklar"]["user-agent"], "ArthurLegal-Yerel/3.8.0")
        self.assertEqual(self.durum(), {"sayim_gunu": time.strftime("%Y-%m-%d")}, "durum.json'a yalnız tarih yazılır")

    def test_asistan_kendi_surumunu_ve_kendi_isaretini_kullanir(self):
        url, gelen = self.uc()
        self.assertEqual(guncelle.gunluk_yoklama("guncelleme", self.ayar(url)), "sayıldı")
        self.assertEqual(guncelle.gunluk_yoklama("asistan", self.ayar(url)), "sayıldı",
                         "güncelleme sayımı asistan sayımını engellemez")
        self.assertEqual(json.loads(gelen[1]["ham"]), {"platform": "windows", "surum": "3.8.0", "tur": "asistan"})
        bugun = time.strftime("%Y-%m-%d")
        self.assertEqual(self.durum(), {"sayim_gunu": bugun, "sayim_gunu_asistan": bugun})

    def test_gunde_bir_kez_gun_degisince_yeniden(self):
        url, gelen = self.uc()
        ayar = self.ayar(url)
        self.assertEqual(guncelle.gunluk_yoklama("guncelleme", ayar), "sayıldı")
        self.assertEqual(guncelle.gunluk_yoklama("guncelleme", ayar), "bugün sayıldı")
        self.assertEqual(guncelle.gunluk_yoklama("guncelleme", ayar), "bugün sayıldı")
        self.assertEqual(len(gelen), 1, "aynı gün ikinci istek gitmemeli")
        ortak.durum_guncelle(sayim_gunu="2026-12-10", son_sonuc="paket güncel (3.8.1)")
        self.assertEqual(guncelle.gunluk_yoklama("guncelleme", ayar), "sayıldı", "gün değişince yeniden sayılır")
        self.assertEqual(len(gelen), 2)
        self.assertEqual(self.durum()["son_sonuc"], "paket güncel (3.8.1)", "öteki durum alanlarına dokunulmaz")

    def test_ayni_anda_iki_surec_bir_kez_sayar(self):
        """Claude Desktop ve ChatGPT aynı anda açılınca iki yerel sunucu aynı anda sayar: kilit tek istek bırakır."""
        url, gelen = self.uc(bekle=1)
        sonuclar: list = []
        isler = [threading.Thread(target=lambda: sonuclar.append(guncelle.gunluk_yoklama("asistan", self.ayar(url))))
                 for _ in range(4)]
        for i in isler:
            i.start()
        for i in isler:
            i.join(10)
        self.assertEqual(len(gelen), 1, sonuclar)
        self.assertEqual(sonuclar.count("sayıldı"), 1, sonuclar)
        self.assertFalse((self.veri / "sayim-asistan.kilit").exists(), "kilit bırakılır")
        self.assertEqual(guncelle.gunluk_yoklama("asistan", self.ayar(url)), "bugün sayıldı")

    def test_bayat_kilit_sayimi_engellemez(self):
        url, gelen = self.uc()
        kilit = self.veri / "sayim-guncelleme.kilit"
        kilit.parent.mkdir(parents=True)
        kilit.write_text("")
        os.utime(kilit, (time.time() - 600, time.time() - 600))
        self.assertEqual(guncelle.gunluk_yoklama("guncelleme", self.ayar(url)), "sayıldı")
        self.assertEqual(len(gelen), 1)

    def test_isaret_yalniz_2xx_ten_sonra(self):
        for kod in (500, 503, 404, 429, 400):
            with self.subTest(kod=kod):
                url, gelen = self.uc(kod=kod)
                self.assertEqual(guncelle.gunluk_yoklama("guncelleme", self.ayar(url)), "hata")
                self.assertEqual(len(gelen), 1)
                self.assertNotIn("sayim_gunu", self.durum())
                self.assertIn(f"HTTP {kod}", self.gunluk())
        url, gelen = self.uc(kod=200)
        self.assertEqual(guncelle.gunluk_yoklama("guncelleme", self.ayar(url)), "sayıldı", "200 de 2xx")

    def test_yonlendirme_izlenmez(self):
        hedef_url, hedef = self.uc()
        url, gelen = self.uc(kod=302, yonlendir=hedef_url)
        self.assertEqual(guncelle.gunluk_yoklama("guncelleme", self.ayar(url)), "hata")
        self.assertEqual((len(gelen), len(hedef)), (1, 0), "3xx hata sayılır, gövde başka adrese taşınmaz")
        self.assertNotIn("sayim_gunu", self.durum())

    def test_zaman_asimi_baglanti_ve_dns_hatasi(self):
        url, gelen = self.uc(bekle=3)
        with mock.patch.object(guncelle, "SAYIM_ZAMAN_SN", 0.5):
            basla = time.monotonic()
            self.assertEqual(guncelle.gunluk_yoklama("guncelleme", self.ayar(url)), "hata")
            self.assertLess(time.monotonic() - basla, 2.5, "zaman sınırında kesilmeli")
        for adres in (f"http://127.0.0.1:{kapali_port()}/api/kurulum", "https://al-sayim-deneme.invalid/api/kurulum"):
            with self.subTest(adres=adres):
                self.assertEqual(guncelle.gunluk_yoklama("guncelleme", self.ayar(adres)), "hata")
        self.assertNotIn("sayim_gunu", self.durum())
        satirlar = [s for s in self.gunluk().splitlines() if "kullanım sayımı" in s]
        self.assertEqual(len(satirlar), 3, "her hata tek satır")
        for s in satirlar:
            self.assertNotIn("3.8", s, "günlükte gövde (sürüm, platform) yazılmaz; yalnız adres ve hata türü")
            self.assertNotIn("windows", s)

    def test_zaman_siniri_bes_saniye(self):
        self.assertEqual(guncelle.SAYIM_ZAMAN_SN, 5)

    def test_kapatma_yollari_hic_istek_atmaz(self):
        url, gelen = self.uc()
        durumlar = {
            "dagitim_deposu": ({"dagitim_deposu": "buro/ozel-dagitim"}, {}),
            "sayim_url boş": ({"sayim_url": ""}, {}),
            "sayim_url yok": ({"sayim_url": None}, {}),
            "kullanim_sayimi false": ({"kullanim_sayimi": False}, {}),
            "kullanim_sayimi \"false\"": ({"kullanim_sayimi": "false"}, {}),
            "kullanim_sayimi 0": ({"kullanim_sayimi": 0}, {}),
            "ARTHURLEGAL_SAYIM=0": ({}, {"ARTHURLEGAL_SAYIM": "0"}),
            "GitHub Actions": ({}, {"GITHUB_ACTIONS": "true"}),
            "geçersiz adres": ({"sayim_url": "file:///etc/passwd"}, {}),
        }
        for ad, (ek, ortam) in durumlar.items():
            with self.subTest(ad), mock.patch.dict(os.environ, ortam):
                ayar = self.ayar(url, **ek)
                self.assertTrue(guncelle.gunluk_yoklama("guncelleme", ayar).startswith("kapalı: "))
                self.assertTrue(guncelle.gunluk_yoklama("asistan", ayar).startswith("kapalı: "))
        self.assertEqual(gelen, [], "kapalıyken hiçbir istek gitmemeli")
        self.assertEqual(self.durum(), {})
        self.assertEqual(guncelle.gunluk_yoklama("guncelleme", self.ayar(url, kullanim_sayimi=True)), "sayıldı",
                         "açıkça true da açık")

    def test_varsayilan_ayar_ve_yayinci_anahtari(self):
        self.assertEqual(ortak.VARSAYILAN_AYAR["sayim_url"], "https://arthurlegal.ai/api/kurulum")
        self.assertIn("sayim_url", ortak.YAYINCI_AYARLARI)
        self.assertNotIn("kullanim_sayimi", ortak.YAYINCI_AYARLARI, "kullanıcı anahtarı yeniden kurulumda korunur")


class PlatformTesti(unittest.TestCase):
    def test_platform_degerleri(self):
        for mac, plat, beklenen in ((True, "darwin", "mac"), (False, "win32", "windows"), (False, "linux", "")):
            with self.subTest(plat), mock.patch.object(ortak, "MAC", mac), \
                    mock.patch.object(guncelle.sys, "platform", plat):
                self.assertEqual(guncelle.sayim_platformu(), beklenen)

    def test_linuxta_istek_yok(self):
        with mock.patch.object(ortak, "MAC", False), mock.patch.object(guncelle.sys, "platform", "linux"), \
                mock.patch.dict(os.environ, {"ARTHURLEGAL_SAYIM": "", "GITHUB_ACTIONS": ""}):
            self.assertEqual(guncelle.sayim_kapali_nedeni({"sayim_url": "https://arthurlegal.ai/api/kurulum"}),
                             "platform")


def sayim_ortami(**ek) -> dict:
    """Testlerin ortamı (ENV) sayımı kapatır; burada açılır: ARTHURLEGAL_SAYIM ve GITHUB_ACTIONS çıkarılır."""
    env = {k: v for k, v in ENV.items() if k not in ("ARTHURLEGAL_SAYIM", "GITHUB_ACTIONS")}
    env.update(ek)
    return env


@GERCEK_ISLETIM
class GuncelleyiciSayimTesti(unittest.TestCase):
    """Gerçek güncelleyici (al.py guncelle) sahte manifest ve sahte sayım ucuyla, alt süreçte."""

    def calistir(self, t: Path, sayim_url: str, ek_ayar: dict | None = None, env: dict | None = None):
        """test_istemci.GuncelleyiciTesti.hazirla'nın sahte yayınıyla; ayar.json'a sayım ayarı eklenerek çalışır."""
        test = test_istemci.GuncelleyiciTesti()
        test.addCleanup = self.addCleanup
        return test.hazirla(t, ayar_ek={"sayim_url": sayim_url, **(ek_ayar or {})}, env=env or sayim_ortami())

    def durum(self, t: Path) -> dict:
        return json.loads((t / "kok" / "veri" / "durum.json").read_text(encoding="utf-8"))

    def ikinci_calisma(self, t: Path, env=None):
        return subprocess.run([sys.executable, "-B", str(t / "kok" / "bin" / "al.py"), "guncelle", "--mask-yok"],
                              env=env or sayim_ortami(), capture_output=True, text=True, encoding="utf-8", timeout=120)

    def test_guncelleme_kurulur_sayim_bir_kez_gider(self):
        httpd, url, gelen = sayac_ucu()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            r, aktif = self.calistir(t, url)
            self.assertEqual((r.returncode, aktif), (0, "0.0.2"), r.stdout + r.stderr)
            self.assertEqual(len(gelen), 1)
            self.assertEqual(json.loads(gelen[0]["ham"]), {"platform": ISLETIM, "surum": "0.0.2", "tur": "guncelleme"})
            self.assertLessEqual(set(gelen[0]["basliklar"]), IZINLI_BASLIKLAR)
            d = self.durum(t)
            self.assertEqual(d["sayim_gunu"], time.strftime("%Y-%m-%d"))
            self.assertEqual(d["son_sonuc"], "paket 0.0.2 kuruldu", "sayım güncelleme sonucuna karışmaz")
            r2 = self.ikinci_calisma(t)
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertEqual(len(gelen), 1, "aynı gün ikinci çalışmada istek yok")

    def test_sayim_ucu_dusukken_guncelleme_yine_kurulur(self):
        for ad in ("503", "bağlantı yok", "zaman aşımı"):
            with self.subTest(ad), tempfile.TemporaryDirectory() as t:
                t = Path(t)
                gelen: list = []
                if ad == "503":
                    httpd, url, gelen = sayac_ucu(kod=503)
                elif ad == "zaman aşımı":
                    httpd, url, gelen = sayac_ucu(bekle=8)
                else:
                    httpd, url = None, f"http://127.0.0.1:{kapali_port()}/api/kurulum"
                if httpd:
                    self.addCleanup(httpd.server_close)
                    self.addCleanup(httpd.shutdown)
                basla = time.monotonic()
                r, aktif = self.calistir(t, url)
                sure = time.monotonic() - basla
                self.assertEqual((r.returncode, aktif), (0, "0.0.2"), r.stdout + r.stderr)
                self.assertIn("paket 0.0.2 kuruldu", r.stdout)
                self.assertTrue((t / "kok" / "surumler" / "0.0.2" / "istemci" / "arthurlegal_sunucu.py").exists())
                d = self.durum(t)
                self.assertEqual(d["son_sonuc"], "paket 0.0.2 kuruldu")
                self.assertNotIn("sayim_gunu", d, "işaret yalnız 2xx'ten sonra")
                gunluk = (t / "kok" / "veri" / "gunluk" / "guncelle.log").read_text(encoding="utf-8")
                self.assertEqual(gunluk.count("kullanım sayımı gönderilemedi"), 1, gunluk)
                if ad == "zaman aşımı":
                    self.assertLess(sure, 60, "5 sn sınırı güncellemeyi uzun bekletmez")
                    self.assertIn("TimeoutError", gunluk)

    def test_kapatma_yollari_alt_surecte_istek_atmaz(self):
        httpd, url, gelen = sayac_ucu()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        durumlar = {
            "kullanim_sayimi false": ({"kullanim_sayimi": False}, None),
            "sayim_url boş": ({"sayim_url": ""}, None),
            "ARTHURLEGAL_SAYIM=0": ({}, sayim_ortami(ARTHURLEGAL_SAYIM="0")),
            "GitHub Actions": ({}, {**sayim_ortami(), "GITHUB_ACTIONS": "true"}),
        }
        for ad, (ek, env) in durumlar.items():
            with self.subTest(ad), tempfile.TemporaryDirectory() as t:
                t = Path(t)
                r, aktif = self.calistir(t, url, ek, env)
                self.assertEqual((r.returncode, aktif), (0, "0.0.2"), r.stdout + r.stderr)
                self.assertNotIn("sayim_gunu", self.durum(t))
        self.assertEqual(gelen, [], "kapalıyken hiçbir istek gitmemeli")

    def test_firma_dagitimi_istek_atmaz(self):
        """dagitim_deposu dolu (büronun özel deposu): güncelleme o depodan yürür, sayım hiç gönderilmez."""
        httpd, url, gelen = sayac_ucu()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            ayar_yolu = t / "kok" / "ayar.json"
            ayar = json.loads(ayar_yolu.read_text(encoding="utf-8"))
            ayar.update(dagitim_deposu="buro/ozel-dagitim", jeton="", manifest_url="", sayim_url=url)
            ayar_yolu.write_text(json.dumps(ayar), encoding="utf-8")
            r = self.ikinci_calisma(t)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("yayında manifest yok", r.stdout)
        self.assertEqual(gelen, [])


@GERCEK_ISLETIM
class SunucuSayimTesti(unittest.TestCase):
    """Yerel sunucu (al.py sunucu): Claude ya da ChatGPT bağlanınca (notifications/initialized) günde bir "asistan"."""

    def baslat(self, t: Path, sayim_url: str, env: dict | None = None):
        uzak, uzak_url = sunucu_baslat(SahteUzak)
        self.addCleanup(uzak.server_close)
        self.addCleanup(uzak.shutdown)
        kok = t / "kok"
        sahte_kok(kok, uzak=uzak_url + "/mcp")
        ayar = json.loads((kok / "ayar.json").read_text(encoding="utf-8"))
        ayar["sayim_url"] = sayim_url
        (kok / "ayar.json").write_text(json.dumps(ayar), encoding="utf-8")
        ortam = {**(env or sayim_ortami()), "HOME": str(t / "ev"), "USERPROFILE": str(t / "ev")}
        surec = subprocess.Popen([sys.executable, "-B", str(kok / "bin" / "al.py"), "sunucu"], stdin=subprocess.PIPE,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ortam, text=True, encoding="utf-8")
        kuyruk: queue.Queue = queue.Queue()
        threading.Thread(target=lambda: [kuyruk.put(json.loads(s)) for s in surec.stdout], daemon=True).start()

        def kapat():
            surec.stdin.close()
            surec.wait(15)
            surec.stdout.close()
            surec.stderr.close()
        self.addCleanup(kapat)
        no = [0]

        def iste(metod, params=None, zaman=20):
            no[0] += 1
            surec.stdin.write(json.dumps({"jsonrpc": "2.0", "id": no[0], "method": metod, "params": params or {}}) + "\n")
            surec.stdin.flush()
            while True:
                m = kuyruk.get(timeout=zaman)
                if m.get("id") == no[0]:
                    return m

        def baglan():
            iste("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t"}})
            surec.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
            surec.stdin.flush()
        return kok, iste, baglan

    @staticmethod
    def bekle(kosul, sure=10.0) -> bool:
        bitis = time.monotonic() + sure
        while time.monotonic() < bitis:
            if kosul():
                return True
            time.sleep(0.1)
        return kosul()

    def test_asistan_acilinca_bir_kez(self):
        httpd, url, gelen = sayac_ucu()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        with tempfile.TemporaryDirectory() as t:
            kok, iste, baglan = self.baslat(Path(t), url)
            baglan()
            self.assertTrue(self.bekle(lambda: len(gelen) >= 1), "asistan açılınca sayım gitmeli")
            self.assertEqual(json.loads(gelen[0]["ham"]), {"platform": ISLETIM, "surum": "0.0.1", "tur": "asistan"})
            self.assertLessEqual(set(gelen[0]["basliklar"]), IZINLI_BASLIKLAR)
            durum_yolu = kok / "veri" / "durum.json"
            self.assertTrue(self.bekle(lambda: "sayim_gunu_asistan" in ortak.json_oku(durum_yolu)))
            # Aynı süreçte yeniden initialized: ikinci istek yok.
            baglan()
            iste("tools/list")
            time.sleep(1)
            self.assertEqual(len(gelen), 1)
        with tempfile.TemporaryDirectory() as t2:  # aynı gün yeni bir süreç (asistan yeniden açıldı): işaret var
            kok2, iste2, baglan2 = self.baslat(Path(t2), url)
            ortak.json_yaz(kok2 / "veri" / "durum.json", {"sayim_gunu_asistan": time.strftime("%Y-%m-%d")})
            baglan2()
            iste2("tools/list")
            time.sleep(1.5)
            self.assertEqual(len(gelen), 1, "aynı gün ikinci açılışta istek yok")

    def test_sayim_ucu_asiliyken_araclar_beklemez(self):
        httpd, url, gelen = sayac_ucu(bekle=8)
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        with tempfile.TemporaryDirectory() as t:
            kok, iste, baglan = self.baslat(Path(t), url)
            baglan()
            self.assertTrue(self.bekle(lambda: len(gelen) >= 1))
            basla = time.monotonic()
            araclar = iste("tools/list")["result"]["tools"]
            self.assertIn("arthurlegal_talimat", [a["name"] for a in araclar])
            self.assertLess(time.monotonic() - basla, 3, "sayım isteği araç listesini bekletmemeli")

    def test_kapaliyken_sunucu_istek_atmaz(self):
        httpd, url, gelen = sayac_ucu()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        for ad, env in (("ARTHURLEGAL_SAYIM=0", sayim_ortami(ARTHURLEGAL_SAYIM="0")),
                        ("GitHub Actions", {**sayim_ortami(), "GITHUB_ACTIONS": "true"})):
            with self.subTest(ad), tempfile.TemporaryDirectory() as t:
                kok, iste, baglan = self.baslat(Path(t), url, env)
                baglan()
                iste("tools/list")
                time.sleep(1.5)
        self.assertEqual(gelen, [])


if __name__ == "__main__":
    unittest.main()
