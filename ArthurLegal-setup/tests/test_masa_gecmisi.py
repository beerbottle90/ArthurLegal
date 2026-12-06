"""Masa geçmişi kaldırmaya dayanıklı (T078, A85): ölçülmüş test kalemleri.

06.12.2026 sabahı kaldırma, Ertuğ'un bütün masa geçmişini sildi: geçmiş kurulum klasöründeydi (veri/masa-gecmisi),
kaldırıcı ({app} tümü, KALDIR.cmd rmdir) klasörle birlikte sildi. Bu dosya o olayın kalıcı testidir (18.11 kuralı):
    (a) geçmişin yeri kurulum kökünün altında değildir;
    (b) Windows kaldırıcısı ([UninstallDelete], [UninstallRun]), KALDIR.cmd ve macOS KALDIR.command geçmiş klasörünü
        kendiliğinden silmez; soru üç dilde, varsayılan cevap "kalsın", sessiz kaldırma sormaz;
    (c) eski yerden taşıma ve birleştirme, yarıda kalan taşıma dahil;
    (d) gerçek kurulumla kaldır ve yeniden kur denemesi Windows'ta elle yapılır (T077 geçiş provası); burada sunucu
        ve macOS kaldırma betiği geçici bir kurulumla gerçekten çalıştırılır.
Ağa çıkmaz; her şey geçici klasörde (ev klasörü dahil: HOME ve USERPROFILE sahte).

    python -m unittest discover -s tests
"""
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path, PureWindowsPath
from unittest import mock

BURASI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BURASI / "istemci"))
sys.path.insert(0, str(BURASI / "istemci" / "arayuz"))
sys.path.insert(0, str(Path(__file__).resolve().parent))   # test_istemci (doğrudan çalıştırınca da)
import al_arayuz  # noqa: E402
import kur  # noqa: E402
import mac  # noqa: E402
import ortak  # noqa: E402
from test_istemci import ENV, SahteUzak, sahte_kok, sunucu_baslat  # noqa: E402

ISS = BURASI / "kurulum" / "ArthurLegal.iss"
MACOS = sys.platform == "darwin"


def kayit_yaz(klasor: Path, baslik: str) -> str:
    """Masanın yazdığı biçimde bir kayıt (al_arayuz.Gecmis.kaydet); kimliği döner."""
    return al_arayuz.Gecmis(str(klasor)).kaydet({"ekran": "sohbet", "kategori": "claude", "tur": "cevap",
                                                 "baslik": baslik, "anlik": {"cevap": baslik + " cevabı"}})["id"]


def liste(klasor: Path) -> list:
    return [k["baslik"] for k in al_arayuz.Gecmis(str(klasor)).listele()["kayitlar"]]


