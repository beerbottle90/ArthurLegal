"""T052: ArthurLegal ArthurMask'i iki kurulum klasöründe de bulur (T029 1. adım).

Yeni ArthurMask sürümleri bitişik adlı "%LOCALAPPDATA%\\Programs\\ArthurMask" klasörüne taşınır; önceki sürümler
"Arthur Mask" klasöründedir. ArthurLegal önce yeniyi, sonra eskiyi arar; bekçi ArthurMask'i kurunca UYAP köprüsünün
Claude Desktop kaydını ve ChatGPT'deki ArthurMask ile UYAP girdilerini bulunan klasörün Python'una yeniden yazar.

Her şey geçici klasörde: bu bilgisayarın Claude ve ChatGPT ayarlarına dokunulmaz (APPDATA, LOCALAPPDATA, CODEX_HOME,
USERPROFILE sahte).

    python -m unittest tests.test_mask_klasoru
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import tomllib
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

BURASI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BURASI / "istemci"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import guncelle  # noqa: E402
import kisayol  # noqa: E402
import ortak  # noqa: E402
from test_istemci import ENV, SADECE_WINDOWS, sahte_kok  # noqa: E402

YENI, ESKI = "ArthurMask", "Arthur Mask"
GERCEK_CLAUDE_KAYDET = guncelle._claude_kaydet   # BekciKayitTesti yamasından önceki asıl işlev


def mask_kur(yerel: Path, ad: str) -> Path:
    """Sahte ArthurMask kurulumu: <yerel>\\Programs\\<ad>\\runtime\\python.exe (ve pythonw.exe)."""
    runtime = yerel / "Programs" / ad / "runtime"
    runtime.mkdir(parents=True, exist_ok=True)
    (runtime / "python.exe").write_bytes(b"")
    (runtime / "pythonw.exe").write_bytes(b"")
    return runtime / "python.exe"


class KlasorAramaTesti(unittest.TestCase):
    """mask_koku: önce "ArthurMask", sonra "Arthur Mask"; mask_python ve mask_surumu'nun yedeği ondan geçer."""

    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory()
        self.addCleanup(self.gecici.cleanup)
        self.yerel = Path(self.gecici.name) / "Local"
        self.yerel.mkdir()
        for y in (mock.patch.dict(os.environ, {"LOCALAPPDATA": str(self.yerel)}), mock.patch.object(ortak, "MAC", False),
                  # mask_surumu'nun kayıt defteri okuması bu bilgisayardaki gerçek ArthurMask'i görmesin
                  mock.patch.object(ortak, "MASK_KAYIT", r"Software\ArthurLegal-T052-yok\{00000000}_is1")):
            y.start()
            self.addCleanup(y.stop)

    def test_yalniz_yeni_klasor(self):
        py = mask_kur(self.yerel, YENI)
        self.assertEqual(ortak.mask_koku(), self.yerel / "Programs" / YENI)
        self.assertEqual(ortak.mask_python(), py)

    def test_yalniz_eski_klasor(self):
        py = mask_kur(self.yerel, ESKI)
        self.assertEqual(ortak.mask_koku(), self.yerel / "Programs" / ESKI)
        self.assertEqual(ortak.mask_python(), py)

    def test_ikisi_de_varsa_yeni_kazanir(self):
        mask_kur(self.yerel, ESKI)
        py = mask_kur(self.yerel, YENI)
        self.assertEqual(ortak.mask_python(), py)

    def test_python_olmayan_klasor_sayilmaz(self):
        """Taşımadan kalan boş ya da yarım "ArthurMask" klasörü eski kurulumu gölgelemez."""
        (self.yerel / "Programs" / YENI / "runtime").mkdir(parents=True)
        py = mask_kur(self.yerel, ESKI)
        self.assertEqual(ortak.mask_python(), py)

    def test_hicbiri_yoksa_none(self):
        self.assertIsNone(ortak.mask_koku())
        self.assertIsNone(ortak.mask_python())
        if sys.platform == "win32":
            self.assertIsNone(ortak.mask_surumu(), "kayıt da klasör de yoksa ArthurMask kurulu değildir")

    @unittest.skipUnless(sys.platform == "win32", "kayıt defteri yedeği Windows'a özgü")
    def test_surum_yedegi_iki_klasorde_de_calisir(self):
        """Kaldırma kaydı okunamazsa ArthurMask'in varlığı klasörden anlaşılır: hangi klasörde olursa olsun."""
        for ad in (ESKI, YENI):
            with tempfile.TemporaryDirectory() as t, mock.patch.dict(os.environ, {"LOCALAPPDATA": t}):
                mask_kur(Path(t), ad)
                self.assertEqual(ortak.mask_surumu(), "0.0.0", ad)

    def test_localappdata_yoksa_goreli_yol_aranmaz(self):
        with mock.patch.dict(os.environ, {"LOCALAPPDATA": ""}):
            self.assertEqual(ortak.mask_kokleri(), [])
            self.assertIsNone(ortak.mask_python())


