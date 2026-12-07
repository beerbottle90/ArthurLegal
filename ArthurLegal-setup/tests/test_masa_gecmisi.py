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
        # Windows çalışma kopyasında (git autocrlf) .iss CRLF ile gelir; desenler LF bekler.
        cls.iss = ISS.read_bytes().decode("utf-8-sig").replace("\r\n", "\n")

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
        for ad, metin in (("GecmisSilinsinMi", ortak.GECMIS_SORUSU), ("GecmisTasinamadi", ortak.GECMIS_TASINAMADI)):
            for d in ortak.DILLER:
                m = re.search(rf"^{d}\.{ad}=(.+)$", self.iss, re.M)
                self.assertIsNotNone(m, (ad, d))
                beklenen = metin[d].format(yol="%1").replace("\n", "%n")
                self.assertEqual(m.group(1), beklenen, (ad, d))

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
            self.assertEqual(silen, ['rm -rf "$KOK"', '[ "$GECMISI_SIL" = 1 ] && [ -n "$GECMIS" ] && rm -rf "$GECMIS"'], d)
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


class GuvenceTesti(unittest.TestCase):
    """QA r1 bulguları. F3: ev klasörü değişkeni boşsa (macOS HOME="", Windows USERPROFILE="") geçmişin yeri kök ya da
    göreli bir yol olmaz; taşıma hiçbir şey yazmadan güvenle başarısız olur. F4: taşımadan sonra kurulum klasöründe
    (veri/masa-gecmisi) kayıt kalırsa kaldırma hiçbir şey silmez: kur --kaldir ve kur --gecmisi-tasi 3 döner,
    KALDIR.cmd ve KALDIR.command kurulum klasörünü silmez, Inno kaldırıcısı InitializeUninstall'da durur."""

    def test_gecerli_ev(self):
        from pathlib import PurePosixPath
        for ham in ("", "/", "~", "~kimse", "goreli/ev"):
            self.assertIsNone(ortak.gecerli_ev(ham, PurePosixPath), ham)
        for ham in ("", "C:\\", "C:", ".", ".arthurlegal", "\\Users\\a", "~"):
            self.assertIsNone(ortak.gecerli_ev(ham, PureWindowsPath), ham)
        self.assertEqual(ortak.gecerli_ev("/Users/a b", PurePosixPath), PurePosixPath("/Users/a b"))
        self.assertEqual(ortak.gecerli_ev("C:\\Users\\a", PureWindowsPath), PureWindowsPath("C:\\Users\\a"))

    def test_bos_ev_degiskeninde_yer_yok(self):
        """Gerçek süreç: HOME ve USERPROFILE boş. macOS'ta Python bunu "/" yapar, Windows'ta boş dizge."""
        with tempfile.TemporaryDirectory() as t:
            env = {**ENV, "HOME": "", "USERPROFILE": "", "ARTHURLEGAL_KOK": t}
            r = subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, {str(BURASI / 'istemci')!r}); "
                                "import ortak; print(ortak.MASA_GECMISI)"],
                               env=env, capture_output=True, text=True, encoding="utf-8", cwd=t)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "None")

    def test_yer_yoksa_tasima_hicbir_sey_yazmaz(self):
        with tempfile.TemporaryDirectory() as t, mock.patch.object(ortak, "MASA_GECMISI", None):
            eski = Path(t) / "kok" / "veri" / "masa-gecmisi"
            kayit_yaz(eski, "Eski kayıt")
            once = sorted(os.listdir(eski))
            onceki_cwd = os.getcwd()
            os.chdir(t)
            try:
                sonuc = ortak.masa_gecmisini_tasi(eski)
            finally:
                os.chdir(onceki_cwd)
            self.assertEqual(sonuc["kalan"], 1)
            self.assertEqual(sorted(os.listdir(eski)), once, "eski kayıtlar yerinde")
            self.assertEqual(sorted(os.listdir(t)), ["kok"], "çalışma klasörüne (göreli yol) bir şey yazılmadı")
            self.assertEqual(ortak.eski_gecmis_sayisi(eski), 1)

    def test_yeni_yer_acilamazsa_tasima_hata_vermeden_kalir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            eski = t / "kok" / "veri" / "masa-gecmisi"
            kayit_yaz(eski, "Eski kayıt")
            (t / "dosya").write_text("x", encoding="utf-8")
            sonuc = ortak.masa_gecmisini_tasi(eski, t / "dosya" / "masa-gecmisi")
            self.assertEqual(sonuc["kalan"], 1)
            self.assertEqual(liste(eski), ["Eski kayıt"])

    def test_yer_yoksa_sorulmaz_silinmez_ve_masa_eski_yere_yazar(self):
        with mock.patch.object(ortak, "MASA_GECMISI", None):
            sorulan = []
            self.assertFalse(kur.gecmisi_sor(lambda istem: sorulan.append(istem) or "e", sorulan.append))
            self.assertEqual(sorulan, [])
            from pathlib import PurePosixPath
            metin = mac.kaldirma_betigi(PurePosixPath("/k"), "ArthurLegal", "tr")
            self.assertIn("GECMIS=''\n", metin)
            self.assertNotIn(ortak.GECMIS_SORUSU["tr"].splitlines()[0], metin, "soru penceresi yok")
            self.assertIn('[ -n "$GECMIS" ] && rm -rf "$GECMIS"', metin)
            import arthurlegal_sunucu as sunucu
            with tempfile.TemporaryDirectory() as t, mock.patch.object(sunucu, "_GECMIS", None), \
                    mock.patch.object(ortak, "ESKI_MASA_GECMISI", Path(t) / "masa-gecmisi"), \
                    mock.patch.object(ortak, "gunluk"):
                self.assertEqual(sunucu.masa_gecmisi().klasor, str(Path(t) / "masa-gecmisi"),
                                 "ev klasörü yoksa masa eski yere yazar; kaldırıcı o zaman durur (F4)")

    def test_kaldir_kayit_kalirsa_hicbir_sey_silmez_ve_3_doner(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            eski = t / "kok" / "veri" / "masa-gecmisi"
            kayit_yaz(eski, "Taşınamayan")
            (t / "dosya").write_text("x", encoding="utf-8")
            for dil in ortak.DILLER:
                with self.subTest(dil=dil), mock.patch.object(ortak, "ESKI_MASA_GECMISI", eski), \
                        mock.patch.object(ortak, "MASA_GECMISI", t / "dosya" / "masa-gecmisi"), \
                        mock.patch.object(ortak, "gunluk"), mock.patch.object(ortak, "dil", return_value=dil), \
                        mock.patch.object(kur, "asistan_kayitlari") as kayitlar, \
                        mock.patch.object(kur, "kisayollar_sil") as kisayollar, \
                        mock.patch("builtins.print") as yazilan:
                    self.assertEqual(kur.main(["--kaldir", "--gecmisi-sor"]), 3)
                    self.assertEqual(kur.main(["--gecmisi-tasi"]), 3)
                    kayitlar.assert_not_called()
                    kisayollar.assert_not_called()
                    metin = yazilan.call_args_list[0].args[0]
                    self.assertEqual(metin, ortak.GECMIS_TASINAMADI[dil].format(yol=eski))
                    self.assertEqual(liste(eski), ["Taşınamayan"])
            # Yer düzelince taşınır ve kapı açılır.
            with mock.patch.object(ortak, "ESKI_MASA_GECMISI", eski), \
                    mock.patch.object(ortak, "MASA_GECMISI", t / "ev" / "masa-gecmisi"), \
                    mock.patch.object(ortak, "gunluk"):
                self.assertEqual(kur.main(["--gecmisi-tasi"]), 0)
            self.assertEqual(liste(t / "ev" / "masa-gecmisi"), ["Taşınamayan"])

    def test_kaldir_cmd_kapilari_rmdirden_once(self):
        """F4 ve F6: rmdir'e yalnız Python var, kur 0 döndü ve eski yerde 2*.json yok iken varılır. Python yoksa, kur
        çöktüyse (1, eksi kod) ya da kayıt kaldıysa .cmd kendisi üç dilde (ASCII) nedenini yazar, 3 ile biter."""
        metin = kur.kaldir_cmd_metni()
        metin.encode("ascii")
        satirlar = metin.split("\r\n")
        kok = "%LOCALAPPDATA%\\Programs\\ArthurLegal"
        calistir = next(i for i, s in enumerate(satirlar) if s.endswith("kur --kaldir --gecmisi-sor"))
        rmdir = next(i for i, s in enumerate(satirlar) if "rmdir /s /q" in s)
        durdu = satirlar.index(":durdu")
        self.assertEqual(satirlar[:calistir + 4], [
            "@echo off", "chcp 65001 >nul",
            f'if not exist "{kok}\\runtime\\python.exe" goto durdu',
            satirlar[calistir],
            "if %errorlevel% equ 3 (pause & exit /b 3)",
            "if %errorlevel% neq 0 goto durdu",
            f'if exist "{kok}\\veri\\masa-gecmisi\\2*.json" goto durdu'])
        self.assertEqual(rmdir, calistir + 4, "rmdir yalnız üç kapıdan sonra")
        self.assertEqual(satirlar[rmdir + 1:durdu], ["exit /b 0"], "rmdir'den sonra :durdu'ya düşülmez")
        self.assertEqual(satirlar[-3:], ["pause", "exit /b 3", ""])
        self.assertNotIn("rmdir", "\n".join(satirlar[durdu:]))
        neden = "\n".join(satirlar[durdu:])
        for d in ("tr", "az", "en"):
            for satir in kur.ascii_yazim(ortak.KALDIRMA_YARIDA[d]).split("\n"):
                if satir and "{yol}" not in satir:
                    self.assertIn("echo " + satir, neden, d)
        self.assertIn(f"echo {kok}\\veri\\masa-gecmisi", neden)
        self.assertLess(neden.index("Kaldirma durduruldu"), neden.index("Silme dayandirildi"))
        self.assertLess(neden.index("Silme dayandirildi"), neden.index("Uninstall stopped"))

    def test_ascii_yazim(self):
        self.assertEqual(kur.ascii_yazim("Kaldırma şöyle: İğne, çğü; ə Ə, hâlâ"), "Kaldirma soyle: Igne, cgu; e E, hala")
        for metin in (ortak.KALDIRMA_YARIDA, ortak.GECMIS_TASINAMADI, ortak.GECMIS_SORUSU):
            for d in ortak.DILLER:
                kur.ascii_yazim(metin[d]).encode("ascii")   # eşlenmeyen harf kalmaz
        self.assertEqual(kur._echo_satirlari("a & b | c < d > e ^ f\n\ng"), "echo a ^& b ^| c ^< d ^> e ^^ f\r\necho.\r\necho g\r\n")

    @unittest.skipUnless(os.name == "posix" and os.geteuid() != 0, "dosya izinleri: macOS ve Linux, root değil")
    def test_okunamayan_eski_klasor_kayit_kalmis_sayilir(self):
        """F7: eski yer okunamıyorsa içinde kayıt kalmış olabilir; kur --kaldir ve --gecmisi-tasi 3 döner."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            eski = t / "kok" / "veri" / "masa-gecmisi"
            kayit_yaz(eski, "Okunamayan")
            self.assertEqual(ortak.eski_gecmis_sayisi(t / "yok"), 0, "klasör yoksa kayıt yok")
            (t / "dosya").write_text("x", encoding="utf-8")
            self.assertEqual(ortak.eski_gecmis_sayisi(t / "dosya"), 0, "klasör değilse kayıt yok")
            eski.chmod(0)
            try:
                self.assertEqual(ortak.eski_gecmis_sayisi(eski), 1)
                with mock.patch.object(ortak, "ESKI_MASA_GECMISI", eski), \
                        mock.patch.object(ortak, "MASA_GECMISI", t / "ev" / "masa-gecmisi"), \
                        mock.patch.object(ortak, "gunluk"), mock.patch.object(ortak, "dil", return_value="tr"), \
                        mock.patch.object(kur, "asistan_kayitlari") as kayitlar, mock.patch("builtins.print"):
                    self.assertEqual(kur.main(["--kaldir"]), 3)
                    self.assertEqual(kur.main(["--gecmisi-tasi"]), 3)
                    kayitlar.assert_not_called()
            finally:
                eski.chmod(0o700)
            self.assertEqual(liste(eski), ["Okunamayan"])

    def test_iss_kaldirma_kapisi(self):
        iss = ISS.read_bytes().decode("utf-8-sig").replace("\r\n", "\n")
        kod = iss[iss.index("function InitializeUninstall"):]
        kod = kod[:kod.index("\nend;\n") + 6]
        self.assertIn("kur --gecmisi-tasi", kod)
        self.assertRegex(kod, r"(?s)if EskiGecmisKaldi then\s+begin.*SuppressibleMsgBox\(FmtMessage\(CustomMessage\("
                              r"'GecmisTasinamadi'\).*Result := False;", "kayıt kalırsa kaldırma başlamaz")
        self.assertIn("FindFirst(ExpandConstant('{app}\\veri\\masa-gecmisi\\2*.json')", iss)
        # [Code] içindeki { } açıklamaları iç içe olamaz: açıklamada '{app}' yazmak açıklamayı erken kapatır.
        govde = re.sub(r"'[^'\n]*'", "''", iss[iss.index("[Code]"):])
        derinlik = 0
        for c in govde:
            if c == "{":
                self.assertEqual(derinlik, 0, "iç içe { } açıklaması")
                derinlik += 1
            elif c == "}":
                derinlik = 0

    @unittest.skipUnless(os.name == "posix" and os.geteuid() != 0, "sh ve dosya izinleri: macOS ve Linux, root değil")
    def test_mac_betigi_kayit_kalirsa_hicbir_sey_silmez(self):
        """KALDIR.command gerçek sh ile: yeni yer yazılamıyor (izin), eski yerde kayıt var, geçmiş sorusuna "sil"
        denmiş. kur --kaldir 3 döner; kurulum klasörü, eski kayıt ve geçmiş klasörü yerinde; neden penceresi çıkar."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            ev, kok = t / "ev", t / "kok"
            gecmis = ev / ".arthurlegal" / "masa-gecmisi"
            kayit_yaz(gecmis, "Yeni yerde")
            kayit_yaz(kok / "veri" / "masa-gecmisi", "3.6.0'dan kalan")
            (kok / "runtime" / "bin").mkdir(parents=True)
            os.symlink(sys.executable, kok / "runtime" / "bin" / "python3")
            (kok / "bin").mkdir()
            (kok / "bin" / "al.py").write_text(
                "import sys\n"
                f"sys.path.insert(0, {str(BURASI / 'istemci')!r})\n"
                "import kur\nkur.run_anahtari = lambda yaz: None\n"
                "assert sys.argv[1] == 'kur'\nsys.exit(kur.main(sys.argv[2:]))\n", encoding="utf-8")
            pencereler = t / "pencereler.txt"
            sahte = t / "osascript"
            sahte.write_text(
                "#!/bin/sh\n"
                f'printf "%s\\n---\\n" "$2" >> {shlex_quote(str(pencereler))}\n'
                'case "$2" in\n'
                '  *"Masa geçmişi de silinsin mi"*) echo "Evet, sil" ;;\n'
                '  *"Kaldırma durduruldu"*) echo "Tamam" ;;\n'
                '  *notification*) ;;\n'
                '  *) echo "Kaldır" ;;\n'
                "esac\n", encoding="utf-8")
            sahte.chmod(0o755)
            betik = mac.kaldirma_betigi(kok, "ArthurLegal", "tr", gecmis).replace("/usr/bin/osascript", str(sahte))
            env = {**ENV, "HOME": str(ev), "USERPROFILE": str(ev), "ARTHURLEGAL_KOK": str(kok),
                   "CODEX_HOME": str(t / "codex"), "ARTHURLEGAL_PROJE_KOKU": str(t / "projeler")}
            gecmis.chmod(0o500)
            try:
                r = subprocess.run(["sh", "-c", betik], env=env, capture_output=True, text=True, encoding="utf-8")
            finally:
                gecmis.chmod(0o700)
            self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
            self.assertTrue((kok / "bin" / "al.py").exists(), "kurulum klasörü silinmedi")
            self.assertEqual(liste(kok / "veri" / "masa-gecmisi"), ["3.6.0'dan kalan"])
            self.assertEqual(liste(gecmis), ["Yeni yerde"], "\"sil\" denmiş olsa da geçmiş klasörü silinmedi")
            goruntu = pencereler.read_text(encoding="utf-8")
            self.assertIn("Kaldırma durduruldu; hiçbir şey silinmedi.", goruntu)
            self.assertIn(str(kok / "veri" / "masa-gecmisi"), goruntu)
            self.assertNotIn("notification", goruntu, "\"kaldırıldı\" bildirimi çıkmaz")


    def _mac_betigini_calistir(self, t: Path, al_py: str | None, python_var: bool = True, eski_kayit: int = 2,
                               eski_izin: int | None = None):
        """KALDIR.command'ı gerçek sh ile geçici ev ve kökte çalıştırır; onay "Kaldır", geçmiş sorusu "Evet, sil".
        al_py None ise gerçek kur.main çalışır. Dönüş: (sonuç, pencere metinleri, kök, eski yer, geçmiş)."""
        ev, kok = t / "ev", t / "kok"
        gecmis = ev / ".arthurlegal" / "masa-gecmisi"
        eski = kok / "veri" / "masa-gecmisi"
        kayit_yaz(gecmis, "Yeni yerde")
        for i in range(eski_kayit):
            kayit_yaz(eski, f"3.6.0'dan kalan {i + 1}")
        (kok / "runtime" / "bin").mkdir(parents=True)
        if python_var:
            os.symlink(sys.executable, kok / "runtime" / "bin" / "python3")
        (kok / "bin").mkdir()
        (kok / "bin" / "al.py").write_text(al_py if al_py is not None else (
            "import sys\n"
            f"sys.path.insert(0, {str(BURASI / 'istemci')!r})\n"
            "import kur\nkur.run_anahtari = lambda yaz: None\n"
            "assert sys.argv[1] == 'kur'\nsys.exit(kur.main(sys.argv[2:]))\n"), encoding="utf-8")
        pencereler = t / "pencereler.txt"
        sahte = t / "osascript"
        sahte.write_text(
            "#!/bin/sh\n"
            f'printf "%s\\n---\\n" "$2" >> {shlex_quote(str(pencereler))}\n'
            'case "$2" in\n'
            '  *"Masa geçmişi de silinsin mi"*) echo "Evet, sil" ;;\n'
            '  *"Kaldırma durduruldu"*) echo "Tamam" ;;\n'
            '  *notification*) ;;\n'
            '  *) echo "Kaldır" ;;\n'
            "esac\n", encoding="utf-8")
        sahte.chmod(0o755)
        betik = mac.kaldirma_betigi(kok, "ArthurLegal", "tr", gecmis).replace("/usr/bin/osascript", str(sahte))
        env = {**ENV, "HOME": str(ev), "USERPROFILE": str(ev), "ARTHURLEGAL_KOK": str(kok),
               "CODEX_HOME": str(t / "codex"), "ARTHURLEGAL_PROJE_KOKU": str(t / "projeler")}
        if eski_izin is not None:
            eski.chmod(eski_izin)
        try:
            r = subprocess.run(["sh", "-c", betik], env=env, capture_output=True, text=True, encoding="utf-8")
        finally:
            if eski.exists() or eski_izin is not None:
                eski.chmod(0o700)
        goruntu = pencereler.read_text(encoding="utf-8") if pencereler.exists() else ""
        return r, goruntu, kok, eski, gecmis

    def _durdu_hicbir_kayit_silinmedi(self, r, goruntu, kok, eski, gecmis, eski_kayit=2, pencere=None):
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertTrue((kok / "bin" / "al.py").exists(), "kurulum klasörü silinmedi")
        self.assertEqual(len(liste(eski)) if eski.is_dir() else 0, eski_kayit, "eski kayıtlar yerinde")
        self.assertEqual(liste(gecmis), ["Yeni yerde"], "\"sil\" denmiş olsa da geçmiş klasörü silinmedi")
        self.assertIn(pencere or ortak.KALDIRMA_YARIDA["tr"].splitlines()[0], goruntu, "neden penceresi")
        self.assertIn(str(eski), goruntu)
        self.assertNotIn("notification", goruntu, "\"kaldırıldı\" bildirimi çıkmaz")

    @unittest.skipUnless(os.name == "posix" and os.geteuid() != 0, "sh ve dosya izinleri: macOS ve Linux, root değil")
    def test_mac_betigi_f4b_eski_klasor_okunamazsa_durur(self):
        """F4b (F7): eski yer okunamıyor (chmod 000), 2 kayıt. Gerçek kur 3 döner (Python kapısı), betik durur."""
        with tempfile.TemporaryDirectory() as t:
            sonuc = self._mac_betigini_calistir(Path(t), None, eski_izin=0)
            self._durdu_hicbir_kayit_silinmedi(*sonuc, pencere="Kaldırma durduruldu; hiçbir şey silinmedi.")

    @unittest.skipUnless(os.name == "posix", "sh: macOS ve Linux")
    def test_mac_betigi_f4c_python_yoksa_durur(self):
        """F4c: kurulum klasöründe Python yok (sh 127), 2 eski kayıt: kurulum klasörü ve kayıtlar yerinde."""
        with tempfile.TemporaryDirectory() as t:
            sonuc = self._mac_betigini_calistir(Path(t), None, python_var=False)
            self.assertIn("python3", sonuc[0].stderr)
            self._durdu_hicbir_kayit_silinmedi(*sonuc)

    @unittest.skipUnless(os.name == "posix", "sh: macOS ve Linux")
    def test_mac_betigi_f4d_kur_cokerse_durur(self):
        """F4d: kur taşımadan önce çöker (çıkış 1), 2 eski kayıt: kurulum klasörü ve kayıtlar yerinde."""
        with tempfile.TemporaryDirectory() as t:
            sonuc = self._mac_betigini_calistir(Path(t), "raise RuntimeError('kur çöktü')\n")
            self.assertIn("RuntimeError", sonuc[0].stderr)
            self._durdu_hicbir_kayit_silinmedi(*sonuc)

    @unittest.skipUnless(os.name == "posix", "sh: macOS ve Linux")
    def test_mac_betigi_kur_cokerse_eski_yer_yoksa_da_durur(self):
        """F6, sıfır olmayan çıkış katmanı: kur çöktü, eski yer hiç yok. Betik kur'un nerede kaldığını bilemez;
        kurulum klasörü silinmez (yeniden kurulum Python'u ve kayıtları onarır)."""
        with tempfile.TemporaryDirectory() as t:
            sonuc = self._mac_betigini_calistir(Path(t), "import sys\nsys.exit(1)\n", eski_kayit=0)
            self._durdu_hicbir_kayit_silinmedi(*sonuc, eski_kayit=0)

    @unittest.skipUnless(os.name == "posix" and os.geteuid() != 0, "sh ve dosya izinleri: macOS ve Linux, root değil")
    def test_mac_betigi_kendi_denetimi_kur_sifir_donse_de_durur(self):
        """F6, dosya katmanı (Python'a dayanmaz): kur 0 döndü ama eski yerde 2*.json var ya da klasör okunamıyor."""
        for ad, izin in (("kayıt kaldı", None), ("okunamıyor", 0)):
            with self.subTest(ad), tempfile.TemporaryDirectory() as t:
                sonuc = self._mac_betigini_calistir(Path(t), "import sys\nsys.exit(0)\n", eski_izin=izin)
                self._durdu_hicbir_kayit_silinmedi(*sonuc)


def shlex_quote(metin: str) -> str:
    import shlex
    return shlex.quote(metin)


if __name__ == "__main__":
    unittest.main()