class YerTesti(unittest.TestCase):
    """(a) Geçmiş kurulum kökünün altında değildir; Windows'ta AppData altında da değildir."""

    def test_gecmis_kurulum_kokunun_disinda(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            env = {**ENV, "ARTHURLEGAL_KOK": str(t / "kok"), "HOME": str(t / "ev"), "USERPROFILE": str(t / "ev")}
            kod = ("import json, ortak; print(json.dumps([str(ortak.MASA_GECMISI), str(ortak.ESKI_MASA_GECMISI), "
                   "str(ortak.KOK)]))")
            r = subprocess.run([sys.executable, "-B", "-c", kod], cwd=BURASI / "istemci", env=env, capture_output=True,
                               text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr)
            yeni, eski, kok = (Path(p) for p in json.loads(r.stdout))
            self.assertEqual(yeni, t / "ev" / ".arthurlegal" / "masa-gecmisi")
            self.assertFalse(yeni.is_relative_to(kok), "geçmiş kurulum klasörünün altında olmamalı")
            self.assertEqual(eski, kok / "veri" / "masa-gecmisi")
        # Bu bilgisayardaki gerçek değerler de aynı kurala uyar; Windows'ta AppData (MSIX yönlendirmesi) dışında.
        self.assertFalse(ortak.MASA_GECMISI.is_relative_to(ortak.KOK))
        self.assertNotIn("AppData", ortak.MASA_GECMISI.parts)
        self.assertEqual(ortak.MASA_GECMISI.parent, ortak.UYAP_VERI.parent, "UYAP verisinin yanında")

    def test_sinirlar_degismedi(self):
        self.assertEqual((al_arayuz.GECMIS_GUN, al_arayuz.GECMIS_AZAMI), (90, 2000))


class TasimaTesti(unittest.TestCase):
    """(c) Eski veri/masa-gecmisi'nden yeni yere kayıpsız taşıma ve birleştirme."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        t = Path(self._t.name)
        self.eski = t / "kok" / "veri" / "masa-gecmisi"
        self.yeni = t / "ev" / ".arthurlegal" / "masa-gecmisi"

    def tearDown(self):
        self._t.cleanup()

    def tasi(self):
        return ortak.masa_gecmisini_tasi(self.eski, self.yeni)

    def test_tasinacak_yoksa_hicbir_sey_yazilmaz(self):
        self.assertEqual(self.tasi(), {"tasinan": 0, "ayni": 0, "korunan": 0, "kalan": 0})
        self.assertFalse(self.yeni.exists())

    def test_tasir_dogrular_eskiyi_siler(self):
        for b in ("Kira artışı", "İhtarname", "Kıdem tazminatı"):
            kayit_yaz(self.eski, b)
        baytlar = {p.name: p.read_bytes() for p in self.eski.glob("2*.json")}
        self.assertEqual(self.tasi(), {"tasinan": 3, "ayni": 0, "korunan": 0, "kalan": 0})
        self.assertEqual(sorted(liste(self.yeni)), sorted(["Kira artışı", "İhtarname", "Kıdem tazminatı"]))
        self.assertEqual({p.name: p.read_bytes() for p in self.yeni.glob("2*.json")}, baytlar, "baytı baytına aynı")
        self.assertFalse(self.eski.exists(), "doğrulanan eski kayıtlar ve boş klasör silinir")
        g = al_arayuz.Gecmis(str(self.yeni))
        for ad in baytlar:
            self.assertEqual(g.getir(ad[:-5])["kayit"]["anlik"]["cevap"].endswith("cevabı"), True)
        self.assertEqual(self.tasi()["tasinan"], 0, "ikinci çağrı bir şey yapmaz")

    def test_yeni_yerdekiyle_birlesir_ayni_kimlik_iki_kez_yazilmaz(self):
        yeni_kimlik = kayit_yaz(self.yeni, "Yeni yerde yazılan")
        kayit_yaz(self.yeni, "Yeni yerde ikinci")
        kayit_yaz(self.eski, "Eski yerde")
        # Aynı kimlik iki yerde (ör. taşıma sürerken yazılan): yeni yerdeki kalır, iki kez listelenmez.
        kopya = json.loads((self.yeni / f"{yeni_kimlik}.json").read_text(encoding="utf-8"))
        kopya["baslik"] = "Eski yerdeki eski hâli"
        (self.eski / f"{yeni_kimlik}.json").write_text(json.dumps(kopya, ensure_ascii=False), encoding="utf-8")
        g = al_arayuz.Gecmis(str(self.eski))
        g._yaz("dizin.json", {"surum": 1, "kayitlar": [g._ozet(kopya)] + g._dizin()})
        self.assertEqual(self.tasi(), {"tasinan": 1, "ayni": 0, "korunan": 1, "kalan": 0})
        basliklar = liste(self.yeni)
        self.assertEqual(sorted(basliklar), sorted(["Yeni yerde yazılan", "Yeni yerde ikinci", "Eski yerde"]))
        dizin = json.loads((self.yeni / "dizin.json").read_text(encoding="utf-8"))["kayitlar"]
        kimlikler = [k["id"] for k in dizin]
        self.assertEqual(len(kimlikler), len(set(kimlikler)), "aynı kimlik iki kez yok")
        self.assertEqual(kimlikler, sorted(kimlikler, reverse=True), "en yeni önce")
        self.assertFalse(self.eski.exists())

    def test_yarida_kalan_tasima_yeniden_denenince_tamamlanir(self):
        for b in ("Bir", "İki", "Üç", "Dört"):
            kayit_yaz(self.eski, b)
        gercek = ortak._atomik_yaz
        sayac = {"n": 0}

        def ikinciden_sonra_kesil(yol, veri):
            if Path(yol).name != "dizin.json":
                sayac["n"] += 1
                if sayac["n"] > 2:
                    raise OSError("disk dolu (deneme)")
            gercek(yol, veri)

        with mock.patch.object(ortak, "_atomik_yaz", ikinciden_sonra_kesil):
            sonuc = self.tasi()
        self.assertEqual((sonuc["tasinan"], sonuc["kalan"]), (2, 2))
        self.assertEqual(len(list(self.eski.glob("2*.json"))), 2, "taşınamayan eski kayıt yerinde kalır")
        self.assertTrue((self.eski / "dizin.json").exists(), "eski dizin taşıma bitmeden silinmez")
        self.assertEqual(len(liste(self.yeni)), 2, "yeni yerin dizini yalnız taşınmış kayıtları gösterir")
        sonuc = self.tasi()
        self.assertEqual((sonuc["tasinan"], sonuc["kalan"]), (2, 0))
        self.assertEqual(sorted(liste(self.yeni)), sorted(["Bir", "İki", "Üç", "Dört"]))
        self.assertFalse(self.eski.exists())

    def test_silmeden_once_kesilen_tasima_kopyalari_cogaltmaz(self):
        """Süreç kopyaladıktan ve dizini yazdıktan sonra, eski kayıtları silmeden kesildi: tekrar çalışınca kayıt
        sayısı aynı kalır, eski yer temizlenir."""
        for b in ("Bir", "İki", "Üç"):
            kayit_yaz(self.eski, b)
        yedek = self.eski.parent / "yedek"
        shutil.copytree(self.eski, yedek)
        self.tasi()
        shutil.copytree(yedek, self.eski)   # silinmemiş gibi
        self.assertEqual(self.tasi(), {"tasinan": 0, "ayni": 3, "korunan": 0, "kalan": 0})
        self.assertEqual(len(liste(self.yeni)), 3)
        self.assertFalse(self.eski.exists())

    def test_dizin_yazilmadan_kesilen_tasima_tamamlanir(self):
        """Kayıtların bir kısmı kopyalandı, dizin yazılmadı (yeni yerde dizin yok): Gecmis kayıt dosyalarından kurar."""
        for b in ("Bir", "İki", "Üç"):
            kayit_yaz(self.eski, b)
        self.yeni.mkdir(parents=True)
        ilk = sorted(self.eski.glob("2*.json"))[0]
        shutil.copy2(ilk, self.yeni / ilk.name)
        self.assertEqual(self.tasi(), {"tasinan": 2, "ayni": 1, "korunan": 0, "kalan": 0})
        self.assertEqual(sorted(liste(self.yeni)), sorted(["Bir", "İki", "Üç"]))

    def test_kopya_dogrulanamazsa_eski_kayit_silinmez(self):
        kimlik = kayit_yaz(self.eski, "Doğrulanacak")
        with mock.patch.object(ortak, "_atomik_yaz", lambda yol, veri: Path(yol).write_bytes(veri[:-5])):
            self.assertEqual(self.tasi()["kalan"], 1)
        self.assertTrue((self.eski / f"{kimlik}.json").exists(), "yeni kopya doğrulanmadan eski silinmez")
        self.assertEqual(self.tasi(), {"tasinan": 1, "ayni": 0, "korunan": 0, "kalan": 0}, "bozuk kopya değiştirilir")
        self.assertEqual(liste(self.yeni), ["Doğrulanacak"])

    def test_eski_dizin_bozuksa_dosyalardan_kurulur(self):
        kayit_yaz(self.eski, "Bir")
        kayit_yaz(self.eski, "İki")
        (self.eski / "dizin.json").write_text("{bozuk", encoding="utf-8")
        kayit_yaz(self.yeni, "Yeni")
        self.tasi()
        self.assertFalse((self.yeni / "dizin.json").exists(), "eksik dizin yazılmaz; Gecmis dosyalardan kurar")
        self.assertEqual(sorted(liste(self.yeni)), sorted(["Bir", "İki", "Yeni"]))

    def test_ayni_yer_verilirse_dokunmaz(self):
        kayit_yaz(self.eski, "Bir")
        self.assertEqual(ortak.masa_gecmisini_tasi(self.eski, self.eski)["tasinan"], 0)
        self.assertEqual(liste(self.eski), ["Bir"])


class KaldirmaTesti(unittest.TestCase):
    """(b) Kaldırıcılar geçmiş klasörünü kendiliğinden silmez; soru üç dilde, varsayılan "kalsın"."""

    @classmethod
    def setUpClass(cls):
        cls.iss = ISS.read_bytes().decode("utf-8-sig")

    def bolum(self, ad):
        m = re.search(r"^\[" + re.escape(ad) + r"\]\n(.*?)(?=^\[)", self.iss, re.S | re.M)
        return [s for s in m.group(1).splitlines() if s.strip() and not s.lstrip().startswith(";")]

    def test_iss_uninstall_delete_yalniz_kurulum_klasoru(self):
        satirlar = self.bolum("UninstallDelete")
        self.assertTrue(satirlar)
        for s in satirlar:
            ad = re.search(r'Name:\s*"([^"]+)"', s).group(1)
            self.assertTrue(ad == "{app}" or ad.startswith("{app}\\"), s)
            self.assertNotRegex(s.lower(), r"arthurlegal\\masa|\.arthurlegal|masa-gecmisi|userprofile|\{%|\{%home")
        for s in self.bolum("UninstallRun"):
            self.assertNotIn("--gecmisi-sor", s, "gizli çalışan kur --kaldir konsolda soru sormaz")
            self.assertIn("kur --kaldir", s, "kaldırıcı kurulum klasörünü silmeden önce eski kayıtlar taşınır")

    def test_iss_soru_varsayilan_hayir_sessizde_sorulmaz(self):
        kod = self.iss[self.iss.index("procedure CurUninstallStepChanged"):]
        kod = kod[:kod.index("\nend;\n") + 6]
        self.assertIn("not UninstallSilent", kod)
        self.assertIn("MB_YESNO or MB_DEFBUTTON2, IDNO) = IDYES", kod, "varsayılan düğme ve bastırılmış cevap Hayır")
        self.assertIn("usPostUninstall) and GecmisiSil", kod, "yalnız Evet'te ve kaldırmanın sonunda")
        self.assertEqual(re.findall(r"DelTree\(([^,]+),", kod), ["GecmisKlasoru"], "yalnız geçmiş klasörü silinir")
        tanim = self.iss[self.iss.index("function GecmisKlasoru"):]
        self.assertIn("GetEnv('USERPROFILE')", tanim[:400])
        self.assertIn("'.arthurlegal\\masa-gecmisi'", tanim[:400])
        self.assertEqual(PureWindowsPath(".arthurlegal", "masa-gecmisi").parts, ortak.MASA_GECMISI.parts[-2:])

    def test_iss_sorusu_uc_dilde_ortakla_ayni(self):
        for d in ortak.DILLER:
            m = re.search(rf"^{d}\.GecmisSilinsinMi=(.+)$", self.iss, re.M)
            self.assertIsNotNone(m, d)
            beklenen = ortak.GECMIS_SORUSU[d].format(yol="%1").replace("\n", "%n")
            self.assertEqual(m.group(1), beklenen, d)

    def test_kaldir_cmd_yalniz_kurulum_klasorunu_siler_ve_sorar(self):
        metin = kur.kaldir_cmd_metni()
        metin.encode("ascii")
        self.assertIn("kur --kaldir --gecmisi-sor\r\n", metin)
        self.assertEqual(re.findall(r'rmdir /s /q "([^"]+)"', metin), ["%LOCALAPPDATA%\\Programs\\ArthurLegal"])
        self.assertNotIn("arthurlegal\\masa", metin.lower())
        self.assertNotIn("USERPROFILE", metin)

    def test_kaldir_cmd_konsol_sorusu(self):
        with tempfile.TemporaryDirectory() as t:
            ev = Path(t)
            gecmis = ev / ".arthurlegal" / "masa-gecmisi"
            uyap = ev / ".arthurlegal" / "uyap"
            for dil, cevaplar in (("tr", ("", "h", "hayır", "e")), ("en", ("", "n", "no", "yes")),
                                  ("az", ("", "x", "xeyr", "Bəli"))):
                for cevap in cevaplar:
                    with self.subTest(dil=dil, cevap=cevap):
                        kayit_yaz(gecmis, "Kayıt")
                        uyap.mkdir(parents=True, exist_ok=True)
                        yazilan = []
                        with mock.patch.object(ortak, "MASA_GECMISI", gecmis), \
                                mock.patch.object(ortak, "dil", return_value=dil), \
                                mock.patch.object(ortak, "gunluk"):
                            silindi = kur.gecmisi_sor(lambda istem: cevap, yazilan.append)
                        sil = cevap == cevaplar[-1]
                        self.assertEqual(silindi, sil)
                        self.assertEqual(gecmis.exists(), not sil, "yalnız açık evet siler; boş cevap kalır")
                        self.assertTrue(uyap.is_dir(), "yalnız masa geçmişi klasörü silinir")
                        self.assertIn(ortak.GECMIS_SORUSU[dil].splitlines()[0], yazilan[0])
                        self.assertIn(str(gecmis), yazilan[0])
            # Konsolu olmayan (gizli) çalıştırma sormaz, silmez.
            kayit_yaz(gecmis, "Kayıt")
            with mock.patch.object(ortak, "MASA_GECMISI", gecmis), mock.patch.object(sys, "stdin") as girdi:
                girdi.isatty.return_value = False
                self.assertFalse(kur.gecmisi_sor())
            self.assertTrue(gecmis.exists())

    def test_mac_betigi_gecmisi_yalniz_acik_silde_siler(self):
        from pathlib import PurePosixPath
        kok, gecmis = PurePosixPath("/Users/a b/Library/Application Support/ArthurLegal"), PurePosixPath("/Users/a b/.arthurlegal/masa-gecmisi")
        for d in ortak.DILLER:
            metin = mac.kaldirma_betigi(kok, "ArthurLegal", d, gecmis)
            kalsin, sil = ortak.GECMIS_DUGMELERI[d]
            self.assertIn(f"GECMIS='{gecmis}'\n", metin)
            self.assertIn(f'default button "{kalsin}"', metin, d)
            self.assertIn(ortak.GECMIS_SORUSU[d].splitlines()[0], metin)
            silen = [s for s in metin.splitlines() if "rm -rf" in s]
            self.assertEqual(silen, ['rm -rf "$KOK"', '[ "$GECMISI_SIL" = 1 ] && rm -rf "$GECMIS"'], d)
            self.assertLess(metin.index("kur --kaldir"), metin.index('rm -rf "$KOK"'), "önce eski kayıtlar taşınır")
            self.assertIn("GECMISI_SIL=0\n", metin)
            self.assertEqual(metin.count("GECMISI_SIL=1"), 1)

    @unittest.skipUnless(os.name == "posix", "sh: macOS ve Linux")
    def test_mac_kaldirma_betigi_gercekten_calisir(self):
        """KALDIR.command geçici bir kurulumda çalıştırılır (onay pencereleri sahte osascript'le cevaplanır): eski
        yerdeki kayıtlar taşınır, kurulum klasörü gider; "kalsın" ya da kapatılan pencerede geçmiş kalır, "sil"de
        yalnız geçmiş klasörü gider."""
        for gecmis_cevabi, kalmali in (("kalsin", True), ("", True), ("sil", False)):
            with self.subTest(cevap=gecmis_cevabi or "pencere kapatıldı"), tempfile.TemporaryDirectory() as t:
                t = Path(t)
                ev, kok = t / "ev", t / "kok"
                gecmis = ev / ".arthurlegal" / "masa-gecmisi"
                kayit_yaz(gecmis, "Yeni yerde")
                kayit_yaz(kok / "veri" / "masa-gecmisi", "3.6.0'dan kalan")
                (ev / ".arthurlegal" / "uyap").mkdir(parents=True)
                (kok / "runtime" / "bin").mkdir(parents=True)
                os.symlink(sys.executable, kok / "runtime" / "bin" / "python3")
                (kok / "bin").mkdir()
                # al.py yerine: kur.main, etkin sürüm yerine bu deponun istemcisinden; LaunchAgent'a dokunulmaz.
                (kok / "bin" / "al.py").write_text(
                    "import sys\n"
                    f"sys.path.insert(0, {str(BURASI / 'istemci')!r})\n"
                    "import kur\nkur.run_anahtari = lambda yaz: None\n"
                    "assert sys.argv[1] == 'kur'\nsys.exit(kur.main(sys.argv[2:]))\n", encoding="utf-8")
                kalsin, sil = ortak.GECMIS_DUGMELERI["tr"]
                sahte = t / "osascript"
                sahte.write_text(
                    "#!/bin/sh\n"
                    'case "$2" in\n'
                    '  *"Masa geçmişi de silinsin mi"*) printf "%s\\n" "$GECMIS_CEVABI" ;;\n'
                    '  *notification*) ;;\n'
                    '  *) echo "Kaldır" ;;\n'
                    "esac\n", encoding="utf-8")
                sahte.chmod(0o755)
                betik = mac.kaldirma_betigi(kok, "ArthurLegal", "tr", gecmis).replace("/usr/bin/osascript", str(sahte))
                env = {**ENV, "HOME": str(ev), "USERPROFILE": str(ev), "ARTHURLEGAL_KOK": str(kok),
                       "CODEX_HOME": str(t / "codex"), "ARTHURLEGAL_PROJE_KOKU": str(t / "projeler"),
                       "GECMIS_CEVABI": {"kalsin": kalsin, "sil": sil, "": ""}[gecmis_cevabi]}
                r = subprocess.run(["sh", "-c", betik], env=env, capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertFalse(kok.exists(), "kurulum klasörü silinir")
                self.assertTrue((ev / ".arthurlegal" / "uyap").is_dir(), "UYAP verisine dokunulmaz")
                self.assertEqual(gecmis.exists(), kalmali)
                if kalmali:
                    self.assertEqual(sorted(liste(gecmis)), sorted(["Yeni yerde", "3.6.0'dan kalan"]),
                                     "kurulum klasöründeki eski kayıt kaldırmadan önce taşındı")


class SunucuGecmisTesti(unittest.TestCase):
    """Yerel sunucu (Claude Desktop ve ChatGPT aynı sunucuyu çalıştırır): ilk açılışta eski kayıtları taşır, Geçmiş
    ekranı (al_gecmis listele) eskileri ve yeni yazılanı gösterir; kurulum klasörüne yazmaz."""

    def test_ilk_acilista_tasir_listeler_yeni_yere_yazar(self):
        uzak, url = sunucu_baslat(SahteUzak)
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            kok, ev = t / "kok", t / "ev"
            sahte_kok(kok, uzak=url + "/mcp")
            eski = kok / "veri" / "masa-gecmisi"
            kayit_yaz(eski, "Kira artışı (3.6.0)")
            kayit_yaz(eski, "İhtarname (3.6.0)")
            env = {**ENV, "HOME": str(ev), "USERPROFILE": str(ev)}
            surec = subprocess.Popen([sys.executable, "-B", str(kok / "bin" / "al.py"), "sunucu"], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, text=True, encoding="utf-8")
            kuyruk = queue.Queue()
            threading.Thread(target=lambda: [kuyruk.put(json.loads(s)) for s in surec.stdout], daemon=True).start()
            no = [0]

            def arac(ad, **arg):
                no[0] += 1
                surec.stdin.write(json.dumps({"jsonrpc": "2.0", "id": no[0], "method": "tools/call",
                                              "params": {"name": ad, "arguments": arg}}) + "\n")
                surec.stdin.flush()
                while True:
                    m = kuyruk.get(timeout=20)
                    if m.get("id") == no[0]:
                        return m["result"]
            try:
                listelenen = arac("al_gecmis", islem="listele")["structuredContent"]
                self.assertEqual(sorted(k["baslik"] for k in listelenen["kayitlar"]),
                                 ["Kira artışı (3.6.0)", "İhtarname (3.6.0)"])
                self.assertFalse(eski.exists(), "eski yer boşaldı")
                teslim = arac("al_masaya_yaz", soru="Tahliye taahhüdü?", cevap="TBK m. 352")["structuredContent"]
                kimlik = teslim["teslim"]["gecmis_id"]
                self.assertTrue((ev / ".arthurlegal" / "masa-gecmisi" / f"{kimlik}.json").is_file())
                self.assertEqual(arac("al_gecmis", islem="listele")["structuredContent"]["toplam"], 3)
                self.assertFalse((kok / "veri" / "masa-gecmisi").exists(), "kurulum klasörüne geçmiş yazılmaz")
            finally:
                surec.stdin.close()
                surec.wait(10)
                surec.stdout.close()
                surec.stderr.close()
                uzak.shutdown()
                uzak.server_close()
            # Kaldır ve yeniden kur: kurulum klasörü tümüyle silinir, yeni kurulumun sunucusu geçmişi aynen görür.
            shutil.rmtree(kok)
            sahte_kok(kok)
            r = subprocess.run([sys.executable, "-B", "-c",
                                "import json, arthurlegal_sunucu as s; "
                                "print(json.dumps(s.masa_gecmisi().listele()['toplam']))"],
                               cwd=kok / "surumler" / "0.0.1" / "istemci",
                               env={**env, "ARTHURLEGAL_KOK": str(kok)}, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout), 3)


if __name__ == "__main__":
    unittest.main()
