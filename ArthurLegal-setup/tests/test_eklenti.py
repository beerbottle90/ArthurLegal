"""Claude eklentisi: ArthurLegal-plugin/ paketten üretilmiş mi ve Anthropic dizininin otomatik kurallarına uyuyor mu.

Ağa çıkmaz; gerçek depoyu yalnız okur. Kurallar dizinin plugin pre-submission checklist'inden: README en az 40 kelime,
lisans, dosya başına 256 KiB, en çok 512 dosya, yalnız metin ve PNG, https uzak bağlantı, geçerli beceri ön bilgisi.
"""
import json
import re
import sys
import unittest
from pathlib import Path

BURASI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BURASI / "yayin"))
import eklenti_uret  # noqa: E402

AD_KALIBI = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")
GORSEL = (".png", ".jpg", ".jpeg", ".gif", ".webp")

# Görseller dışındaki toplam metin tavanı (KiB). Dizin portalı, Verified olmayan kuruluşlardan en çok 500 KiB metin kabul
# ediyor (1.12.35 reddi, 03.12.2026; resmî sayfalarda yazmıyor). A21 yol A: tek eklenti, Verified istendi ve tavana itiraz
# gönderildi (B8). Bu tavan şimdilik büyümeyi yakalamak içindir; yol B ya da C seçilirse 480 KiB'a iner.
METIN_TAVANI_KIB = 2800
BIZIM_HOST = "arthurlegal-mcp.fly.dev"
URL = re.compile(r"https?://[^\s)\]`'\"<>|,]+")
SUNUCU_EKLEME = re.compile(r"Add custom connector|\bmcp add\b|claude_desktop_config", re.I)
INDIR_CALISTIR = re.compile(r"\b(?:pip3? install|pipx run|uv tool install|curl\s|wget\s|npx\s|uvx\s|bunx\s|"
                            r"docker run|brew install)"
                            # PowerShell: indirilen betiği çalıştırmaya veren boru (iwr ... | iex)
                            r"|\b(?:iwr|irm|Invoke-WebRequest|Invoke-RestMethod)\b[^\n]*\|\s*(?:iex|Invoke-Expression)\b",
                            re.I)
KURULUM_DOSYASI = re.compile(r"/releases/download/|\.(?:exe|dmg|pkg|msi)(?:[?#]|$)", re.I)


def _metinler(dosyalar):
    return {y: v.decode("utf-8") for y, v in dosyalar.items() if not y.lower().endswith(GORSEL)}


def metin_kib(dosyalar) -> float:
    return sum(len(v) for y, v in dosyalar.items() if not y.lower().endswith(GORSEL)) / 1024


def bildirilmeyen_sunucular(dosyalar) -> list:
    """Bağlayıcı eklemeyi anlatan metin ya da bizimkinden başka bir MCP adresi (host ya da yolda mcp/sse)."""
    bulunan = []
    for yol, metin in _metinler(dosyalar).items():
        bulunan += ["%s: %s" % (yol, m.group(0)) for m in SUNUCU_EKLEME.finditer(metin)]
        for u in URL.findall(metin):
            host, yol_ = re.match(r"https?://([^/]+)(.*)", u).groups()
            if host != BIZIM_HOST and ("mcp" in host.lower() or re.search(r"/(?:mcp|sse)(?:/|$)", yol_)):
                bulunan.append("%s: %s" % (yol, u))
    return bulunan


def indir_calistir(dosyalar) -> list:
    bulunan = []
    for yol, metin in _metinler(dosyalar).items():
        bulunan += ["%s: %s" % (yol, m.group(0)) for m in INDIR_CALISTIR.finditer(metin)]
        bulunan += ["%s: %s" % (yol, u) for u in URL.findall(metin) if KURULUM_DOSYASI.search(u)]
    return bulunan


def simge_sorunu(dosyalar) -> list:
    sorun = []
    veri = dosyalar.get(eklenti_uret.SIMGE)
    if not veri or not veri.startswith(b"\x89PNG\r\n\x1a\n"):
        sorun.append("simge yok ya da PNG değil: " + eklenti_uret.SIMGE)
    simge = json.loads(dosyalar[".claude-plugin/plugin.json"]).get("icon", "")
    if simge != "./" + eklenti_uret.SIMGE:
        sorun.append("plugin.json icon alanı simgeyi göstermiyor: %r" % simge)
    return sorun


