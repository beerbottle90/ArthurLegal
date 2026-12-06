"""GitHub Actions derlemesinin commit'e bağlanması (yayin/ci_muhur.py): teslim klasörü, SHA256 listesi ve durdurma
koşulları. Ağa çıkmaz; geçici klasörde sahte bir derleme çıktısıyla çalışır."""
import hashlib
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

BURASI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BURASI / "yayin"))
import ci_muhur  # noqa: E402

COMMIT = "0123456789abcdef0123456789abcdef01234567"
KAYNAKLAR = {"surum": "9.9.9", "dallar": {"tapu": "origin/master", "uyap": "origin/main"}}
ORTAM = {"GITHUB_SERVER_URL": "https://github.com", "GITHUB_REPOSITORY": "o/d", "GITHUB_RUN_ID": "42",
         "GITHUB_REF": "refs/heads/main", "INNO_SURUM": "6.7.4", "ImageOS": "win25"}


def ozet(yol: Path) -> str:
    return hashlib.sha256(yol.read_bytes()).hexdigest()


class Muhur(unittest.TestCase):
    def setUp(self):
        self._g = tempfile.TemporaryDirectory()
        self.cikti = Path(self._g.name)

    def tearDown(self):
        self._g.cleanup()

    def _windows(self, uyap=True, al=COMMIT[:9], surum="9.9.9", tapu_ref="origin/master"):
        (self.cikti / "ArthurLegal-Kurulum.exe").write_bytes(b"MZ deneme")
        for ad in ("ArthurLegal-Kurulum.zip", "arthurlegal-paket-9.9.9.zip"):
            with zipfile.ZipFile(self.cikti / ad, "w") as z:
                z.writestr("surum.txt", "9.9.9")
                z.writestr("istemci/ortak.py", "x = 1\n")
        bilesenler = {"tapu": "1.0", **({"uyap": "3.0.0"} if uyap else {})}
        kaynak = {"ArthurLegal": {"commit": al, "ref": "HEAD"}, "tapu": {"commit": "abcdef1", "ref": tapu_ref}}
        if uyap:
            kaynak["uyap"] = {"commit": "1234567", "ref": "origin/main"}
        derleme = {"surum": surum, "icerik": {"bilesenler": bilesenler}, "kaynak": kaynak,
                   "kurulum": {a: ozet(self.cikti / a) for a in ("ArthurLegal-Kurulum.exe", "ArthurLegal-Kurulum.zip")}}
        (self.cikti / "derleme.json").write_text(json.dumps(derleme), encoding="utf-8")

    def _muhurle(self, kirli=(), izinli=(), uyap_beklenir=True, platform="windows", ref="refs/heads/main"):
        return ci_muhur.muhurle(platform, self.cikti, KAYNAKLAR, COMMIT, list(kirli), set(izinli), uyap_beklenir,
                                {**ORTAM, "GITHUB_REF": ref})

    def _kayit(self, platform="windows"):
        return json.loads((self.cikti / "teslim" / f"derleme-{platform}-ci.json").read_text(encoding="utf-8"))

    def test_teslim_ve_sha256_listesi(self):
        self._windows()
        ad = self._muhurle()
        self.assertEqual(ad, f"ArthurLegal-Kurulum-windows-9.9.9-{COMMIT}")
        teslim = self.cikti / "teslim"
        satirlar = (teslim / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
        adlar = sorted(y.name for y in teslim.iterdir() if y.name != "SHA256SUMS.txt")
        self.assertEqual([s.split("  ", 1)[1] for s in satirlar], adlar)
        for s in satirlar:
            o, a = s.split("  ", 1)
            self.assertEqual(o, ozet(teslim / a))
        self.assertIn("derleme-windows-ci.json", adlar)
        self.assertIn("dosya-listesi.txt", adlar)
        kayit = json.loads((teslim / "derleme-windows-ci.json").read_text(encoding="utf-8"))
        self.assertEqual((kayit["commit"], kayit["surum"], kayit["uyap"], kayit["yayina_aday"]),
                         (COMMIT, "9.9.9", True, True))
        self.assertEqual(kayit["kosu"]["adres"], "https://github.com/o/d/actions/runs/42")
        self.assertEqual(kayit["kosu"]["isletim"], "win25")
        self.assertIn("ArthurLegal-Kurulum.zip\t5\tsurum.txt", (teslim / "dosya-listesi.txt").read_text(encoding="utf-8"))

    def test_yayina_aday_yalniz_main_ve_surum_etiketinde(self):
        # Dal, çekme isteği ya da v ile başlamayan etiket: paket derlenir ama yayına aday değildir.
        beklenen = {"refs/heads/main": True, "refs/tags/v3.6.0": True, "refs/tags/v3.6.0-rc1": True,
                    "refs/heads/task/T080-ci-derleme": False, "refs/heads/main-deneme": False,
                    "refs/heads/kurulum/deneme": False, "refs/tags/deneme": False, "refs/pull/145/merge": False,
                    "": False}
        for ref, aday in beklenen.items():
            with self.subTest(ref=ref):
                self._windows()
                self._muhurle(ref=ref)
                kayit = self._kayit()
                self.assertIs(kayit["yayina_aday"], aday)
                self.assertEqual(kayit["kosu"]["ref"], ref)
                (self.cikti / "ArthurLegal-Kurulum.pkg").write_bytes(b"xar!")
                self._macos_derleme()
                self._muhurle(platform="macos", uyap_beklenir=False, ref=ref)
                self.assertIs(self._kayit("macos")["yayina_aday"], aday)

    def test_uyapsiz_windows_mainde_de_aday_degil(self):
        self._windows(uyap=False)
        self._muhurle(uyap_beklenir=False)
        self.assertFalse(self._kayit()["yayina_aday"])

    def test_baska_commit_durur(self):
        self._windows(al="fedcba987")
        with self.assertRaisesRegex(ci_muhur.MuhurHatasi, "commit"):
            self._muhurle()

    def test_surum_uyusmazligi_durur(self):
        self._windows(surum="9.9.8")
        with self.assertRaisesRegex(ci_muhur.MuhurHatasi, "sürüm"):
            self._muhurle()

    def test_commitlenmemis_dosya_durur_izinli_gecer(self):
        self._windows(uyap=False)
        with self.assertRaisesRegex(ci_muhur.MuhurHatasi, "commitlenmemiş"):
            self._muhurle(kirli=["ArthurLegal-setup/kaynaklar.json"], uyap_beklenir=False)
        self._muhurle(kirli=["ArthurLegal-setup/kaynaklar.json"], izinli=["ArthurLegal-setup/kaynaklar.json"],
                      uyap_beklenir=False)
        kayit = json.loads((self.cikti / "teslim" / "derleme-windows-ci.json").read_text(encoding="utf-8"))
        self.assertFalse(kayit["yayina_aday"])

    def test_uyap_beklenirken_yoksa_durur(self):
        self._windows(uyap=False)
        with self.assertRaisesRegex(ci_muhur.MuhurHatasi, "UYAP"):
            self._muhurle(uyap_beklenir=True)

    def test_yanlis_daldan_tapu_durur(self):
        self._windows(tapu_ref="origin/deneme")
        with self.assertRaisesRegex(ci_muhur.MuhurHatasi, "tapu"):
            self._muhurle()

    def test_ozet_uyusmazligi_durur(self):
        self._windows()
        (self.cikti / "ArthurLegal-Kurulum.exe").write_bytes(b"MZ baska")
        with self.assertRaisesRegex(ci_muhur.MuhurHatasi, "özeti"):
            self._muhurle()

    def test_eksik_dosya_durur(self):
        self._windows()
        (self.cikti / "arthurlegal-paket-9.9.9.zip").unlink()
        with self.assertRaisesRegex(ci_muhur.MuhurHatasi, "eksik"):
            self._muhurle()

    def _macos_derleme(self):
        (self.cikti / "derleme-macos.json").write_text(json.dumps({
            "surum": "9.9.9", "icerik": {"bilesenler": {"tapu": "1.0"}},
            "kaynak": {"ArthurLegal": {"commit": COMMIT[:7], "ref": "HEAD"}},
            "kurulum": {"ArthurLegal-Kurulum.pkg": ozet(self.cikti / "ArthurLegal-Kurulum.pkg")}}), encoding="utf-8")

    def test_macos(self):
        (self.cikti / "ArthurLegal-Kurulum.pkg").write_bytes(b"xar!")
        self._macos_derleme()
        ad = self._muhurle(platform="macos", uyap_beklenir=False)
        self.assertEqual(ad, f"ArthurLegal-Kurulum-macos-9.9.9-{COMMIT}")
        self.assertEqual(sorted(y.name for y in (self.cikti / "teslim").iterdir()),
                         ["ArthurLegal-Kurulum.pkg", "SHA256SUMS.txt", "derleme-macos-ci.json", "derleme-macos.json"])


if __name__ == "__main__":
    unittest.main()
