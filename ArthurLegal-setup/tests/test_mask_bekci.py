"""T027: bekleyen ArthurMask kurulumu ve bekçisi (Windows).

Açık asistan ya da açık ArthurMask varken kurulum yapılmaz; dosya imzalı manifestteki özetiyle bekleyen olarak yazılır,
bekçi kapanınca özeti yeniden doğrulayıp kurar. Bekçi tek örnektir, süre sınırı vardır, hiçbir uygulamayı kapatmaz ve
Claude Desktop'un iş nesnesinden (job) kopuk başlar: iş kapanınca (asistan kapanınca) yaşamaya devam eder.

    python -m unittest tests.test_mask_bekci
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

GERCEK_RUN = subprocess.run

BURASI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BURASI / "istemci"))
import guncelle  # noqa: E402
import ortak  # noqa: E402


class _Kurulum:
    """Sahte ArthurMask kurulumu: çağrıları sayar, kurulu sürümü ilerletir."""

    def __init__(self, durum):
        self.cagri = []
        self.durum = durum

    def __call__(self, komut, **_):
        self.cagri.append(komut)
        self.durum["kurulu"] = self.durum["yeni"]
        return subprocess.CompletedProcess(komut, 0)


class BekleyenKurulumTesti(unittest.TestCase):
    def setUp(self):
        self.gecici = tempfile.TemporaryDirectory()
        veri = Path(self.gecici.name) / "veri"
        (veri / "indirilen").mkdir(parents=True)
        self.exe = veri / "indirilen" / "ArthurMask-Kurulum-1.4.2.exe"
        self.exe.write_bytes(b"deneme kurulum dosyasi")
        self.sha = hashlib.sha256(self.exe.read_bytes()).hexdigest()
        self.durum = {"kurulu": "1.4.1", "yeni": "1.4.2", "asistan": False, "mask": False}
        self.kurulum = _Kurulum(self.durum)
        # Kurulumdan sonra kısayol eşitlenir (T047): gerçek masaüstüne ve Başlat menüsüne dokunulmasın.
        ev = Path(self.gecici.name) / "ev"
        self.masa = ev / "Desktop"
        self.menu = ev / "AppData" / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs"
        self.masa.mkdir(parents=True)
        self.menu.mkdir(parents=True)
        yamalar = [
            mock.patch.dict("os.environ", {"USERPROFILE": str(ev), "APPDATA": str(ev / "AppData" / "Roaming")}),
            mock.patch.object(ortak, "mask_python", lambda: Path(__file__)),   # ArthurMask kurulu sayılır
            mock.patch.object(ortak, "VERI", veri),
            mock.patch.object(ortak, "MAC", False),
            mock.patch.object(ortak, "AL", Path(__file__)),   # kurulu sayılır
            mock.patch.object(ortak, "mask_surumu", lambda: self.durum["kurulu"]),
            mock.patch.object(ortak, "asistan_calisiyor", lambda: self.durum["asistan"]),
            mock.patch.object(ortak, "mask_calisiyor", lambda: self.durum["mask"]),
            mock.patch.object(guncelle.subprocess, "run", self.kurulum),
        ]
        for y in yamalar:
            y.start()
            self.addCleanup(y.stop)
        self.veri = veri

    def tearDown(self):
        self.gecici.cleanup()

    def bekleyen(self, sha=None, ad=None):
        guncelle._bekleyen_yol().write_text(json.dumps({"surum": "1.4.2", "sha256": sha or self.sha,
                                                        "dosya": ad or self.exe.name}), encoding="utf-8")

    def gunluk(self) -> str:
        yol = self.veri / "gunluk" / "guncelle.log"
        return yol.read_text(encoding="utf-8") if yol.exists() else ""

    def test_asistan_aciksa_bekler_hicbir_sey_kapatmaz(self):
        self.bekleyen()
        self.durum["asistan"] = True
        self.assertEqual(guncelle.bekleyen_mask_kur(), "")
        self.assertEqual(self.kurulum.cagri, [], "kurulum çalışmaz, uygulama kapatılmaz")
        self.assertTrue(guncelle._bekleyen_yol().exists())

    def test_arthurmask_aciksa_bekler(self):
        self.bekleyen()
        self.durum["mask"] = True
        self.assertEqual(guncelle.bekleyen_mask_kur(), "")
        self.assertEqual(self.kurulum.cagri, [])

    def test_hepsi_kapaliysa_ozet_dogrulanip_kurulur(self):
        self.bekleyen()
        self.assertEqual(guncelle.bekleyen_mask_kur(), "mask: 1.4.2 kuruldu")
        self.assertEqual(len(self.kurulum.cagri), 1)
        self.assertEqual(self.kurulum.cagri[0][0], str(self.exe))
        self.assertIn("/VERYSILENT", self.kurulum.cagri[0])
        self.assertFalse(guncelle._bekleyen_yol().exists(), "durum dosyası kurulumdan sonra kalmaz")
        self.assertFalse(self.exe.exists())
        self.assertIn("ArthurMask 1.4.1 -> 1.4.2", self.gunluk())

    def test_bekci_kurulumundan_sonra_masaustu_simgesi_surumlu(self):
        """T047 F1: ArthurMask'in kurulumu masaüstüne sürümsüz "ArthurMask" koyar ve önceki sürümlü simge kalırdı.
        Kurulumdan sonra ArthurLegal kurulumunun verdiği ad: "ArthurMask <sürüm>", eskiler silinir. Başlat menüsü
        (T050, karar A23): 1.5.0 ve öncesinin sürümsüz "ArthurMask" kısayolu kurulu sürümün adına çevrilir, masaüstü
        kopyasının kaynağı odur; sürümsüz Başlat menüsü kısayolu kalmaz."""
        (self.menu / "ArthurMask.lnk").write_bytes(b"menu kisayolu 1.4.2")
        (self.masa / "ArthurMask.lnk").write_bytes(b"sursumsuz")
        (self.masa / "ArthurMask 1.4.1.lnk").write_bytes(b"eski")
        (self.masa / "Baska.lnk").write_bytes(b"baska")
        self.bekleyen()
        self.assertEqual(guncelle.bekleyen_mask_kur(), "mask: 1.4.2 kuruldu")
        self.assertEqual(sorted(p.name for p in self.masa.iterdir()), ["ArthurMask 1.4.2.lnk", "Baska.lnk"])
        self.assertEqual((self.masa / "ArthurMask 1.4.2.lnk").read_bytes(), b"menu kisayolu 1.4.2")
        self.assertEqual(sorted(p.name for p in self.menu.iterdir()), ["ArthurMask 1.4.2.lnk"])
        self.assertEqual((self.menu / "ArthurMask 1.4.2.lnk").read_bytes(), b"menu kisayolu 1.4.2")

    def test_bekci_kurulumundan_sonra_surumlu_menu_kisayolu_kaynak_olur(self):
        """T047 F1 ile T050: ArthurMask 1.5.1 ve sonrası Başlat menüsüne kendisi "ArthurMask <sürüm>" yazar (T049).
        Bekçi kurulumundan sonra o kısayol olduğu gibi kalır, önceki sürümün menü kısayolu silinir ve masaüstü
        simgesi onun kopyasıdır."""
        (self.menu / "ArthurMask 1.4.2.lnk").write_bytes(b"menu kisayolu 1.4.2")
        (self.menu / "ArthurMask 1.4.1.lnk").write_bytes(b"eski menu")
        (self.masa / "ArthurMask 1.4.1.lnk").write_bytes(b"eski")
        self.bekleyen()
        self.assertEqual(guncelle.bekleyen_mask_kur(), "mask: 1.4.2 kuruldu")
        self.assertEqual(sorted(p.name for p in self.masa.iterdir()), ["ArthurMask 1.4.2.lnk"])
        self.assertEqual((self.masa / "ArthurMask 1.4.2.lnk").read_bytes(), b"menu kisayolu 1.4.2")
        self.assertEqual(sorted(p.name for p in self.menu.iterdir()), ["ArthurMask 1.4.2.lnk"])
        self.assertEqual((self.menu / "ArthurMask 1.4.2.lnk").read_bytes(), b"menu kisayolu 1.4.2")

    def test_basarili_kurulumdan_sonra_eski_kurulum_dosyalari_silinir(self):
        """T047 F4: kurulan ve daha eski ArthurMask kurulum dosyaları (yarım indirmeler dahil) silinir; daha yeni
        sürümün dosyası ve başka dosyalar kalır."""
        indirilen = self.veri / "indirilen"
        for ad in ("ArthurMask-Kurulum-1.1.1.exe", "ArthurMask-Kurulum-1.4.0.exe", "ArthurMask-Kurulum-1.4.1.exe.part",
                   "ArthurMask-Kurulum-1.5.0.exe", "ArthurLegal-paket.zip"):
            (indirilen / ad).write_bytes(b"x")
        self.bekleyen()
        self.assertEqual(guncelle.bekleyen_mask_kur(), "mask: 1.4.2 kuruldu")
        self.assertEqual(sorted(p.name for p in indirilen.iterdir()),
                         ["ArthurLegal-paket.zip", "ArthurMask-Kurulum-1.5.0.exe"])
        self.assertIn("eski ArthurMask kurulum dosyaları silindi", self.gunluk())

    def test_kurulum_basarisizsa_hicbir_sey_silinmez(self):
        indirilen = self.veri / "indirilen"
        (indirilen / "ArthurMask-Kurulum-1.4.0.exe").write_bytes(b"x")
        (self.masa / "ArthurMask 1.4.1.lnk").write_bytes(b"eski")
        self.bekleyen()
        hatali = lambda komut, **_: subprocess.CompletedProcess(komut, 1)  # noqa: E731
        with mock.patch.object(guncelle.subprocess, "run", hatali):
            with self.assertRaises(guncelle.GuncellemeHatasi):
                guncelle.bekleyen_mask_kur()
        self.assertEqual(sorted(p.name for p in indirilen.iterdir()),
                         ["ArthurMask-Kurulum-1.4.0.exe", "ArthurMask-Kurulum-1.4.2.exe"])
        self.assertEqual(sorted(p.name for p in self.masa.iterdir()), ["ArthurMask 1.4.1.lnk"])
        self.assertTrue(guncelle._bekleyen_yol().exists(), "başarısız kurulumda bekleyen kayıt kalır")

    def test_ozet_uyusmazsa_calistirilmaz(self):
        self.bekleyen(sha="0" * 64)
        self.assertIn("özeti uyuşmadı", guncelle.bekleyen_mask_kur())
        self.assertEqual(self.kurulum.cagri, [])
        self.assertFalse(self.exe.exists())
        self.assertFalse(guncelle._bekleyen_yol().exists())

    def test_indirilen_klasoru_disindaki_dosya_reddedilir(self):
        for ad in ("..\\..\\baska.exe", "baska.exe"):
            self.bekleyen(ad=ad)
            self.assertEqual(guncelle.bekleyen_mask_kur(), "")
        self.assertEqual(self.kurulum.cagri, [])

    def test_zaten_kuruluysa_temizler(self):
        self.bekleyen()
        self.durum["kurulu"] = "1.4.2"
        self.assertEqual(guncelle.bekleyen_mask_kur(), "mask: güncel (1.4.2)")
        self.assertEqual(self.kurulum.cagri, [])
        self.assertFalse(self.exe.exists())

    def test_bekci_kapaninca_kurar_ve_gunluge_yazar(self):
        self.bekleyen()
        self.durum["asistan"] = True
        kapat = mock.patch.object(guncelle.time, "sleep", lambda s: self.durum.update(asistan=False))
        with kapat:
            self.assertEqual(guncelle.mask_bekci(sure=60, aralik=0), "mask: 1.4.2 kuruldu")
        g = self.gunluk()
        self.assertIn("ArthurMask bekçisi başladı", g)
        self.assertIn("ArthurMask bekçisi bitti: mask: 1.4.2 kuruldu", g)
        self.assertFalse((self.veri / "mask-bekci.kilit").exists())

    def test_bekci_sure_sinirinda_vazgecer(self):
        self.bekleyen()
        self.durum["asistan"] = True
        bas = time.time()
        son = guncelle.mask_bekci(sure=0.3, aralik=0.05)
        self.assertLess(time.time() - bas, 5)
        self.assertTrue(son.startswith("süre doldu"))
        self.assertEqual(self.kurulum.cagri, [])
        self.assertTrue(guncelle._bekleyen_yol().exists(), "bir sonraki denetim yeniden dener")
        self.assertIn("ArthurMask bekçisi bitti: süre doldu", self.gunluk())

    def test_bekci_tek_ornek(self):
        kilit = self.veri / "mask-bekci.kilit"
        kilit.write_text(json.dumps({"pid": 1234, "baslangic": 1000.0}), encoding="utf-8")
        canli = ("pythonw.exe -B al.py guncelle --mask-bekle", 1001.0)
        with mock.patch.object(guncelle, "_bekci_sureci", return_value=canli), \
                mock.patch.object(guncelle.sys, "platform", "win32"):
            self.assertEqual(guncelle.mask_bekci(sure=60, aralik=0), "bekçi zaten çalışıyor")
            with mock.patch.object(ortak, "isten_kopuk_baslat") as basla:
                self.assertFalse(guncelle.bekci_baslat())
                basla.assert_not_called()
        self.assertTrue(kilit.exists())

    def test_olmus_bekcinin_kilidi_bayattir(self):
        """Bekçi asistanın iş nesnesiyle ya da Görev Yöneticisi'nden öldürüldüyse kilit 13 saat beklemez (T027 r2)."""
        kilit = self.veri / "mask-bekci.kilit"
        for surec, neden in ((None, "süreç yok"), (("notepad.exe", 1001.0), "numara başka sürece geçmiş"),
                             (("pythonw.exe al.py guncelle --mask-bekle", 9999.0), "başlama zamanı tutmuyor")):
            kilit.write_text(json.dumps({"pid": 1234, "baslangic": 1000.0}), encoding="utf-8")
            with mock.patch.object(guncelle, "_bekci_sureci", return_value=surec), \
                    mock.patch.object(guncelle.sys, "platform", "win32"), \
                    mock.patch.object(ortak, "isten_kopuk_baslat", return_value=True) as basla:
                self.assertFalse(guncelle.bekci_canli(kilit), neden)
                self.assertTrue(guncelle.bekci_baslat(), neden)
                basla.assert_called_once()
            self.assertFalse(kilit.exists(), neden)
        self.assertIn("kilidi bayattı", self.gunluk())

    @unittest.skipUnless(sys.platform == "win32", "Windows süreç bilgisi")
    def test_gercek_surec_oldurulunce_kilit_bayat(self):
        """Gerçek süreçle: komut satırında --mask-bekle olan bir süreç bekçi gibi kilidi tutar; öldürülünce bayattır."""
        kilit = self.veri / "mask-bekci.kilit"
        p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)", "--mask-bekle"],
                             creationflags=ortak.PENCERESIZ)
        try:
            kilit.write_text(json.dumps({"pid": p.pid, "baslangic": time.time()}), encoding="utf-8")
            with mock.patch.object(guncelle.subprocess, "run", GERCEK_RUN):
                self.assertTrue(guncelle.bekci_canli(kilit), "çalışan bekçi canlı")
                p.kill()
                p.wait(timeout=10)
                self.assertFalse(guncelle.bekci_canli(kilit), "öldürülen bekçinin kilidi bayat")
        finally:
            if p.poll() is None:
                p.kill()

    def test_kaldirmada_bekleyen_silinir_baska_surece_dokunulmaz(self):
        self.bekleyen()
        (self.veri / "mask-bekci.kilit").write_text(str(4), encoding="utf-8")   # 4: Windows System süreci, bekçi değil
        with mock.patch.object(guncelle.subprocess, "run", wraps=GERCEK_RUN) as calis:
            self.assertEqual(guncelle.bekci_durdur(), "bekçi yok")
        if sys.platform == "win32":
            self.assertFalse([c for c in calis.call_args_list if c[0][0][0] == "taskkill"],
                             "yalnız komut satırı bekçi olan süreç durdurulur")
        self.assertFalse(guncelle._bekleyen_yol().exists())
        self.assertFalse((self.veri / "mask-bekci.kilit").exists())

    def test_bekci_kaldirilinca_kurmaz(self):
        self.bekleyen()
        with mock.patch.object(ortak, "AL", self.veri / "yok" / "al.py"):
            self.assertEqual(guncelle.mask_bekci(sure=60, aralik=0), "bekleyen kurulum yok")
        self.assertEqual(self.kurulum.cagri, [])

    def test_mask_guncelle_aciksa_bekleyen_yazar_ve_bekci_baslatir(self):
        manifest = {"mask": {"surum": "1.4.2", "sha256": self.sha, "url": "https://example.invalid/x.exe"}}
        self.durum["asistan"] = True
        with mock.patch.object(ortak, "akilli_denetim_acik", lambda: False), \
                mock.patch.object(ortak, "asistan_anahtari", lambda: "ikisi"), \
                mock.patch.object(ortak, "isten_kopuk_baslat", return_value=True) as basla:
            sonuc = guncelle.mask_guncelle(manifest)
        self.assertEqual(sonuc, "mask: indirildi, Claude Desktop ve ChatGPT kapanınca kurulacak")
        self.assertEqual(json.loads(guncelle._bekleyen_yol().read_text(encoding="utf-8")),
                         {"surum": "1.4.2", "sha256": self.sha, "dosya": self.exe.name})
        basla.assert_called_once()
        self.assertEqual([str(a) for a in basla.call_args[0][0][-2:]], ["guncelle", "--mask-bekle"])
        self.assertEqual(self.kurulum.cagri, [])

    def test_calistirma_once_bekleyen_dosyayi_dener_agsiz(self):
        """Oturum açılışında ağ yoksa da (manifest gelmez) bekleyen dosya kurulur."""
        self.bekleyen()
        with mock.patch.object(guncelle, "manifest_getir", side_effect=OSError("ağ yok")), \
                mock.patch.object(guncelle, "_claude_kaydet"), mock.patch.object(guncelle, "eski_surumleri_sil"), \
                mock.patch.dict("os.environ", {"ARTHURLEGAL_SAYIM": "0"}):  # T107: gerçek siteye sayım gitmesin
            guncelle.main(["--sessiz"])
        self.assertEqual(len(self.kurulum.cagri), 1)
        self.assertIn("mask: 1.4.2 kuruldu", json.loads((self.veri / "durum.json").read_text(encoding="utf-8"))["son_sonuc"])