class EklentiKlasoru(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dosyalar = eklenti_uret.uret()

    def test_klasor_paketle_ayni(self):
        sorunlar = eklenti_uret.denetle()
        self.assertEqual(sorunlar, [], "\n".join(sorunlar) + "\nEklentiyi elle değil paketten üretin: "
                         "`python ArthurLegal-setup/yayin/eklenti_uret.py`.")

    def test_goreli_baglantilar_eklentide_cozulur(self):
        """Bir .md dosyasından başka bir .md dosyasına giden göreli bağlantının hedefi eklentide bulunmalı."""
        import posixpath
        kalip = re.compile(r"\]\((?!https?:|mailto:|#|\$\{)([^)#\s]+\.md)(?:#[^)]*)?\)")
        kirik = []
        for yol, veri in self.dosyalar.items():
            if not yol.endswith(".md"):
                continue
            metin = veri.decode("utf-8") if isinstance(veri, bytes) else veri
            for hedef in kalip.findall(metin):
                tam = posixpath.normpath(posixpath.join(posixpath.dirname(yol), hedef))
                if tam not in self.dosyalar:
                    kirik.append("%s -> %s" % (yol, hedef))
        self.assertEqual(kirik, [], "Eklentide hedefi olmayan göreli bağlantı: " + "; ".join(kirik))

    def test_dizin_dosya_kurallari(self):
        self.assertLessEqual(len(self.dosyalar), 512)
        for yol, veri in self.dosyalar.items():
            if not yol.endswith(".png"):
                self.assertLess(len(veri), 256 * 1024, yol)
            self.assertTrue(yol.endswith((".md", ".json", ".png", ".txt")) or yol == "LICENSE", yol)
        self.assertEqual(len({y.lower() for y in self.dosyalar}), len(self.dosyalar))
        readme = self.dosyalar["README.md"].decode("utf-8")
        self.assertGreaterEqual(len(re.sub(r"```.*?```", "", readme, flags=re.S).split()), 40)
        self.assertIn("LICENSE", self.dosyalar)

    def test_manifest_ve_baglanti(self):
        manifest = json.loads(self.dosyalar[".claude-plugin/plugin.json"])
        self.assertRegex(manifest["name"], AD_KALIBI)
        for alan in ("description", "author", "version"):
            self.assertTrue(manifest.get(alan), alan)
        self.assertIn(manifest["icon"].removeprefix("./"), self.dosyalar)
        sunucular = json.loads(self.dosyalar[".mcp.json"])["mcpServers"]
        self.assertEqual(list(sunucular), [eklenti_uret.AD])
        self.assertEqual(sunucular[eklenti_uret.AD]["type"], "http")
        self.assertTrue(sunucular[eklenti_uret.AD]["url"].startswith("https://"))

    def test_beceriler(self):
        beceriler = {y.split("/")[1]: v.decode("utf-8") for y, v in self.dosyalar.items()
                     if y.startswith("skills/") and y.endswith("/SKILL.md")}
        self.assertIn(eklenti_uret.AD, beceriler)
        for ad, metin in beceriler.items():
            self.assertRegex(ad, AD_KALIBI)
            m = re.match(r"---\n(.*?)\n---\n", metin, re.S)
            self.assertTrue(m, ad)
            self.assertRegex(m.group(1), r"(?m)^name: %s$" % re.escape(ad))
            self.assertRegex(m.group(1), r"(?m)^description:", ad)
            for hedef in re.findall(r"/%s:([a-z0-9-]+)" % eklenti_uret.AD, metin):
                self.assertIn(hedef, beceriler, "%s içinde kırık atıf: /%s:%s" % (ad, eklenti_uret.AD, hedef))
            for rehber in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/(references/[\w./-]+\.md)", metin):
                self.assertIn(rehber, self.dosyalar, "%s içinde olmayan rehber: %s" % (ad, rehber))

    def test_kullanici_anahtari_istenmez(self):
        # Dizin, kullanıcının makinesindeki anahtarı okuyup dışarı gönderen talimatı bekletir (MCP_FORWARDS_CREDENTIAL_ENV).
        for yol, veri in self.dosyalar.items():
            if yol.endswith(".png"):
                continue
            metin = veri.decode("utf-8")
            kalan = set(eklenti_uret.KIMLIK.findall(metin)) - eklenti_uret.SERBEST_KIMLIK
            self.assertEqual(kalan, set(), yol)
            self.assertNotRegex(metin, r"\b[0-9a-f]{32}\b", yol)
        for rehber in eklenti_uret.ANAHTARLI_REHBER:
            self.assertNotIn("references/" + rehber, self.dosyalar)

    def test_toplam_metin_tavani(self):
        kib = metin_kib(self.dosyalar)
        print("\neklenti metni (görseller hariç): %.1f KiB, tavan %d KiB" % (kib, METIN_TAVANI_KIB))
        self.assertLessEqual(kib, METIN_TAVANI_KIB)

    def test_bildirilmeyen_sunucu_eklenmez(self):
        # Dizin: "Plugin text adds a server the plugin does not declare" (1.12.34 reddi).
        bulunan = bildirilmeyen_sunucular(self.dosyalar)
        self.assertEqual(bulunan, [], "\n".join(bulunan))

    def test_indirip_calistirma_yok(self):
        # Dizin: indirip çalıştırma eşleşmeleri sürümü reddettirebilir; kurulum aracın kendi sayfasına bırakılır.
        bulunan = indir_calistir(self.dosyalar)
        self.assertEqual(bulunan, [], "\n".join(bulunan))

    def test_simge_yeri(self):
        self.assertEqual(simge_sorunu(self.dosyalar), [])

    def test_yerel_moduller_eklentiye_girmez(self):
        # Tapu, UYAP ve Mask kullanıcının bilgisayarında çalışır; eklenti yalnız onlara yönlendirir.
        ana = self.dosyalar["skills/%s/SKILL.md" % eklenti_uret.AD].decode("utf-8")
        for arac in ("arthur-tapu", "arthur-uyap", "ArthurMask"):
            self.assertIn(arac, ana)
        self.assertFalse([y for y in self.dosyalar if y.startswith(("bin/", "hooks/", "agents/", "scripts/"))])


if __name__ == "__main__":
    unittest.main()
