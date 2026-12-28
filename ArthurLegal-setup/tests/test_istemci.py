"""İstemci testleri: Ed25519, Claude yapılandırması, yerel MCP sunucusu (sahte uzak sunucuyla)
ve güncelleyici (sahte GitHub yayınıyla). Ağa çıkmaz; her şey 127.0.0.1'de ve geçici klasörde.

    python -m unittest discover -s tests
"""
import contextlib
import http.server
import inspect
import io
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import zipfile
from pathlib import Path

BURASI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BURASI / "istemci"))
import ed25519  # noqa: E402

TEST_TOHUM = bytes(range(32))
KASA_TOHUM = bytes(range(32, 64))
YABANCI_TOHUM = bytes(range(64, 96))
# ARTHURLEGAL_SAYIM=0: alt süreçteki güncelleyici ve sunucu arthurlegal.ai'ye kullanım sayımı göndermez (T107;
# sayımın kendisi test_kullanim_sayimi.py'de sahte uçla sınanır).
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8", "ARTHURLEGAL_GUNCELLEME": "0", "AL_BILDIRIM": "0",
       "ARTHURLEGAL_SAYIM": "0"}
ENV.pop("ARTHURLEGAL_KOK", None)
MACOS = sys.platform == "darwin"
# Windows kısayolları (.lnk), Başlat menüsü ve %APPDATA% yapılandırmaları; macOS karşılıkları MacKurulumTesti'nde.
SADECE_WINDOWS = unittest.skipIf(MACOS, "Windows'a özgü (macOS: MacKurulumTesti)")

BECERILER = """# commercial-legal - Skill Referans Kitapcigi
## Icindekiler
- /commercial-legal:nda-review
## /commercial-legal:nda-review
# /nda-review
## Instructions
NDA incelemesi adımları. Gizlilik süresi.
## /commercial-legal:renewal
# /renewal
Yenileme adımları.
"""


def sahte_kok(kok: Path, surum="0.0.1", uzak="http://127.0.0.1:9/mcp", manifest="http://127.0.0.1:9/m.json",
              anahtarlar=None):
    (kok / "bin").mkdir(parents=True)
    shutil.copy2(BURASI / "bin" / "al.py", kok / "bin" / "al.py")
    s = kok / "surumler" / surum
    paket_yaz(s, surum)
    p = s / "paketler" / "hukuk-burosu"
    (p / "knowledge" / "skills").mkdir(parents=True)
    (p / "knowledge" / "references").mkdir(parents=True)
    (p / "SYSTEM_PROMPT.md").write_text("# SİSTEM\nArthurLegal Hukuk Bürosu talimatı.", encoding="utf-8")
    (p / "VERSION.md").write_text("1.9.0", encoding="utf-8")
    (p / "knowledge" / "firm-profile.md").write_text("# Büro Profili — [BÜRO_ADI]\n[DOLDUR]", encoding="utf-8")
    (p / "knowledge" / "skills" / "commercial-legal__skills.md").write_text(BECERILER, encoding="utf-8")
    (p / "knowledge" / "references" / "hmk-rehberi.md").write_text("# HMK\nIslah HMK m. 176.\nİstinaf süresi iki hafta.", encoding="utf-8")
    (s / "tapu").mkdir()  # genel derlemede Tapu bileşeni var (seçilirse kaydedilir)
    (s / "tapu" / "server.py").write_text("", encoding="utf-8")
    icerik = {"paketler": {"hukuk-burosu": "1.9.1"}}
    if anahtarlar is not None:
        icerik["anahtarlar"] = anahtarlar
    (s / "icerik.json").write_text(json.dumps(icerik), encoding="utf-8")
    f = kok / "firma"
    (f / "knowledge").mkdir(parents=True)
    (f / "buro").mkdir()
    (f / "firma.json").write_text(json.dumps({"kod": "t", "ad": "Test & Ortakları"}), encoding="utf-8")
    (f / "knowledge" / "firm-profile.md").write_text("# Büro Profili — Test & Ortakları", encoding="utf-8")
    (f / "buro" / "ek-3-kirmizi-hatlar.md").write_text("# Kırmızı hatlar", encoding="utf-8")
    (kok / "ayar.json").write_text(json.dumps({"uzak_mcp": uzak, "manifest_url": manifest, "api_url": "",
                                               "yayin_anahtari": ed25519.public_key(TEST_TOHUM).hex()}), encoding="utf-8")


def paket_yaz(s: Path, surum: str):
    (s / "istemci").mkdir(parents=True)
    for y in (BURASI / "istemci").glob("*.py"):
        shutil.copy2(y, s / "istemci" / y.name)
    if (BURASI / "istemci" / "arayuz").is_dir():                   # derle.py'deki gibi masa dosyaları da
        shutil.copytree(BURASI / "istemci" / "arayuz", s / "istemci" / "arayuz",
                        ignore=shutil.ignore_patterns("__pycache__"))
    (s / "surum.txt").write_text(surum, encoding="utf-8")


def sunucu_baslat(isleyici):
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), isleyici)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}"


# arthurlegal-mcp'nin taranmış Resmî Gazete eki sayfası: metin bloğu + MCP görüntü bloğu (+ masa için özet).
GORUNTULU_SONUC = {"content": [{"type": "text", "text": "{\"sayfa\": 2, \"toplam_sayfa\": 12}"},
                               {"type": "image", "data": "iVBORw0KGgo=", "mimeType": "image/png"}],
                   "structuredContent": {"sayfa": 2, "toplam_sayfa": 12}}


class SahteUzak(http.server.BaseHTTPRequestHandler):
    """ArthurLegal MCP taklidi: oturum başlığı verir, tools/call'a SSE ile cevap verir."""
    def log_message(self, *a):
        pass

    def do_POST(self):
        m = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if "id" not in m:
            self.send_response(202)
            self.end_headers()
            return
        if m["method"] == "initialize":
            sonuc = {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}, "serverInfo": {"name": "sahte"}}
        elif m["method"] == "tools/list":
            sonuc = {"tools": [{"name": n, "description": n, "inputSchema": {"type": "object"}}
                               for n in ("status", "tr_ictihat_ara", "tkgm_tapu_kaydi_oku")]
                     + [{"name": "ornek_yazan", "description": "yazar", "inputSchema": {"type": "object"},
                         "annotations": {"readOnlyHint": False}},
                        # arthurlegal-mcp 1.5.0'dan beri uzak uç da masa aracı ve görünüm işaretleri yayımlar
                        {"name": "al_masasi", "description": "uzak masa", "inputSchema": {"type": "object"},
                         "_meta": {"ui": {"resourceUri": "ui://arthurlegal/masa.html"},
                                   "ui/resourceUri": "ui://arthurlegal/masa.html"}},
                        {"name": "ornek_kartli", "description": "başka görünüm", "inputSchema": {"type": "object"},
                         "_meta": {"ui": {"resourceUri": "ui://baska/kart.html"}, "diger": 1}}]}
        else:
            if self.headers.get("Mcp-Session-Id") != "oturum-1":
                self.send_response(404)
                self.end_headers()
                return
            metin = json.dumps(m["params"], ensure_ascii=False)
            sonuc = (GORUNTULU_SONUC if m["params"].get("name") == "tr_resmi_gazete_ek_sayfa"
                     else {"content": [{"type": "text", "text": metin}]})
            govde = f"event: message\ndata: {json.dumps({'jsonrpc': '2.0', 'id': m['id'], 'result': sonuc})}\n\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            self.wfile.write(govde.encode("utf-8"))
            return
        ham = json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": sonuc}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Mcp-Session-Id", "oturum-1")
        self.send_header("Content-Length", str(len(ham)))
        self.end_headers()
        self.wfile.write(ham)


class Ed25519Testi(unittest.TestCase):
    def test_rfc8032_vektoru(self):
        sk = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
        self.assertEqual(ed25519.public_key(sk).hex(), "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
        imza = ed25519.sign(sk, b"")
        self.assertTrue(imza.hex().startswith("e5564300c360ac72"))
        self.assertTrue(ed25519.verify(ed25519.public_key(sk), b"", imza))
        self.assertFalse(ed25519.verify(ed25519.public_key(sk), b"x", imza))
        self.assertFalse(ed25519.verify(ed25519.public_key(sk), b"", imza[:-1] + bytes([imza[-1] ^ 1])))


class BuroSimgesiTesti(unittest.TestCase):
    """derle.py: büronun simgesi ArthurLegal simgesinin yerini alır; bozuk dosya almaz."""

    def setUp(self):
        sys.path.insert(0, str(BURASI / "yayin"))
        import derle
        self.derle = derle
        self.kok = Path(tempfile.mkdtemp())
        (self.kok / "bin").mkdir()
        (self.kok / "bin" / "arthurlegal.ico").write_bytes(b"\x00\x00\x01\x00arthurlegal")
        (self.kok / "firma" / "marka").mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.kok, ignore_errors=True)

    def test_buro_simgesi_yerine_gecer(self):
        (self.kok / "firma" / "marka" / "simge.ico").write_bytes(b"\x00\x00\x01\x00buro")
        ad = self.derle.buro_simgesi(self.kok / "firma", self.kok / "bin")
        self.assertRegex(ad, r"^buro-[0-9a-f]{8}\.ico$", "ad içeriğin özetini taşır: Windows simge önbelleği")
        self.assertEqual((self.kok / "bin" / "arthurlegal.ico").read_bytes(), b"\x00\x00\x01\x00buro")
        self.assertEqual((self.kok / "bin" / ad).read_bytes(), b"\x00\x00\x01\x00buro")
        (self.kok / "firma" / "marka" / "simge.ico").write_bytes(b"\x00\x00\x01\x00yeni")
        self.assertNotEqual(self.derle.buro_simgesi(self.kok / "firma", self.kok / "bin"), ad, "yeni simge yeni ad")

    def test_simge_yoksa_ya_da_ico_degilse_dokunulmaz(self):
        self.assertFalse(self.derle.buro_simgesi(self.kok / "firma", self.kok / "bin"))
        (self.kok / "firma" / "marka" / "simge.ico").write_bytes(b"\x89PNG")
        self.assertFalse(self.derle.buro_simgesi(self.kok / "firma", self.kok / "bin"))
        self.assertEqual((self.kok / "bin" / "arthurlegal.ico").read_bytes(), b"\x00\x00\x01\x00arthurlegal")
        self.assertEqual(sorted(p.name for p in (self.kok / "bin").iterdir()), ["arthurlegal.ico"])

    def test_baslangic_sayfasi_urun_adiyla(self):
        icerik = {"surum": "0.0.1", "paketler": {}}
        self.derle.rehber_yaz(self.kok, "Örnek Büro", icerik, "Örnek Büro Asistanı")
        sayfa = (self.kok / "rehber" / "baslangic.html").read_text(encoding="utf-8")
        self.assertIn("<title>Örnek Büro Asistanı Başlangıç</title>", sayfa)
        self.assertIn("<i data-os=\"windows\">Örnek Büro Asistanı · Tapu</i>", sayfa)
        self.assertIn("<i data-os=\"mac\">Örnek Büro Asistanı Tapu</i>", sayfa, "macOS uygulamasının adı")
        self.assertIn("<i>Örnek Büro Asistanı - Kaldır</i>", sayfa, "macOS'taki kaldırma uygulamasının adı (kur._kaldir_adi)")
        self.assertNotIn("{{", sayfa)
        # Dil bağlantısı üç dilli ve bayraklıdır; açık sayfanın dili işaretlidir.
        self.assertIn('<a href="baslangic.html" lang="tr" aria-current="page"><svg', sayfa)
        self.assertIn('<a href="baslangic-az.html" lang="az"><svg', sayfa)
        self.assertIn('<a href="baslangic-en.html" lang="en"><svg', sayfa)
        self.assertIn("<b>Always allow</b>", sayfa, "Claude Desktop'un arayüzü Türkçe değil")
        en = (self.kok / "rehber" / "baslangic-en.html").read_text(encoding="utf-8")
        self.assertIn("<title>Örnek Büro Asistanı Start</title>", en)
        self.assertIn("<i data-os=\"windows\">Örnek Büro Asistanı · Tapu</i>", en)
        self.assertIn("<i>Örnek Büro Asistanı - Uninstall</i>", en)
        self.assertIn('<a href="baslangic.html" lang="tr"><svg', en)
        self.assertIn('<a href="baslangic-en.html" lang="en" aria-current="page"><svg', en)
        az = (self.kok / "rehber" / "baslangic-az.html").read_text(encoding="utf-8")
        self.assertIn('<html lang="az">', az)
        self.assertIn('<a href="baslangic-az.html" lang="az" aria-current="page"><svg', az)
        self.assertIn("<i data-os=\"windows\">Örnek Büro Asistanı · Tapu</i>", az)
        self.assertIn("<b>Always allow</b>", az, "Claude Desktop'un menüleri çevrilmez")
        self.assertNotIn("{{", az)
        self.assertNotIn("{{", en)
        # Azerbaycanca sayfa: kaldırma uygulamasının adı Azerbaycanca.
        self.assertIn("<i>Örnek Büro Asistanı - Sil</i>", az)
        self.derle.rehber_yaz(self.kok, "", icerik)
        sayfa = (self.kok / "rehber" / "baslangic.html").read_text(encoding="utf-8")
        self.assertIn("<title>Arthur Başlangıç</title>", sayfa)
        self.assertIn("<i>Arthur&#x27;u Kaldır</i>", sayfa)
        # T086: arthurlegal.ai görünümü. Logo (simge.yatay_svg; yanında ARTHURLEGAL etiketi yok, A61) ve Inter yazı tipi
        # (SIL OFL) sayfanın yanındadır: sayfa internetsiz açılır. Üç sayfada da tire yok.
        import re
        for ad in ("baslangic.html", "baslangic-en.html", "baslangic-az.html"):
            metin = (self.kok / "rehber" / ad).read_text(encoding="utf-8")
            self.assertIn('<div class="logo"><svg viewBox="0 0 290 100" role="img" aria-label="Arthur">', metin, ad)
            self.assertIn('src:url(inter-latin-ext.woff2) format("woff2")', metin, ad)
            self.assertIn('font:16.5px/1.6 Inter,"Segoe UI",system-ui', metin, "yazı tipi yoksa sistem yazı tipi")
            self.assertNotRegex(metin, "[\u2013\u2014]", ad)
            self.assertNotIn("ARTHURLEGAL", metin.replace("ARTHURLEGAL_DURUM", ""), ad)
            self.assertNotRegex(metin, r"(src|href)=\"?https?://[^\"]*\.(woff2?|css)", "yazı tipi ve stil internetten gelmez")
        for ad in ("inter-latin.woff2", "inter-latin-ext.woff2"):
            self.assertTrue((self.kok / "rehber" / ad).read_bytes().startswith(b"wOF2"), ad)
        self.assertIn("SIL Open Font License", (self.kok / "rehber" / "INTER-OFL.txt").read_text(encoding="utf-8"))

    def test_zip_talimati_iki_dilde(self):
        """Akıllı Uygulama Denetimi internetten gelen .cmd'yi engeller: işaret ayıklamadan önce kaldırılır."""
        self.assertIn("Engellemeyi Kaldır", self.derle.ZIP_BENIOKU)
        self.assertIn("Tümünü Ayıkla...", self.derle.ZIP_BENIOKU)
        self.assertIn("Unblock", self.derle.ZIP_README)
        self.assertIn("Extract All...", self.derle.ZIP_README)
        self.assertLess(self.derle.ZIP_BENIOKU.index("Engellemeyi Kaldır"), self.derle.ZIP_BENIOKU.index("Tümünü Ayıkla"))
        # Azerbaycanca talimat (OXU.txt): Windows'un düğmeleri İngilizce adlarıyla, aynı sırayla.
        oxu = self.derle.ZIP_OXU
        self.assertLess(oxu.index("Unblock (Bloku götür)"), oxu.index("Extract All... (Hamısını çıxar...)"))
        self.assertIn("3,7", oxu)
        for metin in (self.derle.ZIP_BENIOKU, self.derle.ZIP_README):
            self.assertIn("OXU.txt", metin, "öteki iki dosya Azerbaycanca talimatı gösterir")
        self.assertEqual(oxu.count("\n"), oxu.count("\r\n"), "Not Defteri için CRLF")

    def test_lisans_sayfasi_uc_dilde(self):
        """Lisans sayfası dile göre: önsöz o dilde, lisans metinleri üçünde de aynı İngilizce asıllar. Azerbaycanca önsöz
        de bağlayıcı metnin İngilizce lisanslar olduğunu ve kabul düğmesinin sihirbazdaki adını yazar."""
        import re
        kurulum = BURASI / "kurulum"
        self.assertEqual([d for d, _, _ in self.derle.LISANS_DOSYALARI], ["tr", "en", "az"])
        self.assertEqual(set(self.derle.LISANS_BASLIKLARI), {"tr", "en", "az"})
        self.assertEqual({len(b) for b in self.derle.LISANS_BASLIKLARI.values()}, {4})
        iss = (kurulum / "ArthurLegal.iss").read_text(encoding="utf-8-sig")
        for dil, onsoz, dosya in self.derle.LISANS_DOSYALARI:
            ham = (kurulum / onsoz).read_bytes()
            self.assertFalse(ham.startswith(b"\xef\xbb\xbf"), "önsöz BOM'suzdur; BOM'u lisans_yaz ekler")
            self.assertIn(f'Name: "{dil}"; MessagesFile:', iss)
            self.assertIn(f'LicenseFile: "{{#Kaynak}}\\{dosya}"', iss)
            self.assertIn(f'Source: "{{#Kaynak}}\\{dosya}"; DestDir: "{{app}}"', iss)
        az = " ".join((kurulum / "lisans_onsoz_az.txt").read_text(encoding="utf-8").split())  # satır kırılımından bağımsız
        self.assertIn("Hüquqi qüvvəyə malik olan ingiliscə lisenziya mətnləridir", az)
        self.assertIn("bu xülasə yalnız məlumat məqsədi daşıyır", az)
        isl = (kurulum / "Azerbaijani.isl").read_text(encoding="utf-8-sig")
        kabul = re.search(r"(?m)^LicenseAccepted=(.*)$", isl).group(1).replace("&", "")
        self.assertIn(f'"{kabul}"', az, "önsöz, sihirbazdaki kabul seçeneğinin adını yazar")
        self.assertEqual(az.count("•"), (kurulum / "lisans_onsoz.txt").read_text(encoding="utf-8").count("•"))


class KurulumBetigiTesti(unittest.TestCase):
    """Üzerine kurulum: kısayollar kurulan sürümün koduyla yazılır, Başlat menüsü klasörü ürün adından gelir."""

    def test_kurulum_ayar_json_u_ezmez(self):
        """23.11.2026: yeniden kurulum ayar.json'u ezip kullanıcının anahtarlarını (hafiza_dizini, bildirim) siliyordu.
        Windows kurulumu, macOS paketi ve zip yolu dosyayı ayar.yeni.json olarak bırakır; kur --kurulum birleştirir."""
        import kur
        import ortak
        iss = (BURASI / "kurulum" / "ArthurLegal.iss").read_text(encoding="utf-8-sig")
        self.assertIn(r'Source: "{#Kaynak}\ayar.json"; DestDir: "{app}"; DestName: "ayar.yeni.json"', iss)
        self.assertNotRegex(iss, r'(?m)^Source: "\{#Kaynak\}\\ayar\.json"; DestDir: "\{app\}"; Flags')
        self.assertEqual(ortak.YENI_AYAR, "ayar.yeni.json")
        mac = (BURASI / "yayin" / "derle_macos.py").read_text(encoding="utf-8")
        self.assertIn('ortak.json_yaz(kok / ortak.YENI_AYAR, {', mac)
        self.assertNotIn('ortak.json_yaz(kok / "ayar.json"', mac)
        self.assertIn("ortak.YENI_AYAR", inspect.getsource(kur.zip_kurulum))
        for anahtar in ("manifest_url", "yedek_depo", "kanal", "uzak_mcp", "yayin_anahtari", "dagitim_deposu", "jeton", "simge"):
            self.assertIn(anahtar, ortak.YAYINCI_AYARLARI, "derle.py'nin yazdığı her anahtar yayıncınındır")
        for anahtar in ("hafiza_dizini", "hafiza_butce", "bildirim"):
            self.assertNotIn(anahtar, ortak.YAYINCI_AYARLARI, "kullanıcının anahtarı korunur")

    def test_ayar_birlestirme(self):
        import ortak
        with tempfile.TemporaryDirectory() as t:
            kok = Path(t)
            oku = lambda: json.loads((kok / "ayar.json").read_text(encoding="utf-8"))  # noqa: E731
            yeni = lambda veri: (kok / "ayar.yeni.json").write_text(  # noqa: E731
                veri if isinstance(veri, str) else json.dumps(veri), encoding="utf-8")
            self.assertFalse(ortak.ayar_birlestir(kok), "yeni dosya yoksa bir şey yapılmaz")
            self.assertFalse((kok / "ayar.json").exists())
            yeni({"uzak_mcp": "https://u/mcp", "simge": "buro-1.ico", "jeton": "j"})
            self.assertTrue(ortak.ayar_birlestir(kok))
            self.assertEqual(oku(), {"uzak_mcp": "https://u/mcp", "simge": "buro-1.ico", "jeton": "j"}, "ilk kurulum")
            self.assertFalse((kok / "ayar.yeni.json").exists())
            (kok / "ayar.json").write_text(json.dumps({**oku(), "hafiza_dizini": "C:/Beyin", "bildirim": False}),
                                           encoding="utf-8")
            once = oku()
            yeni("bozuk")
            self.assertFalse(ortak.ayar_birlestir(kok))
            self.assertEqual(oku(), once, "okunamayan yeni dosya ayara dokunmaz")
            self.assertFalse((kok / "ayar.yeni.json").exists(), "bozuk dosya her çalışmada yeniden denenmez")
            yeni({"uzak_mcp": "https://u2/mcp", "manifest_url": "https://m"})
            self.assertTrue(ortak.ayar_birlestir(kok))
            self.assertEqual(oku(), {"uzak_mcp": "https://u2/mcp", "manifest_url": "https://m", "hafiza_dizini": "C:/Beyin",
                                     "bildirim": False},
                             "yayıncı anahtarları yeni dosyadan (eski jeton ve büro simgesi kalkar), kullanıcınınkiler korunur")

    def test_uzerine_kurulum_yeni_kodla_ve_yeni_klasorle(self):
        iss = (BURASI / "kurulum" / "ArthurLegal.iss").read_text(encoding="utf-8-sig")
        self.assertIn("UsePreviousGroup=no", iss, "Inno önceki kurulumun menü klasörünü yeniden kullanırdı")
        sil, kur = iss.find(r"DeleteFile(ExpandConstant('{app}\aktif.txt'))"), iss.find("kur --kurulum --kisayol")
        self.assertTrue(0 < sil < kur, "al.py aktif.txt'deki eski sürümü seçerdi; önce silinmeli")
        # Kaldırma kısayolunun adı üç dilde de kur._kaldir_adi ile aynı olmalı.
        self.assertIn('#define KaldirAdiTr "Arthur\'u Kaldır"', iss)
        self.assertIn('#define KaldirAdiTr UrunAd + " - Kaldır"', iss)
        self.assertIn('#define KaldirAdiEn "Uninstall Arthur"', iss)
        self.assertIn('#define KaldirAdiEn UrunAd + " - Uninstall"', iss)
        self.assertIn('Name: "{group}\\{cm:KaldirAdi}"', iss)
        import kur
        for dil, ek in (("tr", "Tr"), ("en", "En"), ("az", "Az")):
            varsayilan, urun_eki = kur.KALDIR_ADLARI[dil]
            self.assertIn(f'#define KaldirAdi{ek} "{varsayilan}"', iss)
            self.assertIn(f'#define KaldirAdi{ek} UrunAd + "{urun_eki}"', iss)
            self.assertIn(f"{dil}.KaldirAdi={{#KaldirAdi{ek}}}", iss)

    def test_iki_dil_ve_dil_kur_py_ye_gecer(self):
        """Kurulum İngilizce, Türkçe ve Azerbaycanca; dil sorulur, lisans sayfası dile göre, seçilen dil kur.py'ye
        --dil ile geçer."""
        iss = (BURASI / "kurulum" / "ArthurLegal.iss").read_text(encoding="utf-8-sig")
        self.assertIn('Name: "en"; MessagesFile: "compiler:Default.isl"; LicenseFile: "{#Kaynak}\\LICENSE.txt"', iss)
        self.assertIn('Name: "tr"; MessagesFile: "compiler:Languages\\Turkish.isl"; LicenseFile: "{#Kaynak}\\LISANS.txt"', iss)
        self.assertIn('Name: "az"; MessagesFile: "Azerbaijani.isl"; LicenseFile: "{#Kaynak}\\LISENZIYA.txt"', iss)
        self.assertIn("ShowLanguageDialog=yes", iss)
        self.assertIn("kur --kurulum --kisayol --dil ' +\n       ActiveLanguage", iss)
        for dil in ("en", "tr", "az"):  # sayfa her dilde Türkçe açılır; bayraklar AZ ve EN sayfalarına götürür (A107)
            self.assertIn(f"{dil}.RehberDosyasi=baslangic.html", iss)
        self.assertNotIn("Her zaman izin ver'i seçin", iss, "Claude Desktop'un düğmesi İngilizce: Always allow")
        import re
        import ortak
        diller = re.findall(r'(?m)^Name: "(\w+)"; MessagesFile:', iss)
        self.assertEqual(sorted(diller), sorted(ortak.DILLER), "sihirbazın dilleri kur.py --dil seçenekleriyle aynı")
        self.assertEqual(diller[0], "en", "Windows'un diline uyan dil yoksa ilk dil (İngilizce) seçili gelir")
        # Her özel ileti üç dilde de tanımlı olmalı; CustomMessage('X') tanımsız ileti çalışırken hata verir.
        tanimli = {dil: set(re.findall(rf"^{dil}\.(\w+)=", iss, re.M)) for dil in ("en", "tr", "az")}
        self.assertEqual(tanimli["en"], tanimli["tr"])
        kullanilan = set(re.findall(r"CustomMessage\('(\w+)'\)", iss)) | set(re.findall(r"\{cm:(\w+)\}", iss))
        self.assertTrue(kullanilan, "özel iletiler kullanılıyor")
        self.assertLessEqual(kullanilan, tanimli["en"])
        self.assertLessEqual(kullanilan, tanimli["az"])

    def test_her_ingilizce_iletinin_azerbaycancasi_var(self):
        """[Messages] ve [CustomMessages]: her en. satırının (#if dalları dâhil) bir az. karşılığı vardır; yer tutucular
        (%1, %n, {#UrunAd}) ve sohbete yazılan sabit ifade aynıdır. Eksik ileti sihirbazda İngilizce görünürdü."""
        import re
        iss = (BURASI / "kurulum" / "ArthurLegal.iss").read_text(encoding="utf-8-sig")
        satirlar = {dil: re.findall(rf"(?m)^{dil}\.(\w+)=(.*)$", iss) for dil in ("en", "tr", "az")}
        self.assertGreater(len(satirlar["en"]), 40)
        for dil in ("tr", "az"):  # sayı da aynı: ReadyLabel1 iki #if dalında iki kez
            self.assertEqual([ad for ad, _ in satirlar[dil]], [ad for ad, _ in satirlar["en"]], dil)
        yer_tutucu = re.compile(r"%\d|%n|\{#\w+\}|/MODULLER=[\w,]+|'Arthur Masası'nı aç'|'Always allow'")
        for (ad, en), (_, az) in zip(satirlar["en"], satirlar["az"]):
            with self.subTest(ileti=ad):
                self.assertTrue(az.strip(), "boş çeviri")
                beklenen = [y.replace("KaldirAdiEn", "KaldirAdiAz") for y in yer_tutucu.findall(en)]
                self.assertEqual(sorted(yer_tutucu.findall(az)), sorted(beklenen))
        az = dict(satirlar["az"])
        for ad in ("ModulAdliye", "ModulTapu", "ModulMask"):
            self.assertEqual(az[ad], dict(satirlar["en"])[ad], "ürün adı çevrilmez")
        self.assertEqual((az["ArayuzYeni"], az["ArayuzKlasik"]), ("Arthur yeni interfeys", "Tətbiqin öz söhbəti (klassik)"))
        for ad in ("AsistanClaude", "AsistanChatGPT"):
            self.assertEqual(az[ad], dict(satirlar["en"])[ad], "uygulama adı çevrilmez")

    def test_azerbaycanca_ileti_dosyasi(self):
        """kurulum/Azerbaijani.isl: Inno Setup'la gelmeyen dilin ileti dosyası. UTF-8 BOM'lu (BOM'suz dosyayı Inno ANSI
        sanar), dil kimliği Azerbaycanca (Latin), ve bu bilgisayarda Inno Setup kuruluysa Default.isl'deki her iletinin
        aynı yer tutucularla karşılığı var."""
        import re
        yol = BURASI / "kurulum" / "Azerbaijani.isl"
        self.assertTrue(yol.read_bytes().startswith(b"\xef\xbb\xbf"))
        metin = yol.read_text(encoding="utf-8-sig")
        self.assertIn("\nLanguageName=Az<0259>rbaycan dili\n", metin.replace("\r\n", "\n"))
        self.assertIn("\nLanguageID=$042C\n", metin.replace("\r\n", "\n"))

        def iletiler(ham):
            bolum, sonuc = "", {}
            for satir in ham.splitlines():
                if satir.startswith("["):
                    bolum = satir.strip()
                elif satir.strip() and not satir.startswith(";") and bolum != "[LangOptions]":
                    ad, _, deger = satir.partition("=")
                    sonuc[bolum, ad] = deger
            return sonuc
        az = iletiler(metin)
        self.assertGreater(len(az), 280)
        for ad in ("ButtonNext", "ButtonBack", "ButtonInstall", "ButtonCancel", "ButtonFinish"):
            self.assertIn(("[Messages]", ad), az)
        self.assertEqual([az["[Messages]", ad].replace("&", "") for ad in ("ButtonInstall", "ButtonCancel", "ButtonFinish")],
                         ["Quraşdır", "Ləğv et", "Bitir"])
        adaylar = [Path(os.environ.get(v, "")) / "Inno Setup 6" / "Default.isl" for v in ("ProgramFiles(x86)", "ProgramFiles")]
        adaylar.insert(0, Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Inno Setup 6" / "Default.isl")
        varsayilan = next((a for a in adaylar if a.is_file()), None)
        if varsayilan is None:
            self.skipTest("Inno Setup 6 kurulu değil: Default.isl ile karşılaştırma atlandı")
        en = iletiler(varsayilan.read_text(encoding="utf-8-sig"))
        self.assertEqual(set(en) - set(az), set(), "Default.isl'de olup çevrilmemiş ileti")
        self.assertEqual(set(az) - set(en), set(), "Inno Setup'ın tanımadığı ileti")
        yer_tutucu = re.compile(r"%\d|%n|\[[a-z/]+\]")
        for anahtar, deger in en.items():
            with self.subTest(ileti=anahtar[1]):
                self.assertEqual(sorted(yer_tutucu.findall(az[anahtar])), sorted(yer_tutucu.findall(deger)))
                self.assertEqual(az[anahtar].count("&"), deger.count("&"), "kısayol tuşu işareti")
                self.assertEqual(bool(az[anahtar]), bool(deger))

    def test_aktif_yoksa_en_yeni_surum(self):
        """Kurulumun dayandığı kural: aktif.txt silinince al.py en yeni sürüm klasörünü seçer."""
        with tempfile.TemporaryDirectory() as t:
            kok = Path(t) / "kok"
            sahte_kok(kok, surum="0.0.1")
            paket_yaz(kok / "surumler" / "0.0.2", "0.0.2")
            (kok / "aktif.txt").write_text("0.0.1", encoding="utf-8")
            kod = f"import runpy; print(runpy.run_path(r'{kok / 'bin' / 'al.py'}')['etkin_dizin']())"
            secilen = lambda: Path(subprocess.run([sys.executable, "-c", kod], env=ENV, capture_output=True,  # noqa: E731
                                                  text=True, check=True).stdout.strip()).name
            self.assertEqual(secilen(), "0.0.1")
            (kok / "aktif.txt").unlink()
            self.assertEqual(secilen(), "0.0.2")


@SADECE_WINDOWS
class ClaudeAyariTesti(unittest.TestCase):
    def calistir(self, komut, kok, appdata, yerel):
        kod = f"import sys; sys.path.insert(0, r'{kok}/surumler/0.0.1/istemci'); import claude_ayari, json; print(json.dumps([str(y) for y in claude_ayari.{komut}()]))"
        env = {**ENV, "APPDATA": str(appdata), "LOCALAPPDATA": str(yerel), "HOME": str(kok.parent / "ev")}
        return json.loads(subprocess.run([sys.executable, "-c", kod], env=env, capture_output=True, text=True, encoding="utf-8", check=True).stdout)

    def test_birlestirir_yedekler_kaldirir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            appdata, yerel = t / "Roaming", t / "Local"
            msix = yerel / "Packages" / "Claude_abc" / "LocalCache" / "Roaming" / "Claude"
            msix.mkdir(parents=True)
            yapi = msix / "claude_desktop_config.json"
            yapi.write_text(json.dumps({"preferences": {"x": 1}, "mcpServers": {"arthur-mask": {"command": "m"}}}), encoding="utf-8")
            self.assertEqual(len(self.calistir("kaydet", t / "kok", appdata, yerel)), 1)
            veri = json.loads(yapi.read_text(encoding="utf-8"))
            self.assertEqual(veri["preferences"], {"x": 1})
            self.assertEqual(set(veri["mcpServers"]), {"arthur-mask", "arthurlegal-yerel", "arthur-tapu"})
            self.assertFalse((appdata / "Claude").exists(), "klasik yol yokken MSIX varsa klasik oluşturulmamalı")
            self.assertEqual(len(list(msix.glob("claude_desktop_config.arthurlegal-yedek-*.json"))), 1)
            self.assertEqual(self.calistir("kaydet", t / "kok", appdata, yerel), [], "ikinci kayıt değişiklik yapmamalı")
            mask = yerel / "Programs" / "Arthur Mask" / "runtime"
            mask.mkdir(parents=True)
            (mask / "python.exe").write_bytes(b"")
            self.calistir("kaydet", t / "kok", appdata, yerel)
            self.assertNotIn("arthur-uyap", json.loads(yapi.read_text(encoding="utf-8"))["mcpServers"],
                             "UYAP bu kurulumda yokken kaydedilmemeli")
            (t / "kok" / "surumler" / "0.0.1" / "uyap").mkdir()
            (t / "kok" / "surumler" / "0.0.1" / "uyap" / "server.py").write_text("", encoding="utf-8")
            (t / "kok" / "surumler" / "0.0.1" / "uyap" / "ekran.py").write_text("", encoding="utf-8")
            self.calistir("kaydet", t / "kok", appdata, yerel)
            uyap = json.loads(yapi.read_text(encoding="utf-8"))["mcpServers"]["arthur-uyap"]
            self.assertEqual(uyap["command"], str(mask / "python.exe"))
            self.assertEqual(uyap["args"][-1], "uyap")
            # UYAP avukat paketiyle gelir (3.0.0): yalnız Courthouse ve ArthurMask seçildiyse kaydedilmez.
            (t / "kok" / "moduller.json").write_text(json.dumps({"moduller": ["adliye", "mask"]}), encoding="utf-8")
            self.calistir("kaydet", t / "kok", appdata, yerel)
            self.assertNotIn("arthur-uyap", json.loads(yapi.read_text(encoding="utf-8"))["mcpServers"],
                             "avukat paketi yokken UYAP kaydı silinmeli")
            (t / "kok" / "moduller.json").write_text(json.dumps({"moduller": ["kurumsal", "mask"]}), encoding="utf-8")
            self.calistir("kaydet", t / "kok", appdata, yerel)
            self.assertIn("arthur-uyap", json.loads(yapi.read_text(encoding="utf-8"))["mcpServers"])
            self.calistir("sil", t / "kok", appdata, yerel)
            veri = json.loads(yapi.read_text(encoding="utf-8"))
            self.assertEqual(set(veri["mcpServers"]), {"arthur-mask"})
            self.assertEqual(veri["preferences"], {"x": 1})

    def test_claude_data_yolunu_bulur(self):
        """Claude Desktop 6.x (Windows) ayarı %LOCALAPPDATA%\\Claude-Data\\claude_<kimlik> altında tutar; kayıt oraya gitmeli."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            appdata, yerel = t / "Roaming", t / "Local"
            veri_klasoru = yerel / "Claude-Data" / "claude_pzs8sxrjxfjjc"
            veri_klasoru.mkdir(parents=True)
            yapi = veri_klasoru / "claude_desktop_config.json"
            yapi.write_text(json.dumps({"preferences": {"x": 1}}), encoding="utf-8")
            self.assertEqual(self.calistir("kaydet", t / "kok", appdata, yerel), [str(yapi)])
            veri = json.loads(yapi.read_text(encoding="utf-8"))
            self.assertEqual(veri["preferences"], {"x": 1})
            self.assertIn("arthurlegal-yerel", veri["mcpServers"])
            self.assertFalse((appdata / "Claude").exists(), "Claude-Data varken klasik yol oluşturulmamalı")
            self.calistir("sil", t / "kok", appdata, yerel)
            self.assertNotIn("arthurlegal-yerel", json.loads(yapi.read_text(encoding="utf-8"))["mcpServers"])


@SADECE_WINDOWS
class KisayolTesti(unittest.TestCase):
    """UYAP için tek simge (UYAP Dashboard) yalnız köprü ve ArthurMask birlikteyse; Mask'in Python'unda açılır."""

    LISTE = "import kur; print(json.dumps([[y.name, str(h), a] for y, h, a, _ in kur._kisayol_listesi()]))"
    AC = ("import kisayol, ortak; k = []; ortak.arka_planda = lambda a, o=None: k.append([[str(x) for x in a], "
          "{d: o.get(d) for d in ('HF_HUB_OFFLINE', 'PYTHONNOUSERSITE')}]); print(json.dumps([kisayol.uyap_ekran(), k]))")

    def calistir(self, t, kod):
        tam = f"import sys, json; sys.path.insert(0, r'{t / 'kok'}/surumler/0.0.1/istemci'); {kod}"
        env = {**ENV, "APPDATA": str(t / "Roaming"), "LOCALAPPDATA": str(t / "Local"), "USERPROFILE": str(t / "ev"),
               "HOME": str(t / "ev"), "ARTHURLEGAL_PROJE_KOKU": str(t / "projeler")}
        cikti = subprocess.run([sys.executable, "-c", tam], env=env, capture_output=True, text=True,
                               encoding="utf-8", check=True).stdout
        return json.loads(cikti.strip().splitlines()[-1])       # işleyicinin uyarı satırından sonra

    BASLAT = ("import kisayol, webbrowser; acilan = []; webbrowser.open = lambda u: acilan.append('rehber'); "
              "kisayol.masa = lambda *a: acilan.append('masa') or 0; kisayol.claude_ac = lambda: 'açık'; "
              "kisayol.baslat(); kisayol.baslat(); print(json.dumps([acilan, kisayol.masa_adresi()]))")

    def test_uyap_ozeti_yalniz_saat_ve_sayi(self):
        """Masanın UYAP ekranı köprünün özetini okur: tanınan alanlar geçer, başka alan (ör. esas numarası) geçmez;
        hız sayacı yalnız bugünse."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            veri = t / "uyap"
            veri.mkdir()
            (veri / "durum-ozeti.json").write_text(json.dumps({
                "surum": "2.0.0", "son_islem": "2026-10-28T09:12", "sonuc": "hazir_degil", "mesaj": "x" * 500,
                "gorulen": {"tebligatlar": "09:10"}, "esas_no": "2025/1234", "gunluk_sinir": 200}), encoding="utf-8")
            (veri / "hiz.json").write_text(json.dumps({"gun": time.strftime("%Y-%m-%d"), "gunluk": 7,
                                                       "bekle_bitis": time.time() + 120}), encoding="utf-8")
            kod = (f"import os; os.environ['UYAP_VERI'] = r'{veri}'; import ortak; "
                   "print(json.dumps(ortak.uyap_ozeti()))")
            o = self.calistir(t, kod)
            self.assertNotIn("esas_no", o)
            self.assertEqual((o["sonuc"], o["gorulen"], o["bugun_istek"], o["gunluk_sinir"]),
                             ("hazir_degil", {"tebligatlar": "09:10"}, 7, 200))
            self.assertEqual(len(o["mesaj"]), 240)
            self.assertGreater(o["bekleme_kalan_sn"], 0)
            (veri / "hiz.json").write_text(json.dumps({"gun": "2000-01-01", "gunluk": 99}), encoding="utf-8")
            self.assertNotIn("bugun_istek", self.calistir(t, kod), "dünkü sayaç gösterilmez")

    def test_calistir_masayi_ve_rehberi_her_acilista_acar(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            acilan, adres = self.calistir(t, self.BASLAT)
            # Başlangıç sayfası önce: masa mesajı araçlar Claude'a ulaşınca gelir ve Claude öne çıkar (24.11.2026).
            self.assertEqual(acilan, ["rehber", "masa", "rehber", "masa"], "başlangıç sayfası her tıklamada açılır")
            self.assertTrue(adres.startswith("claude://claude.ai/new?q=Arthur%20Masas%C4%B1%27n%C4%B1%20a%C3%A7"))
            import urllib.parse
            mesaj = urllib.parse.unquote(adres.split("?q=", 1)[1])
            # 21.11.2026: düz mesajla Claude masayı uzak bağlayıcıdan açıyordu; mesaj yerel sunucuyu adıyla söyler.
            # 06.12.2026 (A77, T073): mesaj yalnız bu satırdır; parantezli model satırı kalktı.
            self.assertEqual(mesaj, "Arthur Masası'nı aç: bu bilgisayardaki arthurlegal-yerel sunucusunun al_masasi aracını çağır.")
            for eski in ("(", "Opus", "Claude hatırlar", "bağlayıcı değildir"):
                self.assertNotIn(eski, mesaj, "parantezli model satırı yok")
            self.assertLess(len(adres), 2000, "bağlantı kısa kalır")

    def test_masa_mesaji_yerel_araclar_claudea_ulasinca_acilir(self):
        """24.11.2026: Claude Desktop'un penceresi hemen açılır, bilgisayardaki sunucuların araçları Claude'a 15 sn sonra
        duyurulur; o arada gönderilen masa mesajında Claude yerel al_masasi'yi göremez, masa uzaktan açılır. Simge,
        Claude Desktop yeni açıldıysa mesajı Claude Desktop'un günlüğünde arthurlegal-yerel duyurulunca açar."""
        import kisayol
        saat = lambda z: time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(z))  # noqa: E731
        with tempfile.TemporaryDirectory() as t:
            gunluk = Path(t) / "main.log"
            simdi = time.time()
            eski = (f"{saat(simdi - 3600)} [info] Starting app {{\n"
                    f"{saat(simdi - 3590)} [info] [localMcpBridge] announcing arthurlegal-yerel: 129 tool(s)\n")
            bekle = lambda **k: kisayol.yerel_sunucuyu_bekle(gunluk=gunluk, aralik=0.02, **k)  # noqa: E731
            # Uzun süredir açık ve araçlar duyurulmuş: beklemez.
            gunluk.write_text(eski, encoding="utf-8")
            self.assertEqual(bekle(), "hazır")
            # Yeni açılmış, araçlar henüz duyurulmamış: duyuru gelene kadar bekler.
            gunluk.write_text(eski + f"{saat(simdi - 2)} [info] Starting app {{\n", encoding="utf-8")
            yaz = threading.Timer(0.3, lambda: gunluk.open("a", encoding="utf-8").write(
                f"{saat(time.time())} [info] [localMcpBridge] announcing arthurlegal-yerel: 129 tool(s)\n"))
            yaz.start()
            t0 = time.monotonic()
            self.assertEqual(bekle(), "hazır")
            self.assertGreaterEqual(time.monotonic() - t0, 0.25)
            yaz.join()
            # Bu süreç başlattıysa eski oturumun duyurusu sayılmaz: yeni açılış ve duyuru beklenir.
            gunluk.write_text(eski, encoding="utf-8")
            self.assertEqual(bekle(baslatildi=time.time(), sure=0.3), "zaman aşımı")
            # Açılıştan beri süre doldu (arthurlegal-yerel kapalı olabilir): mesaj yine açılır.
            gunluk.write_text(f"{saat(simdi - 60)} [info] Starting app {{\n", encoding="utf-8")
            self.assertEqual(bekle(), "zaman aşımı")
            # Açılış satırı yok ya da günlük yok: beklenmez (önceki davranış).
            gunluk.write_text("başka bir satır\n", encoding="utf-8")
            self.assertEqual(bekle(), "bilinmiyor")
            self.assertEqual(kisayol.yerel_sunucuyu_bekle(gunluk=Path(t) / "yok.log", aralik=0.02), "bilinmiyor")
        # Gerçek Claude Desktop günlüğünün satırları (24.11.2026, Windows MSIX).
        self.assertEqual(kisayol.CLAUDE_ACILIS, "] Starting app")
        self.assertEqual(kisayol.YEREL_DUYURU, "[localMcpBridge] announcing arthurlegal-yerel")

    def test_ekran_kisayolu_ve_acilisi(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            uyap = t / "kok" / "surumler" / "0.0.1" / "uyap"
            uyap.mkdir()
            (uyap / "ekran.py").write_text("", encoding="utf-8")
            adlar = [s[0] for s in self.calistir(t, self.LISTE)]
            self.assertFalse([a for a in adlar if "UYAP" in a], "ArthurMask yokken UYAP simgesi yok")
            self.assertEqual(self.calistir(t, self.AC), [1, []])
            mask = t / "Local" / "Programs" / "Arthur Mask" / "runtime"
            mask.mkdir(parents=True)
            for ad in ("python.exe", "pythonw.exe"):
                (mask / ad).write_bytes(b"")
            liste = self.calistir(t, self.LISTE)
            ekran = [s for s in liste if s[0] == "Arthur · UYAP Dashboard 0.0.1.lnk"]
            self.assertEqual(len(ekran), 2, "masaüstü ve Başlat menüsü")
            self.assertEqual([s[0] for s in liste if "UYAP" in s[0]], ["Arthur · UYAP Dashboard 0.0.1.lnk"] * 2,
                             "UYAP için tek simge; ayrı giriş kısayolu yok")
            self.assertTrue(all(s[1].endswith("pythonw.exe") and s[2].endswith("kisayol uyap-ekran") for s in ekran))
            sonuc, baslatilan = self.calistir(t, self.AC)
            self.assertEqual(sonuc, 0)
            self.assertEqual(baslatilan[0][0][0], str(mask / "pythonw.exe"))
            self.assertEqual(Path(baslatilan[0][0][-1]), uyap / "ekran.py")
            self.assertEqual(baslatilan[0][1], {"HF_HUB_OFFLINE": "1", "PYTHONNOUSERSITE": "1"})

    def test_urun_adi_kisayollarda_ve_eski_adlar_temizlenir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            self.assertIn("Arthur 0.0.1.lnk", [s[0] for s in self.calistir(t, self.LISTE)], "ürün adı yoksa Arthur")
            (t / "kok" / "firma" / "marka").mkdir(parents=True)
            (t / "kok" / "firma" / "marka" / "tema.json").write_text(json.dumps({"urun": "Örnek Büro Asistanı"}),
                                                                     encoding="utf-8")
            adlar = [s[0] for s in self.calistir(t, self.LISTE)]
            self.assertIn("Örnek Büro Asistanı 0.0.1.lnk", adlar)                 # sürüm adın sonunda
            self.assertIn("Örnek Büro Asistanı · Tapu 0.0.1.lnk", adlar)
            self.assertFalse([a for a in adlar if a.startswith("Arthur")])
            self.assertEqual(self.calistir(t, "import kur; print(json.dumps([kur._menu().name, "
                                              "kur._kaldir_adi(kur.ortak.urun_adi())]))"),
                             ["Örnek Büro Asistanı", "Örnek Büro Asistanı - Kaldır"])
            # Ürün adı değişince önceki adlarla (Arthur, ArthurLegal) kalan kısayollar ve boş kalan Başlat klasörü gider;
            # ArthurMask'e ve başka programın "Arthur…" adlı kısayoluna dokunulmaz.
            masa = t / "ev" / "Desktop"
            programlar = t / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs"
            eski_menu, yeni_menu = programlar / "ArthurLegal", programlar / "Örnek Büro Asistanı"
            for klasor in (masa, eski_menu, yeni_menu):
                klasor.mkdir(parents=True, exist_ok=True)
            for yol in (masa / "ArthurLegal.lnk", masa / "ArthurLegal - Tapu.lnk", eski_menu / "ArthurLegal.lnk",
                        eski_menu / "ArthurLegal'i Kaldır.lnk", masa / "Örnek Büro Asistanı.lnk",
                        masa / "Örnek Büro Asistanı 0.0.0.lnk", masa / "Örnek Büro Asistanı 0.0.1.lnk",
                        yeni_menu / "Örnek Büro Asistanı - Kaldır.lnk", masa / "Başka Program.lnk",
                        masa / "Arthur 0.0.1.lnk", masa / "Arthur · Tapu 0.0.1.lnk", masa / "ArthurMask 1.5.2.lnk",
                        masa / "Arthur Conan.url"):
                yol.write_bytes(b"")
            self.calistir(t, "import kur; kur.eski_kisayollari_temizle(kur._menu(), {y for y, *_ in "
                             "kur._kisayol_listesi()} | {kur._menu() / (kur._kaldir_adi(kur.ortak.urun_adi()) + "
                             "'.lnk')}); print(1)")
            self.assertEqual(sorted(p.name for p in masa.iterdir()), ["Arthur Conan.url", "ArthurMask 1.5.2.lnk",
                                                         "Başka Program.lnk", "Örnek Büro Asistanı 0.0.1.lnk"])
            self.assertFalse(eski_menu.exists(), "boş kalan eski Başlat menüsü klasörü silinir")
            self.assertEqual([p.name for p in yeni_menu.iterdir()], ["Örnek Büro Asistanı - Kaldır.lnk"])
            self.calistir(t, "import kur; kur.kisayollar_sil(); print(1)")
            self.assertEqual(sorted(p.name for p in masa.iterdir()), ["Arthur Conan.url", "ArthurMask 1.5.2.lnk",
                                                         "Başka Program.lnk"])
            self.assertFalse(yeni_menu.exists())

    def test_baslat_menusu_orta_noktali_tireli_eskiler_temizlenir(self):
        """T028: kısayol adları "Arthur · <ad>" (üç dilde). Güncellemede önceki adın (ArthurLegal) orta noktalı ve tireli
        adları da gider, kaldırmada yenileri gider; bu kurulumun yazmadığı kısayola dokunulmaz."""
        beklenen = {"tr": "Arthur · Güncellemeleri Denetle 0.0.1.lnk", "en": "Arthur · Check for Updates 0.0.1.lnk",
                    "az": "Arthur · Yeniləmələri Yoxla 0.0.1.lnk"}
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            menu = t / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Arthur"
            for dil, ad in beklenen.items():
                self.calistir(t, f"import kur; print(kur.main(['--kaydet', '--dil', '{dil}']))")
                adlar = [s[0] for s in self.calistir(t, self.LISTE)]
                self.assertIn(ad, adlar)
                self.assertFalse([a for a in adlar if " - " in a], dil)
            menu.mkdir(parents=True, exist_ok=True)
            for ad in ("ArthurLegal - Yeniləmələri Yoxla 0.0.1.lnk", "ArthurLegal - Tapu 0.0.1.lnk",
                       "ArthurLegal · Yeniləmələri Yoxla 0.0.1.lnk", "Arthur · Yeniləmələri Yoxla 0.0.1.lnk",
                       "Başka - Program.lnk"):
                (menu / ad).write_bytes(b"")
            self.calistir(t, "import kur; kur.eski_kisayollari_temizle(kur._menu(), {y for y, *_ in "
                             "kur._kisayol_listesi()}); print(1)")
            self.assertEqual(sorted(p.name for p in menu.iterdir()),
                             ["Arthur · Yeniləmələri Yoxla 0.0.1.lnk", "Başka - Program.lnk"])
            self.calistir(t, "import kur; kur.kisayollar_sil(); print(1)")
            self.assertEqual([p.name for p in menu.iterdir()], ["Başka - Program.lnk"])

    @SADECE_WINDOWS
    def test_cmd_yedegi_temizlikte_silinmez(self):
        """24.12.2026: Add-Type çalışmayınca .cmd yedeği yazılıyor, hemen ardından gelen temizlik onu eski sayıp siliyordu;
        güncellemeden sonra masaüstünde ve Başlat menüsünde hiç Arthur simgesi kalmıyordu. Önceki sürümün simgeleri
        yine gider; .lnk yeniden yazılabilince yedek de gider."""
        yaz = ("import kur, types; kur.subprocess.run = lambda *a, **k: ({}, "
               "types.SimpleNamespace(returncode={}, stderr=b'Add-Type'))[1]; kur.kisayollar_yaz(); print(1)")
        lnk = "[(y.parent.mkdir(parents=True, exist_ok=True), y.write_bytes(b'')) for y, *_ in kur._kisayol_listesi()]"
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            masa = t / "ev" / "Desktop"
            menu = t / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Arthur"
            for klasor in (masa, menu):
                klasor.mkdir(parents=True)
                (klasor / "Arthur 0.0.0.lnk").write_bytes(b"")
                (klasor / "Arthur 0.0.0.cmd").write_bytes(b"")
            self.calistir(t, yaz.format("None", 1))
            simgeler = ["Arthur 0.0.1.cmd", "Arthur · Tapu 0.0.1.cmd"]
            self.assertEqual(sorted(p.name for p in masa.iterdir()), simgeler)
            self.assertEqual(sorted(p.name for p in menu.iterdir()),
                             sorted(simgeler + ["Arthur · Başlangıç Rehberi 0.0.1.url"]))
            self.assertIn("kisayol baslat", (masa / simgeler[0]).read_text(encoding="ascii"))
            self.calistir(t, yaz.format(lnk, 0))
            self.assertEqual(sorted(p.name for p in masa.iterdir()), ["Arthur 0.0.1.lnk", "Arthur · Tapu 0.0.1.lnk"])
            self.assertFalse([p.name for p in menu.iterdir() if p.suffix != ".lnk"])

    def test_guncellemede_arthurlegal_adli_kisayollar_kalmaz(self):
        """A62, A108, T086: ürünün görünen adı Arthur. 3.7.0'dan önceki kurulumun ArthurLegal adlı simgeleri, Başlat
        menüsü klasörü ve kaldırma kısayolu güncellemede kalmaz; ArthurMask'e ve başka programın "Arthur…" adlı
        kısayoluna dokunulmaz. Kurulum klasörü, AppId ve güncelleme görevi teknik adlardır, değişmez."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            masa = t / "ev" / "Desktop"
            programlar = t / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs"
            eski_menu, menu = programlar / "ArthurLegal", programlar / "Arthur"
            for klasor in (masa, eski_menu, menu):
                klasor.mkdir(parents=True, exist_ok=True)
            eskiler = [masa / "ArthurLegal 3.6.1.lnk", masa / "ArthurLegal · Tapu 3.6.1.lnk",
                       eski_menu / "ArthurLegal 3.6.1.lnk", eski_menu / "ArthurLegal · Başlangıç Rehberi 3.6.1.lnk",
                       eski_menu / "ArthurLegal · Güncellemeleri Denetle 3.6.1.lnk", eski_menu / "ArthurLegal'i Kaldır.lnk",
                       menu / "ArthurLegal · Proje Klasörleri 3.6.1.lnk"]
            yabancilar = [masa / "ArthurMask 1.5.2.lnk", masa / "Arthur Conan.url", masa / "Başka Program.lnk"]
            for y in eskiler + yabancilar:
                y.write_bytes(b"")
            self.assertTrue(self.calistir(t, "import kur; print(json.dumps(kur.eski_surumlu_kisayol_var()))"),
                            "güncelleyici eski adlı simgeyi görür ve kısayolları eşitler (kur --kisayol-esitle)")
            self.calistir(t, "import kur; kur.eski_kisayollari_temizle(kur._menu(), {y for y, *_ in "
                             "kur._kisayol_listesi()} | {kur._menu() / (kur._kaldir_adi(kur.ortak.urun_adi()) + "
                             "'.lnk')}); print(1)")
            self.assertEqual([y.name for y in eskiler if y.exists()], [], "eski adlı simge kalmaz")
            self.assertFalse(eski_menu.exists(), "boş kalan ArthurLegal Başlat menüsü klasörü silinir")
            self.assertEqual(sorted(p.name for p in masa.iterdir()),
                             ["Arthur Conan.url", "ArthurMask 1.5.2.lnk", "Başka Program.lnk"])
            self.assertEqual(self.calistir(t, "import kur; print(json.dumps([kur._menu().name, "
                                              "kur._kaldir_adi(kur.ortak.urun_adi(), 'tr'), str(kur.VARSAYILAN_KOK), kur.RUN_ADI]))"),
                             ["Arthur", "Arthur'u Kaldır", str(t / "Local" / "Programs" / "ArthurLegal"),
                              "ArthurLegalGuncelleme"])

    def test_uyap_simgesi_kisa_adla_eskiler_temizlenir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            (t / "kok" / "surumler" / "0.0.1" / "uyap").mkdir()
            (t / "kok" / "surumler" / "0.0.1" / "uyap" / "ekran.py").write_text("", encoding="utf-8")
            mask = t / "Local" / "Programs" / "Arthur Mask" / "runtime"
            mask.mkdir(parents=True)
            for ad in ("python.exe", "pythonw.exe"):
                (mask / ad).write_bytes(b"")
            (t / "kok" / "firma" / "marka").mkdir(parents=True)
            (t / "kok" / "firma" / "marka" / "tema.json").write_text(
                json.dumps({"urun": "Örnek Büro Asistanı", "kisa_ad": "Örnek"}), encoding="utf-8")
            adlar = [s[0] for s in self.calistir(t, self.LISTE)]
            self.assertEqual([a for a in adlar if "UYAP" in a], ["Örnek · UYAP Dashboard 0.0.1.lnk"] * 2)
            self.assertIn("Örnek Büro Asistanı · Tapu 0.0.1.lnk", adlar)      # öteki simgeler tam adla
            # Önceki sürümlerin UYAP kısayolları gider; kullanıcının kısa adla başlayan başka kısayolu kalır.
            masa = t / "ev" / "Desktop"
            menu = t / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Örnek Büro Asistanı"
            for klasor in (masa, menu):
                klasor.mkdir(parents=True, exist_ok=True)
            for yol in (masa / "Örnek Büro Asistanı - UYAP Ekranı.lnk", menu / "Örnek Büro Asistanı - UYAP Tarayıcısı.lnk",
                        masa / "Örnek - UYAP Dashboard.lnk", masa / "Örnek - UYAP Dashboard 0.0.1.lnk",
                        masa / "Örnek · UYAP Dashboard 0.0.1.lnk", masa / "Örnek.lnk", masa / "Örnek - Notlar.lnk"):
                yol.write_bytes(b"")
            self.calistir(t, "import kur; kur.eski_kisayollari_temizle(kur._menu(), {y for y, *_ in "
                             "kur._kisayol_listesi()}); print(1)")
            self.assertEqual(sorted(p.name for p in masa.iterdir()),
                             ["Örnek - Notlar.lnk", "Örnek · UYAP Dashboard 0.0.1.lnk", "Örnek.lnk"],
                             "aynı sürümün tireli eski adı da gider (T028), yeni ad kalır")
            self.assertEqual(list(menu.iterdir()), [])
            self.calistir(t, "import kur; kur.kisayollar_sil(); print(1)")
            self.assertEqual(sorted(p.name for p in masa.iterdir()), ["Örnek - Notlar.lnk", "Örnek.lnk"])

    def test_guvenli_olmayan_kisa_ad_kullanilmaz(self):
        import ortak
        with tempfile.TemporaryDirectory() as t:
            marka = Path(t) / "marka"
            marka.mkdir()
            (marka / "tema.json").write_text(json.dumps({"urun": "Örnek Büro"}), encoding="utf-8")
            self.assertEqual(ortak.kisa_ad(Path(t)), "Arthur")               # alan yoksa Arthur
            for ad in ("Kötü/Ad", "CON", "a" * 61, "{app}"):
                with self.subTest(ad=ad):
                    (marka / "tema.json").write_text(json.dumps({"kisa_ad": ad}), encoding="utf-8")
                    self.assertEqual(ortak.kisa_ad(Path(t)), "Arthur")
            (marka / "tema.json").write_text(json.dumps({"kisa_ad": " Örnek  Hukuk "}), encoding="utf-8")
            self.assertEqual(ortak.kisa_ad(Path(t)), "Örnek Hukuk")

    def test_kisayollar_kurulumun_dilinde(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            adlar = [s[0] for s in self.calistir(t, self.LISTE)]
            self.assertIn("Arthur · Başlangıç Rehberi 0.0.1.lnk", adlar, "dil yazılmamışsa (eski kurulum) Türkçe")
            (t / "kok" / "rehber").mkdir()
            (t / "kok" / "rehber" / "baslangic-en.html").write_text("", encoding="utf-8")
            self.calistir(t, "import kur; print(kur.main(['--kaydet', '--dil', 'en']))")
            liste = self.calistir(t, self.LISTE)
            adlar = [s[0] for s in liste]
            for ad in ("Arthur 0.0.1.lnk", "Arthur · Tapu 0.0.1.lnk", "Arthur · Start Guide 0.0.1.lnk",
                       "Arthur · Project Folders 0.0.1.lnk", "Arthur · Check for Updates 0.0.1.lnk"):
                self.assertIn(ad, adlar)
            self.assertFalse([a for a in adlar if "Rehberi" in a or "Denetle" in a])
            rehber = next(s for s in liste if s[0] == "Arthur · Start Guide 0.0.1.lnk")
            # Başlangıç sayfası her dilde Türkçe açılır; AZ ve EN sayfalarına bayraklı bağlantı verir (A107, T086).
            self.assertEqual(Path(rehber[1]).name, "baslangic.html")
            self.assertEqual(self.calistir(t, "import kur; print(json.dumps([kur._kaldir_adi('Arthur'), "
                                              "kur._kaldir_adi('Örnek'), kur._kaldir_adi('Arthur', 'tr')]))"),
                             ["Uninstall Arthur", "Örnek - Uninstall", "Arthur'u Kaldır"])
            # Dil değişince öteki dildeki kısayollar ve kaldırma kısayolu temizlenir.
            menu = t / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Arthur"
            menu.mkdir(parents=True)
            for ad in ("Arthur · Başlangıç Rehberi 0.0.1.lnk", "ArthurLegal - Güncellemeleri Denetle 0.0.1.lnk",
                       "Arthur'u Kaldır.lnk", "Uninstall Arthur.lnk"):
                (menu / ad).write_bytes(b"")
            self.calistir(t, "import kur; kur.eski_kisayollari_temizle(kur._menu(), {y for y, *_ in "
                             "kur._kisayol_listesi()} | {kur._menu() / (kur._kaldir_adi(kur.ortak.urun_adi()) + "
                             "'.lnk')}); print(1)")
            self.assertEqual([p.name for p in menu.iterdir()], ["Uninstall Arthur.lnk"])
            # İngilizce sayfa olsa da olmasa da Türkçesi açılır.
            (t / "kok" / "rehber" / "baslangic-en.html").unlink()
            self.assertEqual(self.calistir(t, "import ortak; print(json.dumps(ortak.rehber_dosyasi().name))"),
                             "baslangic.html")

    def test_kisayollar_azerbaycanca(self):
        """Azerbaycanca kurulum: kısayol adlarında ürün adları aynı kalır (Arthur, Tapu, Courthouse, UYAP
        Dashboard), genel sözcükler çevrilir; başlangıç rehberi Türkçe sayfadır (bayrakla Azerbaycancası); mesajlar Azerbaycanca."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            dort_paket(t / "kok")
            secim_yaz(t / "kok", "hukuk-burosu", "adliye", "akademisyen", "tapu", "mask", "hafiza")
            (t / "kok" / "surumler" / "0.0.1" / "uyap").mkdir()
            (t / "kok" / "surumler" / "0.0.1" / "uyap" / "ekran.py").write_text("", encoding="utf-8")
            mask = t / "Local" / "Programs" / "Arthur Mask" / "runtime"
            mask.mkdir(parents=True)
            (mask / "python.exe").write_bytes(b"")
            (t / "kok" / "rehber").mkdir()
            (t / "kok" / "rehber" / "baslangic-az.html").write_text("", encoding="utf-8")
            self.assertEqual(self.calistir(t, "import kur; print(kur.main(['--kaydet', '--dil', 'az']))"), 0)
            self.assertEqual(self.calistir(t, "import ortak; print(json.dumps([ortak.dil(), ortak.metin('tr', 'en', 'az'), "
                                              "ortak.metin('tr', 'en')]))"), ["az", "az", "tr"],
                             "Azerbaycanca karşılığı verilmeyen metin Türkçe kalır")
            # Hafıza kasasının başlangıç notları da kurulumun dilinde; dosya adları araçların kullandığı adlardır.
            kasa = Path(self.calistir(t, "import hafiza; print(json.dumps(str(hafiza.kasa())))"))
            self.assertTrue((kasa / "BENIOKU.md").read_text(encoding="utf-8").startswith("# Arthur Yaddaş\n"))
            self.assertIn("{{KİŞİ-01}}", (kasa / "BENIOKU.md").read_text(encoding="utf-8"))
            self.assertEqual(self.calistir(t, "import hafiza; print(json.dumps([sorted(n) for n in "
                                              "hafiza.BASLANGIC_NOTLARI.values()]))").count(
                                                  sorted(["Core.md", "Kurallar.md", "Last-Session.md", "Threads.md",
                                                          "Journal.md", "BENIOKU.md", "knowledge/index.md"])), 3)
            liste = self.calistir(t, self.LISTE)
            adlar = sorted({s[0] for s in liste})
            self.assertEqual(adlar, ["Arthur 0.0.1.lnk",
                                     "Arthur · Akademik 0.0.1.lnk", "Arthur · Başlanğıc Bələdçisi 0.0.1.lnk",
                                     "Arthur · Courthouse 0.0.1.lnk", "Arthur · Layihə Qovluqları 0.0.1.lnk",
                                     "Arthur · Tapu 0.0.1.lnk", "Arthur · UYAP Dashboard 0.0.1.lnk",
                                     "Arthur · Yaddaş Qovluğu 0.0.1.lnk", "Arthur · Yeniləmələri Yoxla 0.0.1.lnk"])
            rehber = next(s for s in liste if s[0] == "Arthur · Başlanğıc Bələdçisi 0.0.1.lnk")
            self.assertEqual(Path(rehber[1]).name, "baslangic.html", "sayfa her dilde Türkçe açılır (A107)")
            self.assertEqual(self.calistir(t, "import kur; print(json.dumps([kur._kaldir_adi('Arthur'), "
                                              "kur._kaldir_adi('Örnek'), kur._kaldir_adi('Arthur', 'en')]))"),
                             ["Arthur-u Sil", "Örnek - Sil", "Uninstall Arthur"])
            # Dil değişince öteki dillerdeki kısayollar ve kaldırma kısayolları temizlenir; Azerbaycancadan başka dile de.
            menu = t / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Arthur"
            menu.mkdir(parents=True)
            temizle = ("import kur; kur.eski_kisayollari_temizle(kur._menu(), {y for y, *_ in kur._kisayol_listesi()} | "
                       "{kur._menu() / (kur._kaldir_adi(kur.ortak.urun_adi()) + '.lnk')}); print(1)")
            eskiler = ("Arthur · Başlangıç Rehberi 0.0.1.lnk", "Arthur · Start Guide 0.0.1.lnk",
                       "Arthur'u Kaldır.lnk", "Uninstall Arthur.lnk", "Arthur-u Sil.lnk")
            for ad in eskiler:
                (menu / ad).write_bytes(b"")
            self.calistir(t, temizle)
            self.assertEqual([p.name for p in menu.iterdir()], ["Arthur-u Sil.lnk"])
            self.calistir(t, "import kur; print(kur.main(['--kaydet', '--dil', 'tr']))")
            (menu / "Arthur · Başlanğıc Bələdçisi 0.0.1.lnk").write_bytes(b"")
            (menu / "Arthur'u Kaldır.lnk").write_bytes(b"")
            self.calistir(t, temizle)
            self.assertEqual([p.name for p in menu.iterdir()], ["Arthur'u Kaldır.lnk"])
            # Azerbaycanca sayfa olsa da olmasa da Türkçesi açılır.
            self.calistir(t, "import kur; print(kur.main(['--kaydet', '--dil', 'az']))")
            (t / "kok" / "rehber" / "baslangic-az.html").unlink()
            self.assertEqual(self.calistir(t, "import ortak; print(json.dumps(ortak.rehber_dosyasi().name))"),
                             "baslangic.html")
            # Masa bağlantısı Azerbaycanca kurulumda da yalnız aynı satırdır (A77, T073: parantezli model satırı yok).
            import urllib.parse
            adres = self.calistir(t, "import kisayol; print(json.dumps(kisayol.masa_adresi()))")
            mesaj = urllib.parse.unquote(adres.split("?q=", 1)[1])
            self.assertEqual(mesaj, "Arthur Masası'nı aç: bu bilgisayardaki arthurlegal-yerel sunucusunun al_masasi aracını çağır.",
                             "sohbete yazılan ifade çevrilmez; yerel sunucuyu adıyla söyler (21.11.2026)")
            for eski in ("(", "Opus", "Claude yadda saxlayır", "məcburi deyil"):
                self.assertNotIn(eski, mesaj, "parantezli model satırı yok")
            self.assertLess(len(adres), 2000, "bağlantı kısa kalır")
            # Simgelerin konsol mesajları (ArthurMask'in Başlat menüsü kısayolu ve UYAP tarayıcı betiği burada yok).
            self.assertEqual(self.calistir(t, "import kisayol; c = []; kisayol.print = lambda m: c.append(m); "
                                              "print(json.dumps([kisayol.mask(), kisayol.uyap_tarayici(), c]))"),
                             [1, 1, ["ArthurMask bu kompüterdə quraşdırılmayıb.", "Bu quraşdırmada UYAP körpüsü yoxdur."]])

    def test_eski_numarali_kisayol_taninir(self):
        """Güncelleme yarıda kaldıysa: kısayol çalışan sürümden başka bir numara taşıyor; güncelleyici eşitler."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            masa = t / "ev" / "Desktop"
            masa.mkdir(parents=True)
            kod = "import kur; print(json.dumps(kur.eski_surumlu_kisayol_var()))"
            self.assertFalse(self.calistir(t, kod), "hiç kısayol yoksa eşitlenecek bir şey yok")
            (masa / "ArthurLegal 0.0.1.lnk").write_bytes(b"")
            (masa / "Başka Program 0.0.0.lnk").write_bytes(b"")
            self.assertFalse(self.calistir(t, kod), "çalışan sürümle aynı numara; başka programa bakılmaz")
            (masa / "ArthurLegal - Tapu 0.0.0.lnk").write_bytes(b"")
            self.assertTrue(self.calistir(t, kod))
            (masa / "ArthurLegal - Tapu 0.0.0.lnk").unlink()
            (masa / "ArthurLegal - Tapu.lnk").write_bytes(b"")                     # 2.4.0'dan önceki sürümsüz ad
            self.assertTrue(self.calistir(t, kod))

    def test_programlar_listesi_anahtari_kurulum_betigiyle_ayni(self):
        import re
        iss = (BURASI / "kurulum" / "ArthurLegal.iss").read_text(encoding="utf-8-sig")
        appid = re.search(r"^AppId=\{(\{[0-9A-F-]+\})", iss, re.M).group(1)
        kod = "import kur; print(json.dumps(kur.KALDIRMA_ANAHTARI))"
        with tempfile.TemporaryDirectory() as t:
            sahte_kok(Path(t) / "kok")
            self.assertTrue(self.calistir(Path(t), kod).endswith("\\" + appid + "_is1"))
        self.assertIn("UninstallDisplayName={#UrunAd} {#Surum}", iss)

    def test_guncelleyici_yalniz_dogrulanmis_guncellemede_yeniden_yazar(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            (t / "kok" / "runtime").mkdir()
            (t / "kok" / "runtime" / "python.exe").write_bytes(b"")
            kod = ("import guncelle; c = []; guncelle.subprocess.run = lambda a, **k: c.append(a[-1]); "
                   "guncelle._claude_kaydet(True); guncelle._claude_kaydet(False); print(json.dumps(c))")
            self.assertEqual(self.calistir(t, kod), ["--kisayol", "--kisayol-esitle"])

    def test_guvenli_olmayan_urun_adi_kullanilmaz(self):
        import ortak
        with tempfile.TemporaryDirectory() as t:
            marka = Path(t) / "marka"
            marka.mkdir()
            for ad in ("Kötü/Ad", "Ad: İki", "CON", "nul", "a" * 61, "Ad.", "", "{app}", "Yüzde %n", None):
                with self.subTest(ad=ad):
                    (marka / "tema.json").write_text(json.dumps({"urun": ad}), encoding="utf-8")
                    self.assertEqual(ortak.urun_adi(Path(t)), "Arthur")
            (marka / "tema.json").write_text(json.dumps({"urun": "  Örnek   Büro (Hukuk) · Asistanı  "}),
                                             encoding="utf-8")
            self.assertEqual(ortak.urun_adi(Path(t)), "Örnek Büro (Hukuk) · Asistanı")

    def test_simge_ayardaki_ozetli_dosya(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            kod = "import kur; print(json.dumps(kur._simge().name))"
            self.assertEqual(self.calistir(t, kod), "arthurlegal.ico")
            ayar = json.loads((t / "kok" / "ayar.json").read_text(encoding="utf-8"))
            for deger in ("buro-1234abcd.ico", "..\\disari.ico"):          # dosya yok; klasör dışı
                (t / "kok" / "ayar.json").write_text(json.dumps({**ayar, "simge": deger}), encoding="utf-8")
                self.assertEqual(self.calistir(t, kod), "arthurlegal.ico")
            (t / "kok" / "bin" / "buro-1234abcd.ico").write_bytes(b"\x00\x00\x01\x00")
            (t / "kok" / "ayar.json").write_text(json.dumps({**ayar, "simge": "buro-1234abcd.ico"}), encoding="utf-8")
            self.assertEqual(self.calistir(t, kod), "buro-1234abcd.ico")


class ProjeKlasoruTesti(unittest.TestCase):
    """'Use a folder' klasörleri: yönetilen içerik yenilenir, kullanıcı dosyaları korunur."""

    def calistir(self, kok, proje_koku, kod):
        tam = f"import sys, json; sys.path.insert(0, r'{kok}/surumler/0.0.1/istemci'); import proje; {kod}"
        env = {**ENV, "ARTHURLEGAL_PROJE_KOKU": str(proje_koku)}
        return subprocess.run([sys.executable, "-c", tam], env=env, capture_output=True, text=True,
                              encoding="utf-8", check=True).stdout.strip()

    def test_esitle_korur_ve_kaldirir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            pk = t / "projeler"
            self.assertEqual(self.calistir(t / "kok", pk, "print(len(proje.esitle()))"), "1")
            hedef = pk / "Hukuk Bürosu"
            self.assertIn("arthurlegal_talimat", (hedef / "CLAUDE.md").read_text(encoding="utf-8"))
            self.assertIn("Test & Ortakları", (hedef / "knowledge" / "firm-profile.md").read_text(encoding="utf-8"),
                          "büro katmanı paketteki şablonu ezmeli")
            self.assertTrue((hedef / "buro" / "ek-3-kirmizi-hatlar.md").exists())
            (hedef / "calismalar" / "taslak.txt").write_text("avukatın taslağı", encoding="utf-8")
            (hedef / "notlar.txt").write_text("kişisel not", encoding="utf-8")
            self.assertEqual(self.calistir(t / "kok", pk, "print(len(proje.esitle()))"), "0", "sürüm aynıysa dokunmamalı")
            self.calistir(t / "kok", pk, "proje.esitle(zorla=True)")
            self.assertEqual((hedef / "calismalar" / "taslak.txt").read_text(encoding="utf-8"), "avukatın taslağı")
            self.calistir(t / "kok", pk, "proje.kaldir()")
            self.assertFalse((hedef / "SYSTEM_PROMPT.md").exists())
            self.assertFalse((hedef / "knowledge").exists())
            self.assertTrue((hedef / "notlar.txt").exists(), "kullanıcı dosyası silinmemeli")
            self.assertTrue((hedef / "calismalar" / "taslak.txt").exists())


class SunucuTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gecici = tempfile.TemporaryDirectory()
        cls.uzak, url = sunucu_baslat(SahteUzak)
        kok = Path(cls.gecici.name) / "kok"
        sahte_kok(kok, uzak=url + "/mcp")
        # Masa geçmişi ev klasöründedir (ortak.MASA_GECMISI, T078): test gerçek ev klasörüne yazmasın, silmesin.
        cls.ev, cls.kok = Path(cls.gecici.name) / "ev", kok
        env = {**ENV, "HOME": str(cls.ev), "USERPROFILE": str(cls.ev)}
        cls.surec = subprocess.Popen([sys.executable, "-B", str(kok / "bin" / "al.py"), "sunucu"], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, text=True, encoding="utf-8")
        cls.kuyruk = queue.Queue()
        threading.Thread(target=lambda: [cls.kuyruk.put(json.loads(s)) for s in cls.surec.stdout], daemon=True).start()
        cls.no = 0

    @classmethod
    def tearDownClass(cls):
        cls.surec.stdin.close()
        cls.surec.wait(10)
        cls.surec.stderr.close()
        cls.surec.stdout.close()
        cls.uzak.shutdown()
        cls.uzak.server_close()
        cls.gecici.cleanup()

    def iste(self, metod, params=None):
        SunucuTesti.no += 1
        no = SunucuTesti.no
        self.surec.stdin.write(json.dumps({"jsonrpc": "2.0", "id": no, "method": metod, "params": params or {}}) + "\n")
        self.surec.stdin.flush()
        while True:
            m = self.kuyruk.get(timeout=20)
            if m.get("id") == no:
                return m

    def arac(self, ad, **arg):
        return self.iste("tools/call", {"name": ad, "arguments": arg})["result"]

    def test_1_el_sikisma_ve_arac_listesi(self):
        r = self.iste("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t"}})["result"]
        self.assertEqual(r["protocolVersion"], "2025-06-18")
        self.assertIn("arthurlegal_talimat", r["instructions"])
        self.surec.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        self.surec.stdin.flush()
        araclar = {t["name"]: t for t in self.iste("tools/list")["result"]["tools"]}
        adlar = list(araclar)
        self.assertIn("arthurlegal_bilgi_getir", adlar)
        self.assertIn("tr_ictihat_ara", adlar)
        self.assertNotIn("tkgm_tapu_kaydi_oku", adlar, "tapu kaydı aracı buluta aktarılmamalı")
        # Araştırma araçları salt okunur: Claude Desktop kalıcı "Always allow" sunabilsin.
        # Üç işaret her araçta açıkça (OpenAI dizin kuralı, 16.11.2026); uzak ucun açık değerine dokunulmaz.
        self.assertEqual(araclar["tr_ictihat_ara"]["annotations"],
                         {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True})
        self.assertEqual(araclar["ornek_yazan"]["annotations"],
                         {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": True}, "uzak işaret korunur")

    def test_2_talimat_buro_katmani(self):
        metin = self.arac("arthurlegal_talimat", profil="hukuk-burosu")["content"][0]["text"]
        self.assertIn("ArthurLegal Hukuk Bürosu talimatı", metin)
        self.assertIn("Paket 1.9.1", metin)
        self.assertIn("Test & Ortakları", metin)
        self.assertIn("buro/ek-3-kirmizi-hatlar.md", metin)
        varsayilan = self.arac("arthurlegal_talimat")["content"][0]["text"]  # profil verilmeden: kurulum varsayılanı
        self.assertIn("Hukuk Bürosu", varsayilan.splitlines()[0])
        profil = self.arac("arthurlegal_bilgi_getir", yol="firm-profile.md")["content"][0]["text"]
        self.assertIn("Test & Ortakları", profil, "büro katmanı paketteki şablonu ezmeli")

    def test_3_arama_turkce_duyarsiz(self):
        metin = self.arac("arthurlegal_bilgi_ara", sorgu="ıslah", profil="hukuk-burosu")["content"][0]["text"]
        self.assertIn("knowledge/references/hmk-rehberi.md", metin)
        self.assertIn("HMK m. 176", metin)

    def test_4_beceri_bolumu(self):
        metin = self.arac("arthurlegal_bilgi_getir", yol="knowledge/skills/commercial-legal__skills.md",
                          bolum="/commercial-legal:nda-review")["content"][0]["text"]
        self.assertIn("NDA incelemesi", metin)
        self.assertIn("## Instructions", metin, "bölüm iç başlıkta kesilmemeli")
        self.assertNotIn("Yenileme", metin, "sonraki beceri bölüme girmemeli")

    def test_5_uzak_arac_sse_ve_oturum(self):
        r = self.arac("tr_ictihat_ara", sorgu="iş kazası")
        self.assertIn("iş kazası", r["content"][0]["text"])
        r = self.arac("tkgm_tapu_kaydi_oku", metin="x")
        self.assertTrue(r["isError"])

    def test_6_hatalar(self):
        r = self.arac("arthurlegal_bilgi_getir", yol="../../ayar.json")
        self.assertTrue(r["isError"])
        self.assertEqual(self.iste("yok/boyle")["error"]["code"], -32601)
        durum = self.arac("arthurlegal_durum")["content"][0]["text"]
        self.assertIn("uzak_arac_sayisi", durum)
        self.assertEqual(json.loads(durum)["paket_durumu"], "tamam")

    def test_7_masa_ve_kartlar(self):
        """AL Masası (MCP Apps): görünümler kaynak olarak, masa araçları ve kartlı araştırma araçları."""
        r = self.iste("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t"}})["result"]
        self.assertIn("resources", r["capabilities"])
        self.assertIn("al_masasi", r["instructions"])
        uri = {k["uri"] for k in self.iste("resources/list")["result"]["resources"]}
        self.assertEqual(uri, {"ui://arthurlegal/masa.html", "ui://arthurlegal/madde-karti.html",
                               "ui://arthurlegal/ictihat-karti.html"})
        oku = self.iste("resources/read", {"uri": "ui://arthurlegal/masa.html"})["result"]["contents"][0]
        self.assertEqual(oku["mimeType"], "text/html;profile=mcp-app")
        self.assertIn("Arthur Masası", oku["text"])
        self.assertNotIn("/*AL:", oku["text"], "ortak parçalar gömülmüş olmalı")
        self.assertEqual(self.iste("resources/read", {"uri": "ui://yok"})["error"]["code"], -32002)
        liste = self.iste("tools/list")["result"]["tools"]
        self.assertEqual([t["name"] for t in liste].count("al_masasi"), 1, "uzak ucun masa aracı köprülenmez")
        araclar = {t["name"]: t for t in liste}
        self.assertNotEqual(araclar["al_masasi"]["description"], "uzak masa", "listelenen masa yerelinki")
        # Aynı sohbette uzak arthurlegal-mcp de olabilir: açıklama bunun bilgisayardaki masa olduğunu söyler.
        self.assertIn("arthurlegal-mcp", araclar["al_masasi"]["description"])
        # Verilemeyen görünüm işareti silinir; bütün araçlar masayı açar (tam ekran bölmesi en yeni görünümü gösterir).
        self.assertEqual(araclar["ornek_kartli"]["_meta"]["diger"], 1)
        for ad in ("al_masasi", "al_masada_basla", "ornek_kartli", "tr_ictihat_ara", "status", "arthurlegal_talimat"):
            self.assertEqual(araclar[ad]["_meta"]["ui"]["resourceUri"], "ui://arthurlegal/masa.html", ad)
        for ad in ("al_modul_ac", "al_gecmis", "al_dogrulama_kaydi"):
            self.assertNotIn("_meta", araclar[ad], "masanın kendi çağırdığı iç araç görünüm açmaz")
        masa = self.arac("al_masasi", bolum="ictihat")["structuredContent"]
        self.assertEqual((masa["ortam"], masa["bolum"]), ("masaustu", "ictihat"))
        # Sahte kurulumda UYAP köprüsü yok; ArthurMask bu bilgisayarda kurulu olabilir (gerçek LOCALAPPDATA).
        self.assertEqual(masa["moduller"]["uyap"], {"durum": "kurulu-degil"})
        self.assertEqual(set(masa["moduller"]), {"tapu", "beyin", "mask", "uyap", "donna"})
        self.assertIn("tr_ictihat_ara", masa["yetenekler"])
        self.assertTrue(self.arac("al_modul_ac", modul="rm")["isError"])
        self.assertTrue(self.arac("al_modul_ac", modul="uyap")["isError"], "kurulu olmayan modül açılmaz")
        kart = self.arac("tr_ictihat_ara", query="kira")
        self.assertEqual(kart["structuredContent"]["arguments"], {"query": "kira"}, "kart metindeki JSON'u veri olarak alır")
        # Masa geçmişi: yalnız bu (sahte) kurulumun veri klasöründe; UYAP işi yazılmaz.
        self.assertIn("al_gecmis", masa["yetenekler"])
        self.assertIn("al_gecmis", araclar)
        kayit = {"ekran": "ictihat", "kategori": "ictihat", "tur": "ictihat", "baslik": "İçtihat: “kira”",
                 "adimlar": [["tamam", "3 karar"]], "sorgu": {"q": "kira"}, "anlik": {"veri": {"results": []}}}
        k = self.arac("al_gecmis", islem="kaydet", kayit=kayit)["structuredContent"]
        liste = self.arac("al_gecmis", islem="listele")["structuredContent"]
        self.assertEqual([x["id"] for x in liste["kayitlar"]], [k["id"]])
        self.assertEqual(self.arac("al_gecmis", islem="getir", id=k["id"])["structuredContent"]["kayit"]["sorgu"], {"q": "kira"})
        self.assertTrue(self.arac("al_gecmis", islem="kaydet", kayit=dict(kayit, ekran="uyap"))["isError"])
        self.assertTrue(self.arac("al_gecmis", islem="getir", id="../ayar")["isError"])
        # Doğrulama kaydı: geçmişte atıf teyidi yoksa dosya yazılmaz; geçersiz biçim reddedilir.
        bos = self.arac("al_dogrulama_kaydi", bicim="csv")["structuredContent"]
        self.assertEqual((bos["dosya"], bos["satir"]), (None, 0))
        self.assertTrue(self.arac("al_dogrulama_kaydi", bicim="pdf")["isError"])
        self.assertTrue(self.arac("al_dogrulama_kaydi", baslangic="07.11.2026")["isError"])
        # Silme ve temizleme: arayüz kopyası al_gecmis_sil veriyorsa yalnız onunla (al_gecmis silmez), vermiyorsa al_gecmis.
        import arthurlegal_sunucu as s
        if s.al_arayuz is not None and hasattr(s.al_arayuz, "gecmis_sil_araci"):
            self.assertIn("al_gecmis_sil", masa["yetenekler"])
            self.assertTrue(araclar["al_gecmis_sil"]["annotations"]["destructiveHint"])
            self.assertNotIn("_meta", araclar["al_gecmis_sil"], "iç araç görünüm açmaz")
            self.assertTrue(self.arac("al_gecmis", islem="temizle")["isError"], "al_gecmis temizlemez")
            self.assertEqual(self.arac("al_gecmis", islem="listele")["structuredContent"]["toplam"], 1)
            self.assertEqual(self.arac("al_gecmis_sil", islem="temizle")["structuredContent"], {"silinen": 1})
        else:
            self.assertNotIn("al_gecmis_sil", araclar)
            self.assertEqual(self.arac("al_gecmis", islem="temizle")["structuredContent"], {"silinen": 1})
        # Cevap masaya (al_masaya_yaz): sohbet kaydı tam ekran masanın arkasında kalır; sunucu cevabı geri yazmaz.
        r = self.iste("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t"}})["result"]
        self.assertIn("al_masaya_yaz", r["instructions"])
        self.assertEqual(araclar["al_masaya_yaz"]["_meta"]["ui"]["resourceUri"], "ui://arthurlegal/masa.html")
        self.assertIn("al_masaya_yaz", masa["yetenekler"])
        teslim = self.arac("al_masaya_yaz", soru="Kira artışı?", cevap="TBK m. 344 uyarınca")
        self.assertEqual(teslim["structuredContent"]["bolum"], "sohbet")
        self.assertIn("al_gecmis", teslim["structuredContent"]["yetenekler"], "cevap bu bilgisayardaki geçmişe yazılır")
        self.assertNotIn("TBK m. 344", teslim["content"][0]["text"])
        # Cevap teslim anında diske yazılır: kayıt masanın penceresine (tarayıcı deposuna, sohbete) bağlı değildir.
        kimlik = teslim["structuredContent"]["teslim"]["gecmis_id"]
        # Kayıt kurulum klasörünün dışında, ev klasöründeki .arthurlegal/masa-gecmisi'nde (T078: kaldırma silmez).
        self.assertTrue((self.ev / ".arthurlegal" / "masa-gecmisi" / f"{kimlik}.json").is_file())
        self.assertFalse((self.kok / "veri" / "masa-gecmisi").exists(), "kurulum klasörüne geçmiş yazılmaz")
        yazilan = self.arac("al_gecmis", islem="getir", id=kimlik)["structuredContent"]["kayit"]
        self.assertEqual((yazilan["baslik"], yazilan["tur"], yazilan["anlik"]["cevap"]),
                         ("Kira artışı?", "cevap", "TBK m. 344 uyarınca"))
        self.assertIsNone(yazilan["anlik"]["teyit"])
        # Masa atıf teyidini bitirince aynı kimlikle yazar: ikinci kayıt açılmaz.
        tam = self.arac("al_gecmis", islem="kaydet", kayit={
            "id": kimlik, "ekran": "sohbet", "kategori": "claude", "tur": "cevap", "baslik": "Kira artışı?",
            "adimlar": [["tamam", "Atıf teyidi: 1 atıftan 1'i doğrulandı"]],
            "anlik": {"cevap": "TBK m. 344 uyarınca", "teyit": {"toplam": 1, "dogru": 1, "satirlar": []}}})["structuredContent"]
        self.assertEqual(tam["id"], kimlik)
        self.assertEqual(self.arac("al_gecmis", islem="listele")["structuredContent"]["toplam"], 1)
        self.assertTrue(self.arac("al_masaya_yaz", soru="s", cevap="")["isError"])
        # Soru araştırmadan önce masada; kural koşulsuz (masanın notuna bağlı değil).
        self.assertIn("al_masada_basla", r["instructions"])
        self.assertIn("al_masada_basla", masa["yetenekler"])
        # T007: masa açıkken her mesajda ilk araç al_masada_basla; talimat aracı ve sunucu talimatı masaya öncelik verir.
        import arthurlegal_sunucu as s
        kopya = (Path(s.__file__).resolve().parent / "arayuz" / "al_arayuz.py").read_text(encoding="utf-8")
        ilk = re.search(r"ILK_ARAC_KURALI = \((.*?)\)\n", kopya, re.S)
        self.assertIsNotNone(ilk, "arayuz/ kopyası T007 kuralını taşımalı")
        self.assertIn("ilk araç çağrınız al_masada_basla olur", r["instructions"])
        self.assertIn(s.MASA_ONCELIGI, r["instructions"])
        self.assertIn(s.MASA_ONCELIGI, araclar["arthurlegal_talimat"]["description"])
        self.assertNotIn("yalnız 'Sorular masada.'", araclar["al_masada_basla"]["description"])
        basla = self.arac("al_masada_basla", soru="Kira artışı?")["structuredContent"]
        self.assertEqual((basla["bolum"], basla["basla"]), ("sohbet", {"soru": "Kira artışı?"}))
        self.assertTrue(self.arac("al_masada_basla", soru=" ")["isError"])
        bagli = self.arac("al_masasi", baglayicilar=[{"ad": "Gmail"}])["structuredContent"]["baglayicilar"]
        self.assertEqual(bagli, [{"ad": "Gmail", "durum": "bagli"}])
        # Masada dosya (3.5.0): masa dosya düğmelerini al_dosya ile çağırır; araç yalnız masaya görünür.
        self.assertIn("al_dosya", masa["yetenekler"])
        self.assertEqual(araclar["al_dosya"]["_meta"], {"ui": {"visibility": ["app"]}})
        self.assertIn("dosyalar", araclar["al_masaya_yaz"]["inputSchema"]["properties"])
        self.assertIn("dosyalar alanına", r["instructions"])
        dosya = lambda g: self.iste("tools/call", {"name": "al_dosya", "arguments": g})["result"]  # noqa: E731
        uret = dosya({"islem": "uret", "ad": "Not", "bicim": "md", "icerik": "# Not"})
        self.assertEqual(uret["structuredContent"]["ad"], "Not.md")
        self.assertNotIn("veri", json.loads(uret["content"][0]["text"]), "baytlar metin bloğuna yazılmaz")
        self.assertTrue(dosya({"islem": "ac", "ad": "../ayar.json"})["isError"])


    def test_8_goruntu_blogu_kopruden_gecer(self):
        """Uzak aracın görüntü bloğu (taranmış RG eki) Claude'a olduğu gibi gider; metin bloğu ve özet de."""
        r = self.arac("tr_resmi_gazete_ek_sayfa", url="https://www.resmigazete.gov.tr/eskiler/a.pdf", sayfa=2)
        self.assertEqual(r, GORUNTULU_SONUC)


class MasadaDosyaTesti(unittest.TestCase):
    """3.5.0: Claude'un hazırladığı dosya Belgeler içindeki ArthurLegal klasörüne yazılır; masa yalnız o klasördeki,
    bilinen uzantılı dosyayı açar, klasörde gösterir ve indirir."""

    def setUp(self):
        import arthurlegal_sunucu as s
        sys.path.insert(0, str(BURASI / "istemci" / "arayuz"))
        import al_arayuz
        self.s, self.al = s, al_arayuz

    def test_teslim_kaydeder_masa_acar_gosterir_indirir(self):
        from unittest import mock
        s, al = self.s, self.al
        with tempfile.TemporaryDirectory() as t, mock.patch.object(s, "al_arayuz", al), \
                mock.patch.object(s, "dosya_dizini", lambda: Path(t) / "ArthurLegal"):
            masa = al.masa_cevabi("masaustu", ["al_masaya_yaz", "al_dosya"], {})
            veri = al.teslim_cevabi({"soru": "s", "cevap": "c", "dosyalar": [
                {"ad": "Kira ihtarı", "bicim": "docx", "icerik": "# İhtarname"}]}, masa, None, str(s.dosya_dizini()))
            d = veri["teslim"]["dosyalar"][0]
            self.assertEqual((d["ad"], d["kayit"]), ("Kira ihtarı.docx", "Kira ihtarı.docx"))
            self.assertTrue((Path(t) / "ArthurLegal" / "Kira ihtarı.docx").is_file())
            acilan = []
            baslat = lambda yol, goster=False: acilan.append((Path(yol).name, goster))  # noqa: E731
            self.assertEqual(s.dosya_islemi({"islem": "ac", "ad": d["kayit"]}, baslat), {"ad": d["kayit"], "acildi": True})
            self.assertEqual(s.dosya_islemi({"islem": "goster", "ad": d["kayit"]}, baslat)["gosterildi"], True)
            self.assertEqual(acilan, [("Kira ihtarı.docx", False), ("Kira ihtarı.docx", True)])
            indir = s.dosya_islemi({"islem": "indir", "ad": d["kayit"]})
            self.assertEqual((indir["indirme_adi"], indir["boyut"]), ("Kira-ihtari.docx", d["boyut"]))
            (Path(t) / "ArthurLegal" / "kotu.exe").write_bytes(b"MZ")
            for ad in ("../ArthurLegal/Kira ihtarı.docx", "kotu.exe", "yok.docx", ""):
                with self.subTest(ad=ad), self.assertRaises(ValueError):
                    s.dosya_islemi({"islem": "ac", "ad": ad}, baslat)
            with self.assertRaises(ValueError):
                s.dosya_islemi({"islem": "sil", "ad": d["kayit"]}, baslat)
            self.assertEqual(len(acilan), 2, "reddedilen istek hiçbir şey açmaz")

    def test_klasor_ayardan_ya_da_belgelerden(self):
        from unittest import mock
        s = self.s
        with mock.patch.object(s.ortak, "ayar", return_value={"dosya_dizini": "~/AL-dosyalar"}):
            self.assertEqual(s.dosya_dizini(), Path(os.path.expanduser("~/AL-dosyalar")))
        with mock.patch.object(s.ortak, "ayar", return_value={}):
            self.assertEqual(s.dosya_dizini(), s.belgeler_klasoru() / "ArthurLegal")
        self.assertTrue(s.belgeler_klasoru().is_dir())


class SaltOkunurTesti(unittest.TestCase):
    def test_isaretsiz_arac_salt_okunur_olur_acik_isarete_dokunulmaz(self):
        import arthurlegal_sunucu as s
        girdi = [{"name": "a"}, {"name": "b", "annotations": {"title": "B"}},
                 {"name": "c", "annotations": {"readOnlyHint": False}}, {"name": "d", "annotations": {"destructiveHint": True}}]
        cikti = {t["name"]: t["annotations"] for t in s.salt_okunur_isaretle(girdi)}
        self.assertEqual(cikti["a"], {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True})
        self.assertEqual(cikti["b"], {"title": "B", "readOnlyHint": True, "destructiveHint": False, "openWorldHint": True})
        self.assertEqual(cikti["c"], {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": True})
        self.assertEqual(cikti["d"], {"destructiveHint": True, "readOnlyHint": False, "openWorldHint": True})
        self.assertNotIn("annotations", girdi[0], "girdi değiştirilmez")
        self.assertEqual(s.salt_okunur_isaretle(None), [])


class KopruTesti(unittest.TestCase):
    """Uzak araçların köprüsü: uzak masa aracı listelenmez, verilemeyen kart işareti silinir (klasikte hepsi)."""

    def test_kart_verisi_goruntu_blogunu_birakmaz(self):
        """Kartlı araçta kart verisi yalnız metin bloğundan okunur; görüntü bloğu sonuçta kalır."""
        import arthurlegal_sunucu as s
        if s.al_arayuz is None:
            self.skipTest("arayüz yok")
        uzak = {"content": [{"type": "text", "text": "{\"results\": []}"},
                            {"type": "image", "data": "AA==", "mimeType": "image/jpeg"}]}
        cikti = s.kart_verisi("tr_ictihat_ara", uzak)
        self.assertEqual(cikti["content"], uzak["content"])
        self.assertEqual(cikti["structuredContent"], {"results": []})
        self.assertIs(s.kart_verisi("tr_resmi_gazete_ek_sayfa", uzak), uzak, "kartsız araç olduğu gibi döner")
    UZAK = [{"name": "al_masasi", "_meta": {"ui": {"resourceUri": "ui://arthurlegal/masa.html"}}},
            {"name": "tr_mevzuat_madde_getir", "_meta": {"ui": {"resourceUri": "ui://arthurlegal/madde-karti.html"},
                                                         "ui/resourceUri": "ui://arthurlegal/madde-karti.html"}},
            {"name": "tr_ictihat_ara", "_meta": {"ui/resourceUri": "ui://arthurlegal/ictihat-karti.html", "x": 1}},
            {"name": "status"}]

    def test_klasik_arayuzde_kart_isareti_kalmaz(self):
        import arthurlegal_sunucu as s
        cikti = {t["name"]: t for t in s.kopru_araclari(self.UZAK, gorunumler=set())}
        self.assertEqual(set(cikti), {"tr_mevzuat_madde_getir", "tr_ictihat_ara", "status"})
        self.assertNotIn("_meta", cikti["tr_mevzuat_madde_getir"])
        self.assertEqual(cikti["tr_ictihat_ara"]["_meta"], {"x": 1})
        self.assertIn("ui", self.UZAK[1]["_meta"], "girdi değiştirilmez")

    def test_yeni_arayuzde_verilen_gorunum_kalir(self):
        import arthurlegal_sunucu as s
        cikti = {t["name"]: t for t in s.kopru_araclari(self.UZAK, gorunumler={"ui://arthurlegal/madde-karti.html"})}
        self.assertNotIn("al_masasi", cikti)
        self.assertEqual(cikti["tr_mevzuat_madde_getir"]["_meta"], self.UZAK[1]["_meta"])
        self.assertEqual(cikti["tr_ictihat_ara"]["_meta"], {"x": 1})
        self.assertEqual(s.kopru_araclari(None), [])


@SADECE_WINDOWS
class AkilliDenetimTesti(unittest.TestCase):
    """Akıllı Uygulama Denetimi açıkken imzasız ArthurMask kurulumu çalışmaz: güncelleyici onu indirmez."""

    def test_denetim_acikken_mask_indirilmez(self):
        import guncelle
        import ortak
        eski = (ortak.akilli_denetim_acik, ortak.mask_surumu, ortak.indir, ortak.VERI)
        with tempfile.TemporaryDirectory() as t:
            try:
                ortak.VERI = Path(t)
                (Path(t) / "indirilen").mkdir()
                kalan = Path(t) / "indirilen" / "ArthurMask-Kurulum-1.0.0.exe"
                kalan.write_bytes(b"onceki deneme")
                ortak.mask_surumu = lambda: None

                def indir(*a, **k):
                    raise AssertionError("indirilmemeliydi")
                ortak.indir = indir
                ortak.akilli_denetim_acik = lambda: True
                manifest = {"mask": {"surum": "1.0.0", "url": "https://ornek.invalid/m.exe", "sha256": "0" * 64}}
                self.assertIn("Akıllı Uygulama Denetimi açık", guncelle.mask_guncelle(manifest))
                self.assertFalse(kalan.exists(), "önceki denemeden kalan 1 GB'lık dosya silinir")
                # ArthurMask kurulumu imzalıysa (manifest bunu söylerse) denetim engel değildir: indirmeye çalışır.
                manifest["mask"]["imzali"] = True
                with self.assertRaises(AssertionError):
                    guncelle.mask_guncelle(manifest)
                ortak.akilli_denetim_acik = lambda: False
                manifest["mask"].pop("imzali")
                with self.assertRaises(AssertionError):
                    guncelle.mask_guncelle(manifest)
            finally:
                ortak.akilli_denetim_acik, ortak.mask_surumu, ortak.indir, ortak.VERI = eski


class YayimlamaTesti(unittest.TestCase):
    """yayinla.py: yeni yayın önce taslak açılır, bütün dosyalar yüklenince tek adımda yayımlanır (indirme düğmesi
    ve güncelleyici arada "Not Found" görmez); var olan yayında dosya geçici adla yüklenip adı düzeltilir; public
    depoya yalnız bu derlemenin genel kurulumu gider."""

    KURULUMLAR = ("ArthurLegal-Kurulum.exe", "ArthurLegal-Kurulum.zip")

    def setUp(self):
        sys.path.insert(0, str(BURASI / "yayin"))
        import ortak
        import yayinla
        self.y = yayinla
        self.cikti = Path(tempfile.mkdtemp())
        self.eski = (yayinla.CIKTI, yayinla.api, yayinla.github_jetonu)
        yayinla.CIKTI = self.cikti
        yayinla.github_jetonu = lambda: "jeton"
        for ad in ("arthurlegal-paket-9.9.9.zip", "arthurlegal-manifest.json", "arthurlegal-manifest.sig") + self.KURULUMLAR:
            (self.cikti / ad).write_bytes(ad.encode())
        self.d = {"surum": "9.9.9", "icerik": {"paketler": {}, "bilesenler": {"tapu": "0.5.2"}},
                  "paket": {"dosya": "arthurlegal-paket-9.9.9.zip"},
                  "kurulum": {a: ortak.sha256_dosya(self.cikti / a) for a in self.KURULUMLAR}}

    def tearDown(self):
        self.y.CIKTI, self.y.api, self.y.github_jetonu = self.eski
        shutil.rmtree(self.cikti, ignore_errors=True)

    def sahte_github(self, var_olan=None):
        """İstekleri sırayla kaydeden sahte GitHub API'si. var_olan: yayımlanmış yayının dosya adları."""
        import urllib.error
        kayit, yayin = [], {}
        sayac = iter(range(1, 1000))

        def varlik(ad):
            return {"name": ad, "url": f"A/{next(sayac)}"}
        if var_olan is not None:
            yayin.update(url="R/1", upload_url="U{?name,label}", html_url="h", draft=False,
                         assets=[varlik(a) for a in var_olan])

        def api(yontem, url, jeton, veri=None, tur="application/json"):
            yol = url.replace("https://api.github.com/repos/o/r/releases", "R")
            kayit.append((yontem, yol, veri if isinstance(veri, dict) else None))
            if yontem == "GET" and yol.startswith("R/tags/"):
                if not yayin:
                    raise urllib.error.HTTPError(url, 404, "yok", {}, None)
                return dict(yayin)
            if yontem == "GET" and yol.startswith("R?"):
                return []
            if yontem == "POST" and yol == "R":
                yayin.update(url="R/1", upload_url="U{?name,label}", html_url="h", assets=[], **veri)
                return dict(yayin)
            if yontem == "POST" and yol.startswith("U?name="):
                yeni = varlik(urllib.parse.unquote(yol.split("=", 1)[1]))
                yayin["assets"].append(yeni)
                return yeni
            if yontem == "DELETE":
                yayin["assets"] = [a for a in yayin["assets"] if a["url"] != yol]
                return None
            if yontem == "PATCH" and yol.startswith("A/"):
                next(a for a in yayin["assets"] if a["url"] == yol)["name"] = veri["name"]
                return None
            if yontem == "PATCH" and yol == "R/1":
                yayin.update(veri)
                return dict(yayin)
            raise AssertionError(f"beklenmeyen istek: {yontem} {yol}")
        import urllib.parse
        self.y.api = api
        return kayit, yayin

    def test_yeni_yayin_once_taslak_sonra_tek_adimda_latest(self):
        kayit, yayin = self.sahte_github()
        with contextlib.redirect_stdout(io.StringIO()):
            self.y.yayimla("o/r", "v9.9.9", self.d, False, public=True)
        olustur = next(v for y, u, v in kayit if y == "POST" and u == "R")
        self.assertTrue(olustur["draft"])
        self.assertNotIn("make_latest", olustur, "taslak Latest olamaz; işaret yayımlarken verilir")
        yuklenen = [u.split("=", 1)[1] for y, u, v in kayit if y == "POST" and u.startswith("U?")]
        self.assertEqual(yuklenen, ["arthurlegal-paket-9.9.9.zip", *self.KURULUMLAR, "arthurlegal-manifest.sig",
                                    "arthurlegal-manifest.json"], "manifest en son")
        son = kayit[-1]
        self.assertEqual(son, ("PATCH", "R/1", {"draft": False, "prerelease": False, "make_latest": "true"}))
        self.assertFalse(yayin["draft"])

    def test_on_surum_latest_olmaz(self):
        kayit, _ = self.sahte_github()
        with contextlib.redirect_stdout(io.StringIO()):
            self.y.yayimla("o/r", "v9.9.9", self.d, True, public=True)
        self.assertEqual(kayit[-1][2], {"draft": False, "prerelease": True, "make_latest": "false"})

    def test_yayin_sonrasi_deneme_notta_bekler_sonra_islenir(self):
        """Kalite süreci 4 (kurulum sağlığı): yayın notu deneme satırıyla açılır; ortamlar ayrı ayrı denenip işlenir,
        notun geri kalanı değişmez. Bitince tek satır: "Yayın sonrası deneme: Win ✓ Mac ✓ ChatGPT ✓"."""
        kayit, yayin = self.sahte_github()
        with contextlib.redirect_stdout(io.StringIO()):
            self.y.yayimla("o/r", "v9.9.9", self.d, False, public=True, sinav="19/19")
        govde = next(v for y, u, v in kayit if y == "POST" and u == "R")["body"]
        self.assertTrue(govde.endswith("Sürüm sınavı: 19/19\n\nYayın sonrası deneme: Win … Mac … ChatGPT …"), govde)
        self.assertEqual(set(self.y.deneme_sonuclari(govde).values()), {"bekliyor"})
        sonuc = self.y.deneme_isle("o/r", "v9.9.9", ["win", "chatgpt"], ["mac"])
        self.assertEqual(sonuc, {"win": "gecti", "mac": "kaldi", "chatgpt": "gecti"})
        self.assertTrue(yayin["body"].endswith("Yayın sonrası deneme: Win ✓ Mac ✗ ChatGPT ✓"))
        self.y.deneme_isle("o/r", "v9.9.9", ["mac"], [])   # Mac ertesi gün, düzeltmeden sonra
        self.assertEqual(yayin["body"], govde.replace("Win … Mac … ChatGPT …", "Win ✓ Mac ✓ ChatGPT ✓"),
                         "önceki sonuçlar korunur, notun geri kalanı aynen kalır")
        patch = len([1 for y, u, v in kayit if y == "PATCH" and u == "R/1"])
        self.y.deneme_isle("o/r", "v9.9.9", ["win"], [])
        self.assertEqual(len([1 for y, u, v in kayit if y == "PATCH" and u == "R/1"]), patch, "değişmeyen not yazılmaz")
        # Elle açılmış, satırı olmayan yayın: satır sona eklenir.
        yayin["body"] = "Elle yazılmış not"
        self.y.deneme_isle("o/r", "v9.9.9", ["win"], [])
        self.assertEqual(yayin["body"], "Elle yazılmış not\n\nYayın sonrası deneme: Win ✓ Mac … ChatGPT …")
        for hatali in (lambda: self.y.deneme_ortamlari("win,linux"),
                       lambda: self.y.deneme_isle("o/r", "v9.9.9", ["mac"], ["mac"])):
            with self.assertRaises(SystemExit):
                hatali()

    def test_gecis_provasi_yayinin_kapisi(self):
        """Prova sınavdan önce çalışır (ucuz olan önce); düşerse yayın durur, sonucu yayın notunda tek satırdır."""
        kayit, _ = self.sahte_github()
        with contextlib.redirect_stdout(io.StringIO()):
            self.y.yayimla("o/r", "v9.9.9", self.d, False, public=True, sinav="19/19", prova="eski 9.9.8 → 9.9.9 ✓")
        govde = next(v for y, u, v in kayit if y == "POST" and u == "R")["body"]
        self.assertLess(govde.index("Geçiş provası: eski 9.9.8 → 9.9.9 ✓"), govde.index("Sürüm sınavı: 19/19"))
        kaynak = (BURASI / "yayin" / "yayinla.py").read_text(encoding="utf-8")
        self.assertLess(kaynak.index("gecis_provasi_kapisi(k, d, depo, args.etiket)"),
                        kaynak.index("surum_sinavi(args.etiket, args.sinav_kabul)"))
        self.assertIn('"atlandı (--provasiz)"', kaynak, "bilerek atlanan prova notta görünür")
        import gecis_provasi as gp

        def dusen(*a, **k):
            raise gp.ProvaHatasi("Geçiş provası düştü: 9.9.8 → 9.9.9\n  uygulama açık: çalışan sunucu paketsiz")
        eski = gp.yayindaki_surumler
        gp.yayindaki_surumler = dusen
        try:
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as h:
                self.y.gecis_provasi_kapisi({"yayin_deposu": "o/r"}, self.d, "o/r", "v9.9.9")
        finally:
            gp.yayindaki_surumler = eski
        self.assertIn("Yayın durdu", str(h.exception.code))
        self.assertIn("--provasiz", str(h.exception.code))

    def test_yayin_sonrasi_deneme_listesi(self):
        """Üç ortam (Windows Claude Desktop, macOS, ChatGPT masaüstü), her birinde: arthurlegal_durum → paket yüklü,
        bir içtihat sorusu, masa açılıyor ve sürümü AL ile aynı. yayinla.py yayından sonra yazdırır."""
        liste = self.y.deneme_listesi("v9.9.9", "9.9.9")
        for parca in ("Windows · Claude Desktop", "macOS · Claude Desktop", "ChatGPT masaüstü", "arthurlegal_durum",
                      'paket_durumu "tamam"', "yerel_kurulum 9.9.9", "tr_ictihat_ara", "haciz takası",
                      "Masası'nı aç", "şeritteki sürüm v9.9.9 (AL ile aynı)", "kırmızı paket uyarısı yoktur",
                      "--deneme win,mac,chatgpt", "Yayın sonrası deneme: Win ✓ Mac ✓ ChatGPT ✓"):
            self.assertIn(parca, liste)
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti):
            self.assertEqual(self.y.main(["v9.9.9", "--deneme-listesi"]), 0)
        self.assertIn("şeritteki sürüm v9.9.9", cikti.getvalue())
        kaynak = (BURASI / "yayin" / "yayinla.py").read_text(encoding="utf-8")
        self.assertIn('print("\\n" + deneme_listesi(args.etiket, d["surum"]))\n    return 0\n', kaynak,
                      "yayımlama bitince liste yazdırılır")

    def test_var_olan_yayinda_dosya_gecici_adla_degisir(self):
        adlar = ["arthurlegal-paket-9.9.9.zip", *self.KURULUMLAR, "arthurlegal-manifest.sig", "arthurlegal-manifest.json"]
        kayit, yayin = self.sahte_github(var_olan=adlar)
        with contextlib.redirect_stdout(io.StringIO()):
            self.y.yayimla("o/r", "v9.9.9", self.d, False, public=True)
        exe = [(y, u.split("=", 1)[-1] if y == "POST" else u, v) for y, u, v in kayit
               if (y == "POST" and "Kurulum.exe" in u) or (y == "DELETE" and u == "A/2")
               or (y == "PATCH" and v == {"name": "ArthurLegal-Kurulum.exe"})]
        self.assertEqual([x[0] for x in exe], ["POST", "DELETE", "PATCH"], "yeni dosya yüklenmeden eski silinmez")
        self.assertEqual(exe[0][1], "yukleniyor-ArthurLegal-Kurulum.exe")
        self.assertEqual(sorted(a["name"] for a in yayin["assets"]), sorted(adlar))
        self.assertFalse([y for y, u, v in kayit if y == "PATCH" and u == "R/1"], "yayımlanmış yayına dokunulmaz")

    def test_public_depoya_yalniz_bu_derlemenin_genel_kurulumu(self):
        (self.cikti / "ArthurLegal-Kurulum-ornek.exe").write_bytes(b"buro")
        self.assertEqual(self.y.yuklenecek_kurulumlar(self.cikti, self.d, True), list(self.KURULUMLAR))
        self.assertIn("ArthurLegal-Kurulum-ornek.exe", self.y.yuklenecek_kurulumlar(self.cikti, self.d, False))
        (self.cikti / "ArthurLegal-Kurulum.exe").write_bytes(b"UYAP'li deneme derlemesi")
        with self.assertRaises(SystemExit):
            self.y.yuklenecek_kurulumlar(self.cikti, self.d, True)
        (self.cikti / "ArthurLegal-Kurulum.exe").write_bytes(b"ArthurLegal-Kurulum.exe")
        # UYAP köprüsü (3.0.0) yalnız arthur-uyap'ın sabit dalından derlendiyse public'e gider.
        for kaynak in ({}, {"uyap": {"ref": "HEAD"}}, {"uyap": {"ref": "origin/mahkeme-kanali"}}):
            with self.subTest(kaynak=kaynak), self.assertRaises(SystemExit):
                self.y.yuklenecek_kurulumlar(
                    self.cikti, {**self.d, "icerik": {"bilesenler": {"uyap": "2.0.0"}, "kaynak": kaynak}}, True)
        sabit = {**self.d, "icerik": {"bilesenler": {"uyap": "2.0.0"}, "kaynak": {"uyap": {"ref": "origin/main"}}}}
        self.assertEqual(self.y.yuklenecek_kurulumlar(self.cikti, sabit, True), list(self.KURULUMLAR))
        # derle.py'nin yazdığı biçim: kaynaklar derleme.json'un üst düzeyinde.
        ust = {**self.d, "icerik": {"bilesenler": {"uyap": "2.0.0"}},
               "kaynak": {"ArthurLegal": {"commit": "abc1234", "ref": "HEAD"}, "uyap": {"ref": "origin/main"}}}
        self.assertEqual(self.y.yuklenecek_kurulumlar(self.cikti, ust, True), list(self.KURULUMLAR))
        with self.assertRaises(SystemExit):
            self.y.yuklenecek_kurulumlar(self.cikti, {**ust, "kaynak": {"uyap": {"ref": "surum/2.0.0"}}}, True)
        with self.assertRaises(SystemExit):
            self.y.yuklenecek_kurulumlar(self.cikti, {**self.d, "kurulum": {}}, True)

    def test_mac_paketi_yalniz_ayni_derlemeden(self):
        """macOS paketi GitHub Actions'ta derlenir; yayına ancak aynı sürümün ve aynı kaynakların (ArthurLegal ve Tapu
        commit'leri) derlemesiyse ve özeti tutuyorsa girer. Sürüm notu iki kurulumu da söyler."""
        import ortak
        kaynak = {"ArthurLegal": {"commit": "abc1234"}, "tapu": {"commit": "def5678"}}
        self.d["kaynak"] = kaynak
        pkg = self.cikti / "ArthurLegal-Kurulum.pkg"
        pkg.write_bytes(b"pkg")
        mac = {"surum": "9.9.9", "kaynak": kaynak, "kurulum": {pkg.name: ortak.sha256_dosya(pkg)}}
        (self.cikti / "derleme-macos.json").write_text(json.dumps(mac), encoding="utf-8")
        self.assertEqual(self.y.yuklenecek_kurulumlar(self.cikti, self.d, True), [*self.KURULUMLAR, pkg.name])
        uzun = {**mac, "kaynak": {**kaynak, "ArthurLegal": {"commit": "abc1234f"}}}
        (self.cikti / "derleme-macos.json").write_text(json.dumps(uzun), encoding="utf-8")
        self.assertIn(pkg.name, self.y.yuklenecek_kurulumlar(self.cikti, self.d, True), "kısa özetin uzunluğu değişebilir")
        # UYAP yalnız Windows kurulumunda: macOS paketinin kaynaklarında olmaması aynı derleme olmasını bozmaz.
        self.d["kaynak"] = {**kaynak, "uyap": {"commit": "aaa1111"}}
        self.assertIn(pkg.name, self.y.yuklenecek_kurulumlar(self.cikti, self.d, True), "UYAP karşılaştırılmaz")
        self.d["kaynak"] = kaynak
        for bozuk in ({"surum": "9.9.8"}, {"kaynak": {**kaynak, "tapu": {"commit": "0000000"}}},
                      {"kurulum": {pkg.name: "0" * 64}}):
            (self.cikti / "derleme-macos.json").write_text(json.dumps({**mac, **bozuk}), encoding="utf-8")
            with self.subTest(bozuk=bozuk), self.assertRaises(SystemExit):
                self.y.yuklenecek_kurulumlar(self.cikti, self.d, True)
        (self.cikti / "derleme-macos.json").unlink()
        with self.assertRaises(SystemExit):
            self.y.yuklenecek_kurulumlar(self.cikti, self.d, True)
        (self.cikti / "derleme-macos.json").write_text(json.dumps(mac), encoding="utf-8")
        kayit, _ = self.sahte_github()
        with contextlib.redirect_stdout(io.StringIO()):
            self.y.yayimla("o/r", "v9.9.9", self.d, False, public=True)
        govde = next(v for y, u, v in kayit if y == "POST" and u == "R")["body"]
        self.assertIn("Windows ArthurLegal-Kurulum.exe · macOS ArthurLegal-Kurulum.pkg", govde)
        yuklenen = [u.split("=", 1)[1] for y, u, v in kayit if y == "POST" and u.startswith("U?")]
        self.assertLess(yuklenen.index(pkg.name), yuklenen.index("arthurlegal-manifest.json"), "manifest en son")


class GuncelleyiciTesti(unittest.TestCase):
    def hazirla(self, t: Path, kurcala=None, tohum=TEST_TOHUM, anahtarlar=None, eski_uyap=False, yeni_uyap=False,
                ayar_ek=None, env=None):
        """ayar_ek ayar.json'a eklenir, env alt sürecin ortamıdır (T107 sayım testleri: test_kullanim_sayimi)."""
        yayin = t / "yayin"
        yayin.mkdir()
        paket_yaz(t / "yeni", "0.0.2")
        if yeni_uyap:  # paket kendi köprüsünü getiriyor (büro derlemesi)
            (t / "yeni" / "uyap").mkdir()
            (t / "yeni" / "uyap" / "server.py").write_text("# yeni", encoding="utf-8")
        if kurcala == "surum":  # imzalı manifest 0.0.2 der, paketin içi başka sürüm
            (t / "yeni" / "surum.txt").write_text("0.0.9", encoding="utf-8")
        with zipfile.ZipFile(yayin / "arthurlegal-paket-0.0.2.zip", "w") as z:
            for y in (t / "yeni").rglob("*"):
                z.write(y, y.relative_to(t / "yeni").as_posix())
            if kurcala == "zip_kacis":  # sürüm klasörünün dışına yazmaya çalışan girdi
                z.writestr("../kacis.txt", "dışarı")
        import hashlib
        ozet = hashlib.sha256((yayin / "arthurlegal-paket-0.0.2.zip").read_bytes()).hexdigest()
        manifest = {"surum": "0.0.2", "paket": {"dosya": "arthurlegal-paket-0.0.2.zip", "sha256": ozet}}
        if kurcala == "sha":
            manifest["paket"]["sha256"] = "0" * 64
        if kurcala == "eski":  # geçerli imzalı ama kurulu sürümden yeni olmayan manifest (eski yayının yeniden sunulması)
            manifest["surum"] = "0.0.1"
        ham = json.dumps(manifest).encode()
        (yayin / "arthurlegal-manifest.sig").write_text(ed25519.sign(tohum, ham).hex(), encoding="ascii")
        if kurcala == "imza":
            ham = ham.replace(b"0.0.2", b"0.0.3", 1)
        (yayin / "arthurlegal-manifest.json").write_bytes(ham)

        class Statik(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a, **k):
                super().__init__(*a, directory=str(yayin), **k)

            def log_message(self, *a):
                pass

        httpd, url = sunucu_baslat(Statik)
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        sahte_kok(t / "kok", manifest=url + "/arthurlegal-manifest.json", anahtarlar=anahtarlar)
        if eski_uyap:  # yerel derlemeyle kurulmuş köprü
            uyap = t / "kok" / "surumler" / "0.0.1" / "uyap"
            (uyap / "araclar").mkdir(parents=True)
            (uyap / "server.py").write_text("# eski", encoding="utf-8")
            (uyap / "araclar" / "tarayici_uyap.ps1").write_text("", encoding="utf-8")
        if ayar_ek:
            ayar = json.loads((t / "kok" / "ayar.json").read_text(encoding="utf-8"))
            (t / "kok" / "ayar.json").write_text(json.dumps({**ayar, **ayar_ek}), encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", str(t / "kok" / "bin" / "al.py"), "guncelle", "--mask-yok"],
                           env=env or ENV, capture_output=True, text=True, encoding="utf-8", timeout=120)
        aktif = (t / "kok" / "aktif.txt").read_text(encoding="utf-8") if (t / "kok" / "aktif.txt").exists() else ""
        return r, aktif

    def test_imzali_paket_kurulur(self):
        with tempfile.TemporaryDirectory() as t:
            r, aktif = self.hazirla(Path(t))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(aktif, "0.0.2")
            self.assertTrue((Path(t) / "kok" / "surumler" / "0.0.2" / "istemci" / "arthurlegal_sunucu.py").exists())
            self.assertTrue((Path(t) / "kok" / "surumler" / "0.0.1").exists(), "önceki sürüm geri dönüş için kalmalı")
            durum = json.loads((Path(t) / "kok" / "veri" / "durum.json").read_text(encoding="utf-8"))
            self.assertEqual((durum["son_guncelleme"]["onceki"], durum["son_guncelleme"]["yeni"]), ("0.0.1", "0.0.2"))
            self.assertFalse((Path(t) / "kok" / "surumler" / "0.0.2" / "uyap").exists(), "köprü yoktu, gelmemeli")

    def test_yerel_uyap_koprusu_yeni_surume_tasinir(self):
        """GitHub'daki paket UYAP içermez: yerel derlemeyle kurulan köprü güncellemede kaybolmamalı."""
        with tempfile.TemporaryDirectory() as t:
            r, aktif = self.hazirla(Path(t), eski_uyap=True)
            self.assertEqual(aktif, "0.0.2", r.stdout + r.stderr)
            yeni = Path(t) / "kok" / "surumler" / "0.0.2" / "uyap"
            self.assertEqual((yeni / "server.py").read_text(encoding="utf-8"), "# eski")
            self.assertTrue((yeni / "araclar" / "tarayici_uyap.ps1").exists())
            self.assertTrue((Path(t) / "kok" / "surumler" / "0.0.1" / "uyap" / "server.py").exists(),
                            "geri dönüş sürümünün köprüsü yerinde kalmalı")
            gunluk = (Path(t) / "kok" / "veri" / "gunluk" / "guncelle.log").read_text(encoding="utf-8")
            self.assertIn("yerel bileşen taşındı: uyap", gunluk)

    def test_paketin_kendi_uyap_koprusu_eskisinin_yerine_gecer(self):
        with tempfile.TemporaryDirectory() as t:
            r, aktif = self.hazirla(Path(t), eski_uyap=True, yeni_uyap=True)
            self.assertEqual(aktif, "0.0.2", r.stdout + r.stderr)
            yeni = Path(t) / "kok" / "surumler" / "0.0.2" / "uyap"
            self.assertEqual((yeni / "server.py").read_text(encoding="utf-8"), "# yeni")
            self.assertFalse((yeni / "araclar").exists(), "eski köprünün dosyaları karışmamalı")

    def test_kurcalanmis_manifest_reddedilir(self):
        with tempfile.TemporaryDirectory() as t:
            r, aktif = self.hazirla(Path(t), kurcala="imza")
            self.assertIn("imza", r.stdout)
            self.assertEqual(aktif, "")
            self.assertFalse((Path(t) / "kok" / "surumler" / "0.0.3").exists())
            durum = json.loads((Path(t) / "kok" / "veri" / "durum.json").read_text(encoding="utf-8"))
            self.assertNotIn("son_guncelleme", durum, "güncelleme olmadıysa olmuş gibi gösterilmez")

    def test_kasa_anahtariyla_imzali_paket_kurulur(self):
        """Günlük anahtar kaybolursa yayın kasadaki yedekle imzalanır; güvenilen liste çalışan paketten gelir."""
        liste = [ed25519.public_key(TEST_TOHUM).hex(), ed25519.public_key(KASA_TOHUM).hex()]
        with tempfile.TemporaryDirectory() as t:
            r, aktif = self.hazirla(Path(t), tohum=KASA_TOHUM, anahtarlar=liste)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(aktif, "0.0.2")

    def test_listede_olmayan_anahtar_reddedilir(self):
        liste = [ed25519.public_key(TEST_TOHUM).hex(), ed25519.public_key(KASA_TOHUM).hex()]
        with tempfile.TemporaryDirectory() as t:
            r, aktif = self.hazirla(Path(t), tohum=YABANCI_TOHUM, anahtarlar=liste)
            self.assertIn("imza", r.stdout)
            self.assertEqual(aktif, "")

    def test_paketteki_liste_eski_anahtarin_yerine_gecer(self):
        """Anahtar değişikliği güncellemeyle yayılır: listede olmayan eski anahtar (ayar.json'daki) artık geçmez."""
        with tempfile.TemporaryDirectory() as t:
            r, aktif = self.hazirla(Path(t), tohum=TEST_TOHUM, anahtarlar=[ed25519.public_key(KASA_TOHUM).hex()])
            self.assertIn("imza", r.stdout)
            self.assertEqual(aktif, "")

    def test_private_depo_jetonla_iner(self):
        """Dağıtım private depodan: varlıklar GitHub API'sinden, kurulumdaki jetonla indirilir."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            yayin = t / "yayin"
            yayin.mkdir()
            paket_yaz(t / "yeni", "0.0.2")
            zip_yolu = yayin / "arthurlegal-paket-0.0.2.zip"
            with zipfile.ZipFile(zip_yolu, "w") as z:
                for y in (t / "yeni").rglob("*"):
                    z.write(y, y.relative_to(t / "yeni").as_posix())
            import hashlib
            manifest = json.dumps({"surum": "0.0.2", "paket": {"dosya": zip_yolu.name,
                                                               "sha256": hashlib.sha256(zip_yolu.read_bytes()).hexdigest()}}).encode()
            (yayin / "arthurlegal-manifest.json").write_bytes(manifest)
            (yayin / "arthurlegal-manifest.sig").write_text(ed25519.sign(TEST_TOHUM, manifest).hex(), encoding="ascii")
            gorulen = []

            class SahteApi(http.server.BaseHTTPRequestHandler):
                def log_message(self, *a):
                    pass

                def do_GET(self):
                    gorulen.append((self.path, self.headers.get("Authorization"), self.headers.get("Accept")))
                    if self.headers.get("Authorization") != "Bearer jeton-123":
                        self.send_response(404)
                        self.end_headers()
                        return
                    if self.path.startswith("/repos/"):
                        taban = f"http://127.0.0.1:{self.server.server_address[1]}/varlik/"
                        govde = json.dumps([
                            {"draft": True, "prerelease": False, "assets": []},
                            {"draft": False, "prerelease": True, "assets": [  # ön sürüm atlanmalı
                                {"name": "arthurlegal-manifest.json", "url": taban + "yok"}]},
                            {"draft": False, "prerelease": False, "assets": [
                                {"name": a, "url": taban + a} for a in
                                ("arthurlegal-manifest.json", "arthurlegal-manifest.sig", zip_yolu.name)]},
                        ]).encode()
                    else:
                        govde = (yayin / self.path.rsplit("/", 1)[1]).read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Length", str(len(govde)))
                    self.end_headers()
                    self.wfile.write(govde)

            httpd, url = sunucu_baslat(SahteApi)
            self.addCleanup(httpd.server_close)
            self.addCleanup(httpd.shutdown)
            sahte_kok(t / "kok")
            ayar = json.loads((t / "kok" / "ayar.json").read_text(encoding="utf-8"))
            ayar.update(dagitim_deposu="x/y", jeton="jeton-123", manifest_url="", api_tabani=url)
            (t / "kok" / "ayar.json").write_text(json.dumps(ayar), encoding="utf-8")
            r = subprocess.run([sys.executable, "-B", str(t / "kok" / "bin" / "al.py"), "guncelle", "--mask-yok"],
                               env=ENV, capture_output=True, text=True, encoding="utf-8", timeout=120)
            self.assertIn("0.0.2 kuruldu", r.stdout, r.stdout + r.stderr)
            self.assertEqual((t / "kok" / "aktif.txt").read_text(encoding="utf-8"), "0.0.2")
            self.assertTrue(any(a[2] == "application/octet-stream" for a in gorulen), "varlıklar octet-stream ile inmeli")

    def test_sha_uyusmazligi_reddedilir(self):
        with tempfile.TemporaryDirectory() as t:
            r, aktif = self.hazirla(Path(t), kurcala="sha")
            self.assertIn("sha256", r.stdout)
            self.assertEqual(aktif, "")
            self.assertFalse((Path(t) / "kok" / "surumler" / "0.0.2").exists())

    def test_surum_klasoru_disina_yazan_zip_reddedilir(self):
        """Özeti tutan (imzalı yayından gelen) paket de olsa, içindeki girdi sürüm klasörünün dışını gösteriyorsa
        hiçbir dosya açılmaz ve etkin sürüm değişmez."""
        with tempfile.TemporaryDirectory() as t:
            r, aktif = self.hazirla(Path(t), kurcala="zip_kacis")
            self.assertIn("geçersiz yol", r.stdout, r.stdout + r.stderr)
            self.assertEqual(aktif, "")
            surumler = Path(t) / "kok" / "surumler"
            self.assertFalse((surumler / "kacis.txt").exists(), "girdi sürüm klasörünün dışına yazılmamalı")
            self.assertFalse((surumler / "0.0.2").exists())
            self.assertFalse((surumler / "0.0.2.yeni").exists())

    def test_icerigi_manifestle_uyusmayan_paket_reddedilir(self):
        with tempfile.TemporaryDirectory() as t:
            r, aktif = self.hazirla(Path(t), kurcala="surum")
            self.assertIn("beklenen sürümle uyuşmuyor", r.stdout, r.stdout + r.stderr)
            self.assertEqual(aktif, "")
            surumler = Path(t) / "kok" / "surumler"
            self.assertFalse((surumler / "0.0.2").exists())
            self.assertFalse((surumler / "0.0.2.yeni").exists(), "yarım açılan klasör temizlenmeli")

    def test_kurulu_surumden_yeni_olmayan_imzali_manifest_uygulanmaz(self):
        """Eski bir yayının geçerli imzalı manifesti yeniden sunulursa sürüm geri alınmaz, paket indirilmez."""
        with tempfile.TemporaryDirectory() as t:
            r, aktif = self.hazirla(Path(t), kurcala="eski")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("paket güncel", r.stdout)
            self.assertEqual(aktif, "")
            self.assertEqual(sorted(p.name for p in (Path(t) / "kok" / "surumler").iterdir()), ["0.0.1"])
            self.assertFalse((Path(t) / "kok" / "veri" / "indirilen").exists()
                             and any((Path(t) / "kok" / "veri" / "indirilen").iterdir()), "paket indirilmemeli")


class JetonYonlendirmeTesti(unittest.TestCase):
    """Özel dağıtım jetonu yalnız istendiği adrese gider; başka hosta yönlendirmede düşürülür."""

    def _sunucular(self):
        gorulen = []

        class Hedef(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                gorulen.append(("hedef", self.path, self.headers.get("Authorization")))
                govde = b"paket"
                self.send_response(200)
                self.send_header("Content-Length", str(len(govde)))
                self.end_headers()
                self.wfile.write(govde)

        hedef, _ = sunucu_baslat(Hedef)
        hedef_kapi = hedef.server_address[1]

        class Api(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                gorulen.append(("api", self.path, self.headers.get("Authorization")))
                if self.path == "/ayni":
                    yer = "/son"
                elif self.path == "/son":
                    govde = b"ayni-host"
                    self.send_response(200)
                    self.send_header("Content-Length", str(len(govde)))
                    self.end_headers()
                    self.wfile.write(govde)
                    return
                else:  # GitHub gibi: imzalı indirme adresi başka bir hostta
                    yer = f"http://localhost:{hedef_kapi}/imzali?sig=x"
                self.send_response(302)
                self.send_header("Location", yer)
                self.send_header("Content-Length", "0")
                self.end_headers()

        api, url = sunucu_baslat(Api)
        for h in (hedef, api):
            self.addCleanup(h.server_close)
            self.addCleanup(h.shutdown)
        return url, gorulen

    def test_baska_hosta_yonlendirmede_jeton_gitmez(self):
        import ortak
        url, gorulen = self._sunucular()
        govde = ortak.indir(url + "/varlik/1", basliklar={"Authorization": "Bearer jeton-123"})
        self.assertEqual(govde, b"paket")
        self.assertEqual(gorulen, [("api", "/varlik/1", "Bearer jeton-123"), ("hedef", "/imzali?sig=x", None)])

    def test_dosyaya_indirmede_de_jeton_gitmez(self):
        import ortak
        url, gorulen = self._sunucular()
        with tempfile.TemporaryDirectory() as t:
            ortak.indir(url + "/varlik/1", Path(t) / "p.zip", basliklar={"Authorization": "Bearer jeton-123"})
            self.assertEqual((Path(t) / "p.zip").read_bytes(), b"paket")
        self.assertEqual([g[2] for g in gorulen], ["Bearer jeton-123", None])

    def test_ayni_host_icinde_jeton_korunur(self):
        import ortak
        url, gorulen = self._sunucular()
        self.assertEqual(ortak.indir(url + "/ayni", basliklar={"Authorization": "Bearer jeton-123"}), b"ayni-host")
        self.assertEqual([g[2] for g in gorulen], ["Bearer jeton-123", "Bearer jeton-123"])


class YayinAnahtariTesti(unittest.TestCase):
    """yayinla.py: kasa anahtarının üretimi ve onunla imza. Ağa çıkmaz (--kuru); gerçek anahtarlara dokunmaz."""

    def setUp(self):
        sys.path.insert(0, str(BURASI / "yayin"))
        import yayinla
        self.y = yayinla
        self.t = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.t, True)
        eski = {a: getattr(yayinla, a) for a in ("BURASI", "CIKTI", "ANAHTAR", "KASA")}
        self.addCleanup(lambda: [setattr(yayinla, a, d) for a, d in eski.items()])
        yayinla.BURASI, yayinla.CIKTI = self.t, self.t / "cikti"
        yayinla.ANAHTAR = self.t / "imza" / "yayin_anahtari.hex"
        yayinla.KASA = self.t / "imza" / "kasa_anahtari.hex"
        (self.t / "kaynaklar.json").write_text(json.dumps({"surum": "9.9.9", "yayin_deposu": "x/y",
                                                           "yayin_anahtari": "", "dallar": {}}), encoding="utf-8")

    def derleme_yaz(self, anahtarlar):
        (self.t / "cikti").mkdir(exist_ok=True)
        (self.t / "cikti" / "derleme.json").write_text(json.dumps({
            "surum": "9.9.9", "icerik": {}, "mask": {}, "paket": {"dosya": "p.zip", "sha256": "0" * 64},
            "anahtarlar": anahtarlar}), encoding="utf-8")

    def test_kasa_anahtari_uretilir_ve_kasayla_imzalanir(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.y.anahtar_uret()
            self.y.anahtar_uret(kasa=True)
        k = json.loads((self.t / "kaynaklar.json").read_text(encoding="utf-8"))
        self.assertEqual(list(k).index("kasa_anahtari"), list(k).index("yayin_anahtari") + 1)
        with self.assertRaises(SystemExit):  # var olan kasa anahtarı sessizce yenilenmez
            self.y.anahtar_uret(kasa=True)
        self.derleme_yaz([k["yayin_anahtari"], k["kasa_anahtari"]])
        with contextlib.redirect_stdout(io.StringIO()):
            self.y.main(["v9.9.9", "--kuru", "--kasa"])
        ham = (self.t / "cikti" / "arthurlegal-manifest.json").read_bytes()
        imza = bytes.fromhex((self.t / "cikti" / "arthurlegal-manifest.sig").read_text(encoding="ascii"))
        self.assertTrue(ed25519.verify(bytes.fromhex(k["kasa_anahtari"]), ham, imza))
        self.assertFalse(ed25519.verify(bytes.fromhex(k["yayin_anahtari"]), ham, imza))

    def test_paketin_tanimadigi_anahtarla_imzalanmaz(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.y.anahtar_uret()
        self.derleme_yaz(["0" * 64])
        with self.assertRaises(SystemExit):
            self.y.main(["v9.9.9", "--kuru"])


def dort_paket(kok: Path, surum="0.0.1"):
    """sahte_kok'a Kurumsal, Courthouse ve Akademisyen paketlerini ekler (genel derlemede dördü de var)."""
    s = kok / "surumler" / surum
    for profil, dosya in (("kurumsal", "company-profile.md"), ("adliye", "mahkeme-profili.md"),
                          ("akademisyen", "akademisyen-profili.md")):
        p = s / "paketler" / profil
        (p / "knowledge").mkdir(parents=True)
        (p / "SYSTEM_PROMPT.md").write_text(f"# SİSTEM\n{profil} talimatı.", encoding="utf-8")
        (p / "knowledge" / dosya).write_text(f"# {profil} profili — [DOLDUR]", encoding="utf-8")
    (s / "paketler" / "adliye" / "knowledge" / "profiles").mkdir()
    (s / "paketler" / "adliye" / "knowledge" / "profiles" / "asliye-hukuk.md").write_text("# Asliye Hukuk", encoding="utf-8")
    (s / "icerik.json").write_text(json.dumps({"paketler": {"hukuk-burosu": "1.10.1", "kurumsal": "1.10.1",
                                                            "adliye": "1.2.0", "akademisyen": "1.1.1"},
                                               "bilesenler": {"tapu": "0.5.2"}}), encoding="utf-8")


def secim_yaz(kok: Path, *moduller, kimlik=None):
    veri = {"moduller": list(moduller), **({"kimlik": kimlik} if kimlik else {})}
    (kok / "moduller.json").write_text(json.dumps(veri), encoding="utf-8")


def alti_paket(kok: Path, surum="0.0.1"):
    """dort_paket'e avukat olmayanların iki paketini (Profesyonel, Bireysel; T051) ekler: genel derlemede altısı var."""
    dort_paket(kok, surum)
    s = kok / "surumler" / surum
    for profil in ("profesyonel", "bireysel"):
        p = s / "paketler" / profil
        (p / "knowledge").mkdir(parents=True)
        (p / "SYSTEM_PROMPT.md").write_text(f"# SİSTEM\n{profil} talimatı.", encoding="utf-8")
        (p / "knowledge" / f"{profil}-profili.md").write_text(f"# {profil} profili", encoding="utf-8")
    icerik = json.loads((s / "icerik.json").read_text(encoding="utf-8"))
    icerik["paketler"].update({"profesyonel": "1.0.0", "bireysel": "1.0.0"})
    (s / "icerik.json").write_text(json.dumps(icerik), encoding="utf-8")


def pascal_govdesi(iss: str, ad: str) -> str:
    """ArthurLegal.iss'te bir Pascal işlevinin gövdesi ("function <ad>(" satırından ilk "end;" satırına)."""
    bas = re.search(rf"^function {ad}\b", iss, re.M).start()
    return iss[bas:iss.index("\nend;", bas)]


class ModulTesti(unittest.TestCase):
    """2.5.0: tek kurulum dosyası, modül ekranı. Seçim kurulum klasöründeki moduller.json'dadır; kısayollar, Claude
    kaydı, paketler, proje klasörleri ve ArthurMask indirmesi ona uyar. Seçim dosyası olmayan (2.5.0 öncesi) kurulum
    eski modülleriyle sürer."""

    def calistir(self, t, kod, kontrol=True):
        tam = f"import sys, json; sys.path.insert(0, r'{t / 'kok'}/surumler/0.0.1/istemci'); {kod}"
        env = {**ENV, "APPDATA": str(t / "Roaming"), "LOCALAPPDATA": str(t / "Local"), "USERPROFILE": str(t / "ev"),
               "HOME": str(t / "ev"), "ARTHURLEGAL_PROJE_KOKU": str(t / "projeler")}
        r = subprocess.run([sys.executable, "-c", tam], env=env, capture_output=True, text=True, encoding="utf-8",
                           check=kontrol)
        return json.loads(r.stdout.strip().splitlines()[-1]) if kontrol else r

    def kok(self, t, *moduller):
        sahte_kok(t / "kok")
        dort_paket(t / "kok")
        if moduller:
            secim_yaz(t / "kok", *moduller)

    def test_secim_dogrulanir_ve_siralanir(self):
        import ortak
        self.assertEqual(ortak.secim_coz(" Mask, tapu;ADLIYE "), ["adliye", "tapu", "mask"])
        for kotu in ("tapu,mask", "", "adliye,uyap", "courthouse"):
            with self.subTest(kotu=kotu), self.assertRaises(ValueError):
                ortak.secim_coz(kotu)
        self.assertEqual(ortak.MODULLER, ("hukuk-burosu", "kurumsal", "adliye", "akademisyen", "profesyonel", "bireysel",
                                          "tapu", "mask", "hafiza"))

    def test_secim_dosyasi_yoksa_eski_modullerle_surer(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t)
            kod = "import ortak; print(json.dumps(ortak.moduller()))"
            self.assertEqual(self.calistir(t, kod), ["hukuk-burosu", "kurumsal", "tapu", "mask"])
            (t / "kok" / "moduller.json").write_text("bozuk", encoding="utf-8")
            self.assertEqual(self.calistir(t, kod), ["hukuk-burosu", "kurumsal", "tapu", "mask"])
            self.assertEqual(self.calistir(t, "import kur; print(kur.main(['--kaydet', '--moduller', 'mask,adliye']))"), 0)
            self.assertEqual(json.loads((t / "kok" / "moduller.json").read_text(encoding="utf-8")),
                             {"moduller": ["adliye", "mask"]})
            r = self.calistir(t, "import kur; print(kur.main(['--kaydet', '--moduller', 'tapu']))")
            self.assertEqual(r, 2, "paket seçilmemiş: kurulum durur")
            self.assertEqual(self.calistir(t, kod), ["adliye", "mask"], "geçersiz seçim öncekini bozmaz")

    def test_yeniden_kurulum_kullanici_ayarlarini_korur(self):
        """Kurulumdan sonra çalışan kur, kurulumun bıraktığı ayar.yeni.json'u işler: hafıza kasası, bildirim ve
        bütçe gibi kullanıcı anahtarları yeniden kurulumdan sağ çıkar."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "hukuk-burosu")
            kok = t / "kok"
            kullanici = {"hafiza_dizini": str(t / "Beyin"), "bildirim": False, "hafiza_butce": 30000}
            (kok / "ayar.json").write_text(json.dumps({"manifest_url": "https://eski/m.json", "jeton": "eski",
                                                       "dagitim_deposu": "buro/ozel", **kullanici}), encoding="utf-8")
            yeni = {"manifest_url": "https://yeni/m.json", "yedek_depo": "beerbottle90/ArthurLegal", "kanal": "kararli",
                    "uzak_mcp": "http://127.0.0.1:9/mcp", "yayin_anahtari": "ab" * 32}
            (kok / "ayar.yeni.json").write_text(json.dumps(yeni), encoding="utf-8")
            self.assertEqual(self.calistir(t, "import kur; print(kur.main(['--kaydet', '--moduller', 'hukuk-burosu']))"), 0)
            self.assertEqual(json.loads((kok / "ayar.json").read_text(encoding="utf-8")), {**yeni, **kullanici})
            self.assertFalse((kok / "ayar.yeni.json").exists())

    @SADECE_WINDOWS
    def test_courthouse_tapu_mask_simgeleri(self):
        """Kullanıcının istediği: masaüstünde Courthouse, Tapu ve (ArthurMask'in kendi kurulumundan) Mask simgesi."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "adliye", "tapu", "mask")
            liste = self.calistir(t, KisayolTesti.LISTE)
            adlar = sorted({s[0] for s in liste})
            self.assertIn("Arthur · Courthouse 0.0.1.lnk", adlar)
            self.assertIn("Arthur · Tapu 0.0.1.lnk", adlar)
            self.assertNotIn("Arthur 0.0.1.lnk", adlar, "Hukuk Bürosu ve Kurumsal seçilmedi: ana simge yok")
            self.assertFalse([a for a in adlar if "Akademisyen" in a])
            courthouse = [s for s in liste if s[0] == "Arthur · Courthouse 0.0.1.lnk"]
            self.assertEqual(len(courthouse), 2, "masaüstü ve Başlat menüsü")
            self.assertTrue(all(s[2].endswith("kisayol baslat adliye") for s in courthouse))
            masa = self.calistir(t, "import kur; print(json.dumps(sorted(y.name for y, *_ in kur._kisayol_listesi() "
                                    "if y.parent == kur._masaustu())))")
            self.assertEqual(masa, ["Arthur · Courthouse 0.0.1.lnk", "Arthur · Tapu 0.0.1.lnk"],
                             "ArthurMask simgesi listede değildir: kendi kısayolundan kopyalanır (mask_kisayolu_esitle)")

    MASK_KOD = ("import ortak; ortak.mask_surumu = lambda: {surum!r}; import kur; "
                "once = kur.mask_kisayolu_eski_mi(); kur.mask_kisayolu_esitle(); "
                "print(json.dumps([once, kur.mask_kisayolu_eski_mi()]))")

    @SADECE_WINDOWS
    def test_arthurmask_masaustu_simgesi_bitisik_ve_surumlu(self):
        """Kullanıcının istediği (10.11.2026): masaüstündeki ArthurMask simgesi bitişik yazılır ve öteki simgeler gibi
        sürüm taşır. Simgeyi ArthurMask'in kendi kurulumu sürümsüz koyar (1.1.2 ve öncesi ayrı yazılmış adla); bu
        kurulum adını "ArthurMask <sürüm>" yapar, içeriğine dokunmaz."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "adliye")
            masa, menu = t / "ev" / "Desktop", t / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs"
            mask = t / "Local" / "Programs" / "Arthur Mask" / "runtime"
            for klasor in (masa, menu, mask):
                klasor.mkdir(parents=True, exist_ok=True)
            adlar = lambda k: sorted(p.name for p in k.glob("*Mask*"))  # noqa: E731

            # ArthurMask kurulu değil: dokunulacak bir şey yok.
            self.assertEqual(self.calistir(t, self.MASK_KOD.format(surum=None)), [False, False])
            self.assertEqual(adlar(masa), [])

            # ArthurMask 1.1.2: eski adlı kısayollar (kendi kurulumundan).
            (mask / "python.exe").write_bytes(b"")
            (masa / "Arthur Mask.lnk").write_bytes(b"eski-masa")
            (menu / "Arthur Mask.lnk").write_bytes(b"eski-menu")
            (menu / "Arthur Mask Kullanım Notları.lnk").write_bytes(b"notlar")
            self.assertEqual(self.calistir(t, self.MASK_KOD.format(surum="1.1.2")), [True, False])
            self.assertEqual(adlar(masa), ["ArthurMask 1.1.2.lnk"])
            self.assertEqual((masa / "ArthurMask 1.1.2.lnk").read_bytes(), b"eski-menu", "içerik ArthurMask'in kısayolu")
            # T050 (A23): Başlat menüsü de sürüm taşır; sürümsüz ad yazılmaz.
            self.assertEqual(adlar(menu), ["ArthurMask 1.1.2.lnk", "ArthurMask Kullanım Notları 1.1.2.lnk"])

            # ArthurMask 1.2.0'a güncellendi: kurulumu sürümsüz simgeyi yeniden koyar.
            (masa / "ArthurMask.lnk").write_bytes(b"yeni-masa")
            (menu / "ArthurMask.lnk").write_bytes(b"yeni-menu")
            self.assertEqual(self.calistir(t, self.MASK_KOD.format(surum="1.2.0")), [True, False])
            self.assertEqual(adlar(masa), ["ArthurMask 1.2.0.lnk"])
            self.assertEqual((masa / "ArthurMask 1.2.0.lnk").read_bytes(), b"yeni-menu")
            self.assertEqual(adlar(menu), ["ArthurMask 1.2.0.lnk", "ArthurMask Kullanım Notları 1.2.0.lnk"])
            self.assertEqual((menu / "ArthurMask 1.2.0.lnk").read_bytes(), b"yeni-menu")

            # Kullanıcı simgeyi sildi ve ArthurMask bu kurulumda seçilmedi: yeniden eklenmez.
            (masa / "ArthurMask 1.2.0.lnk").unlink()
            self.assertEqual(self.calistir(t, self.MASK_KOD.format(surum="1.2.0")), [False, False])
            self.assertEqual(adlar(masa), [])
            # Seçildiyse kurulum simgeyi koyar.
            secim_yaz(t / "kok", "adliye", "mask")
            self.calistir(t, self.MASK_KOD.format(surum="1.2.0"))
            self.assertEqual(adlar(masa), ["ArthurMask 1.2.0.lnk"])

            # Sürüm okunamadı: sürümsüz ama bitişik ad.
            self.assertEqual(self.calistir(t, self.MASK_KOD.format(surum="0.0.0")), [True, False])
            self.assertEqual(adlar(masa), ["ArthurMask.lnk"])
            self.assertEqual(adlar(menu), ["ArthurMask 1.2.0.lnk", "ArthurMask Kullanım Notları 1.2.0.lnk"],
                             "sürüm okunamazsa Başlat menüsünde ad uydurulmaz, sürümsüz ad yazılmaz")

            # ArthurMask kaldırıldı: bizim yazdığımız ya da adını çevirdiğimiz sürümlü kısayollar artık kalmaz.
            (masa / "ArthurMask.lnk").rename(masa / "ArthurMask 1.2.0.lnk")
            (mask / "python.exe").unlink()
            self.assertEqual(self.calistir(t, self.MASK_KOD.format(surum=None)), [True, False])
            self.assertEqual(adlar(masa), [])
            self.assertEqual(adlar(menu), [])

    @SADECE_WINDOWS
    def test_arthurmask_baslat_menusu_surumlu(self):
        """T050 (A23 "sürümlü olsun"): ArthurMask 1.5.1 kurulumundan beri Başlat menüsü kısayolları sürümlüdür
        (arthur-mask T049). Kurulum onları kaynak alır, 1.5.0'ın sürümsüz adlarını çevirir, sürümsüz ad yazmaz."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "adliye", "mask")
            masa, menu = t / "ev" / "Desktop", t / "Roaming" / "Microsoft" / "Windows" / "Start Menu" / "Programs"
            mask = t / "Local" / "Programs" / "Arthur Mask" / "runtime"
            for klasor in (masa, menu, mask):
                klasor.mkdir(parents=True, exist_ok=True)
            (mask / "python.exe").write_bytes(b"")
            adlar = lambda k: sorted(p.name for p in k.glob("*Mask*"))  # noqa: E731

            # 1.5.0 kurulu: kendi kurulumu sürümsüz yazdı; masaüstünde bizim önceki sürümlü kopyamız da var.
            (menu / "ArthurMask.lnk").write_bytes(b"menu-150")
            (menu / "ArthurMask Kullanım Notları.lnk").write_bytes(b"notlar-150")
            (masa / "ArthurMask.lnk").write_bytes(b"masa-150")
            (masa / "ArthurMask 1.4.1.lnk").write_bytes(b"masa-141")
            self.assertEqual(self.calistir(t, self.MASK_KOD.format(surum="1.5.0")), [True, False])
            self.assertEqual(adlar(menu), ["ArthurMask 1.5.0.lnk", "ArthurMask Kullanım Notları 1.5.0.lnk"])
            self.assertEqual((menu / "ArthurMask Kullanım Notları 1.5.0.lnk").read_bytes(), b"notlar-150")
            self.assertEqual(adlar(masa), ["ArthurMask 1.5.0.lnk"])
            self.assertEqual((masa / "ArthurMask 1.5.0.lnk").read_bytes(), b"menu-150")

            # 1.5.1'e güncellendi: yeni kurulum eski adları sildi, sürümlü adları kendisi yazdı (T049).
            for y in (*menu.glob("*Mask*"), *masa.glob("*Mask*")):
                y.unlink()
            (menu / "ArthurMask 1.5.1.lnk").write_bytes(b"menu-151")
            (menu / "ArthurMask Kullanım Notları 1.5.1.lnk").write_bytes(b"notlar-151")
            (masa / "ArthurMask 1.5.1.lnk").write_bytes(b"masa-151")
            self.assertEqual(self.calistir(t, self.MASK_KOD.format(surum="1.5.1")), [False, False],
                             "yeni kurulumun adları zaten doğru: dokunulacak bir şey yok")
            self.assertEqual(adlar(menu), ["ArthurMask 1.5.1.lnk", "ArthurMask Kullanım Notları 1.5.1.lnk"])
            self.assertEqual(adlar(masa), ["ArthurMask 1.5.1.lnk"])

            # Yarıda kalmış bir durum: eski sürümlü ve sürümsüz adlar yanında kurulu sürümünki de var.
            (menu / "ArthurMask.lnk").write_bytes(b"artik")
            (menu / "ArthurMask 1.5.0.lnk").write_bytes(b"artik")
            (menu / "Arthur Mask Kullanım Notları.lnk").write_bytes(b"artik")
            self.assertEqual(self.calistir(t, self.MASK_KOD.format(surum="1.5.1")), [True, False])
            self.assertEqual(adlar(menu), ["ArthurMask 1.5.1.lnk", "ArthurMask Kullanım Notları 1.5.1.lnk"])
            self.assertEqual((menu / "ArthurMask 1.5.1.lnk").read_bytes(), b"menu-151", "kurulu sürümünki kalır")
            self.assertNotIn("ArthurMask.lnk", adlar(menu))

            # ArthurMask kaldırıldı (kaldırıcı kendi kısayollarını sildi): bizim kalan kopyalarımız da gider.
            (menu / "ArthurMask Kullanım Notları 1.4.0.lnk").write_bytes(b"cevrilen")
            (mask / "python.exe").unlink()
            self.assertEqual(self.calistir(t, self.MASK_KOD.format(surum=None)), [True, False])
            self.assertEqual(adlar(menu), [])
            self.assertEqual(adlar(masa), [])

    @SADECE_WINDOWS
    def test_paket_simgeleri_ve_secimden_cikan_temizlenir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "hukuk-burosu", "adliye", "akademisyen")
            adlar = {s[0] for s in self.calistir(t, KisayolTesti.LISTE)}
            for ad in ("Arthur 0.0.1.lnk", "Arthur · Courthouse 0.0.1.lnk", "Arthur · Akademisyen 0.0.1.lnk"):
                self.assertIn(ad, adlar)
            self.assertFalse([a for a in adlar if "Tapu" in a], "Tapu seçilmedi")
            self.calistir(t, "import kur; print(kur.main(['--kaydet', '--dil', 'en']))")
            adlar = {s[0] for s in self.calistir(t, KisayolTesti.LISTE)}
            self.assertIn("Arthur · Academician 0.0.1.lnk", adlar)
            self.assertIn("Arthur · Courthouse 0.0.1.lnk", adlar, "Courthouse özel ad, çevrilmez")
            self.calistir(t, "import kur; print(kur.main(['--kaydet', '--dil', 'az']))")
            adlar = {s[0] for s in self.calistir(t, KisayolTesti.LISTE)}
            self.assertLessEqual({"Arthur 0.0.1.lnk", "Arthur · Akademik 0.0.1.lnk",
                                  "Arthur · Courthouse 0.0.1.lnk"}, adlar)
            self.assertFalse([a for a in adlar if "Akademisyen" in a or "Academician" in a])
            self.calistir(t, "import kur; print(kur.main(['--kaydet', '--dil', 'en']))")
            # Courthouse seçimden çıkınca simgesi gider; kullanıcının başka kısayolu kalır.
            masa = t / "ev" / "Desktop"
            masa.mkdir(parents=True)
            for ad in ("Arthur · Courthouse 0.0.1.lnk", "Arthur · Academician 0.0.1.lnk", "Başka Program.lnk"):
                (masa / ad).write_bytes(b"")
            secim_yaz(t / "kok", "hukuk-burosu", "akademisyen")
            self.calistir(t, "import kur; kur.eski_kisayollari_temizle(kur._menu(), {y for y, *_ in "
                             "kur._kisayol_listesi()}); print(1)")
            self.assertEqual(sorted(p.name for p in masa.iterdir()),
                             ["Arthur · Academician 0.0.1.lnk", "Başka Program.lnk"])

    @SADECE_WINDOWS
    def test_tapu_yalniz_secilirse_kaydedilir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "adliye", "tapu")
            yapi = t / "Roaming" / "Claude" / "claude_desktop_config.json"
            yapi.parent.mkdir(parents=True)
            yapi.write_text(json.dumps({"mcpServers": {"arthur-mask": {"command": "m"}}}), encoding="utf-8")
            kod = "import claude_ayari; claude_ayari.kaydet(); print(1)"
            self.calistir(t, kod)
            self.assertEqual(set(json.loads(yapi.read_text(encoding="utf-8"))["mcpServers"]),
                             {"arthur-mask", "arthurlegal-yerel", "arthur-tapu"})
            secim_yaz(t / "kok", "adliye")
            self.calistir(t, kod)
            self.assertEqual(set(json.loads(yapi.read_text(encoding="utf-8"))["mcpServers"]),
                             {"arthur-mask", "arthurlegal-yerel"}, "seçimden çıkan Tapu'nun kaydı silinir")
            self.assertEqual(self.calistir(t, "import kisayol; print(json.dumps(kisayol.tapu()))"), 1)

    def test_hafiza_yalniz_secilirse_sunulur_ve_kasa_kalir(self):
        """2.6.7: ArthurLegal Hafıza seçilmediyse araç da talimat maddesi de yok; seçilince kurulum kasayı açar, sunucu
        yazar; seçimden çıkmak kasayı silmez."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "hukuk-burosu")
            kasa = t / "ev" / "ArthurLegal-Hafiza"
            kurallar = kasa / "🔮 850-Companion" / "Kurallar.md"
            kod = ("import arthurlegal_sunucu as s, ortak; b = s.Bilgi(ortak.SURUM_DIZINI, ortak.FIRMA); "
                   "print(json.dumps([[a['name'] for a in s.yerel_araclar(b.profiller(), b.varsayilan())], "
                   "b.talimat('hukuk-burosu')]))")
            yaz = ("import arthurlegal_sunucu as s; print(json.dumps(s.Sunucu()._arac('hafiza_yaz', "
                   "{'yol': 'Kurallar.md', 'metin': '- 27.10: dilekçede kısa cümle', "
                   "'kullanici_sozu': 'dilekçede kısa cümle kur'})))")
            adlar, talimat = self.calistir(t, kod)
            self.assertFalse([a for a in adlar if a.startswith("hafiza_")])
            self.assertNotIn("Arthur Hafıza", talimat)
            self.assertTrue(self.calistir(t, yaz).get("isError"))
            self.assertFalse(kasa.exists(), "seçilmeyen modül kasa açmaz")
            secim_yaz(t / "kok", "hukuk-burosu", "hafiza")
            adlar, talimat = self.calistir(t, kod)
            self.assertIn("hafiza_baslangic", adlar)
            self.assertIn("hafiza_oturum_karti", adlar)
            self.assertIn("Arthur Hafıza açık", talimat)
            self.assertEqual(self.calistir(t, "import kur; print(kur.main(['--kaydet']))"), 0)
            self.assertTrue(kurallar.exists(), "kurulum kasayı Beyin düzeninde açar")
            self.assertTrue([s for s in self.calistir(t, KisayolTesti.LISTE) if "Hafıza Klasörü" in s[0]])
            self.assertNotIn("isError", self.calistir(t, yaz))
            self.assertIn("- 27.10: dilekçede kısa cümle", kurallar.read_text(encoding="utf-8"))
            secim_yaz(t / "kok", "hukuk-burosu")
            # run_anahtari gerçek kayıt defterine (HKCU\...\Run) yazar: testte devre dışı.
            self.assertEqual(self.calistir(t, "import kur; kur.run_anahtari = lambda yaz: None; "
                                              "print(kur.main(['--kaldir']))"), 0)
            self.assertIn("dilekçede kısa cümle", kurallar.read_text(encoding="utf-8"), "kaldırma kasayı silmez")

    def test_sunucu_yalniz_secilen_paketleri_sunar(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "adliye", "mask")
            kod = ("import arthurlegal_sunucu as s, ortak; b = s.Bilgi(ortak.SURUM_DIZINI, ortak.FIRMA); "
                   "p = b.profil(None); a = s.yerel_araclar(b.profiller(), b.varsayilan()); "
                   "print(json.dumps([b.profiller(), p, b.talimat(p), a[0]['inputSchema']['properties']['profil']['enum'], "
                   "a[0]['description']]))")
            profiller, varsayilan, talimat, secenek, aciklama = self.calistir(t, kod)
            self.assertEqual((profiller, varsayilan, secenek), (["adliye"], "adliye", ["adliye"]),
                             "yalnız Courthouse seçilmiş: varsayılan Courthouse")
            self.assertTrue(talimat.startswith("# Arthur: oturum talimatı, Courthouse (Adliye)"))
            self.assertIn("knowledge/mahkeme-profili.md", talimat)
            self.assertIn("knowledge/profiles/", talimat)
            self.assertIn("UYARI: veri çekilemedi, teyidiniz gerekli: https://parselsorgu.tkgm.gov.tr/", talimat,
                          "Tapu seçilmedi: parsel bilgisi uydurulmaz")
            self.assertNotIn("`arthur-tapu` yerel araçlarını kullan", talimat)
            self.assertIn("dosya belgesi (UYAP UDF dâhil)", talimat)
            self.assertNotIn("müvekkil belgesi", aciklama)
            self.assertIn("gerekçeli karar", aciklama)
            r = self.calistir(t, "import arthurlegal_sunucu as s, ortak; b = s.Bilgi(ortak.SURUM_DIZINI, ortak.FIRMA); "
                                 "b.profil('hukuk-burosu')", kontrol=False)
            self.assertIn("Bu kurulumda olmayan profil", r.stderr)
            # Birden çok paket: varsayılan Hukuk Bürosu; talimat öteki paketleri ve ne zaman seçileceklerini söyler.
            secim_yaz(t / "kok", "hukuk-burosu", "adliye", "akademisyen", "tapu")
            profiller, varsayilan, talimat, secenek, aciklama = self.calistir(t, kod)
            self.assertEqual(varsayilan, "hukuk-burosu")
            self.assertEqual(secenek, ["hukuk-burosu", "adliye", "akademisyen"])
            self.assertIn("`adliye` = hâkim ve kalem", talimat)
            self.assertIn("`arthur-tapu` yerel araçlarını kullan", talimat)
            self.assertIn('profil="akademisyen"', aciklama)
            akademisyen = self.calistir(t, "import arthurlegal_sunucu as s, ortak; b = s.Bilgi(ortak.SURUM_DIZINI, "
                                           "ortak.FIRMA); print(json.dumps(b.talimat('akademisyen')))")
            self.assertIn("knowledge/akademisyen-profili.md", akademisyen)
            self.assertIn("maskeli olsa bile sohbete alınmaz", akademisyen)

    def test_secimden_cikan_paketin_proje_klasoru_bosaltilir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "hukuk-burosu", "adliye")
            self.assertEqual(self.calistir(t, "import proje; print(len(proje.esitle()))"), 2)
            courthouse = t / "projeler" / "Courthouse"
            self.assertIn('profil="adliye"', (courthouse / "CLAUDE.md").read_text(encoding="utf-8"))
            self.assertTrue((courthouse / "knowledge" / "profiles" / "asliye-hukuk.md").exists())
            self.assertFalse((t / "projeler" / "Akademisyen").exists(), "seçilmeyen paketin klasörü açılmaz")
            (courthouse / "calismalar" / "taslak.md").write_text("hâkimin taslağı", encoding="utf-8")
            secim_yaz(t / "kok", "hukuk-burosu")
            self.calistir(t, "import proje; proje.esitle(); print(1)")
            self.assertFalse((courthouse / "SYSTEM_PROMPT.md").exists())
            self.assertFalse((courthouse / "knowledge").exists())
            self.assertTrue((courthouse / "calismalar" / "taslak.md").exists(), "kullanıcının dosyası kalır")
            self.assertEqual(list(self.calistir(t, "import proje; print(json.dumps(proje.durum()))")), ["hukuk-burosu"])

    @SADECE_WINDOWS
    def test_mask_secilmediyse_indirilmez(self):
        import guncelle
        import ortak
        eski = (ortak.moduller, ortak.mask_surumu, ortak.indir, ortak.akilli_denetim_acik, ortak.VERI)
        try:
            def indir(*a, **k):
                raise AssertionError("indirilmemeliydi")
            ortak.VERI = Path(tempfile.mkdtemp())
            ortak.indir, ortak.akilli_denetim_acik = indir, lambda: False
            ortak.moduller, ortak.mask_surumu = (lambda: ["adliye"]), (lambda: None)
            manifest = {"mask": {"surum": "1.0.0", "url": "https://ornek.invalid/m.exe", "sha256": "0" * 64}}
            self.assertEqual(guncelle.mask_guncelle(manifest), "mask: kurulumda seçilmedi")
            ortak.mask_surumu = lambda: "0.9.0"  # kendi kurulumuyla gelmiş eski ArthurMask güncellenir
            with self.assertRaises(AssertionError):
                guncelle.mask_guncelle(manifest)
        finally:
            shutil.rmtree(ortak.VERI, ignore_errors=True)
            ortak.moduller, ortak.mask_surumu, ortak.indir, ortak.akilli_denetim_acik, ortak.VERI = eski

    def test_zip_kurulumu_modulleri_sorar(self):
        import kur
        cevaplar = iter(["", "9", "7", "3,7"])
        with contextlib.redirect_stdout(io.StringIO()) as cikti:
            self.assertEqual(kur.zip_secimi("tr", None, lambda _: next(cevaplar)), ["adliye", "tapu"])
        self.assertIn("ArthurMask bu yolla kurulamaz", cikti.getvalue())
        self.assertEqual(cikti.getvalue().count("en az biri olmalı"), 3, "boş, liste dışı ve paketsiz cevap reddedilir")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(kur.zip_secimi("en", ["adliye", "mask"], lambda _: ""), ["adliye"], "Enter: önceki seçim")

            def kapali(_):
                raise EOFError
            self.assertEqual(kur.zip_secimi("tr", None, kapali), ["hukuk-burosu", "kurumsal", "tapu"])
        self.assertEqual(list(kur.MODUL_METNI["tr"]), list(kur.ortak.MODULLER))
        # Azerbaycanca: soru, modül adları ve hata mesajı o dilde; ürün adları aynı.
        cevaplar = iter(["10", "4,7"])
        with contextlib.redirect_stdout(io.StringIO()) as cikti:
            self.assertEqual(kur.zip_secimi("az", ["adliye"], lambda _: next(cevaplar)), ["akademisyen", "tapu"])
        for metin in ("Hansı modullar quraşdırılsın?", "  1  Hüquq Bürosu - ", "  3  Courthouse - ", "  4  Akademik - ",
                      "ArthurMask bu yolla quraşdırıla bilməz.", "ən azı biri olmalıdır"):
            self.assertIn(metin, cikti.getvalue())
        self.assertEqual(set(kur.KALDIR_ADLARI), set(kur.ortak.DILLER))
        for sozluk in (kur.MODUL_METNI, kur.ZIP_METNI, kur.KISAYOL_METNI):
            self.assertEqual(set(sozluk), set(kur.ortak.DILLER))
            self.assertEqual(len({tuple(v) for v in sozluk.values()}), 1, "her dilde aynı anahtarlar, aynı sırayla")
        self.assertEqual({d: kur.MODUL_METNI[d]["adliye"][0] for d in kur.ortak.DILLER},
                         {"tr": "Courthouse", "en": "Courthouse", "az": "Courthouse"})

    def test_sistem_dili_uc_dilden_biri(self):
        """Dil sorulmayan yollar (zip kurulumu, macOS paketi) sistemin dilini kullanır: Türkçe, Azerbaycanca, ötekilerde
        İngilizce. macOS'ta dil sırasının ilki belirler."""
        import ortak
        self.assertEqual(ortak.DILLER, ("tr", "en", "az"))
        self.assertEqual(ortak._WINDOWS_DILLERI, {0x1F: "tr", 0x2C: "az"}, "LANGID'in ana dil kimliği")
        eski = (ortak.MAC, ortak.subprocess.run)
        try:
            ortak.MAC = True
            for diller, beklenen in ((["az-AZ", "en-AZ"], "az"), (["az-Latn-AZ"], "az"), (["tr-TR", "az-AZ"], "tr"),
                                     (["ru-AZ", "az-AZ"], "en"), (["en-US"], "en")):
                cikti = "(\n" + ",\n".join(f'    "{d}"' for d in diller) + "\n)\n"
                ortak.subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a, 0, stdout=cikti, stderr="")
                self.assertEqual(ortak.sistem_dili(), beklenen, diller)
        finally:
            ortak.MAC, ortak.subprocess.run = eski
        self.assertIn(ortak.sistem_dili(), ortak.DILLER)

    def test_guncelleme_baslangic_sayfasini_tazeler(self):
        # 12.12.2026: sayfa yalnız kurulumla yazılıyordu; 3.7.1'e güncellenen bilgisayarda simge 07.12'deki sayfayı
        # ("ArthurLegal" adı, eski bölümler) açıyordu. Paket sayfayı yarı dolu taşır, simge tıklanınca tazelenir.
        sys.path.insert(0, str(BURASI / "yayin"))
        import derle
        import ortak
        import rehber
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            surum, kok = t / "surumler" / "9.9.9", t / "kok"
            derle.rehber_sablonlari_yaz(surum / "rehber", "9.9.9")
            sablon = (surum / "rehber" / "baslangic.html").read_text(encoding="utf-8")
            self.assertIn("{{URUN}}", sablon, "ürün adı kurulumda doldurulur")
            self.assertNotIn("{{LOGO}}", sablon)
            (kok / "rehber").mkdir(parents=True)
            (kok / "rehber" / "baslangic.html").write_text("<title>ArthurLegal Başlangıç</title>Yedek yol 1", encoding="utf-8")
            (kok / "rehber" / "durum.js").write_text("window.ARTHURLEGAL_DURUM = {};", encoding="utf-8")
            eski = ortak.FIRMA
            ortak.FIRMA = t / "firma-yok"
            try:
                degisen = rehber.tazele(surum / "rehber", kok / "rehber")
                self.assertIn("baslangic.html", degisen)
                self.assertIn("masa.png", degisen)
                self.assertEqual(rehber.tazele(surum / "rehber", kok / "rehber"), [], "aynı içerik yeniden yazılmaz")
                self.assertEqual(rehber.tazele(t / "yok", kok / "rehber"), [], "eski pakette rehber/ yok: dokunulmaz")
            finally:
                ortak.FIRMA = eski
            for ad in ortak.REHBER_SAYFALARI.values():
                metin = (kok / "rehber" / ad).read_text(encoding="utf-8")
                self.assertNotIn("{{", metin, ad)
                self.assertNotIn("Yedek yol", metin, ad)
                self.assertIn("<title>Arthur Başlangıç</title>" if ad == "baslangic.html" else "<title>Arthur ", metin)
                gorunen = re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[\s\S]*?</\1>", "", metin))
                self.assertNotIn("ArthurLegal", gorunen.replace("ArthurLegal-Kullanici-Rehberi", ""), ad)
            self.assertEqual((kok / "rehber" / "durum.js").read_text(encoding="utf-8"), "window.ARTHURLEGAL_DURUM = {};")

    def test_baslangic_sayfasinda_eski_proje_yolu_yok(self):
        # 12.12.2026: "Kurulu paketler", "Yedek yol 1" (hazır proje klasörü) ve "Yedek yol 2" (proje ve talimat)
        # bölümleri eskidi ve yanıltıcıydı; üç dilde de sayfadan kalktı, geri gelmez.
        sys.path.insert(0, str(BURASI / "yayin"))
        import derle
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            icerik = {"surum": "0.0.1", "paketler": {"hukuk-burosu": "1", "kurumsal": "1", "adliye": "1", "akademisyen": "1"}}
            derle.rehber_yaz(t, "", icerik)
            for sayfa in ("baslangic.html", "baslangic-en.html", "baslangic-az.html"):
                html = (t / "rehber" / sayfa).read_text(encoding="utf-8")
                self.assertNotIn("{{", html)
                for eski in ('id="paketler"', 'id="klasorler"', "<textarea", "data-hedef", "Use a folder</b> düğmesine",
                             "Yedek yol", "Fallback 1", "Fallback 2", "Ehtiyat yol", "Kurulu paketler",
                             "Installed packages", "Quraşdırılmış paketlər", "asistanısın", "You are the Arthur"):
                    self.assertNotIn(eski, html, f"{sayfa}: {eski}")
                self.assertIn('data-modul="tapu"', html)
                self.assertIn("d.moduller", html)
            self.assertIn("3,7", derle.ZIP_BENIOKU)

    def test_kurulum_betigi_modul_ekrani(self):
        import re
        iss = (BURASI / "kurulum" / "ArthurLegal.iss").read_text(encoding="utf-8-sig")
        self.assertIn("CreateCustomPage(wpLicense", iss, "modül ekranı lisanstan sonra")
        self.assertIn("{param:MODULLER|}", iss)
        self.assertIn("SetPreviousData(PreviousDataKey, 'Moduller', Secim)", iss)
        self.assertIn("ActiveLanguage + ' --moduller ' + Secim", iss)
        self.assertIn("ESKI_SECIM = 'hukuk-burosu,kurumsal,tapu,mask'", iss)
        tanimli = {dil: set(re.findall(rf"^{dil}\.(\w+)=", iss, re.M)) for dil in ("en", "tr", "az")}
        kodlar = re.findall(r"\d: Result := '(\w+)';|else\s+Result := '(Modul\w+)';", pascal_govdesi(iss, "ModulIletisi"))
        iletiler = {a or b for a, b in kodlar if (a or b).startswith("Modul")}
        self.assertEqual(len(iletiler), 9)
        for ileti in iletiler:  # CustomMessage(ModulIletisi(I)) ve ... + 'Aciklama' çalışırken çözülür
            for dil in ("en", "tr", "az"):
                self.assertIn(ileti, tanimli[dil])
                self.assertIn(ileti + "Aciklama", tanimli[dil])
        import ortak
        sira = re.findall(r"\d: Result := '([a-z-]+)';", pascal_govdesi(iss, "ModulKodu")) + ["hafiza"]
        self.assertEqual(tuple(sira), ortak.MODULLER, "Pascal ve Python aynı sırada")


# Avukat olmayan kimliğin metinlerinde ücret ifadesi aranır (A30: Bireysel'de hiç yok).
UCRET = re.compile(r"ücret|ucret|\bfree\b|pulsuz|ödənişsiz|fiyat|price|bedava", re.I)


class KimlikTesti(unittest.TestCase):
    """T051 "Kimsiniz?": kurulumda kullanıcı önce kim olduğunu seçer (avukat, şirket hukukçusu, hâkim ve kalem,
    akademisyen, profesyonel, bireysel). Kimlik modül ekranını önden doldurur; avukat olmayan iki kimlik (Profesyonel,
    Bireysel) avukat paketlerini, Courthouse'u ve UYAP Dashboard'u hiç görmez. Kimliği kaydedilmemiş eski kurulum
    sessiz güncellemede hiçbir şey sorulmadan, yeni simge almadan sürer."""

    calistir = ModulTesti.calistir

    def kok(self, t, *moduller, kimlik=None):
        sahte_kok(t / "kok")
        alti_paket(t / "kok")
        if moduller:
            secim_yaz(t / "kok", *moduller, kimlik=kimlik)

    def test_kimlik_paket_eslesmesi_ve_gizlenenler(self):
        import ortak
        self.assertEqual(ortak.KIMLIK_PAKETI, {"avukat": "hukuk-burosu", "sirket": "kurumsal", "adliye": "adliye",
                                               "akademisyen": "akademisyen", "profesyonel": "profesyonel",
                                               "bireysel": "bireysel"})
        self.assertEqual(ortak.AVUKAT_PAKETLERI, ("hukuk-burosu", "kurumsal", "adliye", "akademisyen"))
        for k in ("profesyonel", "bireysel"):
            with self.subTest(kimlik=k):
                gorunen = ortak.gorunen_moduller(k)
                self.assertEqual(gorunen, (k, "tapu", "mask", "hafiza"))
                self.assertFalse(set(gorunen) & set(ortak.AVUKAT_PAKETLERI), "avukat paketleri ve Courthouse yok")
                self.assertFalse(set(gorunen) & set(ortak.UYAP_PAKETLERI), "UYAP Dashboard açılamaz")
                for avukat_paketi in ortak.AVUKAT_PAKETLERI:
                    with self.assertRaises(ValueError):
                        ortak.secim_coz(f"{k},{avukat_paketi}", k)
                self.assertEqual(ortak.secim_coz(f"hafiza, MASK, {k}", k), [k, "mask", "hafiza"])
        with self.assertRaises(ValueError):
            ortak.secim_coz("profesyonel", "bireysel")
        for k in ("avukat", "sirket", "adliye", "akademisyen"):
            self.assertEqual(ortak.gorunen_moduller(k), ortak.MODULLER, "avukat kimlikleri her şeyi görür")
        self.assertEqual(ortak.kimlik_coz(" Bireysel "), "bireysel")
        for kotu in ("hakim", "", "avukat,bireysel"):
            with self.subTest(kotu=kotu), self.assertRaises(ValueError):
                ortak.kimlik_coz(kotu)

    def test_kimlik_on_secimi_ve_eski_kurulumun_kimligi(self):
        import ortak
        on = ortak.kimlik_on_secimi
        arac = ["tapu", "mask", "hafiza"]
        # A77 (T073): araçlar her kimlikte ve her açılışta önden işaretli; paket kuralı aynı.
        self.assertEqual(on("bireysel", None), ["bireysel"] + arac, "avukat olmayan kimlikte de araçlar önden işaretli")
        self.assertEqual(on("bireysel", ["hukuk-burosu", "tapu", "mask"]), ["bireysel"] + arac)
        self.assertEqual(on("bireysel", ["bireysel", "hafiza"]), ["bireysel"] + arac, "kendi paketi kalır, araçlar eklenir")
        self.assertEqual(on("profesyonel", ["bireysel", "tapu"]), ["profesyonel"] + arac)
        self.assertEqual(on("avukat", ["bireysel", "tapu"]), ["hukuk-burosu"] + arac)
        self.assertEqual(on("adliye", ["hukuk-burosu", "mask"]), ["hukuk-burosu", "adliye"] + arac)
        self.assertEqual(on("sirket", None), ["kurumsal"] + arac)
        for kimlik in ortak.KIMLIKLER:
            with self.subTest(kimlik=kimlik):
                self.assertEqual(on(kimlik, None)[-3:], arac, "her kimlikte araçlar")
        self.assertEqual(ortak.araclari_ekle(["kurumsal", "mask"]), ["kurumsal"] + arac)
        # Kimlik alanı olmayan (T051 öncesi) kurulum: ilk paketin kimliği, önce avukat paketleri.
        self.assertEqual(ortak.kimlik_turet(ortak.ESKI_SECIM), "avukat")
        self.assertEqual(ortak.kimlik_turet(["adliye", "tapu"]), "adliye")
        self.assertEqual(ortak.kimlik_turet(["kurumsal", "bireysel"]), "sirket")
        self.assertEqual(ortak.kimlik_turet(["bireysel", "hafiza"]), "bireysel")
        self.assertEqual(ortak.kimlik_turet(["tapu"]), "")

    def test_kurulum_betigi_kimlik_ekrani(self):
        """Windows sihirbazı: lisanstan sonra "Kimsiniz?" sayfası, ardından uygulama sayfası; /KIMLIK geçersizse ya da
        /MODULLER ona uymuyorsa kurulum durur. Pascal ve Python aynı kimlikleri aynı sırada, aynı paketle taşır."""
        import ortak
        iss = (BURASI / "kurulum" / "ArthurLegal.iss").read_text(encoding="utf-8-sig")
        kimlikler = re.findall(r"\d: Result := '([a-z]+)';|else\s+Result := '([a-z]+)';", pascal_govdesi(iss, "KimlikKodu"))
        self.assertEqual(tuple(a or b for a, b in kimlikler), ortak.KIMLIKLER, "Pascal ve Python aynı sırada")
        moduller = re.findall(r"\d: Result := '([a-z-]+)';", pascal_govdesi(iss, "ModulKodu"))
        self.assertEqual(dict(zip(ortak.KIMLIKLER, moduller)), ortak.KIMLIK_PAKETI, "I'inci kimliğin paketi ModulKodu(I)")
        self.assertIn("Result := (K = 'profesyonel') or (K = 'bireysel');", pascal_govdesi(iss, "AvukatOlmayan"))
        self.assertEqual(ortak.AVUKAT_OLMAYAN, ("profesyonel", "bireysel"))
        self.assertIn("(I >= 6) or (ModulKodu(I) = K)", pascal_govdesi(iss, "KimligeGorunur"),
                      "avukat olmayan kimlik yalnız kendi paketini ve araçları görür")
        self.assertIn("CreateCustomPage(wpLicense, CustomMessage('KimlikBaslik')", iss, "kimlik lisanstan hemen sonra")
        self.assertIn("CreateCustomPage(KimlikSayfasi.ID, CustomMessage('AsistanBaslik')", iss)
        kurulum = pascal_govdesi(iss, "InitializeSetup")
        self.assertIn("{param:KIMLIK|}", kurulum)
        self.assertIn("CustomMessage('KimlikGecersiz')", kurulum)
        self.assertIn("CustomMessage('KimlikUyumsuz')", kurulum)
        self.assertGreaterEqual(kurulum.count("Result := False;"), 5, "her geçersiz parametre kurulumu durdurur")
        self.assertIn("SetPreviousData(PreviousDataKey, 'Kimlik', Kimlik)", iss)
        self.assertIn("if KimlikYaz then\n    SetPreviousData(PreviousDataKey, 'Kimlik', Kimlik)", iss,
                      "kimlik yalnız açıkça seçildiyse kaydedilir; eski kurulumun türetilen kimliği yazılmaz")
        self.assertIn("Result := ' --kimlik ' + Kimlik;", pascal_govdesi(iss, "KimlikArgumani"))
        self.assertIn("+ KimlikArgumani,", iss)
        tanimli = {dil: dict(re.findall(rf"^{dil}\.(Kimlik\w+)=(.*)$", iss, re.M)) for dil in ("en", "tr", "az")}
        for dil in ("en", "tr", "az"):
            for k in ortak.KIMLIKLER:
                self.assertIn(f"Kimlik_{k}", tanimli[dil])
                self.assertIn(f"Kimlik_{k}Aciklama", tanimli[dil])
            for ileti in ("KimlikBaslik", "KimlikAciklama", "KimlikGerekli", "KimlikGecersiz", "KimlikUyumsuz", "KimlikOzet"):
                self.assertIn(ileti, tanimli[dil])
        # Zip kurulumunun konsol sorusu sihirbazla aynı adları aynı sırada söyler.
        import kur
        for dil in ("en", "tr", "az"):
            self.assertEqual(list(kur.KIMLIK_METNI[dil]["secenekler"]), list(ortak.KIMLIKLER))
            self.assertEqual({k: v[0] for k, v in kur.KIMLIK_METNI[dil]["secenekler"].items()},
                             {k: tanimli[dil][f"Kimlik_{k}"] for k in ortak.KIMLIKLER})
        self.assertEqual(len({tuple(v) for v in kur.KIMLIK_METNI.values()}), 1, "her dilde aynı anahtarlar")

    def test_kur_kimligi_yazar_uymayani_ve_gecersizi_reddeder(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t)
            secim = t / "kok" / "moduller.json"
            kur = "import kur; print(kur.main({}))"
            self.assertEqual(self.calistir(t, kur.format(["--kaydet", "--moduller", "bireysel,hafiza", "--kimlik", "bireysel"])), 0)
            self.assertEqual(json.loads(secim.read_text(encoding="utf-8")),
                             {"moduller": ["bireysel", "hafiza"], "kimlik": "bireysel"})
            self.assertEqual(self.calistir(t, "import ortak; print(json.dumps(ortak.kimlik()))"), "bireysel")
            onceki = secim.read_bytes()
            self.assertEqual(self.calistir(t, kur.format(["--kaydet", "--moduller", "hukuk-burosu", "--kimlik", "bireysel"])),
                             2, "Bireysel kimliğiyle avukat paketi: kurulum durur")
            self.assertEqual(self.calistir(t, kur.format(["--kaydet", "--kimlik", "profesyonel"])), 2,
                             "kimlik değişti, seçim (Bireysel) yeni kimliğe uymuyor")
            self.assertEqual(secim.read_bytes(), onceki, "geçersiz seçim öncekini bozmaz")
            gecersiz = ("import kur\ntry:\n    r = kur.main(['--kaydet', '--kimlik', 'hakim'])\n"
                        "except SystemExit as e:\n    r = e.code\nprint(r)")
            self.assertEqual(self.calistir(t, gecersiz), 2, "bilinmeyen kimlik reddedilir")
            self.assertEqual(secim.read_bytes(), onceki)
            # Kimliksiz yeni seçim (/MODULLER tek başına) kayıtlı kimliğe uymuyorsa kimlik düşer, paketlerden türetilir.
            self.assertEqual(self.calistir(t, kur.format(["--kaydet", "--moduller", "bireysel,adliye"])), 0)
            self.assertEqual(json.loads(secim.read_text(encoding="utf-8")), {"moduller": ["adliye", "bireysel"]})
            self.assertEqual(self.calistir(t, "import ortak; print(json.dumps(ortak.kimlik()))"), "adliye")
            self.assertEqual(self.calistir(t, kur.format(["--kaydet", "--moduller", "hukuk-burosu,tapu", "--kimlik", "avukat"])), 0)
            self.assertEqual(self.calistir(t, kur.format(["--kaydet", "--moduller", "bireysel"])), 0)
            self.assertEqual(json.loads(secim.read_text(encoding="utf-8")), {"moduller": ["bireysel"], "kimlik": "avukat"},
                             "avukat Bireysel paketini de seçebilir")
            secim_yaz(t / "kok", "hukuk-burosu", kimlik="bireysel")  # elle bozulmuş dosya
            self.assertEqual(self.calistir(t, "import ortak; print(json.dumps(ortak.kimlik()))"), "avukat",
                             "seçime uymayan kayıtlı kimlik kullanılmaz, paketlerden türetilir")

    def test_eski_kurulum_sessiz_guncellemede_sorulmaz_yeni_simge_almaz(self):
        """Kimlik alanı olmayan kurulum (T051 öncesi) güncelleyicinin kur --kaydet adımından geçer: soru yok, seçim
        dosyasına kimlik yazılmaz, yeni paket ya da simge gelmez."""
        sorma = ("import builtins, kur\n"
                 "def soruldu(*a, **k):\n    raise AssertionError('soru soruldu')\n"
                 "builtins.input = kur.zip_kimlik = kur.zip_secimi = kur.zip_asistan = soruldu\n"
                 "print(kur.main(['--kaydet']))")
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "hukuk-burosu", "tapu")
            secim = t / "kok" / "moduller.json"
            onceki = secim.read_bytes()
            onceki_simgeler = {s[0] for s in self.calistir(t, KisayolTesti.LISTE)}
            self.assertEqual(self.calistir(t, sorma), 0)
            self.assertEqual(secim.read_bytes(), onceki, "kimlik yazılmaz, seçim değişmez")
            self.assertEqual(self.calistir(t, "import ortak; print(json.dumps(ortak.kimlik()))"), "avukat")
            simgeler = {s[0] for s in self.calistir(t, KisayolTesti.LISTE)}
            self.assertEqual(simgeler, onceki_simgeler, "yeni simge yok")
            self.assertFalse([a for a in simgeler if "Profesyonel" in a or "Bireysel" in a])
        with tempfile.TemporaryDirectory() as t:  # 2.5.0 öncesi: seçim dosyası hiç yok
            t = Path(t)
            self.kok(t)
            self.assertEqual(self.calistir(t, sorma), 0)
            self.assertFalse((t / "kok" / "moduller.json").exists(), "sessiz güncelleme seçim dosyası yazmaz")
            self.assertEqual(self.calistir(t, "import ortak; print(json.dumps(ortak.kimlik()))"), "avukat")

    @SADECE_WINDOWS
    def test_profesyonel_ve_bireysel_simgeleri_uc_dilde_surumlu(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "bireysel", "hafiza", kimlik="bireysel")
            for dil, ad in (("tr", "Bireysel"), ("en", "Personal"), ("az", "Fərdi")):
                with self.subTest(dil=dil):
                    self.calistir(t, f"import kur; print(kur.main(['--kaydet', '--dil', '{dil}']))")
                    liste = self.calistir(t, KisayolTesti.LISTE)
                    simge = [s for s in liste if s[0] == f"Arthur · {ad} 0.0.1.lnk"]
                    self.assertEqual(len(simge), 2, "masaüstü ve Başlat menüsü")
                    self.assertTrue(all(s[2].endswith("kisayol baslat bireysel") for s in simge))
                    adlar = {s[0] for s in liste}
                    self.assertNotIn("Arthur 0.0.1.lnk", adlar, "avukat paketi yok: ana simge yok")
                    self.assertFalse([a for a in adlar if "UYAP" in a or "Courthouse" in a])
            secim_yaz(t / "kok", "profesyonel", "tapu", "mask", kimlik="profesyonel")
            for dil, ad in (("tr", "Profesyonel"), ("en", "Professional"), ("az", "Peşəkar")):
                with self.subTest(dil=dil):
                    self.calistir(t, f"import kur; print(kur.main(['--kaydet', '--dil', '{dil}']))")
                    adlar = {s[0] for s in self.calistir(t, KisayolTesti.LISTE)}
                    self.assertIn(f"Arthur · {ad} 0.0.1.lnk", adlar)
                    self.assertIn("Arthur · Tapu 0.0.1.lnk", adlar)
                    self.assertFalse([a for a in adlar if "UYAP" in a], "ArthurMask seçili ama avukat paketi yok")
                    self.assertFalse([a for a in adlar if "Bireysel" in a or "Personal" in a or "Fərdi" in a])

    def test_simge_adlari_ve_aciklamalari_uc_dilde(self):
        """Windows ve macOS aynı sözlükten (kur.KISAYOL_METNI) ve aynı listeden (PROFIL_SIMGELERI) ad alır: Windows
        "ArthurLegal · Bireysel 3.5.8.lnk", macOS "ArthurLegal Bireysel.app" ve masaüstünde "… 3.5.8"."""
        import kur
        self.assertLessEqual({"profesyonel", "bireysel"}, set(kur.PROFIL_SIMGELERI))
        self.assertEqual({d: (m["profesyonel"], m["bireysel"]) for d, m in kur.KISAYOL_METNI.items()},
                         {"tr": ("Profesyonel", "Bireysel"), "en": ("Professional", "Personal"), "az": ("Peşəkar", "Fərdi")})
        for dil, m in kur.KISAYOL_METNI.items():
            for profil in ("profesyonel", "bireysel"):
                self.assertIn("{s}", m[profil + "_aciklama"], "açıklama sürümü taşır")
            self.assertNotRegex(m["bireysel"] + m["bireysel_aciklama"], UCRET, "Bireysel'de ücret ifadesi yok (A30)")

    def test_bireysel_metinlerinde_ucret_yok(self):
        """A30: Bireysel'in hiçbir metninde ücret ifadesi olmaz (sihirbaz, konsol, simge, Mac kutuları)."""
        import kur
        iss = (BURASI / "kurulum" / "ArthurLegal.iss").read_text(encoding="utf-8-sig")
        metinler = re.findall(r"^(?:en|tr|az)\.(?:Kimlik_bireysel|ModulBireysel)\w*=(.*)$", iss, re.M)
        self.assertEqual(len(metinler), 12, "kimlik ve modül, başlık ve açıklama, üç dilde")
        for dil in kur.ortak.DILLER:
            metinler += [*kur.KIMLIK_METNI[dil]["secenekler"]["bireysel"], *kur.MODUL_METNI[dil]["bireysel"]]
        sys.path.insert(0, str(BURASI / "yayin"))
        import derle_macos
        for dil, ileti in derle_macos.iletiler().items():
            metinler += [d for a, d in ileti.items() if "bireysel" in a.lower()]
        for metin in metinler:
            self.assertNotRegex(metin, UCRET)

    def test_proje_klasorleri(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "bireysel", kimlik="bireysel")
            self.assertEqual(self.calistir(t, "import proje; print(len(proje.esitle()))"), 1)
            bireysel = t / "projeler" / "Bireysel"
            self.assertIn('profil="bireysel"', (bireysel / "CLAUDE.md").read_text(encoding="utf-8"))
            self.assertTrue((bireysel / "SYSTEM_PROMPT.md").exists())
            self.assertEqual(sorted(p.name for p in (t / "projeler").iterdir()), ["Bireysel"],
                             "avukat paketlerinin klasörü açılmaz")
            secim_yaz(t / "kok", "profesyonel", kimlik="profesyonel")
            self.calistir(t, "import proje; proje.esitle(); print(1)")
            self.assertIn('profil="profesyonel"', (t / "projeler" / "Profesyonel" / "CLAUDE.md").read_text(encoding="utf-8"))
            self.assertFalse((bireysel / "SYSTEM_PROMPT.md").exists(), "seçimden çıkan Bireysel boşaltılır")

    def test_zip_kurulumu_kimlik_sorar_ve_listeyi_daraltir(self):
        import kur
        cevaplar = iter(["", "9", "x", "6"])
        with contextlib.redirect_stdout(io.StringIO()) as cikti:
            self.assertEqual(kur.zip_kimlik("tr", None, lambda _: next(cevaplar)), "bireysel")
        self.assertEqual(cikti.getvalue().count("1 ile 6 arasında"), 3, "ilk kurulumda Enter'ın varsayılanı yok")
        self.assertIn("  6  Bireysel: avukat değilim", cikti.getvalue())

        def kapali(_):
            raise EOFError
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(kur.zip_kimlik("en", "adliye", lambda _: ""), "adliye", "Enter: önceki kimlik")
            self.assertEqual(kur.zip_kimlik("az", "sirket", kapali), "sirket")
            self.assertEqual(kur.zip_kimlik("tr", None, kapali), "avukat")
        # Bireysel kimliğiyle modül listesi: yalnız Bireysel, Tapu ve Hafıza (ArthurMask zip'le kurulamaz).
        cevaplar, sorular = iter(["2", "4", "1,2"]), []

        def girdi(soru):
            sorular.append(soru)
            return next(cevaplar)
        with contextlib.redirect_stdout(io.StringIO()) as cikti:
            secim = kur.zip_secimi("tr", ["hukuk-burosu", "tapu"], girdi, kimlik="bireysel")
        self.assertEqual(secim, ["bireysel", "tapu"])
        metin = kur.MODUL_METNI["tr"]
        self.assertIn(f"  1  {metin['bireysel'][0]} - ", cikti.getvalue())
        self.assertIn(f"  3  {metin['hafiza'][0]} - ", cikti.getvalue())
        for gizli in ("hukuk-burosu", "kurumsal", "adliye", "akademisyen", "profesyonel"):
            self.assertNotIn(metin[gizli][0], cikti.getvalue())
        self.assertEqual(cikti.getvalue().count(kur.ZIP_METNI["tr"]["hata"]), 2, "paketsiz ve liste dışı cevap reddedilir")
        self.assertIn("[Enter: " + ", ".join(metin[m][0] for m in ("bireysel", "tapu", "hafiza")) + "]: ", sorular[0],
                      "önceki avukat seçimi taşınmaz; araçlar önden işaretli (A77)")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(kur.zip_secimi("en", None, kapali, kimlik="profesyonel"), ["profesyonel", "tapu", "hafiza"])


# 3.4.0'a kadarki güncelleyici: uygulama açıkken de "etkin + bir önceki" dışındaki klasörleri siler ve bunu bir kez,
# kayıt adımından (kur --kaydet) önce yapar. 19.11.2026'da yayımlanmış paketlerle yapılan provada 3.4.0'ın bu sırası
# görüldü. (Silme ikinci kez, kayıttan sonra çağrılırsa geri konan klasörü de siler: o sıra hiç yayımlanmadı.)
ESKI_SILME = ("    if not fazla or (ortak.asistan_calisiyor() if acik is None else acik):\n", "    if not fazla:\n")
ESKI_SIRA = ("        _claude_kaydet(guncellendi or mask_kuruldu)\n"
             "        try:  # yalnız uygulama kapalıyken; açıkken bir sonraki denetime kalır\n"
             "            eski_surumleri_sil()\n",
             "        eski_surumleri_sil()\n"
             "        _claude_kaydet(guncellendi or mask_kuruldu)\n"
             "        try:\n"
             "            pass\n")


def olay_oncesi_guncelleyici(s: Path):
    yol = s / "istemci" / "guncelle.py"
    metin = yol.read_text(encoding="utf-8")
    for eski, yeni in (ESKI_SILME, ESKI_SIRA):
        assert metin.count(eski) == 1, f"guncelle.py değişti, test güncellenmeli: {eski!r}"
        metin = metin.replace(eski, yeni)
    yol.write_text(metin, encoding="utf-8")


def korumasiz_kur(s: Path):
    """3.4.0'ın kur.py'si: açık sunucunun paketini geri koyan adım yok."""
    with open(s / "istemci" / "kur.py", "a", encoding="utf-8") as f:
        f.write("\n\ndef calisan_sunucuyu_onar(acik=None):\n    return \"\"\n")


class GecisProvasiTesti(unittest.TestCase):
    """yayin/gecis_provasi.py (kalite süreci 4): sürüm geçişini kullanıcının bilgisayarındaki ESKİ güncelleyici yapar;
    prova yayından önce "eski güncelleyici + aday"ı geçici kurulumda, uygulama açık ve kapalıyken dener. Ağa çıkmaz
    (eski sürümler zip'ten, aday yerel HTTP'den); gerçek kuruluma ve Claude Desktop ayarına dokunmaz (sarmalayıcı)."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(BURASI / "yayin"))
        import gecis_provasi
        cls.gp = gecis_provasi
        cls.ortak_dizin = Path(tempfile.mkdtemp(prefix="al-prova-test-"))
        cls.runtime = gecis_provasi.runtime_kur(cls.ortak_dizin / "runtime", "sistem").parent
        if MACOS:
            cls.runtime = cls.runtime.parent
        cls.aday = json.loads((BURASI / "kaynaklar.json").read_text(encoding="utf-8"))["surum"]  # masa sürümüyle aynı

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.ortak_dizin, ignore_errors=True)

    def surum_zip(self, t: Path, surum: str, degistir=None) -> Path:
        s = Path(tempfile.mkdtemp(prefix=f"kaynak-{surum}-", dir=t))
        shutil.rmtree(s)
        paket_yaz(s, surum)
        p = s / "paketler" / "hukuk-burosu"
        p.mkdir(parents=True)
        (p / "SYSTEM_PROMPT.md").write_text("# SİSTEM\nArthurLegal Hukuk Bürosu talimatı.", encoding="utf-8")
        (s / "icerik.json").write_text(json.dumps({"paketler": {"hukuk-burosu": "1.9.1"}}), encoding="utf-8")
        for d in degistir or ():
            d(s)
        z = t / f"{s.name}.zip"
        with zipfile.ZipFile(z, "w") as arsiv:
            for y in s.rglob("*"):
                if "__pycache__" not in y.parts:
                    arsiv.write(y, y.relative_to(s).as_posix())
        return z

    def prova(self, t: Path, eski_degistir=(), aday_degistir=(), aday=None, **k):
        import ortak
        aday = aday or self.aday
        az = self.surum_zip(t, aday, aday_degistir)
        manifest = {"urun": "arthurlegal-yerel", "surum": aday, "paket": {"dosya": az.name, "sha256": ortak.sha256_dosya(az)}}
        eski = {"surum": "0.0.2", "zip": self.surum_zip(t, "0.0.2", eski_degistir)}
        onceki = {"surum": "0.0.1", "zip": self.surum_zip(t, "0.0.1")}
        with contextlib.redirect_stdout(io.StringIO()):
            return self.gp.prova(az, manifest, eski, onceki, self.runtime, **k)

    def test_gecis_iki_senaryoda_gecer_ve_gercek_bilgisayara_dokunmaz(self):
        with tempfile.TemporaryDirectory() as t:
            sonuc = self.prova(Path(t), sakla=True)
            self.assertEqual(sonuc["durum"], "gecti")
            self.assertEqual(sonuc["ozet"], f"eski güncelleyici 0.0.2 (çalışan sunucu 0.0.1) → {self.aday}: "
                                            "uygulama açık ✓ · kapalı ✓")
            klasor = Path(sonuc["klasor"])
            try:
                for senaryo in ("acik", "kapali"):
                    kok = klasor / senaryo
                    self.assertEqual((kok / "aktif.txt").read_text(encoding="utf-8"), self.aday)
                    cagrilar = self.gp.kur_cagrilari(kok)
                    kur = [c for c in cagrilar if c["hedef"] == "kur"]
                    self.assertTrue(kur and "--kaydet" in kur[0]["argumanlar"], "eski güncelleyici kayıt adımını çağırdı")
                    self.assertEqual(kur[0]["surum"], self.aday, "kayıt adımı yeni sürümün koduyla")
                    self.assertTrue(any(c["hedef"] == "kur-onar" for c in cagrilar))
                    gunluk = kok / "veri" / "gunluk" / "kurulum.log"
                    self.assertFalse(gunluk.exists() and "asistan kaydı" in gunluk.read_text(encoding="utf-8"),
                                     "Claude/ChatGPT kaydı, kısayol, kayıt defteri yazılmadı")
                self.assertTrue((klasor / "acik" / "surumler" / "0.0.1" / "paketler").exists(),
                                "uygulama açıkken çalışan sunucunun klasörü silinmedi")
                self.assertFalse((klasor / "kapali" / "surumler" / "0.0.1").exists(), "uygulama kapalı: eskisi silindi")
            finally:
                shutil.rmtree(klasor, ignore_errors=True)

    def test_olay_oncesi_gecis_duser(self):
        """18.11.2026'nın yolu: eski güncelleyici açık uygulamanın sunucusunun klasörünü siler, yeni sürümde onu geri
        koyan adım yoktur. Prova yayından önce düşer (yayımlanmış 3.3.2 → 3.4.0 paketleriyle de düşüyor)."""
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(self.gp.ProvaHatasi) as h:
                self.prova(Path(t), eski_degistir=[olay_oncesi_guncelleyici], aday_degistir=[korumasiz_kur])
            ileti = str(h.exception)
            self.assertIn("uygulama açık: uygulama açıkken çalışan sunucu (0.0.1) geçişten sonra", ileti)
            self.assertIn("paket", ileti)
            self.assertNotIn("uygulama kapalı:", ileti, "uygulama kapalıyken sunucu yoktur, geçiş sağlam")
            klasor = re.search(r"duruyor: (.+)$", ileti, re.M).group(1).strip()
            shutil.rmtree(klasor, ignore_errors=True)

    def test_yeni_surumun_korumasi_eski_guncelleyicinin_sildigini_geri_koyar(self):
        """3.4.0 → 3.4.1'in yolu: eski güncelleyici klasörü siler, adayın kayıt adımı paketleri geri koyar."""
        with tempfile.TemporaryDirectory() as t:
            sonuc = self.prova(Path(t), eski_degistir=[olay_oncesi_guncelleyici])
            self.assertEqual(sonuc["durum"], "gecti")
            self.assertIn("uygulama açık: çalışan sunucunun (0.0.1) paketleri geri kondu", sonuc["notlar"])

    def test_aday_yayindakinden_yeni_degilse_atlanir(self):
        with tempfile.TemporaryDirectory() as t:
            sonuc = self.prova(Path(t), aday="0.0.2")
            self.assertEqual(sonuc["durum"], "atlandi")
            self.assertIn("yeni değil", sonuc["ozet"])


class PaketYokTesti(unittest.TestCase):
    """18.11.2026: `arthurlegal_talimat` "Bu kurulumda paket yok." hatası veriyordu; asistan bunu cevabın sonuna tek
    satır not düşüyor, sohbet ArthurLegal'in hiçbir kuralı olmadan sürüyordu. Artık hata yerine çekirdek kurallar ve
    kullanıcıya ilk cevabın başında aynen iletilecek onarım cümlesi döner; `arthurlegal_durum` durumu açıkça gösterir.
    Boş pakete götüren yollar: çalışan sunucunun sürüm klasörünün silinmesi (güncelleyici), paketsiz seçim dosyası,
    seçilen paketin sürümde bulunmaması."""

    calistir = ModulTesti.calistir
    KOD = ("import arthurlegal_sunucu as s; u = s.Sunucu(); u.ev = {ev!r}; "
           "t = u._arac('arthurlegal_talimat', {{}}); g = u._arac('arthurlegal_bilgi_getir', {{'yol': 'hmk-rehberi.md'}}); "
           "d = json.loads(u._arac('arthurlegal_durum', {{}})['content'][0]['text']); "
           "print(json.dumps([t.get('isError', False), t['content'][0]['text'], g.get('isError', False), "
           "g['content'][0]['text'], d['paket_durumu'], d['paketler']]))")
    INDIRME = "https://github.com/beerbottle90/ArthurLegal#" + ("mac" if MACOS else "indir")  # kurulumun kendi sayfası

    def sor(self, t, ev=None):
        return self.calistir(t, self.KOD.format(ev=ev))

    def cekirdek_mi(self, hata, talimat):
        self.assertFalse(hata, "talimat hata döndürmez: asistan kuralları uygulayabilmeli")
        self.assertTrue(talimat.startswith("# Arthur: çekirdek kurallar (paket yüklenemedi)"), talimat[:80])
        # Geçiş provasının kapısı bu başlığı tanımalı: başlık değişip kapı eski başlıkta kalınca prova paketi
        # yüklenemeyen kurulumu geçiriyordu (Kalite T087 r1, F1). Bu denetim gömülü Python gerektirmez.
        if str(BURASI / "yayin") not in sys.path:
            sys.path.insert(0, str(BURASI / "yayin"))
        import gecis_provasi
        self.assertTrue(talimat.startswith(gecis_provasi.CEKIRDEK_BASLARI), talimat[:80])
        for parca in ("İlk cevabının EN BAŞINA", "Madde atfı kapısı", "tr_mevzuat_madde_getir", "Karar künyesi kapısı",
                      "UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>", 'sort="ilgi"', 'sort="yeni"',
                      "en az üç farklı ifadeyle", "aksi yöndeki kararı ayrıca ara", "kaç adaydan kaçını okuduğunu",
                      "yerleşik içtihat gibi sunma", "Süreli işte"):
            self.assertIn(parca, talimat)
        cumle = next(s[2:] for s in talimat.splitlines() if s.startswith("> "))
        self.assertNotIn("\n", cumle)
        return cumle

    def test_paket_varken_degismez(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            hata, talimat, getir_hata, _, durum, paketler = self.sor(t)
            self.assertFalse(hata or getir_hata)
            self.assertIn("ArthurLegal Hukuk Bürosu talimatı", talimat)
            self.assertNotIn("çekirdek kurallar", talimat)
            self.assertEqual((durum, paketler), ("tamam", {"hukuk-burosu": "1.9.1"}))

    def test_calisan_sunucunun_surum_klasoru_silinince(self):
        """Sahadaki en olası yol, uçtan uca: sunucu 0.0.1'den çalışırken iki güncelleme iner ve 3.4.0'a kadarki
        güncelleyici "iki önceki" klasörü siler. Sunucu yaşar (kodu bellekte), araştırma köprüsü çalışır, paket yoktur."""
        with tempfile.TemporaryDirectory() as t:
            kok = Path(t) / "kok"
            sahte_kok(kok)
            surec = subprocess.Popen([sys.executable, "-B", str(kok / "bin" / "al.py"), "sunucu"], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ENV, text=True, encoding="utf-8")
            kuyruk = queue.Queue()
            threading.Thread(target=lambda: [kuyruk.put(json.loads(s)) for s in surec.stdout], daemon=True).start()
            no = [0]

            def istek(metod, params):
                no[0] += 1
                surec.stdin.write(json.dumps({"jsonrpc": "2.0", "id": no[0], "method": metod, "params": params}) + "\n")
                surec.stdin.flush()
                while True:
                    m = kuyruk.get(timeout=20)
                    if m.get("id") == no[0]:
                        return m.get("result", m.get("error"))

            def arac(ad, **arg):
                return istek("tools/call", {"name": ad, "arguments": arg})

            try:
                self.assertIn("ArthurLegal Hukuk Bürosu talimatı", arac("arthurlegal_talimat")["content"][0]["text"])
                masa = arac("al_masasi")["structuredContent"]
                self.assertNotIn("paket", masa, "paket yüklenirken masa uyarmaz")
                time.sleep(0.5)  # görünümler açılışta arka planda belleğe alınır (~50 ms)
                for yeni in ("0.0.2", "0.0.3"):  # iki güncelleme; uygulama hiç kapanmadı
                    paket_yaz(kok / "surumler" / yeni, yeni)
                    shutil.copytree(kok / "surumler" / "0.0.1" / "paketler", kok / "surumler" / yeni / "paketler")
                (kok / "aktif.txt").write_text("0.0.3", encoding="utf-8")
                shutil.rmtree(kok / "surumler" / "0.0.1", ignore_errors=True)  # eski kural: surumler()[:-2]
                self.assertFalse((kok / "surumler" / "0.0.1" / "paketler").exists())

                r = arac("arthurlegal_talimat")
                cumle = self.cekirdek_mi(r.get("isError", False), r["content"][0]["text"])
                self.assertIn("yeniden açın", cumle, "paketi olan yeni sürüm diskte: uygulamayı kapatıp açmak yeter")
                self.assertIn("Claude Desktop", cumle)
                self.assertTrue(cumle.endswith(self.INDIRME), "sürerse: güncel kurulum")
                durum = json.loads(arac("arthurlegal_durum")["content"][0]["text"])
                self.assertEqual(durum["paketler"], {})
                self.assertEqual((durum["paket_durumu"]["calisan_surum_klasoru"], durum["paket_durumu"]["etkin_surum"],
                                  durum["paket_durumu"]["surum_klasorundeki_paketler"], durum["paket_durumu"]["onarim"]),
                                 ("0.0.1", "0.0.3", [], cumle))
                getir = arac("arthurlegal_bilgi_getir", yol="hmk-rehberi.md")
                self.assertTrue(getir["isError"])
                self.assertIn(cumle, getir["content"][0]["text"])
                gunluk = (kok / "veri" / "gunluk" / "sunucu.log").read_text(encoding="utf-8")
                self.assertEqual(gunluk.count("paket yüklenemedi (surum)"), 1, "neden günlüğe bir kez yazılır")

                # Kurulum sağlığı (kalite süreci 4): masa açılır ve her ekranda onarım adımlarıyla uyarır. Masa
                # dosyaları da silinen klasördeydi: görünüm açılışta belleğe alındığı için yine okunur.
                p = arac("al_masasi")["structuredContent"]["paket"]
                self.assertEqual((p["sorun"], p["yeniden_acmak_yeter"], p["adres"]), ("surum", True, self.INDIRME))
                self.assertEqual(sorted(p["adimlar"]), ["az", "en", "tr"])
                self.assertIn(p["adimlar"]["tr"]["kapat_ac"], cumle, "masa ve asistan aynı adımı söyler")
                self.assertIn(p["adimlar"]["tr"]["kurulum"], cumle)
                self.assertIn("Claude Desktop", p["adimlar"]["en"]["kapat_ac"])
                self.assertIn("PAKET:", arac("al_masasi")["structuredContent"]["not"])
                basla = arac("al_masada_basla", soru="Kira artışı?")["structuredContent"]
                self.assertEqual(basla["paket"]["sorun"], "surum", "soru ve cevap pencereleri de uyarır")
                uri = "ui://arthurlegal/masa.html"
                html = istek("resources/read", {"uri": uri})["contents"][0]["text"]
                self.assertIn("function paketSeridi()", html)
            finally:
                surec.stdin.close()
                surec.wait(10)
                surec.stderr.close()
                surec.stdout.close()

    def test_gecis_surumunde_calisan_sunucunun_paketleri_geri_konur(self):
        """Bu düzeltmeyi taşıyan sürüme geçişi kurulu (eski) güncelleyici yapar ve eski kuralla siler. Silmeden hemen
        sonra yeni sürümün `kur --kaydet` adımını çalıştırır: o adım, açık sunucunun kaybolan paketlerini geri koyar.
        Klasör sürüm sayılmaz ve uygulama kapanınca silinir."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            kok = t / "kok"
            sahte_kok(kok)
            surec = subprocess.Popen([sys.executable, "-B", str(kok / "bin" / "al.py"), "sunucu"], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ENV, text=True, encoding="utf-8")
            kuyruk = queue.Queue()
            threading.Thread(target=lambda: [kuyruk.put(json.loads(s)) for s in surec.stdout], daemon=True).start()
            no = [0]

            def talimat():
                no[0] += 1
                surec.stdin.write(json.dumps({"jsonrpc": "2.0", "id": no[0], "method": "tools/call",
                                              "params": {"name": "arthurlegal_talimat", "arguments": {}}}) + "\n")
                surec.stdin.flush()
                while True:
                    m = kuyruk.get(timeout=20)
                    if m.get("id") == no[0]:
                        return m["result"]["content"][0]["text"]

            yeni_kod = "sys.path[0] = sys.path[0].replace('0.0.1', '0.0.2'); "
            onar = yeni_kod + "import kur; print(json.dumps(kur.calisan_sunucuyu_onar(acik={acik})))"
            sil = yeni_kod + "import guncelle, ortak; print(json.dumps([guncelle.eski_surumleri_sil(acik={acik}), ortak.surumler()]))"
            try:
                self.assertIn("ArthurLegal Hukuk Bürosu talimatı", talimat())  # sunucu 0.0.1'den çalışıyor
                paket_yaz(kok / "surumler" / "0.0.2", "0.0.2")
                shutil.copytree(kok / "surumler" / "0.0.1" / "paketler", kok / "surumler" / "0.0.2" / "paketler")
                (kok / "aktif.txt").write_text("0.0.2", encoding="utf-8")
                self.assertEqual(self.calistir(t, onar.format(acik=True)), "", "klasör yerindeyken dokunulmaz")
                shutil.rmtree(kok / "surumler" / "0.0.1", ignore_errors=True)  # eski güncelleyicinin sildiği klasör
                self.assertIn("çekirdek kurallar", talimat())
                self.assertEqual(self.calistir(t, onar.format(acik=False)), "", "uygulama kapalı: çalışan sunucu yok")
                self.assertFalse((kok / "surumler" / "0.0.1").exists())
                self.assertEqual(self.calistir(t, onar.format(acik=True)), "0.0.1")
                metin = talimat()
                self.assertIn("ArthurLegal Hukuk Bürosu talimatı", metin, "aynı sunucu talimatı yeniden bulur")
                self.assertNotIn("çekirdek kurallar", metin)
                eski = kok / "surumler" / "0.0.1"
                self.assertTrue((eski / "gecici-paketler.txt").exists())
                self.assertFalse((eski / "istemci").exists(), "istemci kodu konmaz: sürüm sayılmaz")
                self.assertEqual(self.calistir(t, onar.format(acik=True)), "", "paket yerindeyken yinelenmez")
                # Uygulama açıkken klasör kalır; kapanınca güncelleyici siler. İşaretsiz klasöre dokunulmaz.
                (kok / "surumler" / "0.0.3").mkdir()  # kurulumun o sırada kopyaladığı yeni sürüm olabilir
                self.assertEqual(self.calistir(t, sil.format(acik=True)), [[], ["0.0.2"]])
                self.assertTrue(eski.exists())
                self.assertEqual(self.calistir(t, sil.format(acik=False)), [["0.0.1"], ["0.0.2"]])
                self.assertFalse(eski.exists())
                self.assertTrue((kok / "surumler" / "0.0.3").exists())
            finally:
                surec.stdin.close()
                surec.wait(10)
                surec.stderr.close()
                surec.stdout.close()

    def test_secimde_paket_yoksa_kurulum_istenir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            dort_paket(t / "kok")
            secim_yaz(t / "kok", "tapu", "mask")  # elle ya da başka bir araçla yazılmış seçim: paket yok
            hata, talimat, getir_hata, getir, durum, paketler = self.sor(t)
            cumle = self.cekirdek_mi(hata, talimat)
            self.assertEqual(cumle, "Arthur paketi bu kurulumda yüklenemiyor, bu cevap paketin tam kuralları olmadan "
                                    "hazırlandı; onarmak için güncel Arthur kurulumunu yeniden çalıştırıp en az bir "
                                    "asistan paketi seçin: " + self.INDIRME)
            self.assertNotIn("kapatıp", cumle, "uygulamayı kapatıp açmak bu durumu onarmaz")
            self.assertTrue(getir_hata)
            self.assertIn(cumle, getir)
            self.assertEqual((durum["neden"], durum["secilen_paketler"], durum["onarim"], paketler),
                             ("seçim dosyasında (moduller.json) asistan paketi yok", [], cumle, {}))
            self.assertEqual(durum["surum_klasorundeki_paketler"], ["hukuk-burosu", "kurumsal", "adliye", "akademisyen"])
            # Masa da uyarır; uygulamayı kapatıp açmak onarmadığı için o adım yok, kurulum adımı var.
            p = self.calistir(t, "import arthurlegal_sunucu as s; u = s.Sunucu(); "
                                 "print(json.dumps(u._arac('al_masasi', {})['structuredContent'].get('paket')))")
            self.assertEqual((p["sorun"], p["yeniden_acmak_yeter"], p["adres"]), ("secim", False, self.INDIRME))
            self.assertNotIn("kapat_ac", p["adimlar"]["tr"])
            self.assertEqual(p["adimlar"]["tr"]["kurulum"],
                             "güncel Arthur kurulumunu yeniden çalıştırıp en az bir asistan paketi seçin")
            self.assertEqual(p["adimlar"]["az"]["kurulum"],
                             "cari Arthur quraşdırmasını yenidən işə salıb ən azı bir köməkçi paketi seçin")

    def test_secilen_paket_surumde_yoksa(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")  # sürümde yalnız Hukuk Bürosu
            secim_yaz(t / "kok", "adliye", "mask")
            hata, talimat, _, _, durum, _ = self.sor(t)
            self.cekirdek_mi(hata, talimat)
            self.assertEqual((durum["neden"], durum["secilen_paketler"], durum["surum_klasorundeki_paketler"]),
                             ("seçilen paket bu sürümde yok", ["adliye"], ["hukuk-burosu"]))
            # Seçim dosyası yok: 2.5.0 öncesinin modülleri (Hukuk Bürosu, Kurumsal) sayılır; sürümde ikisi de yoksa aynı yol.
            (t / "kok" / "moduller.json").unlink()
            (t / "kok" / "surumler" / "0.0.1" / "paketler" / "hukuk-burosu" / "SYSTEM_PROMPT.md").unlink()
            hata, talimat, _, _, durum, _ = self.sor(t)
            cumle = self.cekirdek_mi(hata, talimat)
            self.assertNotIn("kapatıp", cumle, "başka sürüm yok: kurulum yeniden çalıştırılır")
            self.assertEqual(durum["secilen_paketler"], ["hukuk-burosu", "kurumsal"])
            self.assertIn("sürüm klasöründe paket dosyaları yok", durum["neden"])

    def test_onarim_cumlesi_dile_uygulamaya_ve_kuruluma_gore(self):
        """Cümle arayüzün dilindedir (TR, EN, AZ), sunucuyu çalıştıran uygulamayı adıyla söyler; büroya özel kurulumda
        genel indirme sayfasına göndermez."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            kok = t / "kok"
            sahte_kok(kok)
            paket_yaz(kok / "surumler" / "0.0.2", "0.0.2")
            shutil.copytree(kok / "surumler" / "0.0.1" / "paketler", kok / "surumler" / "0.0.2" / "paketler")
            (kok / "aktif.txt").write_text("0.0.2", encoding="utf-8")
            shutil.rmtree(kok / "surumler" / "0.0.1" / "paketler")  # kod 0.0.1'den çalışır (calistir)
            (kok / "veri").mkdir(exist_ok=True)
            beklenen = {
                "tr": ("yeniden açın, sorun sürerse güncel Arthur kurulumunu yeniden çalıştırıp", "ChatGPT'"),
                "en": ("and open it again, and if the problem continues run the current Arthur installer again",
                       "quit ChatGPT "),
                "az": ("yenidən açın, problem davam edərsə cari Arthur quraşdırmasını yenidən işə salıb", "ChatGPT-"),
            }
            for dil, (parca, chatgpt) in beklenen.items():
                with self.subTest(dil=dil):
                    (kok / "veri" / "durum.json").write_text(json.dumps({"dil": dil}), encoding="utf-8")
                    cumle = self.cekirdek_mi(*self.sor(t)[:2])
                    self.assertIn(parca, cumle)
                    self.assertIn("Claude Desktop", cumle)
                    self.assertTrue(cumle.endswith(self.INDIRME))
                    cumle = self.cekirdek_mi(*self.sor(t, ev="chatgpt")[:2])
                    self.assertIn(chatgpt, cumle)
                    self.assertNotIn("Claude", cumle)
            (kok / "veri" / "durum.json").write_text(json.dumps({"dil": "tr"}), encoding="utf-8")
            (kok / "firma" / "marka").mkdir()
            (kok / "firma" / "marka" / "tema.json").write_text(json.dumps({"urun": "Test Hukuk"}), encoding="utf-8")
            cumle = self.cekirdek_mi(*self.sor(t)[:2])
            self.assertIn("Test Hukuk paketi bu oturumda yüklenemedi", cumle)
            self.assertTrue(cumle.endswith("Test Hukuk kurulum dosyasını yeniden çalıştırıp en az bir asistan paketi seçin."))
            self.assertNotIn("github.com", cumle)
            # Masanın paket uyarısı aynı adımları verir: büroda indirme sayfası (düğme) yok, ChatGPT'de uygulama adı.
            kod = ("import arthurlegal_sunucu as s; u = s.Sunucu(); u.ev = {ev!r}; "
                   "print(json.dumps(u._arac('al_masasi', {{}})['structuredContent'].get('paket')))")
            p = self.calistir(t, kod.format(ev=None))
            self.assertNotIn("adres", p)
            self.assertEqual(p["adimlar"]["tr"]["kurulum"], "Test Hukuk kurulum dosyasını yeniden çalıştırıp en az bir asistan paketi seçin")
            p = self.calistir(t, kod.format(ev="chatgpt"))
            self.assertIn("ChatGPT", p["adimlar"]["tr"]["kapat_ac"])
            self.assertNotIn("Claude", json.dumps(p, ensure_ascii=False))

    def test_guncelleyici_uygulama_acikken_surum_klasoru_silmez(self):
        """Kök neden: etkin + bir önceki kalır, daha eskiler silinir; ama uygulama açıkken hiçbiri silinmez, çünkü açık
        uygulamanın sunucusu başlatıldığı klasörden okumayı sürdürür. Silme uygulama kapalıyken yapılır."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            for yeni in ("0.0.2", "0.0.3"):
                paket_yaz(t / "kok" / "surumler" / yeni, yeni)
            (t / "kok" / "aktif.txt").write_text("0.0.3", encoding="utf-8")
            kod = "import guncelle; print(json.dumps(guncelle.eski_surumleri_sil(acik={acik})))"
            self.assertEqual(self.calistir(t, kod.format(acik=True)), [])
            self.assertTrue((t / "kok" / "surumler" / "0.0.1" / "paketler" / "hukuk-burosu" / "SYSTEM_PROMPT.md").exists())
            self.assertEqual(self.calistir(t, kod.format(acik=False)), ["0.0.1"])
            self.assertEqual(sorted(p.name for p in (t / "kok" / "surumler").iterdir()), ["0.0.2", "0.0.3"])
            # 0.0.1 silindi: aynı çağrı etkin sürümün kodundan yinelenir.
            self.assertEqual(self.calistir(t, "sys.path[0] = sys.path[0].replace('0.0.1', '0.0.3'); "
                                           + kod.format(acik=False)), [], "etkin ve bir önceki kalır")


class ArayuzTesti(unittest.TestCase):
    """2.7.0: kurulumda seçilen arayüz. Yeni: simge ArthurLegal Masası'nı açar, yerel sunucu masa ve kartlarla çalışır.
    Klasik: simge Claude Desktop'ı ve başlat panelini açar, sunucu 2.6'daki gibi metinle çalışır."""

    calistir = ModulTesti.calistir

    def test_kurulum_ekrani(self):
        """Modül ekranından sonra iki seçenek; aynı yüzeydeki radyo düğmeleri, yalnız biri seçilir; ilk kurulumda yeni
        arayüz seçili gelir; seçim kur.py'ye --arayuz ile geçer; bitiş sayfasının kutuları seçime göre."""
        iss = (BURASI / "kurulum" / "ArthurLegal.iss").read_text(encoding="utf-8-sig")
        self.assertIn("CreateCustomPage(ModulSayfasi.ID, CustomMessage('ArayuzBaslik')", iss)
        self.assertIn("TNewRadioButton.Create(ArayuzSayfasi)", iss)
        self.assertIn("Arayuz := GetPreviousData('Arayuz', ArayuzKodu(0))", iss, "ilk kurulumda yeni arayüz seçili")
        self.assertIn("SetPreviousData(PreviousDataKey, 'Arayuz', Arayuz)", iss)
        self.assertIn("{param:ARAYUZ|}", iss)
        self.assertIn("' --moduller ' + Secim + ' --arayuz ' + Arayuz", iss)
        self.assertIn("tr.ArayuzYeni=Arthur yeni arayüz", iss)
        self.assertIn("tr.ArayuzKlasik=Uygulamanın kendi sohbeti (klasik)", iss)
        calis = iss.split("\n[Run]")[1].split("\n[UninstallRun]")[0]
        self.assertIn('kisayol baslat"; Description: "{code:MasaAcMetni}"; Flags: postinstall nowait skipifsilent; '
                      'Check: ArayuzYeni', calis)
        self.assertEqual(calis.count("Check: not ArayuzYeni"), 1, "klasikte rehber kutusu")
        # Klasikte seçilen uygulama(lar)ın kutusu (K21): Claude Desktop ve ChatGPT ayrı ayrı.
        self.assertIn("Check: (not ArayuzYeni) and AsistanVar('claude')", calis)
        self.assertIn("Check: (not ArayuzYeni) and AsistanVar('chatgpt') and ChatGPTKurulu", calis)

    def test_secim_yazilir_varsayilan_yeni(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            kod = "import ortak; print(json.dumps(ortak.arayuz()))"
            self.assertEqual(self.calistir(t, kod), "yeni", "seçim yazılmamışsa (2.7.0'a güncellenen kurulum) yeni")
            self.assertEqual(self.calistir(t, "import kur; print(kur.main(['--kaydet', '--arayuz', 'klasik']))"), 0)
            self.assertEqual(self.calistir(t, kod), "klasik")
            r = self.calistir(t, "import kur; kur.main(['--kaydet', '--arayuz', 'masa'])", kontrol=False)
            self.assertEqual(r.returncode, 2, "bilinmeyen arayüz reddedilir")
            self.assertEqual(self.calistir(t, kod), "klasik", "geçersiz değer öncekini bozmaz")

    def test_klasikte_simge_paneli_acar_sunucu_masasiz(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            sunucu = ("import arthurlegal_sunucu as s; b = s.Sunucu().isle('initialize', {}); "
                      "print(json.dumps([s.al_arayuz is not None, [a['name'] for a in s.masa_araclari()], "
                      "'resources' in b['capabilities'], 'al_masasi' in b['instructions'], "
                      "'_meta' in s.gorunum_meta([{'name': 'tr_ictihat_ara'}])[0]]))")
            import arthurlegal_sunucu as s
            sil = ["al_gecmis_sil"] if hasattr(s.al_arayuz, "gecmis_sil_araci") else []   # arayüz kopyası verdiyse
            self.assertEqual(self.calistir(t, sunucu), [True, ["al_masasi", "al_masada_basla", "al_masaya_yaz",
                                                               "al_modul_ac", "al_masa_durumu", "al_gecmis"] + sil +
                                                              ["al_dogrulama_kaydi", "al_dosya", "al_dil", "al_guncelleme"],
                                                        True, True, True])
            self.calistir(t, "import kur; print(kur.main(['--kaydet', '--arayuz', 'klasik']))")
            self.assertEqual(self.calistir(t, sunucu), [False, [], False, False, False])
            acilan, _ = self.calistir(t, KisayolTesti.BASLAT)
            self.assertEqual(acilan, ["rehber", "rehber"], "klasikte her açılışta panel; masa bağlantısı açılmaz")
            self.assertIn('"arayuz": "klasik"', (t / "kok" / "rehber" / "durum.js").read_text(encoding="utf-8"))
            for ad in ("rehber.html", "rehber-en.html", "rehber-az.html"):  # panel klasikte masa paragrafını gizler
                html = (BURASI / "kurulum" / ad).read_text(encoding="utf-8")
                self.assertIn('<p data-arayuz="yeni" data-asistan="claude">', html)
                self.assertIn('<p data-arayuz="yeni" data-asistan="chatgpt">', html)
                self.assertIn("d.arayuz", html)

    def test_oneri_cumlesi_her_yuzeyde_ayni(self):
        """Kesin öneri cümlesi (tavsiye, bağlayıcı değil) tek dosyadadır; başlangıç sayfası ve README aynı cümleyi yazar."""
        oneri = json.loads((BURASI / "istemci" / "arayuz" / "ortak" / "tasarim" / "model-onerisi.json").read_text(encoding="utf-8"))
        self.assertIn("bağlayıcı değildir", oneri["cumle"])
        # README.md Türkçe ve İngilizce, README.az.md Azerbaycanca kurulum anlatımıdır.
        readme = "".join((BURASI.parent / ad).read_text(encoding="utf-8") for ad in ("README.md", "README.az.md"))
        self.assertIn('<a href="README.az.md">', readme)
        for ad, cumle in (("rehber.html", oneri["cumle"]), ("rehber-en.html", oneri["cumle_en"]),
                          ("rehber-az.html", oneri["cumle_az"])):
            html = (BURASI / "kurulum" / ad).read_text(encoding="utf-8")
            self.assertIn('<div class="kart" id="model-efor" data-asistan="claude">', html)
            self.assertIn(cumle, html)
            self.assertIn(cumle, readme)

    KURUCU_NOTU = {
        "tr": "Kurucular, profesyonel tarafta ideal sonuçlar için Opus 5.5 Extra efor öneriyor.",
        "en": "The founders recommend Opus 5.5 with Extra effort for ideal results on the professional side.",
        "az": "Təsisçilər peşəkar tərəfdə ideal nəticələr üçün Opus 5.5 Extra effort tövsiyə edir.",
    }

    def test_kurucu_notu_kesin_cumlenin_hemen_altinda(self):
        """A77 (06.12, T074): kurucuların cümlesi model önerisinin göründüğü her kullanıcı yüzeyinde kesin cümlenin hemen
        altında, kendi dilinde; ChatGPT kartında yok (orada Opus seçilemez). Kesin cümle aynen kalır."""
        oneri = json.loads((BURASI / "istemci" / "arayuz" / "ortak" / "tasarim" / "model-onerisi.json").read_text(encoding="utf-8"))
        if "kurucu_notu" in oneri:   # masa kopyası yayın zincirinde app4all'dan eşitlenir (esitle.py)
            for dil, alan in (("tr", "kurucu_notu"), ("en", "kurucu_notu_en"), ("az", "kurucu_notu_az")):
                self.assertEqual(oneri[alan], self.KURUCU_NOTU[dil])
        for notu in self.KURUCU_NOTU.values():
            for tire in ("-", "–", "—"):
                self.assertNotIn(tire, notu, "metinde tire yok")
        kesin = {"tr": oneri["cumle"], "en": oneri["cumle_en"], "az": oneri["cumle_az"]}

        def hemen_altinda(metin, dil, yer):
            i = metin.find(kesin[dil])
            self.assertGreaterEqual(i, 0, "%s: kesin cümle aynen kalır" % yer)
            j = metin.find(self.KURUCU_NOTU[dil], i)
            self.assertTrue(0 < j - i - len(kesin[dil]) < 80, "%s: kurucuların cümlesi kesin cümlenin hemen altında" % yer)

        for ad, dil in (("rehber.html", "tr"), ("rehber-en.html", "en"), ("rehber-az.html", "az")):
            html = (BURASI / "kurulum" / ad).read_text(encoding="utf-8")
            claude = html[html.index('id="model-efor" data-asistan="claude"'):html.index('id="model-chatgpt"')]
            hemen_altinda(claude, dil, ad)
            chatgpt = html[html.index('id="model-chatgpt"'):]
            chatgpt = chatgpt[:chatgpt.index("</div>")]
            self.assertNotIn("Opus", chatgpt, ad + ": ChatGPT kartında Opus cümlesi yok")
        kok = BURASI.parent
        readme = (kok / "README.md").read_text(encoding="utf-8")
        hemen_altinda(readme, "tr", "README.md")
        hemen_altinda(readme, "en", "README.md")
        hemen_altinda((kok / "README.az.md").read_text(encoding="utf-8"), "az", "README.az.md")
        for paket in ("ArthurLegal-Professional-v1.0.4-Public-Release", "ArthurLegal-Personal-v1.0.4-Public-Release"):
            for dosya in ("README.md", "KURULUM.md", "INSTALLATION.md"):
                hemen_altinda((kok / paket / dosya).read_text(encoding="utf-8"), "tr", paket + "/" + dosya)
        # Sürüm sınavı yalnız Hukuk Bürosu SYSTEM_PROMPT'u değişince koşar: o talimata bu cümle girmez.
        hb = next(kok.glob("ArthurLegal-Law-Firm-v*-Public-Release")) / "SYSTEM_PROMPT.md"
        self.assertNotIn("Kurucular", hb.read_text(encoding="utf-8"))

    def test_model_kurali_talimatta_ve_masa_modeli_tasir(self):
        """Sunucu Claude'un modelini değiştiremez: kural talimata girer (klasik arayüzde de), masa Claude'un bildirdiği
        modeli ölçüme dayalı öneriyle karşılaştırır ve ölçümde yetersiz kalan modelde Claude'a bir kez söyletir."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            kod = ("import arthurlegal_sunucu as s; b = s.Sunucu().isle('initialize', {}); "
                   "print(json.dumps(['MODEL.' in b['instructions'], len(b['instructions'])]))")
            var, uzunluk = self.calistir(t, kod)
            self.assertTrue(var)
            self.assertLess(uzunluk, 2048, "Claude Desktop uzun talimatın yalnız başını gösterebilir")
            masa = ("import arthurlegal_sunucu as s; u = s.Sunucu(); "
                    "d = u._masa_verisi({'model': 'Claude Haiku 5.5'}); o = u._masa_verisi({'model': 'Claude Opus 5.5'}); "
                    "print(json.dumps([d['model']['duzey'], 'MODEL:' in d['not'], o['model']['duzey'], 'MODEL:' in o['not'], "
                    "'model' in u._masa_verisi({})]))")
            self.assertEqual(self.calistir(t, masa), ["dusuk", True, "onerilen", False, False])
            self.calistir(t, "import kur; print(kur.main(['--kaydet', '--arayuz', 'klasik']))")
            self.assertTrue(self.calistir(t, kod)[0], "klasik arayüzde de model kuralı talimatta")

    def test_masa_verisi_kurulumun_kimligini_tasir(self):
        """T051 adım 3: yerel sunucu kurulumun kimliğini masa verisiyle gönderir (moduller.json'daki seçim; alanı olmayan
        eski kurulumda paketlerden türetilen). Masa avukat olmayan kimlikte UYAP'ı ve avukatın iş akışlarını gizler."""
        kod = "import arthurlegal_sunucu as s; print(json.dumps(s.Sunucu()._masa_verisi({}).get('kimlik')))"
        for secim, kimlik, beklenen in ((None, None, "avukat"), (("bireysel",), "bireysel", "bireysel"),
                                        (("profesyonel", "tapu"), None, "profesyonel"),
                                        (("kurumsal", "mask"), None, "sirket"), (("hukuk-burosu",), "avukat", "avukat")):
            with self.subTest(secim=secim, kimlik=kimlik), tempfile.TemporaryDirectory() as t:
                t = Path(t)
                sahte_kok(t / "kok")
                if secim is not None:
                    secim_yaz(t / "kok", *secim, kimlik=kimlik)
                self.assertEqual(self.calistir(t, kod), beklenen)

    def test_talimat_hafiza_acikken_2048_altinda(self):
        """T007 r3: Hafıza açıkken talimat T007 kuralıyla 2143 karaktere çıkmış, model cümlesinin sonu kesilmişti.
        Claude'da ve ChatGPT'de, Hafıza açık ve kapalı, talimat 2000 karakterin altında kalır ve tamdır."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            kod = ("import arthurlegal_sunucu as s; sonuc = []\n"
                   "for hafiza in (True, False):\n"
                   "    for ev in (None, 'chatgpt'):\n"
                   "        s.ortak.hafiza_acik = (lambda h=hafiza: h); u = s.Sunucu(); u.ev = ev\n"
                   "        b = u.isle('initialize', {})['instructions']\n"
                   "        sonuc.append([hafiza, ev, len(b), b.endswith('sormayın.'), 'Arthur Hafıza açık' in b, "
                   "'ilk araç çağrınız al_masada_basla olur' in b])\n"
                   "print(json.dumps(sonuc))")
            for hafiza, ev, uzunluk, model_tam, hafiza_var, kural_var in self.calistir(t, kod):
                durum = f"hafiza={hafiza} ev={ev}"
                self.assertLess(uzunluk, 2000, durum)
                self.assertEqual(hafiza_var, hafiza, durum)
                self.assertTrue(kural_var, durum)
                if ev is None:
                    self.assertTrue(model_tam, "model cümlesi tam: " + durum)


class MasaEnterHatirlatmasiTesti(unittest.TestCase):
    """Yeni arayüzde simge Claude Desktop'u 'ArthurLegal Masası'nı aç' yazılmış olarak açar ama göndermez: Enter'a
    basılmazsa masa açılmaz. Hatırlatma kurulumun son ekranında (Windows kalın, macOS vurgulu), başlangıç rehberinde
    ve README'nin dört kurulum bölümünde durur."""

    def test_hatirlatma_her_yerde(self):
        import re
        iss = (BURASI / "kurulum" / "ArthurLegal.iss").read_text(encoding="utf-8")
        for dil in ("en", "tr", "az"):
            self.assertRegex(iss, rf"(?m)^{dil}\.MasaEnterHatirlatma=.*'Arthur Masası'nı aç'.*Enter")
        self.assertIn("CustomMessage('MasaEnterHatirlatma')", iss)
        self.assertIn("EnterHatirlatmasi.Font.Style := [fsBold]", iss)
        # macOS sihirbazının bitiş sayfası: üç dilde birer vurgulu hatırlatma.
        self.assertEqual((BURASI / "yayin" / "derle_macos.py").read_text(encoding="utf-8").count('<p class="onemli"><b>'), 3)
        sys.path.insert(0, str(BURASI / "yayin"))
        import derle_macos
        for dil in ("tr", "en", "az"):
            self.assertRegex(derle_macos.METIN[dil]["bitis"],
                             r'<p class="onemli"><b>[^<]*\n?<i>Arthur Masası\'nı aç</i>[^<]*Enter')
        for ad in ("rehber.html", "rehber-en.html", "rehber-az.html"):
            html = (BURASI / "kurulum" / ad).read_text(encoding="utf-8")
            self.assertRegex(html, r'<p data-arayuz="yeni" class="onemli"><b>[^<]*Enter')
        readme = (BURASI.parent / "README.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(len(re.findall(r"> \[!IMPORTANT\]\n> \*\*[^*\n]*Enter", readme)), 4)


class KullaniciRehberiTesti(unittest.TestCase):
    """Kullanıcı rehberi PDF'i depoda sabit adla durur (docs/rehber/): README'nin başı ve başlangıç sayfasının büyük
    düğmesi ona bağlanır; rehber güncellense de bağlantı bozulmaz. Başlangıç sayfasının görseli masanın açılış ekranıdır
    ve iki derleyici de onu rehber/masa.png olarak pakete koyar."""

    PDF = "docs/rehber/ArthurLegal-Kullanici-Rehberi.pdf"
    PDF_EN = "docs/rehber/ArthurLegal-User-Guide.pdf"
    PDF_AZ = "docs/rehber/ArthurLegal-Istifadeci-Beledcisi.pdf"

    def test_pdf_readme_ve_baslangic_sayfasi(self):
        kok = BURASI.parent
        for pdf in (self.PDF, self.PDF_EN, self.PDF_AZ):   # rehber üç dilde (kaynağı arthurlegal-marketing)
            self.assertTrue((kok / pdf).read_bytes().startswith(b"%PDF"), pdf)
        self.assertTrue((kok / "docs" / "rehber" / "kapak.png").exists())
        readme = (kok / "README.md").read_text(encoding="utf-8")
        ust = readme[:readme.index('<h2 id="kurulum">')]
        self.assertIn('id="rehber"', ust, "rehber bloğu README'nin başında, kurulum anlatımından önce")
        self.assertIn(f'<a href="{self.PDF}">', ust)
        for ad in ("rehber.html", "rehber-en.html", "rehber-az.html"):
            html = (BURASI / "kurulum" / ad).read_text(encoding="utf-8")
            pdf = {"rehber.html": self.PDF, "rehber-en.html": self.PDF_EN, "rehber-az.html": self.PDF_AZ}[ad]
            self.assertIn(f'class="rehber-pdf" href="https://github.com/beerbottle90/ArthurLegal/blob/main/{pdf}"', html)
            self.assertIn('<img src="masa.png"', html)
            self.assertNotIn("banner", html, "eski piksel afiş yok")
            self.assertIn('<div class="logo">{{LOGO}}</div>', html, "başlıkta güncel Arthur logosu (derle.logo_svg)")
            self.assertNotIn("ArthurLegal", html.replace("beerbottle90/ArthurLegal/blob/main/docs/rehber/ArthurLegal-", ""),
                             "görünen ad Arthur (A62, A108); yalnız belgenin GitHub adresi teknik addır")
            self.assertIn('<p data-arayuz="klasik">', html)
            self.assertIn("data-uyap", html)
        self.assertTrue((BURASI / "varlik" / "rehber-masa.png").exists())
        # Görsel şablonlarla birlikte yazılır (derle.rehber_sablonlari_yaz); macOS derlemesi aynı işlevi kullanır.
        self.assertIn('"rehber-masa.png"', (BURASI / "yayin" / "derle.py").read_text(encoding="utf-8"))
        self.assertIn("derle.rehber_yaz(", (BURASI / "yayin" / "derle_macos.py").read_text(encoding="utf-8"))


class MacKurulumTesti(unittest.TestCase):
    """macOS kurulumu (.pkg, yayin/derle_macos.py): paketler, istemci ve güncelleme kanalı Windows'takiyle aynı; değişen
    yalnız işletim sistemine bağlanan yerler (Python yolu, Claude ayar dosyası, uygulamalar ve masaüstü takma adları,
    LaunchAgent, ArthurMask). İşletim sisteminden bağımsız kısımlar her bilgisayarda ortak.MAC = True ile sınanır;
    sembolik bağ ve sh isteyenler yalnız macOS'ta (GitHub Actions: .github/workflows/macos-kurulum.yml)."""

    # (yol, hedef, argüman): ev klasörünün altındakiler ev klasörüne göre, öteki yollar POSIX biçiminde.
    LISTE = ("import kur; ev = Path.home(); g = lambda p: Path(p).relative_to(ev).as_posix() "
             "if Path(p).is_relative_to(ev) else Path(p).as_posix(); "
             "print(json.dumps([[g(y), g(h), a] for y, h, a, _ in kur._kisayol_listesi()]))")

    def calistir(self, t, kod):
        tam = (f"import sys, json; from pathlib import Path; sys.path.insert(0, r'{t / 'kok'}/surumler/0.0.1/istemci'); "
               f"import ortak; ortak.MAC = True; {kod}")
        env = {**ENV, "HOME": str(t / "ev"), "USERPROFILE": str(t / "ev"), "ARTHURLEGAL_PROJE_KOKU": str(t / "projeler")}
        r = subprocess.run([sys.executable, "-c", tam], env=env, capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            self.fail(r.stdout + r.stderr)
        return json.loads(r.stdout.strip().splitlines()[-1])

    def kok(self, t, *moduller):
        sahte_kok(t / "kok")
        dort_paket(t / "kok")
        (t / "ev").mkdir()
        if moduller:
            secim_yaz(t / "kok", *moduller)

    def test_simgeler_uygulamalar_ve_masaustu_takma_adlari(self):
        """İstenen: masaüstünde Courthouse, Tapu ve Mask simgeleri. macOS'ta paket ve Tapu simgeleri ~/Applications'ta
        uygulamadır (Launchpad, Spotlight), masaüstünde takma adları durur; uygulamaların adları sürüm taşımaz, masaüstü
        takma adları Windows'taki kısayollar gibi sürümü adında taşır."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "adliye", "tapu", "mask")
            py = ((t / "kok").resolve() / "runtime" / "bin" / "python3").as_posix()
            liste = {y: (h, a) for y, h, a in self.calistir(t, self.LISTE)}
            for anahtar in [a for a in liste if a.startswith("Desktop/ArthurMask")]:
                liste.pop(anahtar)  # bu Mac'te /Applications'ta kurulu bir ArthurMask varsa (takma adı sürümlüdür)
            self.assertEqual(sorted(y for y in liste if not y.startswith("Applications/Arthur/")),
                             ["Applications/Arthur Courthouse.app", "Applications/Arthur Tapu.app",
                              "Desktop/Arthur Courthouse 0.0.1.app", "Desktop/Arthur Tapu 0.0.1.app"],
                             "Hukuk Bürosu ve Kurumsal seçilmedi: ana simge yok")
            hedef, arg = liste["Applications/Arthur Courthouse.app"]
            self.assertEqual(hedef, py)
            self.assertTrue(arg.startswith("-B ") and arg.endswith("kisayol baslat adliye"), arg)
            self.assertTrue(liste["Applications/Arthur Tapu.app"][1].endswith("kisayol tapu"))
            self.assertEqual(liste["Desktop/Arthur Courthouse 0.0.1.app"], ("Applications/Arthur Courthouse.app", ""))
            yardimci = {y.rsplit("/", 1)[1]: h for y, (h, a) in liste.items() if y.startswith("Applications/Arthur/")}
            self.assertEqual(sorted(yardimci), ["Arthur'u Kaldır.app", "Başlangıç Rehberi.app",
                                                "Güncellemeleri Denetle.app", "Proje Klasörleri.app"])
            self.assertEqual((yardimci["Başlangıç Rehberi.app"], yardimci["Arthur'u Kaldır.app"],
                              yardimci["Güncellemeleri Denetle.app"]), ("/usr/bin/open", "/bin/sh", py))
            # ArthurMask kuruluysa ve seçildiyse masaüstünde onun da takma adı olur. Uygulama önce /Applications'ta
            # aranır (ortak.mask_uygulamasi); bu Mac'te orada gerçek bir ArthurMask kuruluysa aşağıdaki sahte Mask'i
            # gölgeler ve takma adı gerçek sürümle kurulur, o yüzden sahte Mask'e bağlı denetimler atlanır.
            gercek_mask = any((Path("/Applications") / ad).exists() for ad in ("ArthurMask.app", "Arthur Mask.app"))
            if not gercek_mask:
                self.assertNotIn("Desktop/ArthurMask.app", [y for y, *_ in self.calistir(t, self.LISTE)],
                                 "ArthurMask kurulu değil")
            mask = t / "ev" / "Applications" / "ArthurMask.app" / "Contents" / "Resources" / "runtime" / "bin"
            mask.mkdir(parents=True)
            (mask / "python3").write_bytes(b"")
            liste = {y: (h, a) for y, h, a in self.calistir(t, self.LISTE)}
            if not gercek_mask:
                self.assertTrue(liste["Desktop/ArthurMask.app"][0].endswith("Applications/ArthurMask.app"))
            # Sürümü okunan ArthurMask'in takma adı öteki simgeler gibi sürüm taşır.
            import plistlib
            (mask.parents[2] / "Info.plist").write_bytes(plistlib.dumps({"CFBundleShortVersionString": "1.2.0"}))
            liste = {y: (h, a) for y, h, a in self.calistir(t, self.LISTE)}
            if not gercek_mask:
                self.assertNotIn("Desktop/ArthurMask.app", liste)
                self.assertTrue(liste["Desktop/ArthurMask 1.2.0.app"][0].endswith("Applications/ArthurMask.app"))
            secim_yaz(t / "kok", "adliye", "tapu")
            self.assertNotIn("Desktop/ArthurMask.app", [y for y, *_ in self.calistir(t, self.LISTE)], "Mask seçilmedi")
            # Ana simge (Hukuk Bürosu), İngilizce adlar; seçilmeyen Tapu ve Courthouse yok.
            secim_yaz(t / "kok", "hukuk-burosu", "akademisyen")
            self.calistir(t, "ortak.durum_guncelle(dil='en'); print(1)")
            adlar = [y for y, *_ in self.calistir(t, self.LISTE)]
            for ad in ("Applications/Arthur.app", "Desktop/Arthur 0.0.1.app", "Applications/Arthur Academician.app",
                       "Applications/Arthur/Start Guide.app", "Applications/Arthur/Uninstall Arthur.app"):
                self.assertIn(ad, adlar)
            self.assertFalse([a for a in adlar if "Tapu" in a or "Courthouse" in a])
            # Azerbaycanca adlar: ürün adı aynı, genel sözcükler çevrilir.
            self.calistir(t, "ortak.durum_guncelle(dil='az'); print(1)")
            adlar = [y for y, *_ in self.calistir(t, self.LISTE)]
            for ad in ("Applications/Arthur.app", "Desktop/Arthur 0.0.1.app", "Applications/Arthur Akademik.app",
                       "Applications/Arthur/Başlanğıc Bələdçisi.app", "Applications/Arthur/Layihə Qovluqları.app",
                       "Applications/Arthur/Yeniləmələri Yoxla.app", "Applications/Arthur/Arthur-u Sil.app"):
                self.assertIn(ad, adlar)
            durum = self.calistir(t, "import kisayol; y = kisayol.durum_yaz('kurulu'); "
                                     "print(y.read_text(encoding='utf-8').split('=', 1)[1].strip().rstrip(';'))")
            self.assertEqual(durum["isletim"], "mac", "başlangıç sayfası Mac'e özgü cümleleri gösterir")

    def test_uygulama_yazilir_kullanicinin_uygulamasina_dokunulmaz(self):
        import plistlib
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "adliye")
            kod = ("import mac, plistlib; app = mac.uygulamalar() / 'Arthur Courthouse.app'; "
                   "mac.uygulama_yaz(app, Path('/k/runtime/bin/python3'), '-B /k/bin/al.py kisayol baslat adliye', "
                   "'Courthouse', '0.0.1', None); "
                   "b = plistlib.loads((app / 'Contents' / 'Info.plist').read_bytes()); "
                   "betik = (app / 'Contents' / 'MacOS' / 'arthurlegal').read_text(encoding='utf-8'); "
                   "print(json.dumps([b, betik, mac.bizim_mi(app), mac.surumu(app), "
                   "mac.eski_surumlu_kisayol_var([(app, 0, 0, 0)], '0.0.1'), "
                   "mac.eski_surumlu_kisayol_var([(app, 0, 0, 0)], '0.0.2')]))")
            bilgi, betik, bizim, surum, ayni, eski = self.calistir(t, kod)
            self.assertTrue(bilgi["CFBundleIdentifier"].startswith("com.arthurlegal.kisayol."))
            self.assertEqual((bilgi["CFBundleExecutable"], bilgi["CFBundleShortVersionString"], bilgi["LSUIElement"]),
                             ("arthurlegal", "0.0.1", True), "Dock'ta simge açmaz; sürüm uygulamanın bilgisinde")
            self.assertTrue(betik.startswith("#!/bin/sh\n"))
            self.assertIn(" -B /k/bin/al.py kisayol baslat adliye >/dev/null 2>&1\n", betik)
            self.assertEqual((bizim, surum, ayni, eski), (True, "0.0.1", False, True))
            uyg = t / "ev" / "Applications"
            if os.name == "posix":
                self.assertTrue(os.access(uyg / "Arthur Courthouse.app" / "Contents" / "MacOS" / "arthurlegal", os.X_OK))
            # Kullanıcının aynı adlı uygulaması: üzerine yazılmaz, yanına kopya kalmaz.
            kendi = uyg / "Arthur Tapu.app" / "Contents"
            kendi.mkdir(parents=True)
            (kendi / "Info.plist").write_bytes(plistlib.dumps({"CFBundleIdentifier": "com.ornek.tapu"}))
            self.calistir(t, "import mac; mac.uygulama_yaz(mac.uygulamalar() / 'Arthur Tapu.app', Path('/k/py'), 'x', "
                             "'Tapu', '0.0.1', None); print(1)")
            self.assertEqual(plistlib.loads((kendi / "Info.plist").read_bytes())["CFBundleIdentifier"], "com.ornek.tapu")
            self.assertEqual(sorted(p.name for p in uyg.iterdir()), ["Arthur Courthouse.app", "Arthur Tapu.app"])

    @unittest.skipUnless(MACOS, "sembolik bağ ve sh: macOS")
    def test_kisayollar_yazilir_secimden_cikan_silinir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "adliye", "tapu")
            ev, kok = t / "ev", t / "kok"
            masa, uyg = ev / "Desktop", ev / "Applications"
            masa.mkdir()
            (masa / "Başka Program.app").mkdir()                              # kullanıcının gerçek klasörü
            os.symlink("/System/Applications/Notes.app", masa / "Notlar.app")  # kullanıcının takma adı
            self.calistir(t, "import kur; kur.kisayollar_yaz(); print(1)")
            self.assertTrue((uyg / "Arthur Courthouse.app" / "Contents" / "MacOS" / "arthurlegal").exists())
            self.assertEqual(os.readlink(masa / "Arthur Courthouse 0.0.1.app"), str(uyg / "Arthur Courthouse.app"))
            self.assertTrue((uyg / "Arthur" / "Arthur'u Kaldır.app").is_dir())
            kaldir = kok / "KALDIR.command"
            self.assertTrue(os.access(kaldir, os.X_OK))
            self.assertEqual(subprocess.run(["sh", "-n", str(kaldir)]).returncode, 0)
            self.assertEqual(subprocess.run(["bash", "-n", str(BURASI / "kurulum" / "macos" / "postinstall")]).returncode, 0)
            # Courthouse seçimden çıkar, Hukuk Bürosu girer: eski uygulama ve takma adı gider, kullanıcınınkiler kalır.
            secim_yaz(kok, "hukuk-burosu", "tapu")
            self.calistir(t, "import kur; kur.kisayollar_yaz(); print(1)")
            self.assertFalse((uyg / "Arthur Courthouse.app").exists())
            self.assertEqual(sorted(p.name for p in masa.iterdir()),
                             ["Arthur 0.0.1.app", "Arthur Tapu 0.0.1.app", "Başka Program.app", "Notlar.app"])
            self.calistir(t, "import kur; kur.kisayollar_sil(); print(1)")
            self.assertEqual(sorted(p.name for p in masa.iterdir()), ["Başka Program.app", "Notlar.app"])
            self.assertEqual(sorted(p.name for p in uyg.iterdir()), [])

    @unittest.skipUnless(os.name == "posix", "sembolik bağ: macOS ve Linux")
    def test_masaustu_takma_adi_surumu_tasir_guncellemede_yenilenir(self):
        """Masaüstündeki takma ad Windows'taki gibi "<ad> <sürüm>" adını taşır. 3.0.11 ve öncesinin sürümsüz takma adı
        ya da önceki sürümün numaralı takma adı güncelleyicinin eşitlemesinde yenisiyle değişir; kullanıcının kendi
        takma adlarına ve gerçek dosyalarına dokunulmaz, sildiği takma ad geri yazılmaz."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "hukuk-burosu", "tapu")
            masa, uyg = t / "ev" / "Desktop", t / "ev" / "Applications"
            masa.mkdir()
            (masa / "ArthurLegal 9.9.9.app").mkdir()                         # kullanıcının gerçek klasörü
            os.symlink("/System/Applications/Notes.app", masa / "Notlar.app")  # kullanıcının takma adı
            self.calistir(t, "import kur; kur.kisayollar_yaz(); print(1)")
            self.assertEqual(os.readlink(masa / "Arthur 0.0.1.app"), str(uyg / "Arthur.app"))
            self.assertEqual(os.readlink(masa / "Arthur Tapu 0.0.1.app"), str(uyg / "Arthur Tapu.app"))
            self.assertTrue((uyg / "Arthur.app").is_dir(), "uygulamanın adı sürüm taşımaz (Dock)")
            self.assertFalse(self.calistir(t, "import kur; print(json.dumps(kur.eski_surumlu_kisayol_var()))"))
            # Önceki kurulumların takma adları: sürümsüz (3.0.11 ve öncesi) ve eski numaralı.
            (masa / "Arthur 0.0.1.app").unlink()
            os.symlink(uyg / "Arthur.app", masa / "Arthur.app")
            os.symlink(uyg / "Arthur Tapu.app", masa / "Arthur Tapu 0.0.0.app")
            self.assertTrue(self.calistir(t, "import kur; print(json.dumps(kur.eski_surumlu_kisayol_var()))"),
                            "güncelleyici eski adlı takma adı görür (kur --kisayol-esitle)")
            self.calistir(t, "import kur; kur.kisayollar_yaz(); print(1)")
            self.assertEqual(sorted(p.name for p in masa.iterdir()),
                             ["Arthur 0.0.1.app", "Arthur Tapu 0.0.1.app", "ArthurLegal 9.9.9.app", "Notlar.app"])
            self.assertFalse(self.calistir(t, "import kur; print(json.dumps(kur.eski_surumlu_kisayol_var()))"))
            # Kullanıcı takma adı sildiyse eşitleme onu geri yazmaz (Windows'taki gibi; tam yazım güncellemede).
            (masa / "Arthur Tapu 0.0.1.app").unlink()
            self.assertFalse(self.calistir(t, "import kur; print(json.dumps(kur.eski_surumlu_kisayol_var()))"))
            self.calistir(t, "import kur; kur.kisayollar_sil(); print(1)")
            self.assertEqual(sorted(p.name for p in masa.iterdir()), ["ArthurLegal 9.9.9.app", "Notlar.app"])

    @unittest.skipUnless(os.name == "posix", "sembolik bağ: macOS ve Linux")
    def test_guncellemede_arthurlegal_adli_uygulamalar_kalmaz(self):
        """A62, A108, T086: 3.7.0'dan önceki kurulumun ArthurLegal adlı uygulamaları, Uygulamalar'daki ArthurLegal yardımcı
        klasörü ve masaüstü takma adları güncellemede gider, yerine Arthur adlıları yazılır. Kullanıcının ArthurMask'ine,
        başka bir "Arthur…" uygulamasına giden takma adına ve kendi klasörüne dokunulmaz. Dock'a sabitlenmiş eski simge
        bir kez kopar: uygulamanın adı değişti."""
        import plistlib
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "hukuk-burosu", "tapu")
            masa, uyg = t / "ev" / "Desktop", t / "ev" / "Applications"
            masa.mkdir()
            eski = ("ArthurLegal.app", "ArthurLegal Tapu.app", "ArthurLegal/ArthurLegal'i Kaldır.app",
                    "ArthurLegal/Başlangıç Rehberi.app")
            self.calistir(t, "import mac; " + "; ".join(
                f"mac.uygulama_yaz(mac.uygulamalar() / {ad!r}, Path('/k/py'), 'x', 'eski', '3.6.1', None)" for ad in eski)
                + "; print(1)")
            self.assertTrue(all((uyg / ad).is_dir() for ad in eski))
            os.symlink(uyg / "ArthurLegal.app", masa / "ArthurLegal 3.6.1.app")
            os.symlink(uyg / "ArthurLegal Tapu.app", masa / "ArthurLegal Tapu 3.6.1.app")
            for ad, kimlik in (("ArthurMask.app", "com.ornek.arthurmask"), ("Arthur Notlar.app", "com.ornek.notlar")):
                (uyg / ad / "Contents").mkdir(parents=True)
                (uyg / ad / "Contents" / "Info.plist").write_bytes(plistlib.dumps({"CFBundleIdentifier": kimlik}))
            os.symlink(uyg / "Arthur Notlar.app", masa / "Arthur Notlar.app")  # kullanıcının takma adı
            (masa / "ArthurLegal Eski Dosyalar.app").mkdir()                   # kullanıcının gerçek klasörü
            self.assertTrue(self.calistir(t, "import kur; print(json.dumps(kur.eski_surumlu_kisayol_var()))"),
                            "güncelleyici kısayolları eşitler (kur --kisayol-esitle)")
            self.calistir(t, "import kur; kur.kisayollar_yaz(); print(1)")
            self.assertEqual(sorted(p.name for p in uyg.iterdir()),
                             ["Arthur", "Arthur Notlar.app", "Arthur Tapu.app", "Arthur.app", "ArthurMask.app"])
            self.assertTrue((uyg / "Arthur" / "Arthur'u Kaldır.app").is_dir())
            self.assertEqual(sorted(p.name for p in masa.iterdir()),
                             ["Arthur 0.0.1.app", "Arthur Notlar.app", "Arthur Tapu 0.0.1.app",
                              "ArthurLegal Eski Dosyalar.app"])
            self.assertEqual(plistlib.loads((uyg / "ArthurMask.app" / "Contents" / "Info.plist").read_bytes()),
                             {"CFBundleIdentifier": "com.ornek.arthurmask"})

    def test_oturum_acilisi_ajani(self):
        """Windows'taki Run anahtarının karşılığı: LaunchAgent oturum açılışında ve altı saatte bir sessiz günceller."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "adliye")
            kod = ("import mac, os, plistlib; os.getuid = getattr(os, 'getuid', lambda: 501); c = []; "
                   "mac.subprocess.run = lambda a, **k: c.append(a) or type('R', (), {'returncode': 113 * (a[1] == 'print'), "
                   "'stdout': '', 'stderr': ''})(); "
                   "mac.ajan(True, Path('/k/runtime/bin/python3'), Path('/k/bin/al.py')); "
                   "p = plistlib.loads(mac.ajan_yolu().read_bytes()); "
                   "mac.ajan(False, Path('/k/runtime/bin/python3'), Path('/k/bin/al.py')); "
                   "print(json.dumps([p, c, mac.ajan_yolu().exists(), os.getuid()]))")
            plist, komutlar, kaldi, uid = self.calistir(t, kod)
            self.assertEqual(plist["Label"], "com.arthurlegal.guncelleme")
            self.assertEqual((plist["ProgramArguments"][1], plist["ProgramArguments"][-2:]), ("-B", ["guncelle", "--sessiz"]))
            self.assertEqual((plist["RunAtLoad"], plist["StartInterval"]), (True, 6 * 3600))
            self.assertEqual([k[:2] for k in komutlar], [["launchctl", "print"], ["launchctl", "bootstrap"],
                                                         ["launchctl", "bootout"]])
            self.assertEqual(komutlar[1][2], f"gui/{uid}")
            self.assertFalse(kaldi, "kaldırmada ajan dosyası silinir")

    def test_ajan_calisan_guncelleyiciyi_kapatmaz(self):
        """T095: çalışan ya da değişmemiş yüklü ajan kapatılmaz (güncelleyici kendini öldürürdü)."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "adliye")
            kod = """
import mac, os
os.getuid = getattr(os, 'getuid', lambda: 501)
mac.time.sleep = lambda s: None
def dene(yuklu, cikti='', python='/k/python3', hatalar=0):
    c, kalan = [], [hatalar]
    def run(a, **k):
        c.append(a[1]); kod = 0
        if a[1] == 'print': kod = 0 if yuklu else 113
        if a[1] == 'bootstrap' and kalan[0]: kalan[0] -= 1; kod = 5
        return type('R', (), {'returncode': kod, 'stdout': cikti, 'stderr': ''})()
    mac.subprocess.run = run
    mac.ajan(True, Path(python), Path('/k/al.py'))
    return c
from pathlib import Path
calisan = 'x = {\\n\\tstate = running\\n\\tpid = 42\\n}'
print(json.dumps([dene(False, hatalar=2), dene(True, calisan), dene(True), dene(True, calisan, '/yeni/python3'),
                  '/yeni/python3'.replace('/', os.sep) in mac.ajan_yolu().read_text(), dene(True, '', '/b/python3')]))
"""
            self.assertEqual(self.calistir(t, kod), [
                ["print", "bootstrap", "bootstrap", "bootstrap"],   # yüklü değil, geçici hata yinelenir
                ["print"],                                          # çalışıyor: dokunulmaz
                ["print", "kickstart"],                             # yüklü, aynı: yalnız başlatılır
                ["print"], True,                                    # çalışıyor, içerik değişti: yalnız dosya
                ["print", "bootout", "bootstrap"]])                 # boşta, içerik değişti: yeniden yüklenir

    def test_claude_ayari_mac_yolunda(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            self.kok(t, "adliye", "tapu")
            kod = "import claude_ayari; print(json.dumps([str(y) for y in claude_ayari.kaydet()]))"
            yapi = t / "ev" / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
            self.assertEqual([Path(y).resolve() for y in self.calistir(t, kod)], [yapi.resolve()],
                             "Claude Desktop henüz açılmamış olsa da yazılır")
            sunucular = json.loads(yapi.read_text(encoding="utf-8"))["mcpServers"]
            self.assertEqual(set(sunucular), {"arthurlegal-yerel", "arthur-tapu"})
            self.assertEqual(Path(sunucular["arthurlegal-yerel"]["command"]).resolve(),
                             (t / "kok" / "runtime" / "bin" / "python3").resolve())
            self.assertEqual(sunucular["arthurlegal-yerel"]["args"][-1], "sunucu")
            secim_yaz(t / "kok", "adliye")
            self.calistir(t, kod)
            self.assertEqual(set(json.loads(yapi.read_text(encoding="utf-8"))["mcpServers"]), {"arthurlegal-yerel"},
                             "seçimden çıkan Tapu'nun kaydı silinir")

    def test_arthur_mask_mac_kosullari(self):
        """Mac'te ArthurMask'i güncelleyici ilk kez kurar: yalnız seçildiyse, Apple Silicon ve macOS 14'te, manifestte
        macOS disk görüntüsü varsa ve sha256'sı tutuyorsa. Kurulu ArthurMask'in güncellemesine karışılmaz."""
        import platform
        import guncelle
        import ortak
        eski = (ortak.MAC, ortak.moduller, ortak.mask_surumu, ortak.indir, ortak.VERI, guncelle.subprocess.run)
        eski_mac_ver = platform.mac_ver
        t = Path(tempfile.mkdtemp())
        islemci, macos = ["1"], ["15.0"]
        try:
            platform.mac_ver = lambda *a: (macos[0], ("", "", ""), "arm64")
            def indir(url, hedef=None, **k):
                Path(hedef).parent.mkdir(parents=True, exist_ok=True)
                Path(hedef).write_bytes(b"bozuk")
                return "1" * 64
            ortak.MAC, ortak.VERI, ortak.indir = True, t, indir
            guncelle.subprocess.run = lambda a, **k: subprocess.CompletedProcess(a, 0, stdout=islemci[0] + "\n", stderr="")
            manifest = {"mask_macos": {"surum": "1.0.0", "url": "https://ornek.invalid/m.dmg", "sha256": "0" * 64}}
            ortak.mask_surumu, ortak.moduller = (lambda: "1.0.0"), (lambda: ["adliye", "mask"])
            self.assertTrue(guncelle.mask_guncelle(manifest).startswith("mask: kurulu (1.0.0)"))
            ortak.mask_surumu, ortak.moduller = (lambda: None), (lambda: ["adliye"])
            self.assertEqual(guncelle.mask_guncelle(manifest), "mask: kurulumda seçilmedi")
            ortak.moduller = lambda: ["adliye", "mask"]
            islemci[0] = "0"
            self.assertIn("yalnız Apple Silicon", guncelle.mask_guncelle(manifest))
            islemci[0], macos[0] = "1", "13.6"
            self.assertIn("macOS 14 (Sonoma)", guncelle.mask_guncelle(manifest))
            macos[0] = "14.0"
            self.assertEqual(guncelle.mask_guncelle({}), "mask: manifest'te macOS sürümü yok")
            with self.assertRaises(guncelle.GuncellemeHatasi):
                guncelle.mask_guncelle(manifest)
            self.assertEqual(list((t / "indirilen").iterdir()), [], "özeti tutmayan disk görüntüsü silinir")
        finally:
            ortak.MAC, ortak.moduller, ortak.mask_surumu, ortak.indir, ortak.VERI, guncelle.subprocess.run = eski
            platform.mac_ver = eski_mac_ver
            shutil.rmtree(t, ignore_errors=True)

    def test_kurulum_paketi_sihirbazi(self):
        """Distribution.xml: modül ekranı (Özelleştir) Windows sihirbazıyla aynı metinlerle; yalnız ev klasörüne kurulum;
        kur.py'yi çağıran 'son' bileşeni en son; ArthurMask yalnız Apple Silicon ve macOS 14'te seçilebilir."""
        import xml.etree.ElementTree as ET
        sys.path.insert(0, str(BURASI / "yayin"))
        import derle_macos
        import ortak
        ileti = derle_macos.iletiler()
        self.assertEqual(set(ileti), {"tr", "en", "az"})
        self.assertEqual(set(ileti["tr"]), set(ileti["en"]))
        self.assertEqual(set(ileti["tr"]), set(ileti["az"]))
        # Sihirbazın dilleri: <dil>.lproj klasörleri ve her dilin lisans dosyası derle.lisans_yaz'ın yazdıklarıdır.
        self.assertEqual(list(derle_macos.DILLER), [(d, dosya) for d, _, dosya in derle_macos.derle.LISANS_DOSYALARI])
        for sozluk in (derle_macos.METIN, derle_macos.MASK_KOSULU, derle_macos.ARAYUZ_KUTUSU):
            self.assertEqual(set(sozluk), {"tr", "en", "az"})
        self.assertEqual({tuple(m) for m in derle_macos.METIN.values()}, {("baslik", "karsilama", "bitis", "paket_yok")})
        for dil, m in derle_macos.METIN.items():
            self.assertNotRegex(m["paket_yok"], r'["$`\\]', "metin kabuk betiğinde çift tırnak içine yazılır")
            self.assertIn("<b>Always allow</b>", m["bitis"], "Claude Desktop'un menüsü çevrilmez")
            self.assertIn("Cmd+Q", m["bitis"])
        with tempfile.TemporaryDirectory() as t:
            yol = Path(t) / "Distribution.xml"
            moduller = list(ortak.MODULLER)
            derle_macos.dagitim_yaz(yol, "9.9.9", moduller)
            kok = ET.parse(yol).getroot()
            self.assertEqual(kok.find("options").get("customize"), "always")
            alan = kok.find("domains")
            self.assertEqual((alan.get("enable_currentUserHome"), alan.get("enable_localSystem"),
                              alan.get("enable_anywhere")), ("true", "false", "false"), "yönetici şifresi istemez")
            kimlikler = [f"kimlik-{k}" for k in ortak.KIMLIKLER]
            self.assertEqual([s.get("choice") for s in kok.find("choices-outline")],
                             ["cekirdek", *kimlikler, "asistan-claude", "asistan-chatgpt", *moduller, "arayuz-yeni", "son"])
            secim = {c.get("id"): c for c in kok.findall("choice")}
            # Kimsiniz? (T051): Installer'da seçenek düğmesi yok; biri işaretliyken ötekiler soluk ve işaretsiz.
            # Avukat olmayan kimlikte avukat paketleri gizlenir ve işaretleri düşer, kimliğin kendi paketi kilitli gelir.
            betik = kok.find("script").text
            for k in ortak.KIMLIKLER:
                c = secim[f"kimlik-{k}"]
                self.assertEqual((c.get("title"), c.get("start_selected"), c.get("enabled")),
                                 (f"KimlikMac_{k}", f"kimlik_on('{k}')", f"!baska_kimlik('{k}')"))
                self.assertEqual(c.get("selected"), f"my.choice.selected && !baska_kimlik('{k}')")
                self.assertEqual(c.find("pkg-ref").get("id"), f"com.arthurlegal.kimlik.{k}")
                for dil in ("tr", "en", "az"):
                    self.assertIn(f"KimlikMac_{k}", ileti[dil])
                    self.assertIn(f"KimlikMac_{k}Aciklama", ileti[dil])
            self.assertEqual(ileti["tr"]["KimlikMac_bireysel"], "Kimsiniz: Bireysel", "Bireysel paketiyle karışmaz")
            self.assertEqual(ileti["en"]["KimlikMac_profesyonel"], "Who you are: Professional")
            for p in ortak.PAKETLER:
                self.assertEqual((secim[p].get("visible"), secim[p].get("enabled")), (f"gorunur('{p}')", f"!zorunlu('{p}')"))
                self.assertEqual(secim[p].get("selected"), f"(my.choice.selected && gorunur('{p}')) || zorunlu('{p}')")
            for b in ortak.BILESENLER:
                self.assertIsNone(secim[b].get("visible"), "araçlar her kimlikte görünür")
            self.assertIn("var KIMLIK_PAKETI = {" + ", ".join(f"'{k}': '{p}'" for k, p in ortak.KIMLIK_PAKETI.items()) + "};",
                          betik)
            self.assertIn("var AVUKAT_OLMAYAN = ['profesyonel', 'bireysel'];", betik)
            self.assertIn("var PAKET_SIRASI = [" + ", ".join(f"'{p}'" for p in ortak.PAKETLER) + "];", betik)
            for fonk in ("secili_kimlik()", "baska_kimlik(k)", "gorunur(paket)", "zorunlu(paket)", "kimlik_on(k)"):
                self.assertIn(f"function {fonk}", betik)
            pkg = {p.get("id") for p in kok.findall("pkg-ref") if p.text}
            self.assertLessEqual({f"com.arthurlegal.kimlik.{k}" for k in ortak.KIMLIKLER}, pkg)
            # Derlemede paketi olmayan kimliğin kutusu yoktur.
            derle_macos.dagitim_yaz(yol, "9.9.9", moduller, ["avukat", "adliye"])
            kisa = ET.parse(yol).getroot()
            self.assertEqual([s.get("choice") for s in kisa.find("choices-outline")][1:3], ["kimlik-avukat", "kimlik-adliye"])
            self.assertIn("var KIMLIK_PAKETI = {'avukat': 'hukuk-burosu', 'adliye': 'adliye'};", kisa.find("script").text)
            for m in moduller:
                for dil in ("tr", "en", "az"):
                    self.assertIn(secim[m].get("title"), ileti[dil])
                    self.assertIn(secim[m].get("description"), ileti[dil])
                if m in ortak.BILESENLER:
                    continue
                self.assertIn(f"onceki('{m}')", secim[m].get("start_selected"), "önceki seçim işaretli gelir")
            # A77, T073: araçlar her kimlikte ve her açılışta önden işaretli; ArthurMask yalnız bu Mac'e uygunsa.
            self.assertEqual(secim["tapu"].get("start_selected"), "true")
            self.assertEqual(secim["hafiza"].get("start_selected"), "true")
            self.assertEqual(secim["mask"].get("start_enabled"), "mask_uygun()")
            self.assertEqual(secim["mask"].get("start_selected"), "mask_uygun()")
            self.assertIn("compareVersions(system.version.ProductVersion, '14.0')", kok.find("script").text)
            self.assertIn("Apple Silicon", ileti["tr"]["ModulMaskAciklama"], "Mac'teki koşul modül açıklamasında")
            # Arayüz: Windows'taki iki seçeneğin karşılığı tek kutu; ilk kurulumda işaretli, klasik seçildiyse işaretsiz.
            self.assertEqual((secim["arayuz-yeni"].get("title"), secim["arayuz-yeni"].get("start_selected")),
                             ("ArayuzYeni", "!onceki('arayuz-klasik')"))
            self.assertIn("uygulamanın kendi sohbeti (klasik)", ileti["tr"]["ArayuzYeniAciklama"], "işareti kaldırmanın anlamı")
            self.assertIn("Apple Silicon", ileti["az"]["ModulMaskAciklama"])
            self.assertIn("tətbiqin öz söhbəti (klassik)", ileti["az"]["ArayuzYeniAciklama"])
            # Yapay zekâ uygulaması (K21): iki kutu, önceki seçim ya da bu Mac'te kurulu olan işaretli; Mac'te uygulama
            # kurulmaz, açıklama indirme adresini söyler (Windows'taki Microsoft Store cümlesi değil).
            for a, ileti_adi in (("claude", "AsistanClaude"), ("chatgpt", "AsistanChatGPT")):
                c = secim[f"asistan-{a}"]
                self.assertEqual((c.get("title"), c.get("start_selected")), (ileti_adi, f"asistan_sec('{a}')"))
                for dil in ("tr", "en", "az"):
                    self.assertIn(ileti_adi + "Aciklama", ileti[dil])
                    self.assertNotIn("Microsoft Store", ileti[dil][ileti_adi + "Aciklama"])
            self.assertIn("function asistan_sec(ad)", kok.find("script").text)
            self.assertIn("chatgpt.com/download", ileti["tr"]["AsistanChatGPTAciklama"])
            self.assertTrue(all(p.get("auth") == "none" for p in kok.findall("pkg-ref") if p.text))
            strings = Path(t) / "Localizable.strings"
            derle_macos.strings_yaz(strings, {"A": 'tırnak " ve\nsatır'})
            self.assertIn(strings.read_bytes()[:2], (b"\xff\xfe", b"\xfe\xff"), "UTF-16")
            self.assertEqual(strings.read_bytes().decode("utf-16"), '"A" = "tırnak \\" ve\\nsatır";\n')
        son = (BURASI / "kurulum" / "macos" / "postinstall").read_text(encoding="utf-8")
        self.assertIn('kur --kurulum --kisayol --dil "$DIL" --moduller "$SECIM" --arayuz "$ARAYUZ"', son)
        self.assertIn('${ASISTAN:+--asistan "$ASISTAN"}', son)
        # Kimsiniz? kutusu modül değildir: işareti listeden önce alınır ve --kimlik olarak geçer; tek değilse geçmez.
        self.assertIn('${KIMLIK:+--kimlik "$KIMLIK"}', son)
        self.assertLess(son.index('rm -f "$KOK"/secim/kimlik-*'), son.index('for f in "$KOK"/secim/*'),
                        "kimlik işareti modül listesine girmez")
        self.assertIn('[ "$KIMLIK_SAYISI" = 1 ] || KIMLIK=""', son)
        self.assertIn(': > "$KOK/onceki/kimlik-$SONK"', son, "yeniden açılışta kimlik işaretli gelir")
        for dil in ("tr", "en", "az"):
            for paket in ("Profesyonel", "Bireysel") if dil == "tr" else ("Professional", "Personal") if dil == "en" \
                    else ("Peşəkar", "Fərdi"):
                self.assertIn(paket, derle_macos.METIN[dil]["paket_yok"], "altı paketin hepsi sayılır")
                self.assertIn(paket, derle_macos.METIN[dil]["karsilama"])
        self.assertLess(son.index('rm -f "$KOK/secim/asistan-claude" "$KOK/secim/asistan-chatgpt"'),
                        son.index('for f in "$KOK"/secim/*'), "uygulama işaretleri modül listesine girmez")
        self.assertLess(son.index('rm -f "$KOK/secim/arayuz-yeni"'), son.index('for f in "$KOK"/secim/*'),
                        "arayüz işareti modül listesine girmez")
        self.assertIn("{{PAKET_YOK_TR}}", son)
        self.assertIn("{{PAKET_YOK_EN}}", son)
        self.assertIn("{{PAKET_YOK_AZ}}", son)
        # Kurulumun dili Mac'in ilk dilidir; kur.py'nin tanıdığı dillerden biri değilse İngilizce.
        self.assertIn('case "$DIL" in tr|az) ;; *) DIL=en ;; esac', son)
        derleyici = (BURASI / "yayin" / "derle_macos.py").read_text(encoding="utf-8")
        self.assertIn('son.replace("{{PAKET_YOK_%s}}" % dil.upper(), METIN[dil]["paket_yok"])', derleyici)
        self.assertIn('d = kaynak / f"{dil}.lproj"', derleyici, "tr.lproj, en.lproj, az.lproj")
        self.assertIn('kimlikler = [k for k in ortak.KIMLIKLER if ortak.KIMLIK_PAKETI[k] in moduller]', derleyici)
        self.assertIn('(isaret / f"kimlik-{k}").write_text("", encoding="utf-8")', derleyici)
        self.assertIn('dagitim_yaz(hazirlik / "Distribution.xml", surum, moduller, kimlikler)', derleyici)
        # Windows'taki ClaudeKapat gibi: Claude Desktop yerel sunucuları yalnız açılışta okur; kayıt (kur) ve masa
        # mesajı (kisayol baslat) ondan sonra gelir. Yalnız bu kullanıcının Claude Desktop'u, Claude Code ("claude") değil.
        kapat = son.index('/usr/bin/pkill -TERM -x -U "$KULLANICI" Claude')
        self.assertLess(kapat, son.index('al.py" kur --kurulum'), "Claude Desktop kayıttan önce kapatılır")
        self.assertLess(kapat, son.index('al.py" kisayol baslat'))
        for satir in son.splitlines():
            if "pkill" in satir or "pgrep" in satir:  # Claude Desktop ya da ChatGPT ($AD: ChatGPT, Codex), tam adla
                self.assertRegex(satir, r'-x -U "\$KULLANICI" (Claude\b|"\$AD")', satir)
        self.assertIn("for AD in ChatGPT Codex; do", son)
        self.assertLess(son.index('pkill -TERM -x -U "$KULLANICI" "$AD"'), son.index('al.py" kur --kurulum'))

    def test_kaldirma_betigi(self):
        from pathlib import PurePosixPath
        import mac
        metin = mac.kaldirma_betigi(PurePosixPath("/Users/a b/Library/Application Support/ArthurLegal"), 'Örnek "Büro"', "tr")
        self.assertIn("KOK='/Users/a b/Library/Application Support/ArthurLegal'", metin)
        # kur --kaldir 3 dönerse (kurulum klasöründe taşınamayan masa kaydı, T078 F4) klasör silinmez; başka sıfır olmayan
        # çıkışta ya da eski yerde kayıt veya okunamayan klasör kaldıysa da (T078 F6) rm -rf'ye varılmaz.
        self.assertRegex(metin, r'(?s)kur --kaldir\nDURUM=\$\?\n(#[^\n]*\n)?if \[ \$DURUM -eq 3 \]; then\n.*?\n  exit 3\nfi\n'
                                r'.*\[ \$DURUM -ne 0 \] && KALDI=1\n.*if \[ \$KALDI = 1 \]; then\n.*?\n  exit 3\nfi\nrm -rf "\$KOK"\n')
        self.assertIn('Örnek \\"Büro\\"', metin, "AppleScript dizgesinde tırnak kaçışlı")
        self.assertIn("Kaldır", metin)
        self.assertIn("Uninstall", mac.kaldirma_betigi(PurePosixPath("/k"), "ArthurLegal", "en"))
        az = mac.kaldirma_betigi(PurePosixPath("/k"), "ArthurLegal", "az")
        self.assertIn('buttons {"Ləğv et", "Sil"} default button "Ləğv et"', az, "varsayılan düğme vazgeçmedir")
        self.assertIn("[ \"$CEVAP\" = Sil ] || exit 0\n", az)
        self.assertIn("ArthurLegal silindi.", az)
        if MACOS:
            self.assertEqual(subprocess.run(["sh", "-n"], input=metin, text=True).returncode, 0)


class YavasUzak(SahteUzak):
    """Geç cevap veren ArthurLegal MCP taklidi: ağı yavaş ya da uzak ucu ağır bilgisayar."""
    GECIKME = 2.0

    def do_POST(self):
        time.sleep(self.GECIKME)
        super().do_POST()


class DusenUzak(SahteUzak):
    """İlk isteklerde 503 veren, sonra düzelen uzak uç: açılışta ağ yok, biraz sonra geliyor."""
    kalan = 2

    def do_POST(self):
        if DusenUzak.kalan > 0:
            DusenUzak.kalan -= 1
            self.rfile.read(int(self.headers["Content-Length"]))
            self.send_response(503)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        super().do_POST()


class IlkAcilisTesti(unittest.TestCase):
    """18.11.2026: araç önbelleği yokken tools/list uzak ucu sınırsız bekliyordu. Uca ulaşılamayan bilgisayarda cevap
    40 sn sürüyor, ChatGPT sunucunun açılışına tanıdığı 30 sn dolunca bağlantıyı kesiyor, önbellek hiç yazılmıyor ve
    masa hiçbir denemede açılmıyordu. Artık tools/list sınırlı bekler, yerel araçlar ve masa hemen gelir; uzak araçlar
    arkada alınınca istemciye tools/list_changed gider."""

    calistir = ModulTesti.calistir
    SENARYO = """
import threading, time
import arthurlegal_sunucu as s
s.ILK_LISTE_BEKLEME, s.YENIDEN_DENEME = 0.5, (0.2,)
u = s.Sunucu()
yazilan = []
u.yaz = yazilan.append
u.isle('initialize', {'clientInfo': {'name': 'codex-mcp-client'}})
u.baslatildi = True
threading.Thread(target=u._uzak_baglan, daemon=True).start()
t0 = time.monotonic()
ilk = [a['name'] for a in u.isle('tools/list', {})['tools']]
sure = time.monotonic() - t0
son = time.monotonic() + BILDIRIM_BEKLE
while not yazilan and time.monotonic() < son:
    time.sleep(0.05)
sonra = [a['name'] for a in u.isle('tools/list', {})['tools']]
print(json.dumps({'sure': sure, 'ilk': ilk, 'sonra': sonra, 'yazilan': yazilan, 'hata': u.uzak_hata,
                  'onbellek': u.onbellek.exists()}))
"""

    def senaryo(self, t, bildirim_bekle):
        (t / "senaryo.py").write_text(f"BILDIRIM_BEKLE = {bildirim_bekle}\n" + self.SENARYO, encoding="utf-8")
        return self.calistir(t, f"exec(open(r'{t / 'senaryo.py'}', encoding='utf-8').read())")

    def uzakla(self, isleyici):
        uzak, url = sunucu_baslat(isleyici)
        self.addCleanup(uzak.server_close)
        self.addCleanup(uzak.shutdown)
        return url + "/mcp"

    def test_yavas_uzak_uc_acilisi_bekletmez(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok", uzak=self.uzakla(YavasUzak))
            r = self.senaryo(t, 30)
        self.assertLess(r["sure"], YavasUzak.GECIKME, "tools/list uzak ucun cevabını beklemeden döner")
        self.assertIn("al_masasi", r["ilk"], "masa ve yerel araçlar hemen gelir")
        self.assertIn("arthurlegal_talimat", r["ilk"])
        self.assertNotIn("tr_ictihat_ara", r["ilk"])
        self.assertEqual(r["yazilan"], [{"jsonrpc": "2.0", "method": "notifications/tools/list_changed"}],
                         "liste gelince istemciye haber verilir")
        self.assertIn("tr_ictihat_ara", r["sonra"])
        self.assertTrue(r["onbellek"], "liste diske yazılır: sonraki açılış hiç beklemez")
        self.assertIsNone(r["hata"])

    def test_ulasilamayan_uzak_uc_arkada_yeniden_denenir(self):
        DusenUzak.kalan = 2
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok", uzak=self.uzakla(DusenUzak))
            r = self.senaryo(t, 30)
        self.assertIn("al_masasi", r["ilk"])
        self.assertNotIn("tr_ictihat_ara", r["ilk"], "ilk deneme düştü: liste yerel araçlarla verilir")
        self.assertEqual(len(r["yazilan"]), 1, "ağ gelince tek bildirim")
        self.assertIn("tr_ictihat_ara", r["sonra"])
        self.assertTrue(r["onbellek"])

    def test_onbellek_varsa_uzak_uc_beklenmez(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok", uzak=self.uzakla(YavasUzak))
            (t / "kok" / "veri").mkdir()
            (t / "kok" / "veri" / "uzak_araclar.json").write_text(json.dumps({"zaman": 1, "araclar": [
                {"name": "tr_onbellekten", "description": "x", "inputSchema": {"type": "object"}}]}), encoding="utf-8")
            r = self.senaryo(t, 0)
        self.assertLess(r["sure"], YavasUzak.GECIKME)
        self.assertIn("tr_onbellekten", r["ilk"])
        self.assertEqual(r["yazilan"], [], "liste değişmeden bildirim gitmez")


class AralikliTazelemeTesti(unittest.TestCase):
    """T069: 06.12.2026'da sunucudaki kurum listesi 13'ten 19'a çıktı, açık uygulama eski şemayla kalıp tbmm değerini
    reddetti. Yerel sunucu artık açıkken de uzak listeyi aralıklarla çeker. Ağa çıkmaz: uzak uç sahte nesne, saat sahte
    duvar saati; döngü gerçek iş parçacığında, kısa uykuyla döner."""

    calistir = ModulTesti.calistir
    SENARYO = """
import threading, time
import arthurlegal_sunucu as s

def arac(ad):
    return {'name': ad, 'description': ad, 'inputSchema': {'type': 'object'}}

class SahteUzak:
    cagri = 0
    def araclar(self):
        c = CEVAPLAR[min(self.cagri, len(CEVAPLAR) - 1)]
        self.cagri += 1
        if c == 'hata':
            raise OSError('ağ yok')
        return [arac(a) for a in c]

u = s.Sunucu()
u.uzak = SahteUzak()
yazilan = []
u.yaz = yazilan.append
u.isle('initialize', {'clientInfo': {'name': 'claude-ai'}})
u.baslatildi = True
simdi = [1000.0]
u.saat = lambda: simdi[0]
dongu = threading.Thread(target=u._aralikli_tazele, kwargs={'uyku': 0.01}, daemon=True)
dongu.start()
time.sleep(0.05)
adimlar = []
for saat in ADIMLAR:
    tur = u.tazeleme_turu
    simdi[0] = 1000.0 + saat * 3600
    son = time.monotonic() + 0.4
    while u.tazeleme_turu == tur and time.monotonic() < son:
        time.sleep(0.01)
    adimlar.append({'saat': saat, 'cagri': u.uzak.cagri, 'bildirim': len(yazilan)})
u._kapaniyor.set()
dongu.join(2)
gunluk = u.onbellek.parent / 'gunluk' / 'sunucu.log'
print(json.dumps({'adimlar': adimlar, 'yazilan': yazilan, 'durdu': not dongu.is_alive(),
                  'liste': [a['name'] for a in u.isle('tools/list', {})['tools']],
                  'onbellek': u.onbellek.read_text(encoding='utf-8'),
                  'gunluk': [l for l in (gunluk.read_text(encoding='utf-8').splitlines() if gunluk.exists() else [])
                             if 'uzak araç listesi alınamadı' in l]}))
"""
    ONBELLEK = json.dumps({"zaman": 1, "araclar": [{"name": "tr_eski", "description": "tr_eski",
                                                      "inputSchema": {"type": "object"}}]})

    def senaryo(self, cevaplar, adimlar, ayar=None):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            if ayar:
                yol = t / "kok" / "ayar.json"
                yol.write_text(json.dumps({**json.loads(yol.read_text(encoding="utf-8")), **ayar}), encoding="utf-8")
            (t / "kok" / "veri").mkdir()
            (t / "kok" / "veri" / "uzak_araclar.json").write_text(self.ONBELLEK, encoding="utf-8")
            (t / "senaryo.py").write_text(f"CEVAPLAR = {cevaplar!r}\nADIMLAR = {adimlar!r}\n" + self.SENARYO,
                                          encoding="utf-8")
            r = self.calistir(t, f"exec(open(r'{t / 'senaryo.py'}', encoding='utf-8').read())")
        self.assertTrue(r["durdu"], "istemci kapanınca döngü durur")
        return r

    def test_liste_degisince_bildirim_gider(self):
        r = self.senaryo([["tr_eski", "tr_yeni"]], [5.9, 6.1, 11])
        self.assertEqual([a["cagri"] for a in r["adimlar"]], [0, 1, 1], "vakti gelmeden uzak uca gidilmez, gelince bir kez")
        self.assertEqual(r["yazilan"], [{"jsonrpc": "2.0", "method": "notifications/tools/list_changed"}])
        self.assertIn("tr_yeni", r["liste"], "açık oturumdaki tools/list yeni aracı verir")
        self.assertIn("tr_yeni", r["onbellek"], "yeni liste önbelleğe yazılır")
        self.assertEqual(r["gunluk"], [])

    def test_liste_ayniysa_bildirim_gitmez(self):
        r = self.senaryo([["tr_eski"]], [6.1, 12.2])
        self.assertEqual([a["cagri"] for a in r["adimlar"]], [1, 2])
        self.assertEqual(r["yazilan"], [], "liste aynı: bildirim yok")
        self.assertEqual(r["onbellek"], self.ONBELLEK, "liste aynı: önbellek yazılmaz")

    def test_uzak_hata_verince_liste_korunur_ve_seyreklesir(self):
        r = self.senaryo(["hata", "hata", ["tr_eski", "tr_yeni"]], [6.1, 12.0, 18.2, 30.0, 42.3])
        # 6.1'de ilk hata; ikinci deneme 6 değil 12 saat sonra (18.2), üçüncüsü 24 saat sonra (42.3).
        self.assertEqual([a["cagri"] for a in r["adimlar"]], [1, 1, 2, 2, 3], "art arda hatada bekleme ikiye katlanır")
        self.assertEqual([a["bildirim"] for a in r["adimlar"]], [0, 0, 0, 0, 1], "hata kullanıcıya bildirilmez")
        self.assertEqual(len(r["gunluk"]), 2, "her başarısız deneme günlüğe tek satır")
        self.assertIn("tr_yeni", r["liste"], "ağ gelince yeni liste gelir")

    def test_hata_sirasinda_eldeki_liste_kalir(self):
        r = self.senaryo(["hata"], [6.1])
        self.assertEqual(r["adimlar"][0]["cagri"], 1)
        self.assertIn("tr_eski", r["liste"])
        self.assertEqual(r["onbellek"], self.ONBELLEK)
        self.assertEqual(r["yazilan"], [])
        self.assertEqual(len(r["gunluk"]), 1)

    def test_aralik_siniri_tutar(self):
        olcum = ("import arthurlegal_sunucu as s; a = s.tazeleme_araligi; "
                 "print(json.dumps({'varsayilan': a(ayar={}), 'cok_sik': a(ayar={'arac_tazeleme_saat': 0.01}), "
                 "'sifir': a(ayar={'arac_tazeleme_saat': 0}), 'eksi': a(ayar={'arac_tazeleme_saat': -5}), "
                 "'cok_seyrek': a(ayar={'arac_tazeleme_saat': 1000}), "
                 "'bozuk': [a(ayar={'arac_tazeleme_saat': b}) for b in ('abc', None, float('nan'), float('inf'), [1])], "
                 "'hata1': a(1, ayar={}), 'hata50': a(50, ayar={}), 'sik_hata1': a(1, ayar={'arac_tazeleme_saat': 0.01}), "
                 "'ayarsiz': a()}))")
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            r = self.calistir(t, olcum)
        saat = 3600
        self.assertEqual(r["varsayilan"], 6 * saat, "önerilen 6 saat")
        self.assertEqual(r["ayarsiz"], 6 * saat, "ayar.json'da anahtar yoksa 6 saat")
        self.assertEqual([r["cok_sik"], r["sifir"], r["eksi"]], [1 * saat] * 3, "en sık 1 saat")
        self.assertEqual(r["cok_seyrek"], 24 * saat, "en seyrek 24 saat")
        self.assertEqual(r["bozuk"], [6 * saat] * 5, "sayı olmayan ayar önerilen değere düşer")
        self.assertEqual(r["hata1"], 12 * saat)
        self.assertEqual(r["hata50"], 24 * saat, "hata katlaması 24 saati aşmaz")
        self.assertEqual(r["sik_hata1"], 2 * saat)
        # Döngüde de: ayarda 0,01 saat yazsa bile 59. dakikada uzak uca gidilmez, 61. dakikada gidilir.
        r = self.senaryo([["tr_eski"]], [0.5, 59 / 60, 61 / 60], ayar={"arac_tazeleme_saat": 0.01})
        self.assertEqual([a["cagri"] for a in r["adimlar"]], [0, 0, 1])

    def test_dongu_istemci_basina_bir_kez_baslar(self):
        kaynak = (BURASI / "istemci" / "arthurlegal_sunucu.py").read_text(encoding="utf-8")
        blok = kaynak[kaynak.index('elif m["method"] == "notifications/initialized"'):kaynak.index("self._kapaniyor.set()")]
        self.assertIn("if ilk:", blok)
        self.assertGreater(blok.index("_aralikli_tazele"), blok.index("if ilk:"),
                           "her initialized yeni döngü açmaz: yalnız ilkinde")


class ChatGPTKipiTesti(unittest.TestCase):
    """16.11.2026 (K25): ChatGPT'de görünümü yalnız al_masasi taşır; soru, adımlar ve cevap bu süreçte bellekte
    tutulur, açık masa al_masa_durumu ile yoklar. 23.11.2026'dan beri Claude Desktop'taki ekrandaki masa da aynı
    yoklamayı yapar (pencereler kendiliğinden tam ekrana geçemiyor); Claude'da araçlar yine masayı açar."""

    calistir = ModulTesti.calistir
    UZAK = ("u.uzak_araclar = s.salt_okunur_isaretle([{'name': 'tr_ictihat_ara', 'annotations': {'readOnlyHint': True}, "
            "'_meta': {'ui': {'resourceUri': 'ui://arthurlegal/masa.html'}}}]); ")
    LISTE = ("l = u.isle('tools/list', {})['tools']; "
             "gor = sorted(a['name'] for a in l if ((a.get('_meta') or {}).get('ui') or {}).get('resourceUri')); "
             "isaret = all(isinstance((a.get('annotations') or {}).get(k), bool) for a in l "
             "for k in ('readOnlyHint', 'destructiveHint', 'openWorldHint')); ")

    def test_ev_tanima_arac_listesi_ve_talimat(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            kod = ("import arthurlegal_sunucu as s; u = s.Sunucu(); "
                   "b = u.isle('initialize', {'clientInfo': {'name': 'codex-mcp-client'}}); " + self.UZAK + self.LISTE +
                   "print(json.dumps([u.ev, 'MODEL.' in b['instructions'], 'iki üç cümlelik özetini' in b['instructions'], gor, "
                   "'al_masa_durumu' in [a['name'] for a in l], isaret, "
                   "next(a for a in l if a['name'] == 'tr_ictihat_ara')['annotations']['openWorldHint']]))")
            self.assertEqual(self.calistir(t, kod), ["chatgpt", False, True, ["al_masasi"], True, True, True])
            claude = ("import arthurlegal_sunucu as s; u = s.Sunucu(); "
                      "b = u.isle('initialize', {'clientInfo': {'name': 'claude-ai'}}); " + self.UZAK + self.LISTE +
                      "print(json.dumps([u.ev, 'MODEL.' in b['instructions'], 'al_masaya_yaz' in gor, "
                      "'tr_ictihat_ara' in gor, 'al_masa_durumu' in [a['name'] for a in l], isaret]))")
            self.assertEqual(self.calistir(t, claude), [None, True, True, True, True, True])

    def test_kurulum_ayari_ev_sahibini_belirler(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            kod = ("import os; os.environ['AL_EV'] = 'chatgpt'; import arthurlegal_sunucu as s; u = s.Sunucu(); "
                   "u.isle('initialize', {'clientInfo': {'name': 'bilinmeyen'}}); "
                   "v = u._masa_verisi({}); print(json.dumps([u.ev, v.get('ev'), 'al_masa_durumu' in v['yetenekler']]))")
            self.assertEqual(self.calistir(t, kod), ["chatgpt", "chatgpt", True])

    def test_chatgptde_model_alani_yok(self):
        """K14: ChatGPT'de masa model istemez ve göstermez (17.11 canlı denemede model kendini yanlış adla bildirdi)."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            kod = ("import arthurlegal_sunucu as s; "
                   "m = lambda ev: sorted(a['name'] for a in s.masa_araclari(ev) if 'model' in a['inputSchema']['properties']); "
                   "u = s.Sunucu(); u.isle('initialize', {'clientInfo': {'name': 'codex-mcp-client'}}); "
                   "v = u._masa_verisi({'model': 'GPT-5'}); print(json.dumps([m(None), m('chatgpt'), 'model' in v]))")
            self.assertEqual(self.calistir(t, kod), [["al_masada_basla", "al_masasi"], [], False])

    def test_soru_adim_ve_cevap_canli_masada(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            kod = ("import arthurlegal_sunucu as s; u = s.Sunucu(); u.ev = 'chatgpt'; "
                   "u.uzak.cagir = lambda *x, **k: {'content': [{'type': 'text', 'text': json.dumps({'items': [{'ok': True}]})}]}; "
                   "u._arac('arthurlegal_durum', {}); "
                   "u._arac('al_masada_basla', {'soru': 'TBK m. 49?'}); "
                   "u._arac('tr_mevzuat_madde_getir', {'number': '6098', 'madde_no': '49'}); "
                   "u._arac('al_masaya_yaz', {'soru': 'TBK m. 49?', 'cevap': '## C'}); "
                   "u._arac('tr_mevzuat_madde_getir', {'number': '6098', 'madde_no': '49'}); "
                   "d = u._arac('al_masa_durumu', {})['structuredContent']; c = d['calisma']; "
                   "print(json.dumps([c['soru'], [a['arac'] for a in c['adimlar']], c['adimlar'][0].get('veri'), "
                   "bool(c['bitti']), d['cevap']['girdi']['cevap'], bool(d['cevap']['gecmis_id']), "
                   "u._arac('al_masa_durumu', {'surum': d['surum']})['structuredContent']]))")
            soru, adimlar, veri, bitti, cevap, gecmis, ayni = self.calistir(t, kod)
            self.assertEqual([soru, adimlar, veri, bitti, cevap, gecmis],
                             ["TBK m. 49?", ["tr_mevzuat_madde_getir"], {"items": [{"ok": True}]}, True, "## C", True])
            self.assertTrue(ayni["degismedi"])
            claude = ("import arthurlegal_sunucu as s; u = s.Sunucu(); "
                      "u._arac('al_masada_basla', {'soru': 'S', 'masa': 2}); "
                      "d = u._arac('al_masa_durumu', {})['structuredContent']; "
                      "print(json.dumps([d['calisma']['soru'], d['calisma']['masa'], 'al_masa_durumu' in u._masa_verisi({})['yetenekler'], "
                      "u._masa_verisi({}).get('ev')]))")
            self.assertEqual(self.calistir(t, claude), ["S", 2, True, None], "Claude'da da canlı masa; ev ChatGPT değil")

    def test_yeniden_acilan_masa_numarasi(self):
        """21.11.2026: model masayı aynı sohbette yeniden açarsa iki masa aynı akışı alt alta göstermesin; her açılış bir
        numara alır, yoklama güncel numarayı (değişmedi cevabında da) söyler, eski masa tek satıra iner."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            kod = ("import arthurlegal_sunucu as s; u = s.Sunucu(); u.ev = 'chatgpt'; "
                   "a = u._arac('al_masasi', {}); b = u._arac('al_masasi', {}); "
                   "d = u._arac('al_masa_durumu', {})['structuredContent']; "
                   "e = u._arac('al_masa_durumu', {'surum': d['surum']})['structuredContent']; "
                   "print(json.dumps([a['structuredContent']['canli_masa'], json.loads(b['content'][0]['text'])['canli_masa'], "
                   "d['masa'], e['masa'], e.get('degismedi')]))")
            self.assertEqual(self.calistir(t, kod), [1, 2, 2, 2, True])
            claude = ("import arthurlegal_sunucu as s; u = s.Sunucu(); "
                      "print(json.dumps(u._arac('al_masasi', {})['structuredContent'].get('canli_masa')))")
            self.assertEqual(self.calistir(t, claude), 1, "Claude'da numara masanın sohbetini tanıtır")


class CevapBildirimiTesti(unittest.TestCase):
    """23.11.2026 kullanıcı isteği: "her cevap geldiğinde kullanıcı notification ile bilgilendirilmeli". Teslim bu
    bilgisayardaki kurulumdan geçer; bildirim buradan gider. Bildirimde soru ve cevap metni yoktur (müvekkil bilgisi
    kilit ekranına ve bildirim geçmişine yazılmaz); ayarla kapanır; aynı cevap iki kez teslim edilirse tek bildirim."""

    calistir = ModulTesti.calistir

    def test_metin_icerik_tasimaz_ve_xml_kacirilir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            kod = ("import bildirim as b; "
                   "m = [b.metin(d, e) for d in ('tr', 'az', 'en', 'xx') for e in ('claude', 'chatgpt')]; "
                   "x = b.windows_betigi(\"A'nın <b>&\", 'g', 'claude://'); "
                   "print(json.dumps([m, x]))")
            metinler, betik = self.calistir(t, kod)
        self.assertEqual({b for b, _ in metinler}, {"Arthur"})
        self.assertIn("Claude'daki", metinler[0][1])
        self.assertIn("ChatGPT'deki", metinler[1][1])
        self.assertIn("in Claude", metinler[4][1])
        self.assertEqual(metinler[6], metinler[0], "bilinmeyen dil Türkçe")
        self.assertIn("A''nın &lt;b&gt;&amp;", betik, "metin XML'e ve PowerShell dizgisine kaçırılır")
        self.assertIn('launch="claude://"', betik)
        self.assertIn("CreateToastNotifier('ArthurLegal.Masa')", betik)

    def test_ayar_kapatir_ve_tek_bildirim(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            kod = ("import os; import bildirim as b; gosterilen = []; b._goster = lambda d, e: gosterilen.append(d); "
                   "os.environ['AL_BILDIRIM'] = '1'; ilk = b.cevap_geldi('tr', None); ikinci = b.cevap_geldi('tr', None); "
                   "os.environ['AL_BILDIRIM'] = '0'; b._son = 0.0; kapali = b.cevap_geldi('tr', None); "
                   "import time; time.sleep(0.2); print(json.dumps([ilk, ikinci, kapali, gosterilen]))")
            self.assertEqual(self.calistir(t, kod), [True, False, False, ["tr"]])
            (t / "kok" / "ayar.json").write_text(json.dumps({"bildirim": False}), encoding="utf-8")
            kod = "import os; os.environ['AL_BILDIRIM'] = '1'; import bildirim as b; print(json.dumps(b.acik()))"
            self.assertFalse(self.calistir(t, kod), "ayar.json'da bildirim false kapatır")

    def test_sunucu_yalniz_gercek_oturumda_ve_basarili_teslimde_bildirir(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            sahte_kok(t / "kok")
            kod = ("import arthurlegal_sunucu as s, bildirim; giden = []; bildirim.cevap_geldi = lambda d, e: giden.append([d, e]); "
                   "u = s.Sunucu(); u._arac('al_masaya_yaz', {'soru': 's', 'cevap': 'c'}); a = len(giden); "
                   "u.baslatildi = True; u._arac('al_masaya_yaz', {'soru': 's', 'cevap': ''}); b = len(giden); "
                   "u._arac('al_masaya_yaz', {'soru': 's', 'cevap': 'c'}); print(json.dumps([a, b, len(giden)]))")
            self.assertEqual(self.calistir(t, kod), [0, 0, 1], "deneme ve hatalı teslim bildirmez")


class IlkKurulumOnSecimiTesti(unittest.TestCase):
    """A107, T086: ilk kurulumda (önceki kimlik ve seçim yok) Windows'ta ve macOS'ta Avukat kimliği, Hukuk Bürosu paketi
    ve bütün araçlar önden işaretli gelir (Mac'te ArthurMask yalnız bu Mac uygunsa). Kimlik ve paket birlikte kurulur:
    Mac kurulumu paket_yok ile durmaz. Önceki seçim korunur; sessiz kurulum değişmez. Başlangıç sayfası her dilde
    Türkçe açılır."""

    def test_ortak_ilk_kurulum_kimligi(self):
        import ortak
        self.assertEqual(ortak.ilk_kurulum_kimligi(), "avukat")
        self.assertEqual(ortak.kimlik_on_secimi(ortak.ilk_kurulum_kimligi()), ["hukuk-burosu", "tapu", "mask", "hafiza"])
        self.assertEqual(ortak.ilk_kurulum_kimligi(["adliye", "akademisyen"]), "adliye", "derlemede Hukuk Bürosu yoksa")
        self.assertEqual(ortak.ilk_kurulum_kimligi([]), "")

    def test_inno_ilk_kurulumda_avukat_ve_hukuk_burosu(self):
        iss = (BURASI / "kurulum" / "ArthurLegal.iss").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
        fonk = iss[iss.index("function VarsayilanKimlik: String;"):]
        fonk = fonk[:fonk.index("\nend;")]
        self.assertIn("for I := KIMLIK_SAYISI - 1 downto 0 do\n    if DerlemedeVar(I) then\n      Result := KimlikKodu(I);",
                      fonk, "derlemedeki ilk kimlik: Avukat (ortak.ilk_kurulum_kimligi)")
        bas = iss.index("procedure InitializeWizard;")
        govde = iss[bas:iss.index("\nend;", bas)]
        blok = ("  if (Secim = '') and not WizardSilent then\n  begin\n    if Kimlik = '' then\n"
                "      Kimlik := VarsayilanKimlik;\n    if Kimlik <> '' then\n    begin\n"
                "      Secim := KimlikOnSecimi(Kimlik, '');\n      KimlikUygulanan := Kimlik;\n    end;\n  end;")
        self.assertIn(blok, govde)
        self.assertLess(govde.index("SecimiDogrula(GetPreviousData('Moduller', ''), Temiz)"), govde.index(blok),
                        "önceki seçim önce okunur, korunur")
        self.assertLess(govde.index("else if WizardSilent then\n      Secim := ESKI_SECIM;"), govde.index(blok),
                        "sessiz ilk kurulum değişmez")
        self.assertLess(govde.index("Temiz := GetPreviousData('Kimlik', '');"), govde.index(blok), "önceki kimlik korunur")

    @unittest.skipUnless(shutil.which("node"), "Node.js yok")
    def test_mac_dagitim_betigi_on_secimi(self):
        """Distribution.xml'in kendi JavaScript'i Node'da çalışır; Installer'ın system nesnesi taklit edilir (onceki/
        işaretleri, işlemci, macOS sürümü) ve her kutunun başlangıç işareti okunur."""
        import xml.etree.ElementTree as ET
        sys.path.insert(0, str(BURASI / "yayin"))
        import derle_macos
        import ortak
        with tempfile.TemporaryDirectory() as t:
            yol = Path(t) / "Distribution.xml"
            derle_macos.dagitim_yaz(yol, "9.9.9", list(ortak.MODULLER))
            kok = ET.parse(yol).getroot()
            betik = kok.find("script").text
            secimler = {c.get("id"): c.get("start_selected") for c in kok.findall("choice") if c.get("start_selected")}
        node = r"""
const [betik, secimler, durumlar] = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const surum = (a, b) => { const x = a.split('.').map(Number), y = b.split('.').map(Number);
  for (let i = 0; i < Math.max(x.length, y.length); i++) { const f = (x[i] || 0) - (y[i] || 0); if (f) return f > 0 ? 1 : -1; }
  return 0; };
const ifade = '{' + Object.entries(secimler).map(([k, v]) => JSON.stringify(k) + ': (' + v + ')').join(', ') + '}';
console.log(JSON.stringify(durumlar.map(d => new Function('system', 'choices', betik + '\nreturn ' + ifade + ';')({
  env: {HOME: '/ev'}, version: {ProductVersion: d.macos}, compareVersions: surum,
  sysctl: a => (a == 'hw.optional.arm64' && d.arm ? 1 : 0),
  files: {fileExistsAtPath: y => d.onceki.some(o => y == '/ev/Library/Application Support/ArthurLegal/onceki/' + o)}
}, {}))));
"""

        def beklenen(kimlik, paketler, mask=True):
            b = {f"kimlik-{k}": k == kimlik for k in ortak.KIMLIKLER}
            b.update({p: p in paketler for p in ortak.PAKETLER})
            b.update({"tapu": True, "mask": mask, "hafiza": True, "arayuz-yeni": True})
            return b
        durumlar = [
            ({"onceki": [], "arm": True, "macos": "14.5"}, beklenen("avukat", ["hukuk-burosu"])),
            ({"onceki": [], "arm": False, "macos": "14.5"}, beklenen("avukat", ["hukuk-burosu"], mask=False)),
            ({"onceki": [], "arm": True, "macos": "13.6"}, beklenen("avukat", ["hukuk-burosu"], mask=False)),
            ({"onceki": ["kimlik-adliye", "adliye", "tapu"], "arm": True, "macos": "15.1"}, beklenen("adliye", ["adliye"])),
            ({"onceki": ["kimlik-avukat", "hukuk-burosu", "kurumsal"], "arm": True, "macos": "15.1"},
             beklenen("avukat", ["hukuk-burosu", "kurumsal"])),
            ({"onceki": ["kurumsal"], "arm": True, "macos": "15.1"}, beklenen("sirket", ["kurumsal"])),
            ({"onceki": ["kimlik-bireysel", "bireysel"], "arm": True, "macos": "15.1"}, beklenen("bireysel", ["bireysel"])),
        ]
        r = subprocess.run(["node", "-e", node], input=json.dumps([betik, secimler, [d for d, _ in durumlar]]),
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        for (d, b), sonuc in zip(durumlar, json.loads(r.stdout)):
            with self.subTest(**d):
                self.assertEqual({k: sonuc[k] for k in b}, b)

    @unittest.skipUnless(shutil.which("node"), "Node.js yok")
    def test_mac_betikli_kurulum_secimi(self):
        """Betikli kurulum (installer -applyChoiceChangesXML): Installer'ın davranışı Node'da taklit edilir. Başlangıç
        işaretleri start_selected'dan, her değişiklikten sonra selected ifadeleri sabitlenene kadar yeniden hesaplanır.
        Soluk (enabled false) kutuya yazılan değişikliğin uygulanıp uygulanmadığı Apple belgesinde açık değil: iki
        varsayımda da iş akışının secim.xml'i ve denetimin yeniden kurulum seçimi aynı sonucu verir (önce önden seçili
        Avukat ve Hukuk Bürosu düşer, sonra Hâkim ve kalem seçilir). Yalnız işaret yazan eski biçimde açıkça işaretlenen
        kimlik üstün gelir (secili_kimlik)."""
        import importlib.util
        import plistlib
        import textwrap
        import xml.etree.ElementTree as ET
        sys.path.insert(0, str(BURASI / "yayin"))
        import derle_macos
        import ortak
        with tempfile.TemporaryDirectory() as t:
            yol = Path(t) / "Distribution.xml"
            derle_macos.dagitim_yaz(yol, "9.9.9", list(ortak.MODULLER))
            kok = ET.parse(yol).getroot()
        betik = kok.find("script").text
        ifadeler = [{c.get("id"): c.get(a) for c in kok.findall("choice") if c.get(a)}
                    for a in ("start_selected", "selected", "enabled")]
        akis = (BURASI.parent / ".github" / "workflows" / "macos-kurulum.yml").read_text(encoding="utf-8")
        ci = akis[akis.index('cat > "$RUNNER_TEMP/secim.xml"'):]
        ci = textwrap.dedent(ci[ci.index("<?xml"):ci.index("</plist>") + len("</plist>")].replace("\r\n", "\n"))
        ci = [[d["choiceIdentifier"], d["attributeSetting"]] for d in plistlib.loads(ci.encode("utf-8"))]
        tanim = importlib.util.spec_from_file_location("mac_denetim", BURASI / "tests" / "mac_kurulum_denetimi.py")
        mac_denetim = importlib.util.module_from_spec(tanim)
        tanim.loader.exec_module(mac_denetim)
        onceki = ["adliye", "asistan-claude", "hafiza", "kimlik-adliye", "mask", "tapu"]
        yeniden = [[d["choiceIdentifier"], d["attributeSetting"]] for d in plistlib.loads(mac_denetim.secim_xml(onceki))]
        eski_bicim = [[i, v] for i, v in ci if v]
        node = r"""
const [betik, [bas, sec, acik], durumlar] = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const surum = (a, b) => { const x = a.split('.').map(Number), y = b.split('.').map(Number);
  for (let i = 0; i < Math.max(x.length, y.length); i++) { const f = (x[i] || 0) - (y[i] || 0); if (f) return f > 0 ? 1 : -1; }
  return 0; };
console.log(JSON.stringify(durumlar.map(d => {
  const isaret = {}, choices = {};
  const kutular = new Set([...Object.keys(bas), ...Object.keys(sec), ...Object.keys(acik)]);
  for (const k of kutular) choices[k] = {get selected() { return !!isaret[k]; }};
  const system = {env: {HOME: '/ev'}, version: {ProductVersion: '15.1'}, compareVersions: surum,
    sysctl: a => (a == 'hw.optional.arm64' ? 1 : 0),
    files: {fileExistsAtPath: y => d.onceki.some(o => y == '/ev/Library/Application Support/ArthurLegal/onceki/' + o)}};
  const yap = harita => new Function('system', 'choices', betik + '\nreturn {' + Object.entries(harita).map(([k, v]) =>
    JSON.stringify(k) + ': function (my) { return (' + v + '); }').join(', ') + '};')(system, choices);
  const B = yap(bas), S = yap(sec), A = yap(acik);
  const my = k => ({choice: {selected: !!isaret[k]}});
  for (const k of kutular) isaret[k] = k in B ? !!B[k](my(k)) : false;
  const sabitle = () => {
    for (let n = 0; n < 20; n++) {
      let degisti = false;
      for (const k in S) { const v = !!S[k](my(k)); if (v !== !!isaret[k]) { isaret[k] = v; degisti = true; } }
      if (!degisti) return;
    }
    throw new Error('seçim sabitlenmedi');
  };
  sabitle();
  for (const [k, v] of d.xml) {
    if (d.soluk_da_degisir || !(k in A) || A[k](my(k))) isaret[k] = !!v;
    sabitle();
  }
  return isaret;
})));
"""

        def secili(sonuc):
            return ([k for k in ortak.KIMLIKLER if sonuc.get(f"kimlik-{k}")], [p for p in ortak.PAKETLER if sonuc.get(p)])
        durumlar = []
        for soluk in (False, True):
            durumlar += [
                ({"onceki": [], "xml": [], "soluk_da_degisir": soluk}, (["avukat"], ["hukuk-burosu"])),
                ({"onceki": [], "xml": ci, "soluk_da_degisir": soluk}, (["adliye"], ["adliye"])),
                ({"onceki": [], "xml": yeniden, "soluk_da_degisir": soluk}, (["adliye"], ["adliye"])),
                ({"onceki": onceki, "xml": yeniden, "soluk_da_degisir": soluk}, (["adliye"], ["adliye"])),
            ]
        durumlar.append(({"onceki": [], "xml": eski_bicim, "soluk_da_degisir": True}, (["adliye"], ["hukuk-burosu", "adliye"])))
        r = subprocess.run(["node", "-e", node], input=json.dumps([betik, ifadeler, [d for d, _ in durumlar]]),
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        for (d, b), sonuc in zip(durumlar, json.loads(r.stdout)):
            with self.subTest(onceki=d["onceki"], xml=len(d["xml"]), soluk_da_degisir=d["soluk_da_degisir"]):
                self.assertEqual(secili(sonuc), b)
                self.assertTrue(sonuc["tapu"] and sonuc["hafiza"] and sonuc["mask"])

    def test_baslangic_sayfasi_her_dilde_turkce(self):
        import ortak
        from unittest import mock
        for dil in ("tr", "en", "az"):
            with mock.patch.object(ortak, "dil", lambda d=dil: d):
                self.assertEqual(ortak.rehber_dosyasi(), ortak.KOK / "rehber" / "baslangic.html", dil)


if __name__ == "__main__":
    unittest.main()