@unittest.skipUnless(sys.platform == "win32", "Windows iş nesnesi")
class IsNesnesiTesti(unittest.TestCase):
    """Bekçi Claude Desktop'un iş nesnesinden kopuk başlar: iş kapanınca (KILL_ON_JOB_CLOSE) ebeveyn ölür, bekçi yaşar.
    Karşılaştırma: koparmaya izin vermeyen işte (Claude Desktop'un koparmaya izin vermediği durum) bekçi de ölür."""

    def calistir(self, koparmaya_izin: bool) -> bool:
        import ctypes
        from ctypes import wintypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.CreateJobObjectW.restype = wintypes.HANDLE
        k32.OpenProcess.restype = wintypes.HANDLE

        class Temel(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                        ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                        ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                        ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                        ("SchedulingClass", wintypes.DWORD)]

        class Sayac(ctypes.Structure):
            _fields_ = [(a, ctypes.c_uint64) for a in ("R", "W", "O", "RT", "WT", "OT")]

        class Genis(ctypes.Structure):
            _fields_ = [("Temel", Temel), ("IoInfo", Sayac), ("ProcessMemoryLimit", ctypes.c_size_t),
                        ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                        ("PeakJobMemoryUsed", ctypes.c_size_t)]

        is_ = k32.CreateJobObjectW(None, None)
        bilgi = Genis()
        bilgi.Temel.LimitFlags = 0x2000 | (0x800 if koparmaya_izin else 0)  # KILL_ON_JOB_CLOSE | BREAKAWAY_OK
        self.assertTrue(k32.SetInformationJobObject(is_, 9, ctypes.byref(bilgi), ctypes.sizeof(bilgi)))
        isaret = Path(tempfile.mkdtemp()) / "yasiyor.txt"
        # Bekçi yerine 6 saniye sonra işaret dosyası yazan bir süreç; ebeveyn onu ortak.isten_kopuk_baslat ile başlatır.
        cocuk = f"import time, pathlib; time.sleep(6); pathlib.Path(r'{isaret}').write_text('evet')"
        ebeveyn = ("import sys; sys.path.insert(0, r'%s'); import ortak; sys.stdin.readline(); "
                   "ortak.isten_kopuk_baslat([sys.executable, '-c', %r]); print('basladi', flush=True); "
                   "import time; time.sleep(60)") % (BURASI / "istemci", cocuk)
        p = subprocess.Popen([sys.executable, "-c", ebeveyn], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        try:
            tutamak = k32.OpenProcess(0x1F0FFF, False, p.pid)
            self.assertTrue(k32.AssignProcessToJobObject(is_, tutamak))
            p.stdin.write("basla\n")
            p.stdin.flush()
            self.assertEqual(p.stdout.readline().strip(), "basladi")
            k32.CloseHandle(is_)          # Claude Desktop kapandı: iş nesnesi kapanır, içindekiler öldürülür
            p.wait(timeout=10)
            k32.CloseHandle(tutamak)
            time.sleep(8)
            return isaret.exists()
        finally:
            if p.poll() is None:
                p.kill()
            p.stdin.close()
            p.stdout.close()

    def test_bekci_asistan_kapaninca_yasar(self):
        self.assertTrue(self.calistir(koparmaya_izin=True), "iş kapandıktan sonra kopuk süreç işini bitirdi")

    def test_koparma_yasaksa_kopuk_degil(self):
        self.assertFalse(self.calistir(koparmaya_izin=False), "karşılaştırma: koparılamayan süreç işle birlikte öldü")


if __name__ == "__main__":
    unittest.main()
