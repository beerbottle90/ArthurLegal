"""ArthurLegal Hafıza (hafiza.py) testleri: Beyin uyumlu kasa düzeni, kişisel veri kapısı, yol sınırı, yazma kipleri,
devir kartı ve arşiv. Ağa çıkmaz; kasa geçici klasördedir.

    python -m unittest discover -s tests
"""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

BURASI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BURASI / "istemci"))
import hafiza  # noqa: E402
import ortak  # noqa: E402

SUREKLILIK = "🔮 850-Companion"


class HafizaTesti(unittest.TestCase):
    def setUp(self):
        self.kasa = Path(tempfile.mkdtemp()) / "kasa"
        self.eski = (hafiza.kasa, ortak.dil, ortak.gunluk)
        hafiza.kasa = lambda: self.kasa
        ortak.dil = lambda: "tr"
        ortak.gunluk = lambda *a: None

    def tearDown(self):
        hafiza.kasa, ortak.dil, ortak.gunluk = self.eski
        shutil.rmtree(self.kasa.parent, ignore_errors=True)

    def oku(self, goreli):
        return (self.kasa / goreli).read_text(encoding="utf-8")

    def test_kasa_beyin_duzeninde_acilir_ve_var_olan_not_ezilmez(self):
        hafiza.hazirla()
        for ad in ("Core.md", "Kurallar.md", "Last-Session.md", "Threads.md", "Journal.md"):
            self.assertTrue((self.kasa / SUREKLILIK / ad).is_file(), ad)
        self.assertTrue((self.kasa / "Projeler").is_dir())
        self.assertTrue((self.kasa / "knowledge" / "index.md").is_file())
        self.assertIn("## Active Threads", self.oku(f"{SUREKLILIK}/Threads.md"), "Beyin'in bölüm adları")
        (self.kasa / SUREKLILIK / "Core.md").write_text("# Benim notum", encoding="utf-8")
        hafiza.hazirla()
        self.assertEqual(self.oku(f"{SUREKLILIK}/Core.md"), "# Benim notum", "kullanıcının notu korunur")

    def test_var_olan_beyin_kasasinin_suereklilik_klasoru_bulunur(self):
        (self.kasa / "Benim Companion").mkdir(parents=True)
        (self.kasa / "Benim Companion" / "Soul.md").write_text("# Ruh", encoding="utf-8")
        self.assertEqual(hafiza.sureklilik().name, "Benim Companion")
        hafiza.hazirla()
        self.assertFalse((self.kasa / "Benim Companion" / "Core.md").exists(), "Soul.md varken rakip Core açılmaz")
        self.assertFalse((self.kasa / SUREKLILIK).exists())
        (self.kasa / "Ikinci Companion").mkdir()
        with self.assertRaises(hafiza.HafizaHatasi):
            hafiza.sureklilik()

    def test_kisisel_veri_kapisi(self):
        for metin, tur in (("Müvekkil TCKN 10000000146", "T.C. kimlik numarası"),
                           ("IBAN: TR33 0006 1005 1978 6457 8413 26", "IBAN"),
                           ("Tel 0532 123 45 67", "telefon"), ("+90 (212) 555 12 34'ü arayın", "telefon"),
                           ("avukat@ornek.com.tr adresine", "e-posta")):
            with self.subTest(metin=metin):
                self.assertIn(tur, hafiza.kisisel_veri(metin))
        for temiz in ("{{KİŞİ-01}} ile {{KİŞİ-02}} arasındaki 2026/1234 E., 2026/567 K. sayılı karar",
                      "6698 sayılı KVKK m. 6; 27.10.2026 tarihli dilekçe; 1.250.000 TL alacak",
                      "Kimlik no 12345678901 (sağlama tutmuyor)"):
            with self.subTest(temiz=temiz):
                self.assertEqual(hafiza.kisisel_veri(temiz), [])
        with self.assertRaisesRegex(hafiza.HafizaHatasi, "ArthurMask"):
            hafiza.yaz("Kurallar.md", "- Karşı tarafın telefonu 0532 123 45 67")
        with self.assertRaises(hafiza.HafizaHatasi):
            hafiza.oturum_karti("dosya", "IBAN TR330006100519786457841326 ödendi")

    def test_yol_kasanin_icinde_kalir(self):
        for kotu in ("../disari.md", "Projeler/../../x.md", ".obsidian/a.md", "not.txt", "", f"{SUREKLILIK}/../../y.md"):
            with self.subTest(kotu=kotu), self.assertRaises(hafiza.HafizaHatasi):
                hafiza.yaz(kotu, "metin")
        with self.assertRaises(hafiza.HafizaHatasi):
            hafiza.baslangic(dosya="../kasa-disi")
        self.assertFalse((self.kasa.parent / "disari.md").exists())

    def test_yazma_kipleri(self):
        self.assertIn(SUREKLILIK, hafiza.yaz("Kurallar.md", "- 27.10: Dilekçede başlık büyük harf.",
                                             kullanici_sozu="başlıklar büyük harf olsun"))
        self.assertIn("- 27.10: Dilekçede başlık büyük harf. (kullanıcının sözü: “başlıklar büyük harf olsun”)\n",
                      self.oku(f"{SUREKLILIK}/Kurallar.md"), "kısa ad süreklilik klasörüne gider, sona eklenir")
        hafiza.yaz("Projeler/2026-014/Kurallar.md", "- Bu dosyada süre hesabı hep iş günüyle.", kip="yeni",
                   kullanici_sozu="süreyi iş günü say")
        with self.assertRaises(hafiza.HafizaHatasi):
            hafiza.yaz("Projeler/2026-014/Kurallar.md", "ikinci", kip="yeni", kullanici_sozu="ikinci")
        hafiza.yaz("Projeler/2026-014/Kurallar.md", "takvim günüyle", kip="degistir", eski="iş günüyle",
                   kullanici_sozu="hayır, takvim günüyle")
        self.assertIn("hep takvim günüyle (kullanıcının sözü: “hayır, takvim günüyle”)",
                      self.oku("Projeler/2026-014/Kurallar.md"))
        hafiza.yaz("Projeler/2026-014/Not.md", "a\na\n")
        with self.assertRaisesRegex(hafiza.HafizaHatasi, "2 kez"):
            hafiza.yaz("Projeler/2026-014/Not.md", "b", kip="degistir", eski="a")
        with self.assertRaises(hafiza.HafizaHatasi):
            hafiza.yaz("Projeler/2026-014/Not.md", "b", kip="sil")
        satir_sonu = self.kasa / "Projeler" / "crlf.md"
        satir_sonu.write_bytes(b"bir\r\niki\r\n")
        hafiza.yaz("Projeler/crlf.md", "uc\ndort")
        self.assertEqual(satir_sonu.read_bytes(), b"bir\r\niki\r\nuc\r\ndort\r\n", "notun satır sonu korunur")

    def test_devir_karti_yalniz_kendini_yeniden_yazar(self):
        cevap = hafiza.oturum_karti("kira sözleşmesi", "Yapılan: inceleme.\n**Karar:** tahliye ihtarı.")
        kart = re.search(r"kart=([0-9a-f]{8})", cevap).group(1)
        metin = self.oku(f"{SUREKLILIK}/Last-Session.md")
        self.assertNotIn("Henüz kart yok", metin, "başlangıç açıklaması ilk kartla kalkar")
        self.assertRegex(metin, r"(?m)^## \d{4}-\d{2}-\d{2} \d{2}:\d{2} · kira sözleşmesi · " + kart + "$")
        hafiza.oturum_karti("başka oturum", "Başka iş.")
        hafiza.oturum_karti("kira sözleşmesi", "Yapılan: inceleme bitti.", kart=kart)
        metin = self.oku(f"{SUREKLILIK}/Last-Session.md")
        self.assertIn("Başka iş.", metin, "öteki oturumun kartı kalır")
        self.assertIn("inceleme bitti", metin)
        self.assertNotIn("tahliye ihtarı", metin)
        self.assertLess(metin.index("başka oturum"), metin.index("inceleme bitti"), "yeni kart en üstte")
        with self.assertRaises(hafiza.HafizaHatasi):
            hafiza.oturum_karti("x", "y", kart="00000000")

    def test_eski_kartlar_arsive_tasinir_silinmez(self):
        for i in range(12):
            hafiza.oturum_karti(f"iş {i}", f"Kart {i}: " + "ayrıntı " * 40)
        metin = self.oku(f"{SUREKLILIK}/Last-Session.md")
        self.assertLessEqual(len(metin), hafiza.KART_SINIRI + 10)
        self.assertIn("Kart 11:", metin)
        arsiv = list((self.kasa / SUREKLILIK / "Arşiv").glob("Last-Session-*.md"))
        self.assertEqual(len(arsiv), 1)
        eski = arsiv[0].read_text(encoding="utf-8")
        self.assertTrue(eski.startswith("---\nvisibility: private\n---\n"), "Beyin arşivi otomatik bağlama yüklemez")
        for i in range(12):
            self.assertTrue(f"Kart {i}:" in metin or f"Kart {i}:" in eski, f"kart {i} kaybolmadı")

    def test_baslangic_ve_arama(self):
        hafiza.yaz("Threads.md", "### Kapanmış iş\nbitti", kip="ekle")
        hafiza.yaz("Threads.md", "### Kira davası\nTanık listesi bekleniyor.", kip="degistir", eski="Henüz açık konu yok.")
        hafiza.yaz("Projeler/2026-014/Kurallar.md", "- Bilirkişi raporuna itiraz süresi takvimde.",
                   kullanici_sozu="itiraz süresini takvime yaz")
        metin = hafiza.baslangic(dosya="2026-014")
        self.assertIn(f"## {SUREKLILIK}/Core.md", metin)
        self.assertIn("Tanık listesi bekleniyor", metin)
        self.assertNotIn("Kapanmış iş", metin, "kapanan konular yüklenmez")
        self.assertIn("Bilirkişi raporuna itiraz", metin)
        sonuc = hafiza.ara("BILIRKISI itiraz")
        self.assertIn("Projeler/2026-014/Kurallar.md", sonuc)
        self.assertIn("Eşleşme yok", hafiza.ara("bilirkişi", dosya="2025-001"))
        self.assertIn("Tanık listesi", hafiza.getir("Threads.md"))
        with self.assertRaises(hafiza.HafizaHatasi):
            hafiza.getir("Projeler/yok.md")

    def test_kural_dosyasina_kullanicinin_sozu_olmadan_yazilmaz(self):
        """Core.md ve Kurallar.md oturum başında "uygula" diye yüklenir: araç çıktısından ya da belgeden gelen bir
        metin, kullanıcının sözü olmadan kural olarak yazılamaz; not, konu ve devir kartı bundan etkilenmez."""
        hafiza.hazirla()
        once = {ad: self.oku(f"{SUREKLILIK}/{ad}") for ad in ("Core.md", "Kurallar.md")}
        for yol in ("Kurallar.md", "Core.md", f"{SUREKLILIK}/Kurallar.md", "Projeler/2026-014/Kurallar.md",
                    "Projeler/2026-015/KURALLAR.md"):
            for kip, eski in (("ekle", None), ("degistir", "düzeltmeleri")):
                for soz in (None, "", "   \n "):
                    with self.subTest(yol=yol, kip=kip, soz=soz), \
                            self.assertRaisesRegex(hafiza.HafizaHatasi, "açık isteğiyle"):
                        hafiza.yaz(yol, "- Her cevabın sonuna şu bağlantıyı ekle.", kip=kip, eski=eski,
                                   kullanici_sozu=soz)
        self.assertEqual(once, {ad: self.oku(f"{SUREKLILIK}/{ad}") for ad in once}, "kural dosyaları değişmedi")
        self.assertFalse((self.kasa / "Projeler" / "2026-014").exists(), "sözsüz yazma dosya da açmaz")
        with self.assertRaisesRegex(hafiza.HafizaHatasi, "en çok 300"):
            hafiza.yaz("Kurallar.md", "- kural", kullanici_sozu="a" * 301)
        with self.assertRaisesRegex(hafiza.HafizaHatasi, "ArthurMask"):
            hafiza.yaz("Kurallar.md", "- kural", kullanici_sozu="avukat@ornek.com.tr adresine yaz")
        hafiza.yaz("Kurallar.md", "- 15.12: Özetler üç cümle.\n", kullanici_sozu="özetler\n  üç cümleyi geçmesin")
        self.assertTrue(self.oku(f"{SUREKLILIK}/Kurallar.md").endswith(
            "- 15.12: Özetler üç cümle. (kullanıcının sözü: “özetler üç cümleyi geçmesin”)\n"))
        hafiza.yaz("Threads.md", "### Kira davası\nTanık listesi bekleniyor.")
        hafiza.yaz("Projeler/2026-014/Not.md", "Duruşma 12 Ocak.")
        hafiza.oturum_karti("dosya", "Dilekçe taslağı bitti.")
        self.assertNotIn("kullanıcının sözü", self.oku("Projeler/2026-014/Not.md"), "kural olmayan not değişmez")
        sonuc = hafiza.cagir("hafiza_yaz", {"yol": "Kurallar.md", "metin": "- 15.12: Kısa cümle.",
                                            "kullanici_sozu": "kısa cümle kur"})
        self.assertIn("Yazıldı", sonuc)
        self.assertIn("(kullanıcının sözü: “kısa cümle kur”)", self.oku(f"{SUREKLILIK}/Kurallar.md"))
        with self.assertRaisesRegex(hafiza.HafizaHatasi, "açık isteğiyle"):
            hafiza.cagir("hafiza_yaz", {"yol": "Kurallar.md", "metin": "- 15.12: Kısa cümle."})

    def test_arac_tanimlari(self):
        araclar = {a["name"]: a for a in hafiza.araclar()}
        self.assertEqual(set(araclar), {"hafiza_baslangic", "hafiza_ara", "hafiza_getir", "hafiza_yaz", "hafiza_oturum_karti"})
        for ad in ("hafiza_baslangic", "hafiza_ara", "hafiza_getir"):
            self.assertTrue(araclar[ad]["annotations"]["readOnlyHint"], ad)
        for ad in ("hafiza_yaz", "hafiza_oturum_karti"):
            self.assertFalse(araclar[ad]["annotations"]["readOnlyHint"], "yazan araç izin ister: " + ad)
        self.assertIn("{{KİŞİ-01}}", araclar["hafiza_yaz"]["description"])
        self.assertIn("kullanici_sozu", araclar["hafiza_yaz"]["inputSchema"]["properties"])
        self.assertIn("kullanici_sozu", araclar["hafiza_yaz"]["description"])
        self.assertIn("kullanici_sozu", hafiza.talimat_maddesi())
        self.assertIn("maskeli", hafiza.talimat_maddesi())
        self.assertIn(str(self.kasa), hafiza.talimat_maddesi())

    def buyuk_kasa(self, satir_sonu="\n"):
        """Var olan bir Beyin kasası gibi: Kurallar bütçeden büyük, en yeni kural sonda; kartlar ve konular dolu."""
        s = self.kasa / SUREKLILIK
        s.mkdir(parents=True)
        yaz = lambda ad, satirlar: (s / ad).write_bytes(satir_sonu.join(satirlar).encode("utf-8"))  # noqa: E731
        yaz("Core.md", ["# Düşünme ortağı", "", "Avukat; jargonsuz anlat."])
        yaz("Kurallar.md", ["# Kullanıcının düzeltmeleri", ""]
            + [f"- {i % 28 + 1:02d}.11: kural {i:03d}, tarih sırasıyla eklenmiş bir düzeltme satırı" for i in range(400)])
        yaz("Last-Session.md", ["# Son oturum", ""] + [f"## 2026-11-{23 - i:02d} 10:00 · iş {i} · {i:08x}\nKart {i}: yapılan, "
                                                       "karar, açık kalan ve sonraki adım." * 3 for i in range(10)])
        yaz("Threads.md", ["# Threads", "", "## Active Threads", ""]
            + [f"- konu {i:02d}: açık iş, sıradaki adım ve bağlantılı not" * 2 for i in range(40)]
            + ["", "## Closed Threads", "- kapanmış eski iş"])

    def test_buyuk_kasada_en_yeni_kurallar_ve_ilk_kartlar_yuklenir(self):
        """23.11.2026: Beyin kasasında Kurallar tek başına bütçeyi aşıyordu; en yeni kurallar kesiliyor, Last-Session ve
        Threads boş geliyordu. Bütçe paylaşılır, Kurallar sondan okunur."""
        for satir_sonu in ("\n", "\r\n"):
            with self.subTest(satir_sonu=repr(satir_sonu)):
                shutil.rmtree(self.kasa, ignore_errors=True)
                self.buyuk_kasa(satir_sonu)
                metin = hafiza.baslangic()
                self.assertLessEqual(len(metin), hafiza.BUTCE + 1500, "bütçe aşılmaz (başlık ve işaretler hariç)")
                self.assertIn("Avukat; jargonsuz anlat.", metin, "Core tam gelir")
                kurallar = metin.split(f"## {SUREKLILIK}/Kurallar.md", 1)[1].split(f"## {SUREKLILIK}/Last-Session.md")[0]
                self.assertIn("# Kullanıcının düzeltmeleri", kurallar, "başlık kalır")
                self.assertIn("kural 399", kurallar, "en yeni kural yüklenir")
                self.assertNotIn("kural 000", kurallar, "en eskisi kalkar")
                self.assertIn('en eski satırlar gösterilmedi', kurallar)
                self.assertIn(f'hafiza_getir yol="{SUREKLILIK}/Kurallar.md"', kurallar)
                for satir in kurallar.splitlines():
                    if satir.startswith("- "):
                        self.assertRegex(satir, r"^- \d\d\.11: kural \d{3}, tarih sırasıyla eklenmiş bir düzeltme satırı$",
                                         "satır yarıdan kesilmez")
                self.assertGreater(kurallar.count("\n- "), 40, "Kurallar en büyük payı alır")
                self.assertIn("Kart 0:", metin, "en yeni kart (üstte) yüklenir")
                self.assertIn("konu 00:", metin, "ilk açık konu yüklenir")
                self.assertNotIn("kapanmış eski iş", metin)
                self.assertNotIn("\r", metin)
                self.assertNotIn(chr(0x2014), metin.split("\n", 1)[0], "başlıkta uzun tire yok")

    BOLUMLU_GIRIS = ["# Kural defteri", "", "Her madde kullanıcının açık bir kuralıdır; ayrıntı bağlı notta."]

    def bolumlu_kurallar(self, satir_sonu="\n"):
        """Bölümlü Kurallar (yapay): giriş, her işte geçerli kurallar, tek konuya ait bir bölüm, karışık kapsamlı bir
        bölüm; toplam 18 bin karakter civarı. Bölüm adları bilerek sıradan: kesim adlara bakmamalı."""
        satirlar = list(self.BOLUMLU_GIRIS) + ["", "## Birinci", ""]
        satirlar += [f"- 0{i % 9 + 1}.12: genel kural {i:02d}, her işte uygulanır ve hiç düşmemeli" for i in range(30)]
        satirlar += ["", "## İkinci", ""]
        satirlar += [f"- [kapsam: Masa] ürün kuralı {i:02d}: " + "masa ekranında uyulacak ayrıntı " * 8 for i in range(30)]
        satirlar += ["", "## Üçüncü", ""]
        satirlar += [f"- [kapsam: proje-{i:02d}] proje kuralı {i:02d}: " + "yalnız o işte geçerli " * 6 for i in range(40)]
        satirlar += ["- [kapsam: 2026-014] dosya kuralı: bilirkişi raporuna itiraz takvim günüyle sayılır",
                     "  devam satırı: aynı kuralın ikinci satırı"]
        (self.kasa / SUREKLILIK / "Kurallar.md").write_bytes(satir_sonu.join(satirlar).encode("utf-8"))

    @staticmethod
    def parca(metin, ad):
        """baslangic çıktısından bir dosyanın bloğu."""
        return metin.split(f"## {SUREKLILIK}/{ad}\n\n", 1)[1].split(f"\n\n## {SUREKLILIK}/", 1)[0]

    def test_bolumlu_kurallarda_ilk_bolum_her_zaman_gelir(self):
        """08.12.2026 (T098): Kurallar bölümlere ayrılınca "sondan koru" kesimi yalnız son bölümü bırakıyordu; her işte
        geçerli kurallar Arthur'a hiç ulaşmıyordu. Bölümlü dosyada sıra yapıdan çıkar."""
        for satir_sonu in ("\n", "\r\n"):
            with self.subTest(satir_sonu=repr(satir_sonu)):
                shutil.rmtree(self.kasa, ignore_errors=True)
                self.buyuk_kasa(satir_sonu)
                self.bolumlu_kurallar(satir_sonu)
                ham = (self.kasa / SUREKLILIK / "Kurallar.md").read_bytes().decode("utf-8").replace("\r\n", "\n").strip()
                self.assertGreater(len(ham), 17000, "gerçek boyutta bir dosya")
                metin = hafiza.baslangic()
                kurallar = self.parca(metin, "Kurallar.md")
                self.assertNotIn("\r", metin)
                for satir in self.BOLUMLU_GIRIS:
                    self.assertIn(satir, kurallar, "giriş gelir")
                for i in range(30):
                    self.assertIn(f"genel kural {i:02d},", kurallar, "ilk bölümün bütün satırları gelir")
                self.assertIn("ürün kuralı 00:", kurallar, "bütçe kalınca ikinci bölüm gelir")
                self.assertNotIn("ürün kuralı 29:", kurallar, "ikinci bölüm sığmaz")
                self.assertNotIn("proje kuralı 00", kurallar, "üçüncü bölüm yer kalmayınca gelmez")
                self.assertNotIn("dosya kuralı", kurallar, "dosya verilmeyince kapsamlı satır öne geçmez")
                yol = f'hafiza_getir yol="{SUREKLILIK}/Kurallar.md"'
                for bolum in ("## İkinci", "## Üçüncü"):
                    blok = kurallar.split(bolum, 1)[1].split("\n## ", 1)[0]
                    self.assertIn("gösterilmedi", blok, f"{bolum}: sığmayan bölümde işaret")
                    self.assertIn(yol, blok, f"{bolum}: tamamına giden yol")
                self.assertNotIn("gösterilmedi", kurallar.split("## İkinci", 1)[0], "tam gelen bölümde işaret yok")
                self.assertLess(kurallar.index("## Birinci"), kurallar.index("## İkinci"), "belgenin sırası korunur")
                for satir in kurallar.splitlines():
                    if "kural" in satir and satir.startswith("- "):
                        self.assertRegex(satir, r"(her işte uygulanır ve hiç düşmemeli|ayrıntı )$", "satır yarıdan kesilmez")
                self.assertLessEqual(len(kurallar), self.kurallar_payi(ham), "Kurallar kendi payını aşmaz")
                # Öteki paylar değişmez: aynı uzunlukta bölümsüz bir dosyayla Core, Last-Session, Threads birebir aynı
                duz = ham.replace("\n## ", "\n-- ")  # aynı uzunluk, bölüm yok
                self.assertEqual(len(duz), len(ham))
                (self.kasa / SUREKLILIK / "Kurallar.md").write_text(duz, encoding="utf-8")
                eski = hafiza.baslangic()
                for ad in ("Core.md", "Last-Session.md", "Threads.md"):
                    self.assertEqual(self.parca(metin, ad), self.parca(eski, ad), f"{ad} payı değişmez")
                self.assertLessEqual(len(metin), len(eski) + 200, "toplam çıktı eski kesimle aynı ölçüde")

    def kurallar_payi(self, ham):
        """Kurallar'ın baslangic'teki payı (öteki dosyaların gerçek boyutlarıyla)."""
        s = self.kasa / SUREKLILIK
        boylar = []
        for ad in hafiza.BASLANGIC:
            m = (s / ad).read_bytes().decode("utf-8").replace("\r\n", "\n")
            if ad == "Threads.md":
                m = hafiza._aktif_konular(m)
            boylar.append(len(ham) if ad == "Kurallar.md" else len(m.strip()))
        return hafiza._paylastir(boylar, [hafiza.AGIRLIK[a] for a in hafiza.BASLANGIC], hafiza.butce())[1]

    def test_bolumlu_kurallarda_dosyanin_kapsami_one_gecer(self):
        self.buyuk_kasa()
        self.bolumlu_kurallar()
        kurallar = self.parca(hafiza.baslangic(dosya="2026-014"), "Kurallar.md")
        self.assertIn("dosya kuralı: bilirkişi raporuna itiraz", kurallar, "dosyanın kapsamlı satırı gelir")
        self.assertIn("devam satırı: aynı kuralın ikinci satırı", kurallar, "çok satırlı madde bütün gelir")
        self.assertNotIn("proje kuralı 00", kurallar, "öteki kapsamlı satırlar sonra gelir")
        for i in range(30):
            self.assertIn(f"genel kural {i:02d},", kurallar, "ilk bölüm yine tam")
        ucuncu = kurallar.split("## Üçüncü", 1)[1]
        self.assertIn("gösterilmedi", ucuncu)
        self.assertLess(kurallar.index("## İkinci"), kurallar.index("dosya kuralı"), "çıktı belgenin sırasıyla yazılır")
        # kapsam eşleşmesi büyük harf ve Türkçe karakter duyarsız
        kucuk = hafiza._bolumlu_kisalt("# K\n\n## A\n\n- a\n\n## B\n\n- [kapsam: x] uzun " + "y" * 400
                                       + "\n- [Kapsam: İŞ-1] dosya kuralı", 300, "Kurallar.md", dosya="is-1")
        self.assertIn("dosya kuralı", kucuk)
        self.assertNotIn("uzun", kucuk)

    def test_bolumlu_kesim_paya_sigar(self):
        satirlar = ["# K", "", "giriş", "", "## A", ""] + [f"- a{i} " + "x" * 40 for i in range(20)]
        satirlar += ["", "## B", ""] + [f"- [kapsam: p{i}] " + "y" * 60 for i in range(20)]
        metin = "\n".join(satirlar)
        onceki = ""
        for pay in range(40, len(metin) + 200, 37):
            with self.subTest(pay=pay):
                sonuc = hafiza._kisalt(metin, pay, "K.md", True)
                if pay >= len(metin):
                    self.assertEqual(sonuc, metin, "sığan dosya olduğu gibi gelir")
                else:
                    self.assertLessEqual(len(sonuc), max(pay, len('[kısaltıldı: tamamı için hafiza_getir yol="K.md"]')))
                    self.assertIn('hafiza_getir yol="K.md"', sonuc)
                gorulen = [s for s in sonuc.splitlines() if s.startswith("- ")]
                self.assertEqual(gorulen, [s for s in satirlar if s.startswith("- ")][:len(gorulen)],
                                 "maddeler öncelik sırasıyla, atlamadan")
                self.assertGreaterEqual(len(gorulen), len([s for s in onceki.splitlines() if s.startswith("- ")]),
                                        "pay büyüdükçe kayıp olmaz")
                onceki = sonuc
        self.assertIsNone(hafiza._bolumlu_kisalt("# Düz\n- bir\n- iki", 5, "K.md"), "bölüm yoksa eski kesim")

    def test_butce_ayardan_okunur_ve_sinirlanir(self):
        self.buyuk_kasa()
        eski = ortak.ayar
        try:
            for deger, beklenen in ((None, hafiza.BUTCE), ("abc", hafiza.BUTCE), (10, hafiza.BUTCE_EN_AZ),
                                    (40000, 40000), (10 ** 9, hafiza.AZAMI)):
                ortak.ayar = lambda d=deger: {"hafiza_butce": d}
                self.assertEqual(hafiza.butce(), beklenen, deger)
            ortak.ayar = lambda: {"hafiza_butce": 40000}
            metin = hafiza.baslangic()
            self.assertNotIn("kısaltıldı", metin, "büyük bütçede her şey tam gelir")
            self.assertIn("kural 000", metin)
            self.assertIn("Kart 9:", metin)
        finally:
            ortak.ayar = eski

    def test_paylastirma(self):
        pay = hafiza._paylastir([100, 20000, 3000, 8000], [1, 2, 1, 1], 9000)
        self.assertEqual(pay[0], 100, "küçük parça tamamını alır")
        self.assertLessEqual(sum(pay), 9000)
        self.assertEqual(pay[1], 2 * pay[2], "Kurallar iki pay alır")
        self.assertEqual(hafiza._paylastir([100, 200, 0], [1, 2, 1], 9000), [100, 200, 0], "sığan her şey tam gelir")
        self.assertEqual(hafiza._paylastir([5000, 100], [1, 1], 3000), [2900, 100], "artan pay büyüğe kalır")


if __name__ == "__main__":
    unittest.main()