@unittest.skipUnless(sys.platform == "win32", "ArthurMask süreç denetimi Windows'a özgü")
class MaskCalisiyorTesti(unittest.TestCase):
    """Açık ArthurMask iki klasörden birinden çalışıyor olabilir: kurulum her ikisine de bakarak bekler."""

    def test_iki_klasore_de_bakar(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.dict(os.environ, {"LOCALAPPDATA": t}):
            mask_kur(Path(t), ESKI)
            mask_kur(Path(t), YENI)
            komutlar = []

            def sahte(komut, **_):
                komutlar.append(komut[-1])
                return subprocess.CompletedProcess(komut, 0, stdout=b"0\n")

            with mock.patch.object(ortak.subprocess, "run", sahte):
                self.assertFalse(ortak.mask_calisiyor())
            self.assertEqual(len(komutlar), 1)
            for ad in (YENI, ESKI):
                self.assertIn("'" + str(Path(t) / "Programs" / ad) + "\\'", komutlar[0])
            with mock.patch.object(ortak.subprocess, "run",
                                   lambda k, **_: subprocess.CompletedProcess(k, 0, stdout=b"2\n")):
                self.assertTrue(ortak.mask_calisiyor(), "eski klasörden açık bir ArthurMask açık sayılır")

    def test_klasor_yoksa_powershell_calismaz(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.dict(os.environ, {"LOCALAPPDATA": t}), \
                mock.patch.object(ortak.subprocess, "run", side_effect=AssertionError("çağrılmamalı")):
            self.assertFalse(ortak.mask_calisiyor())

    def test_gercek_powershell_komutu_calisir(self):
        """Komut gerçek PowerShell'de hatasız çalışır ve sayı döner (yalnız okur; bu klasörlerden süreç yoktur).
        Kullanıcı adında kesme işareti ve Türkçe harf olabilir: tek tırnaklı PowerShell dizgisi kaçışla korunur."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t) / "O'Brien Ertuğ"
            mask_kur(t, ESKI)
            mask_kur(t, YENI)
            yama = mock.patch.dict(os.environ, {"LOCALAPPDATA": str(t)})
            yama.start()
            self.addCleanup(yama.stop)
            gercek = subprocess.run
            ciktilar = []

            def izle(komut, **kw):
                r = gercek(komut, **kw)
                ciktilar.append((r.returncode, r.stdout, r.stderr))
                return r

            with mock.patch.object(ortak.subprocess, "run", izle):
                self.assertFalse(ortak.mask_calisiyor())
            self.assertEqual(ciktilar[0][0], 0, ciktilar[0][2])
            self.assertEqual(ciktilar[0][1].strip(), b"0")

    def test_eski_klasorden_calisan_gercek_surec_gorulur(self):
        """Gerçek süreç: eski "Arthur Mask" klasöründen çalışan bir program (Windows'un ping.exe kopyası) açık sayılır."""
        kaynak = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "PING.EXE"
        if not kaynak.exists():
            self.skipTest("ping.exe yok")
        with tempfile.TemporaryDirectory() as t:
            t = Path(t) / "O'Brien Ertuğ"
            mask_kur(t, YENI)
            kopya = mask_kur(t, ESKI).with_name("ping.exe")
            yama = mock.patch.dict(os.environ, {"LOCALAPPDATA": str(t)})
            yama.start()
            self.addCleanup(yama.stop)
            kopya.write_bytes(kaynak.read_bytes())
            p = subprocess.Popen([str(kopya), "-n", "30", "127.0.0.1"], stdout=subprocess.DEVNULL,
                                 creationflags=ortak.PENCERESIZ)
            try:
                self.assertTrue(ortak.mask_calisiyor())
            finally:
                p.kill()
                p.wait(timeout=10)
            self.assertFalse(ortak.mask_calisiyor())


class UyapEkraniTesti(unittest.TestCase):
    """UYAP Dashboard simgesi ArthurMask'in Python'unda açılır: hangi klasördeyse orada; yoksa açık bir mesaj."""

    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory()
        self.addCleanup(self.gecici.cleanup)
        t = Path(self.gecici.name)
        self.yerel, self.surum = t / "Local", t / "surum"
        (self.surum / "uyap").mkdir(parents=True)
        (self.surum / "uyap" / "ekran.py").write_text("", encoding="utf-8")
        self.acilan = []
        for y in (mock.patch.dict(os.environ, {"LOCALAPPDATA": str(self.yerel)}), mock.patch.object(ortak, "MAC", False),
                  mock.patch.object(ortak, "SURUM_DIZINI", self.surum),
                  mock.patch.object(ortak, "arka_planda", lambda a, o=None: self.acilan.append([str(x) for x in a]))):
            y.start()
            self.addCleanup(y.stop)

    def test_yeni_klasorden_acilir(self):
        mask_kur(self.yerel, ESKI)
        py = mask_kur(self.yerel, YENI)
        self.assertEqual(kisayol.uyap_ekran(), 0)
        self.assertEqual(self.acilan[0][0], str(py.with_name("pythonw.exe")))

    def test_eski_klasorden_acilir(self):
        py = mask_kur(self.yerel, ESKI)
        self.assertEqual(kisayol.uyap_ekran(), 0)
        self.assertEqual(self.acilan[0][0], str(py.with_name("pythonw.exe")))

    def test_hicbiri_yoksa_mesaj_verir_cokmez(self):
        cikti = io.StringIO()
        with redirect_stdout(cikti), mock.patch.object(ortak, "dil", lambda: "tr"):
            self.assertEqual(kisayol.uyap_ekran(), 1)
        self.assertIn("UYAP Dashboard yok", cikti.getvalue())
        self.assertIn("ArthurMask gerekir", cikti.getvalue())
        self.assertEqual(self.acilan, [])


class BekciKayitTesti(unittest.TestCase):
    """Bekçi ArthurMask'i kurunca kayıtlar hemen yenilenir (kur --kaydet); beklerken ya da kurulum hatasında yenilenmez."""

    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory()
        self.addCleanup(self.gecici.cleanup)
        veri = Path(self.gecici.name) / "veri"
        (veri / "indirilen").mkdir(parents=True)
        self.exe = veri / "indirilen" / "ArthurMask-Kurulum-1.6.0.exe"
        self.exe.write_bytes(b"deneme kurulum dosyasi")
        self.durum = {"kurulu": "1.5.0", "asistan": False, "kod": 0}
        self.kurulumlar, self.kayitlar = [], []

        def kurulum(komut, **_):
            self.kurulumlar.append(komut)
            if self.durum["kod"] == 0:
                self.durum["kurulu"] = "1.6.0"
            return subprocess.CompletedProcess(komut, self.durum["kod"])

        for y in (mock.patch.object(ortak, "VERI", veri), mock.patch.object(ortak, "MAC", False),
                  mock.patch.object(ortak, "AL", Path(__file__)),
                  mock.patch.object(ortak, "mask_surumu", lambda: self.durum["kurulu"]),
                  mock.patch.object(ortak, "asistan_calisiyor", lambda: self.durum["asistan"]),
                  mock.patch.object(ortak, "mask_calisiyor", lambda: False),
                  mock.patch.object(guncelle.subprocess, "run", kurulum),
                  mock.patch.object(guncelle, "_claude_kaydet", lambda guncellendi=False: self.kayitlar.append(guncellendi)),
                  # T047 (#134) kurulumdan sonra kısayol eşitler: bu testte gerçek masaüstüne dokunulmasın
                  mock.patch.object(guncelle, "_mask_kurulumundan_sonra", lambda s: None, create=True)):
            y.start()
            self.addCleanup(y.stop)
        guncelle._bekleyen_yol().write_text(json.dumps({
            "surum": "1.6.0", "sha256": hashlib.sha256(self.exe.read_bytes()).hexdigest(), "dosya": self.exe.name}),
            encoding="utf-8")
        self.veri = veri

    def gunluk(self) -> str:
        yol = self.veri / "gunluk" / "guncelle.log"
        return yol.read_text(encoding="utf-8") if yol.exists() else ""

    def test_kurunca_kayitlar_yenilenir(self):
        self.durum["asistan"] = True
        with mock.patch.object(guncelle.time, "sleep", lambda s: self.durum.update(asistan=False)):
            self.assertEqual(guncelle.mask_bekci(sure=60, aralik=0), "mask: 1.6.0 kuruldu")
        self.assertEqual(len(self.kurulumlar), 1)
        self.assertEqual(self.kayitlar, [False], "kurulumdan sonra bir kez, kısayolları yeniden yazmadan")
        self.assertIn("Claude ve ChatGPT kayıtları yenilendi", self.gunluk())

    def test_kurulum_hatasinda_yenilenmez(self):
        self.durum["kod"] = 5
        self.assertTrue(guncelle.mask_bekci(sure=60, aralik=0).startswith("hata: "))
        self.assertEqual(self.kayitlar, [])

    def test_sure_dolunca_yenilenmez(self):
        self.durum["asistan"] = True
        guncelle.mask_bekci(sure=0.1, aralik=0.02)
        self.assertEqual((self.kurulumlar, self.kayitlar), ([], []))

    def test_kayit_hatasi_bekciyi_dusurmez(self):
        with mock.patch.object(guncelle, "_claude_kaydet", side_effect=subprocess.TimeoutExpired("kur", 180)):
            self.assertEqual(guncelle.mask_bekci(sure=60, aralik=0), "mask: 1.6.0 kuruldu")
        self.assertIn("kayıtları yenilenemedi", self.gunluk())
        self.assertFalse((self.veri / "mask-bekci.kilit").exists())

    def test_kayit_adimi_kur_kaydet_calistirir(self):
        """_claude_kaydet'in çalıştırdığı komut: etkin sürümün al.py'si ile kur --kaydet (asistan_kayitlari)."""
        cagri = []
        with mock.patch.object(ortak, "python_yolu", lambda pencereli=False: Path(__file__)), \
                mock.patch.object(guncelle.subprocess, "run", lambda k, **_: cagri.append([str(x) for x in k])):
            GERCEK_CLAUDE_KAYDET()
        self.assertEqual(cagri, [[str(Path(__file__)), "-B", str(Path(__file__)), "kur", "--kaydet", "--kisayol-esitle"]])


@SADECE_WINDOWS
class YenidenKayitTesti(unittest.TestCase):
    """Uçtan uca (geçici klasörde): ArthurMask eski klasördeyken kayıtlı; bekçi yeni sürümü kurar, ArthurMask yeni
    klasöre taşınıp eskiyi siler; bekçinin kayıt adımı UYAP'ı (bütün Claude ayar dosyalarında) ve ChatGPT'deki
    ArthurMask ile UYAP girdilerini yeni klasörün Python'una yazar. Claude'daki arthur-mask girdisi olduğu gibi kalır."""

    BEKCI = r"""
import hashlib, shutil, sys, json, os
from pathlib import Path
import guncelle, kur, ortak
yerel = Path(os.environ["LOCALAPPDATA"]) / "Programs"
def tasiyan_kurulum(exe, surum, kurulu):          # ArthurMask 1.6.0 kurulumu: yeni klasöre kurar, eskiyi siler
    (yerel / "ArthurMask" / "runtime").mkdir(parents=True)
    for ad in ("python.exe", "pythonw.exe"):
        (yerel / "ArthurMask" / "runtime" / ad).write_bytes(b"")
    shutil.rmtree(yerel / "Arthur Mask")
    exe.unlink()
    return f"mask: {surum} kuruldu"
guncelle._mask_kurulumu_calistir = tasiyan_kurulum
guncelle._claude_kaydet = lambda guncellendi=False: kur.asistan_kayitlari(["claude", "chatgpt"])  # = kur --kaydet
ortak.asistan_calisiyor = lambda: False
ortak.mask_calisiyor = lambda: False
ortak.mask_surumu = lambda: "1.5.0"
exe = ortak.VERI / "indirilen" / "ArthurMask-Kurulum-1.6.0.exe"
exe.parent.mkdir(parents=True, exist_ok=True)
exe.write_bytes(b"kurulum")
guncelle._bekleyen_yol().write_text(json.dumps({"surum": "1.6.0", "dosya": exe.name,
                                                "sha256": hashlib.sha256(b"kurulum").hexdigest()}), encoding="utf-8")
print(json.dumps(guncelle.mask_bekci(sure=30, aralik=0)))
"""

    def calistir(self, t, kod):
        tam = f"import sys, json; sys.path.insert(0, r'{t / 'kok'}/surumler/0.0.1/istemci'); {kod}"
        env = {**ENV, "APPDATA": str(t / "Roaming"), "LOCALAPPDATA": str(t / "Local"), "USERPROFILE": str(t / "ev"),
               "HOME": str(t / "ev"), "CODEX_HOME": str(t / "codex"), "ARTHURLEGAL_PROJE_KOKU": str(t / "projeler")}
        r = subprocess.run([sys.executable, "-c", tam], env=env, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout.strip().splitlines()[-1])

    def test_bekci_kurunca_yollar_yeni_klasore_yazilir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            uyap = t / "kok" / "surumler" / "0.0.1" / "uyap"
            uyap.mkdir()
            for ad in ("server.py", "ekran.py"):
                (uyap / ad).write_text("", encoding="utf-8")
            yerel = t / "Local"
            # Claude Desktop'ın üç aday ayar dosyası: klasik, Microsoft Store (MSIX), Claude-Data
            ayarlar = [t / "Roaming" / "Claude",
                       yerel / "Packages" / "Claude_abc" / "LocalCache" / "Roaming" / "Claude",
                       yerel / "Claude-Data" / "claude_xyz"]
            mask_girdisi = {"command": str(yerel / "Programs" / ESKI / "runtime" / "python.exe"), "args": ["kendi"]}
            for a in ayarlar:
                a.mkdir(parents=True)
                (a / "claude_desktop_config.json").write_text(json.dumps({"mcpServers": {"arthur-mask": mask_girdisi}}),
                                                              encoding="utf-8")
            eski = mask_kur(yerel, ESKI)
            self.calistir(t, "import kur; print(json.dumps(kur.asistan_kayitlari(['claude', 'chatgpt'])))")
            for a in ayarlar:
                s = json.loads((a / "claude_desktop_config.json").read_text(encoding="utf-8"))["mcpServers"]
                self.assertEqual(s["arthur-uyap"]["command"], str(eski), a)
            codex = tomllib.loads((t / "codex" / "config.toml").read_text(encoding="utf-8"))["mcp_servers"]
            self.assertEqual((codex["arthur-mask"]["command"], codex["arthur-uyap"]["command"]), (str(eski), str(eski)))

            self.assertEqual(self.calistir(t, self.BEKCI), "mask: 1.6.0 kuruldu")
            yeni = yerel / "Programs" / YENI / "runtime" / "python.exe"
            self.assertFalse(eski.exists(), "sahte ArthurMask kurulumu eski klasörü sildi")
            for a in ayarlar:
                s = json.loads((a / "claude_desktop_config.json").read_text(encoding="utf-8"))["mcpServers"]
                self.assertEqual(s["arthur-uyap"]["command"], str(yeni), a)
                self.assertEqual(s["arthur-mask"], mask_girdisi, "arthur-mask girdisini ArthurMask kendisi yazar")
            codex = tomllib.loads((t / "codex" / "config.toml").read_text(encoding="utf-8"))["mcp_servers"]
            self.assertEqual((codex["arthur-mask"]["command"], codex["arthur-uyap"]["command"]), (str(yeni), str(yeni)))
            self.assertIn("kayıtları yenilendi", (t / "kok" / "veri" / "gunluk" / "guncelle.log").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
