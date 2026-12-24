#!/usr/bin/env python3
"""Claude eklentisi: Law Firm paketinden Anthropic dizinine gönderilen `ArthurLegal-plugin/` klasörünü üretir.

Kaynak, depodaki güncel `ArthurLegal-Law-Firm-v*-Public-Release` paketidir. SYSTEM_PROMPT ana beceri olur
(`/arthurlegal:arthurlegal`), birleşik skill dosyalarındaki her `## /<alan>:<skill>` bölümü kendi becerisine ayrılır
(`/arthurlegal:<alan>-<skill>`), rehberler, profiller ve büro profili `references/` altına girer. Eklenti klasörü
elle düzenlenmez: paket değişince bu betik çalıştırılır ve çıktı commitlenir; elle yapılan değişiklik testte yakalanır.

Sürüm eklentinin kendi sayacıdır: üretilen içerik klasördekinden farklıysa betik son haneyi kendisi bir artırır (paketin
sürümünün gerisinde kalmaz). Kurulu kopyalar ve Claude dizini güncellemeyi sürümden anlar, aynı sürümle gelen değişiklik
avukata inmez. Paketin sürümünü artırmak gerekmez: SYSTEM_PROMPT değişmez, sürüm sınavı koşmaz. Hangi paketten
üretildiği README'de yazar.

    python yayin/eklenti_uret.py                        klasörü paketten yeniden üret (gerekirse sürümü artırır)
    python yayin/eklenti_uret.py --denetle              yalnız denetle: klasör paketten farklıysa 1 ile çık
    python yayin/eklenti_uret.py --denetle --taban REF  ayrıca: eklenti REF'tekinden farklıysa sürümü artmış mı

Eklenti, Claude dizinindeki Arthur MCP profiline (`/directory/mcp`) bağlanır. Tapu (`arthur-tapu`), UYAP
(`arthur-uyap`) ve ArthurMask masaüstü kurulumun yerel modülleridir: eklenti onları taşımaz, ana beceri kuruluysa
onlara yönlendirir (yerel kurulumun `arthurlegal_talimat` kurallarıyla aynı). Yalnız standart kütüphane.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

KOK = Path(__file__).resolve().parents[2]
CIKTI = "ArthurLegal-plugin"
AD = "arthurlegal"
MCP_URL = "https://arthurlegal-mcp.fly.dev/directory/mcp"
DEPO = "https://github.com/beerbottle90/ArthurLegal"
GIZLILIK = "https://github.com/beerbottle90/arthurlegal-mcp/blob/master/PRIVACY.md"
DESTEK_EPOSTA = "ertug@datsproject.io"
# Bağlayıcının dizin ilanının yazdığı yargı çevresi sayısı (LEI, doktrin ve sözleşme arşivi yargı çevresi değildir).
# tests/dizin_kaydi.json ile aynı kalır. Haftalık dizin denetimi (tests/dizin_denetimi.py) canlı uçtaki öneklerle
# karşılaştırır. 09.12.2026 (T099): ilandaki `pl_` araçları ve `nl_search_caselaw`, `nl_search_legislation` uçtan
# kalktı, kayıt 12'den 11'e indi; portaldaki ilan metni elle güncellenir (B7).
YARGI_CEVRESI = 11
# Eklentinin kendi metninin (README, plugin.json) yazdığı kapsam: Arthur'un iddiası (A177, 11.12.2026; 13.12.2026 T115
# ile ch, at ve nl döndü, 15.12.2026'da Bundestag DIP araçları kalktı; 24.12.2026 T112 ile uk döndü; canlı /directory/mcp önekleri de, fr, it, ch, at,
# nl, uk, tr, us ve echr). İlan B7 ile güncellenince YARGI_CEVRESI de buna göre değişir.
EKLENTI_KAPSAM_EN = "9 countries and the ECtHR"
EKLENTI_KAPSAM_UZUN_EN = ("Türkiye, Germany (case law), France, Italy, Switzerland, Austria, the Netherlands, the United Kingdom "
                          "and United States federal law, plus the European Court of Human Rights")
# Dizin profilinin araç sayısı ve tam uçta olup dizinde olmayan araçlar (arthurlegal-mcp server.py
# DIRECTORY_EXCLUDED_PREFIXES, DIRECTORY_EXCLUDED_TOOLS, build_directory). 09.12.2026 canlı: tam uç 160, dizin 134; T099
# 13 aracı kaldırır (147, 121), T101 `it_search_articles`'ı ekler: tam uç 148, dizin 122. Toplu dağıtım
# sonrası (T103, T105; arthurlegal-mcp#164): tam uç 102, dizin 76. A171 kapanışı ve v3.7.1 sonrası 12.12.2026
# canlı (arthurlegal-mcp gh-27a0f14): tam uç 73, dizin 47. T115 (ch_ 6, at_ 5, nl_ 4 araç) ve Bundestag DIP'in iki
# aracının kapanışı (arthurlegal-mcp#185) sonrası 15.12.2026: tam uç 90, dizin 60 (build_directory ile sayıldı).
# T112 (uk_ 5 araç; arthurlegal-mcp#222) sonrası 24.12.2026: tam uç 91, dizin 65.
DIZIN_ARAC = 65
DIZIN_DISI = "`tkgm_`, `hesap_`, `tr_resmi_gazete_ek_sayfa`, `al_masada_basla`, `al_masaya_yaz` ve `al_dosya`"

# Ana beceri Law Firm SYSTEM_PROMPT'undan üretilir; talimat tam uç (/mcp) için yazılmıştır. Eklenti dizin profiline
# bağlandığı için tam uca ait cümleler burada dizine göre değiştirilir. Her kalıp metinde birebir bulunmalıdır:
# talimat değişip kalıp tutmazsa üretim durur (dizinde olmayan aracı öğreten metin sessizce eklentiye girmesin).
DIZIN_UYARLAMALARI: List[Tuple[str, str]] = [
    ("`https://arthurlegal-mcp.fly.dev/mcp`, auth yok.",
     "`%s` (bu eklentinin bağlantısı, Claude dizin profili), auth yok, %d araç; tam uçtaki %s bu profilde yoktur."
     % (MCP_URL, DIZIN_ARAC, DIZIN_DISI)),
    (", `tkgm_` (tapu-kadastro), `hesap_`; ayrıca `status` ve Arthur Masası'nın `al_masasi`, `al_masada_basla`, "
     "`al_masaya_yaz` araçları (`al_dosya`'yı masa kendisi çağırır).",
     "; ayrıca `status` ve Arthur Masası'nın `al_masasi` aracı (dizinde masa cevabı sohbette kalır)."),
    ("`hesap_kalemleri` (işlem menüsü), `hesap_vekalet_ucreti`, `hesap_yargi_harci`, `hesap_faiz`, "
     "`hesap_iscilik_alacagi` kullanılır ve aracın tazelik satırı (kaynak Resmî Gazete tarih ve sayısı, son kontrol) "
     "cevaba aynen yazılır; durum `guncel` değilse toplam kesin sonuç gibi sunulmaz.",
     "hesap kartları (`hesap_` araçları) bu eklentinin bağlantısında yoktur: Arthur masaüstü kurulumu varsa yerel "
     "`arthurlegal-yerel` sunucusundaki `hesap_kalemleri` (işlem menüsü), `hesap_vekalet_ucreti`, "
     "`hesap_yargi_harci`, `hesap_faiz`, `hesap_iscilik_alacagi` kullanılır ve aracın tazelik satırı (kaynak Resmî "
     "Gazete tarih ve sayısı, son kontrol) cevaba aynen yazılır; durum `guncel` değilse toplam kesin sonuç gibi "
     "sunulmaz. Yerel sunucu yoksa toplam verilmez; `UYARI: veri çekilemedi, teyidiniz gerekli: "
     "https://www.barobirlik.org.tr/` (avukatlık ücreti) ya da `UYARI: veri çekilemedi, teyidiniz gerekli: "
     "https://www.resmigazete.gov.tr/` (harç, faiz, tavan) yazılır."),
    ("(hesap için önce `hesap_vekalet_ucreti`)",
     "(masaüstü kurulumunda hesap için önce yerel `hesap_vekalet_ucreti`)"),
    ("taranmış sayfa görüntü olarak döner ve tutar o görüntüden okunur.",
     "taranmış sayfa görüntü olarak döner ve tutar o görüntüden okunur. Bu araç yalnız masaüstü kurulumunun yerel "
     "sunucusundadır, bu eklentide yoktur: ekin bağlantısını ver, içeriğini yazma."),
    ("`tkgm_*` (Claude Desktop yerel kurulumunda aynı adlar öneksiz)",
     "`tkgm_*` (bu eklentinin bağlantısında yoktur; yalnız masaüstü kurulumunda, en baştaki eklenti farklarının 4. "
     "maddesine göre)"),
]


def dizine_uyarla(metin: str) -> str:
    for eski, yeni in DIZIN_UYARLAMALARI:
        if metin.count(eski) != 1:
            raise EklentiHata("dizin uyarlaması tutmadı (%d eşleşme): %s" % (metin.count(eski), eski[:70]))
        metin = metin.replace(eski, yeni)
    return metin

# Dizin, eklenti simgesini `.claude-plugin/icon.png` yolunda bekler; resmî manifest başvurusu `icon` alanının eklenti
# içindeki bir görselin yolu olmasını ister (code.claude.com/docs/en/plugins/manifest-reference, 03.12.2026 okundu).
# İkisi aynı dosyadır; `logo.png` önceki sürümlerle uyum için kalır.
SIMGE = ".claude-plugin/icon.png"

# Rehberlerde yalnız eklentiye ait yeniden yazımlar. Dizin, eklentinin bildirmediği bir sunucuyu eklemeyi anlatan metni
# ("Add custom connector", `claude mcp add`, bağlayıcı adresi) ve indirip çalıştırma talimatını reddeder. Paketlerde bu
# metinler kullanıcının kendi kurulumu için kalır; eklentide üçüncü taraf bağlantı yalnız "kullanıcıda zaten bağlıysa"
# anılır, adres ve kurulum adımı verilmez. Her kalıp (düzenli ifade, re.S) rehberde tam bir kez eşleşmelidir: rehber
# değişip kalıp tutmazsa üretim durur (eski metin sessizce eklentiye girmesin).
_BAGLIYSA = "yalnız kullanıcının Claude hesabında zaten bağlıysa kullanılır; eklenti bu bağlantıyı kurmaz ve adres vermez."
# Kendi bağlayıcımızın sunduğu kaynağın rehberi üç yolu sayar; claude.ai Projects yolu eklentide yoktur. 11.12.2026
# (T108, A171): İrlanda, doktrin ve sözleşme emsali rehberleri artık yalnız WebFetch yolunu anlatır, listeden çıktı.
# 15.12.2026: T115 ile dönen Avusturya ve Hollanda araçlarının rehberleri de aynı üç yolu sayar.
_KENDI_KAYNAK = ("de-eli-mcp", "at-ris-mcp", "nl-rechtspraak-mcp", "uk-legislation-mcp")
_PROJECTS_YOLU = (re.escape(", claude.ai Projelerinde KURULUM Adım 4'teki Arthur MCP bağlayıcısından."), ".")
REHBER_DIZIN_UYARLAMALARI: Dict[str, List[Tuple[str, str]]] = {
    "courtlistener-rehberi.md": [
        (r"> işletilir ve \*\*Anthropic connector dizininde\*\* listelidir\. Bu rehber MCP\n> kullanım prosedürünü "
         r"tanımlar\.",
         "> işletilir. Bu rehber CourtListener bağlantısının kullanım prosedürünü tanımlar (bağlantı için aşağıya bak)."),
        (r"## Bağlantı\n\n\*\*Claude Code:\*\*.*?Custom connector elle eklemeye gerek yok\.\n",
         "## Bağlantı\n\nCourtListener bağlantısı " + _BAGLIYSA + " Bağlı değilse ABD içtihadı için atıf üretme;\n"
         "`UYARI: veri çekilemedi, teyidiniz gerekli: https://www.courtlistener.com/` yaz.\n"),
        (r"\*Son güncelleme: 30\.08\.2026 — v1\.6\.1\.", "*Son güncelleme: 30.08.2026, v1.6.1."),
        (r"- CourtListener REST araç listesi için Free Law Wiki teyit edilir:\n  `https://wiki\.free\.law/[^`]*`\.",
         "- CourtListener araç listesi bağlı bağlantının kendisinden okunur."),
        (r" OAuth, Anthropic connector dizininde\.\*", "*"),
    ],
    "edgar-rehberi.md": [
        (r"## MCP connector olarak eklemek\n.*?istendiğinde değer katar\.\n\Z",
         "## MCP connector olarak eklemek\n\nBu kaynak eklentide yukarıdaki `WebFetch` prosedürüyle kullanılır; "
         "bağlayıcı gerekmez ve eklenti kurmaz.\n"),
    ],
    "switzerland-caselaw-rehberi.md": [
        (r"\*\*MCP endpoint: `https://mcp\.opencaselaw\.ch/sse`\*\*[^\n]*\n",
         "**Bağlantı:** OpenCaseLaw.ch MCP " + _BAGLIYSA + "\n"),
        (r"> ⚠️ \*\*REST/WebFetch yedeği YOK\.\*\*.*?Yalnızca `/sse` yaşıyor\.\n",
         "> ⚠️ **REST/WebFetch yedeği YOK.** OpenCaseLaw.ch'nin REST ucu yoktur; içtihat yalnız bağlantıdan gelir.\n"),
        (r"1\. \*\*Söyle:\*\* \"Arthur'un İsviçre araçlarına ulaşılamadı; ek kaynak olarak OpenCaseLaw\.ch connector'ı "
         r"eklenebilir:\n.*?auth: None\.\"\n",
         "1. **Söyle:** \"Arthur'un İsviçre araçlarına ulaşılamadı; OpenCaseLaw.ch bağlantısı da bu oturumda bağlı "
         "değil.\"\n"),
        (r"fedlex-connector MCP — İsviçre Mevzuatı \(hosted, kurulum kolay\)", "fedlex-connector MCP: İsviçre Mevzuatı (hosted)"),
        (r" \*\*Kurulum yok — sadece connector ekle\.\*\*", ""),
        (r"- \*\*Claude Code:\*\* `claude mcp add[^\n]*\n- \*\*Claude\.ai Projects:\*\*[^\n]*\n  \(auth yok\)\n",
         "- **Bağlantı:** fedlex-connector " + _BAGLIYSA + "\n"),
        (r"> \*\*Alternatif \(Claude Code, self-host\):\*\*.*?Python self-host\.\n>\n", ""),
    ],
    "arthur-mask-rehberi.md": [
        (r"1\. Doğrudan indirme bağlantısı.*?Bağlantı her sürümde aynıdır\.\n",
         "1. ArthurMask, Arthur kurulumuyla gelir; kurulum dosyası resmî sürüm sayfasındadır:\n"
         "   https://github.com/beerbottle90/ArthurLegal/releases/tag/arthur-mask\n"),
    ],
    # Lisans dosyası: dizinin taraması kurulum dosyası adını da bulabilir; eklentide yalnız sürüm sayfası kalır.
    "ATTRIBUTION.md": [
        (r"eklenen `ArthurMask-Kurulum\.exe` kurulum\ndosyasıyla dağıtılan", "eklenen kurulum\ndosyasıyla dağıtılan"),
    ],
}
for _ad in _KENDI_KAYNAK:
    REHBER_DIZIN_UYARLAMALARI.setdefault(_ad + "-rehberi.md", []).append(_PROJECTS_YOLU)


def rehberi_dizine_uyarla(ad: str, metin: str) -> str:
    for kalip, yeni in REHBER_DIZIN_UYARLAMALARI.get(ad, []):
        bulunan = len(re.findall(kalip, metin, flags=re.S))
        if bulunan != 1:
            raise EklentiHata("%s: rehber uyarlaması tutmadı (%d eşleşme): %s" % (ad, bulunan, kalip[:70]))
        metin = re.sub(kalip, lambda _m: yeni, metin, flags=re.S)
    return metin


PAKET = re.compile(r"^ArthurLegal-Law-Firm-v(\d+\.\d+\.\d+)-Public-Release$")
SURUM = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
BOLUM = re.compile(r"(?m)^## /([a-z0-9-]+):([a-z0-9-]+)\n")
KOMUT = re.compile(r"/([a-z]+(?:-[a-z]+)*):([a-z0-9]+(?:-[a-z0-9]+)*)")
ONBILGI = re.compile(r"\A\s*---\n(.*?)\n---\n", re.S)
REHBER = re.compile(r"(?<![\w/$}])(?:knowledge/)?references/([\w.-]+\.md)")
IKILI = {".png"}

# Kullanıcının makinesindeki bir API anahtarını okuyup dış bir hizmete gönderen rehber eklentiye girmez (dizin bunu
# "credential leaving the machine" diye bekletir); Projects paketinde kalabilirler. Rehbere yapılan atıf, varsa aynı
# işi anahtarsız yapan rehbere döner, yoksa rehberin eklentide olmadığı yazılır. Anahtarı anan satırlar da düşer.
ANAHTARLI_REHBER = {
    "us-legislation-rehberi.md": None,
}
KIMLIK = re.compile(r"\b[A-Z][A-Z0-9]*_(?:API_KEY|TOKEN|SECRET)\b")
SERBEST_KIMLIK = {"EMBEDDINGS_API_KEY", "OPENALEX_API_KEY"}   # sunucu tarafı ya da isteğe bağlı; kullanıcıdan istenmez


class EklentiHata(Exception):
    pass


def paket_dizini(kok: Path = KOK) -> Tuple[Path, str]:
    bulunan = [(p, m.group(1)) for p in kok.iterdir() if p.is_dir() for m in [PAKET.match(p.name)] if m]
    if len(bulunan) != 1:
        raise EklentiHata("depoda tek bir güncel Law Firm paketi bekleniyordu, bulunan: %d" % len(bulunan))
    return bulunan[0]


def _oku(yol: Path) -> str:
    return yol.read_text(encoding="utf-8").lstrip("﻿").replace("\r\n", "\n")


def becerilere_ayir(knowledge: Path) -> Tuple[List[Tuple[str, str, str]], Dict[str, str]]:
    """(alan, skill, bölüm metni) listesi ve alan başına ortak not (skill dosyasının içindekilerden sonraki kısmı)."""
    beceriler, notlar = [], {}
    for dosya in sorted((knowledge / "skills").glob("*__skills.md")):
        alan = dosya.name.split("__")[0]
        parcalar = BOLUM.split(_oku(dosya))
        on = parcalar[0].split("\n---\n", 1)
        notlar[alan] = on[1].strip().strip("-").strip() if len(on) == 2 else ""
        for i in range(1, len(parcalar), 3):
            if parcalar[i] != alan:
                raise EklentiHata("%s içinde başka alanın bölümü: /%s:%s" % (dosya.name, parcalar[i], parcalar[i + 1]))
            govde = re.sub(r"\n-{3,}\s*\Z", "", parcalar[i + 2].rstrip())
            beceriler.append((alan, parcalar[i + 1], govde.strip() + "\n"))
    return beceriler, notlar


def anahtarsiz(metin: str) -> str:
    """Anahtarlı rehberlere atfı yönlendirir, kullanıcı anahtarını anan satırları atar."""
    for rehber, yerine in ANAHTARLI_REHBER.items():
        kalip = re.compile(r"(?:\$\{CLAUDE_PLUGIN_ROOT\}/|knowledge/)?(?:references/)?" + re.escape(rehber))
        metin = kalip.sub(yerine or (rehber + " (bu eklentide yok: kullanıcı API anahtarı ister)"), metin)
    return "\n".join(s for s in metin.split("\n")
                     if not (set(KIMLIK.findall(s)) - SERBEST_KIMLIK))


def _komutlar(metin: str, adlar: set) -> str:
    def degistir(m: re.Match) -> str:
        yeni = "%s-%s" % (m.group(1), m.group(2))
        return "/%s:%s" % (AD, yeni) if yeni in adlar else m.group(0)
    return KOMUT.sub(degistir, metin)


def beceri_metni(metin: str, adlar: set, rehberler: set) -> str:
    """Beceri gövdesi: komutlar eklenti adına, knowledge yolları eklenti köküne (Claude Code gövdede çözer)."""
    metin = _komutlar(anahtarsiz(metin), adlar)
    metin = metin.replace("knowledge/firm-profile.md", "${CLAUDE_PLUGIN_ROOT}/references/firm-profile.md")
    metin = metin.replace("knowledge/profiles/", "${CLAUDE_PLUGIN_ROOT}/references/profiles/")
    return REHBER.sub(lambda m: "${CLAUDE_PLUGIN_ROOT}/references/" + m.group(1) if m.group(1) in rehberler
                      else m.group(0), metin)


def rehber_metni(metin: str, adlar: set) -> str:
    """Rehberler düz dosyadır, gövdede değişken çözülmez: yollar eklenti köküne göre kalır."""
    metin = _komutlar(anahtarsiz(metin), adlar)
    # Pakette rehberler knowledge/references/, profiller knowledge/profiles/ altındadır; eklentide profiller
    # references/profiles/ altına girer. Rehberden profile giden göreli bağlantı buna göre düzeltilir.
    return (metin.replace("knowledge/references/", "references/").replace("knowledge/profiles/", "references/profiles/")
            .replace("knowledge/firm-profile.md", "references/firm-profile.md").replace("](../profiles/", "](profiles/"))


ANA_ACIKLAMA = (
    "Arthur'un çalışma kuralları: Türk hukuku odaklı hukuk bürosu asistanının yazım biçimi, e-postaya hazır "
    "çıktı iskeleti, kanun maddesi ve karar künyesi doğrulama kapıları, canlı veri çekilemediğinde UYARI satırı, "
    "16 pratik alanın beceri haritası ve Tapu, UYAP, ArthurMask yönlendirmesi. Türk hukukuyla ilgili her soruda ve "
    "/arthurlegal: becerilerinden biri çalışmadan önce yüklenir. Working rules of the Arthur legal assistant "
    "(Turkish law first); load before any legal task or any other /arthurlegal: skill."
)


def ana_beceri(sistem: str, surum: str, adlar: set, rehberler: set) -> str:
    govde = sistem.split("\n---\n", 1)[1] if "\n---\n" in sistem else sistem
    on = f"""---
name: {AD}
description: >-
  {ANA_ACIKLAMA}
---

# Arthur: çalışma kuralları (Claude eklentisi, Law Firm paketi {surum})

Aşağıdaki metin Arthur Law Firm paketinin sistem talimatıdır; bu eklentide her hukuki işte eksiksiz uygulanır.
Talimat claude.ai Project için yazıldığından bu eklentideki farklar şunlardır:

1. Metinde "knowledge" diye geçen dosyalar bu eklentidedir: birleşik skill dosyalarının her bölümü ayrı bir
   beceridir ve `/{AD}:<alan>-<skill>` adıyla çağrılır (ör. `/{AD}:commercial-legal-nda-review`); rehberler
   `${{CLAUDE_PLUGIN_ROOT}}/references/`, pratik profilleri `${{CLAUDE_PLUGIN_ROOT}}/references/profiles/`, büro profili
   `${{CLAUDE_PLUGIN_ROOT}}/references/firm-profile.md` dosyasındadır. Okumadığın dosyanın içeriğini varsayma.
2. Metinde geçen `~/.claude/plugins/config/...` yolları bu eklentide yoktur; büro bilgisi büro profilindedir. Profil
   doldurulmamışsa varsayım yapma, eksik bilgiyi kullanıcıya sor.
3. Araştırma araçları (`tr_`, `de_`, `it_`, `us_` ... önekli) ve `status` eklentinin Arthur MCP bağlantısından
   gelir ({MCP_URL}). Bu bağlantı Claude dizin profilidir ({DIZIN_ARAC} araç); şu araçlar burada yoktur:
   {DIZIN_DISI}. Arthur masaüstü kurulumu varsa araştırma araçları da bunlar da yerel
   `arthurlegal-yerel` sunucusundan gelir; o durumda yerel sunucudakini kullan. Yerel sunucu yoksa aşağıdaki
   metinde bu araçlar geçse de onları çağırma; o işte veri çekilemediği için UYARI satırı yazılır.
4. Tapu, parsel ve harç işlerinde Arthur kurulumunun yerel `arthur-tapu` araçlarını kullan (`parsel_sorgula`,
   `konumdan_parsel`, `yer_bul`); sohbetteki ilk canlı çağrının onay kartını olduğu gibi göster. `tkgm_` önekli uzak
   araçlar bu eklentide yoktur ve kullanılmaz. `arthur-tapu` kurulu değilse taşınmaz ya da parsel bilgisini uydurma;
   `UYARI: veri çekilemedi, teyidiniz gerekli: https://parselsorgu.tkgm.gov.tr/` yaz.
5. UYAP işleri yalnız Arthur kurulumunun yerel `arthur-uyap` köprüsüyle yapılır (salt okunur, esas numaraları
   etiketli); kuruluysa onun kendi talimatı geçerlidir: son gün hesaplanmaz ve sana gün gelmez. Kurulu değilse UYAP
   verisi uydurulmaz; `UYARI: veri çekilemedi, teyidiniz gerekli: https://avukat.uyap.gov.tr/` yazılır.
6. ArthurMask için aşağıdaki kurallar geçerlidir; müvekkil belgesi sohbete doğrudan yapıştırılmışsa kullanıcıyı
   ArthurMask'e yönlendir.

---

"""
    return on + beceri_metni(dizine_uyarla(govde.strip()), adlar, rehberler) + "\n"


def beceri_dosyasi(alan: str, skill: str, govde: str, alan_notu: str, adlar: set, rehberler: set) -> str:
    m = ONBILGI.match(govde)
    if not m:
        raise EklentiHata("/%s:%s bölümünde ön bilgi (---) yok" % (alan, skill))
    onbilgi = re.sub(r"(?m)^name:.*$", "name: %s-%s" % (alan, skill), m.group(1), count=1)
    metin = "---\n%s\n---\n\n%s" % (onbilgi, govde[m.end():].strip())
    if alan_notu:
        metin += "\n\n---\n\n" + alan_notu
    return beceri_metni(metin, adlar, rehberler).rstrip() + "\n"


def readme(surum: str, paket_surumu: str, beceri_sayisi: int, rehber_sayisi: int, alanlar: List[str]) -> str:
    alan_listesi = ", ".join("`%s`" % a for a in alanlar)
    return f"""# Arthur for Claude

Arthur is a Turkish-law-first legal assistant for law firms. This plugin brings its working rules and
{beceri_sayisi} practice skills to Claude: contracts and NDAs, corporate and M&A, employment, KVKK and privacy,
regulatory, intellectual property, litigation and petitions, tax, administrative law, criminal defense, energy and
finance, expert opinions, contract drafting and law firm operations. Statutes and decisions are quoted from the official
text through Arthur MCP, which covers {EKLENTI_KAPSAM_UZUN_EN}.

Plugin version {surum}, built from the Arthur Law Firm package {paket_surumu}. Source: [{DEPO}]({DEPO}).

## What it contains

- **`/{AD}:{AD}`**: the working rules: output format, citation and statute-verification gates, and the `UYARI` line
  that replaces any fact a live source could not return. Claude loads it before any legal task.
- **{beceri_sayisi} practice skills**, called as `/{AD}:<area>-<skill>`, for example
  `/{AD}:commercial-legal-nda-review` or `/{AD}:tax-legal-gib-ozelge-request`. Areas: {alan_listesi}.
- **`references/`**: {rehber_sayisi} guides, practice profiles and a firm profile template that the skills read.
- **One connector: Arthur MCP** (`{MCP_URL}`), read-only legal research with no account.

## What it runs and sends

The plugin contains no scripts, hooks or programs; it is Markdown, the plugin icon and one connector declaration. Its only
network connection is Arthur MCP: when Claude calls one of its tools, the tool name and its arguments (search words,
statute and article numbers, decision identifiers) go to that server, which queries the official sources and returns
the result. Interactive views (article card, decision list, the Arthur desk) load the MCP Apps client library from
unpkg.com. What the server stores and for how long is in its [privacy policy]({GIZLILIK}). Do not put client names or
other confidential facts into requests; mask documents on your own computer first with ArthurMask.

Some skills also ask Claude to use tools the user already has, through Claude and with the user's own permissions; the
plugin installs none of them and sends nothing to them by itself:

- **Claude's web search and web fetch**, for official public sources such as EUR-Lex, legislation.gov.uk, HUDOC, KAP
  and GovInfo (search words and document identifiers).
- **Connectors the user has added**, when they are connected: CourtListener and TR Legal MCP for case law; document
  stores such as Google Drive, Box or iManage; Slack for posting a report the user asked for; DocuSign for sending a
  document for signature after the user approves it.
- **The local Arthur modules** described below (`arthur-tapu`, `arthur-uyap`, ArthurMask), which run on the
  user's computer.

## Desktop modules (not part of this plugin)

ArthurTapu (land registry), UYAP Dashboard (a read-only bridge to the lawyer's own UYAP account), ArthurMask and
Arthur Hafıza run on the lawyer's computer and come with the Arthur installer ([download]({DEPO}#download)).
When they are installed, the `{AD}` skill sends land-registry work to `arthur-tapu` and UYAP work to `arthur-uyap`;
when they are not, it says the data could not be retrieved instead of guessing.

## A lawyer stays in charge

Every output is a draft for review by a qualified lawyer and is marked as such. Arthur does not give legal advice,
does not file anything and does not write to UYAP.

## License and support

[LICENSE](LICENSE) (ArthurLegal Proprietary Non-Commercial License). Parts derived from Anthropic's claude-for-legal
are under Apache 2.0: [LICENSE-APACHE-2.0-THIRD-PARTY.txt](LICENSE-APACHE-2.0-THIRD-PARTY.txt),
[ATTRIBUTION.md](ATTRIBUTION.md). Support: [GitHub issues]({DEPO}/issues) or {DESTEK_EPOSTA}.

## Türkçe

Arthur, Türk hukuku odaklı hukuk bürosu asistanıdır. Bu eklenti çalışma kurallarını ve {beceri_sayisi} beceriyi
Claude'a ekler; mevzuat ve kararlar Arthur MCP üzerinden resmî metinden alıntılanır. Tapu, UYAP Dashboard,
ArthurMask ve Arthur Hafıza bilgisayarınızdaki Arthur kurulumuyla gelir ([indir]({DEPO}#indir)); kuruluysa eklenti
onlara yönlendirir. Çıktılar avukat incelemesi öncesi taslaktır.
"""


def _simge_png() -> bytes:
    yol = KOK / "ArthurLegal-setup" / "varlik" / "simge.py"
    spec = importlib.util.spec_from_file_location("al_simge", yol)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul.simge_png(512)


def _sayi(surum: str) -> Tuple[int, int, int]:
    m = SURUM.match(surum)
    if not m:
        raise EklentiHata("sürüm üç sayı olmalı (ör. 1.12.5): %r" % surum)
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def yeni_surum(eski: str, paket_surumu: str) -> str:
    """İçerik değişince eklenti sürümü bir artar; paketin sürümünün gerisinde kalmaz."""
    a, b, c = _sayi(eski)
    return max("%d.%d.%d" % (a, b, c + 1), paket_surumu, key=_sayi)


def mevcut_surum(kok: Path = KOK) -> Optional[str]:
    """Depodaki eklenti klasörünün sürümü; klasör yoksa None."""
    yol = kok / CIKTI / ".claude-plugin" / "plugin.json"
    return json.loads(yol.read_text(encoding="utf-8"))["version"] if yol.exists() else None


def uret(kok: Path = KOK, surum: Optional[str] = None) -> Dict[str, bytes]:
    """Eklenti klasörünün tamamı: göreli yol -> içerik. Sürüm verilmezse klasördeki (yoksa paketin) sürümü."""
    paket, paket_surumu = paket_dizini(kok)
    surum = surum or mevcut_surum(kok) or paket_surumu
    knowledge = paket / "knowledge"
    beceriler, notlar = becerilere_ayir(knowledge)
    adlar = {"%s-%s" % (a, s) for a, s, _ in beceriler}
    if len(adlar) != len(beceriler):
        raise EklentiHata("aynı adlı iki beceri var")
    rehberler = {p.name for p in (knowledge / "references").glob("*.md")} - set(ANAHTARLI_REHBER)

    dosyalar: Dict[str, str] = {}
    dosyalar["skills/%s/SKILL.md" % AD] = ana_beceri(_oku(paket / "SYSTEM_PROMPT.md"), paket_surumu, adlar, rehberler)
    for alan, skill, govde in beceriler:
        dosyalar["skills/%s-%s/SKILL.md" % (alan, skill)] = beceri_dosyasi(
            alan, skill, govde, notlar.get(alan, ""), adlar, rehberler)
    for p in sorted((knowledge / "references").glob("*.md")):
        if p.name in rehberler:
            dosyalar["references/" + p.name] = rehber_metni(rehberi_dizine_uyarla(p.name, _oku(p)), adlar)
    for p in sorted((knowledge / "profiles").glob("*.md")):
        dosyalar["references/profiles/" + p.name] = rehber_metni(_oku(p), adlar)
    dosyalar["references/firm-profile.md"] = rehber_metni(_oku(knowledge / "firm-profile.md"), adlar)

    manifest = {
        "name": AD,
        "displayName": "Arthur",
        "version": surum,
        "description": ("Turkish-law-first legal assistant for law firms: %d practice skills with citations checked "
                        "against the official text through Arthur MCP (%s)."
                        % (len(beceriler), EKLENTI_KAPSAM_EN)),
        "author": {"name": "Arthur", "url": DEPO},
        "homepage": DEPO + "/tree/main/" + CIKTI,
        "repository": DEPO,
        "keywords": ["legal", "law-firm", "turkish-law", "citations", "kvkk", "contracts"],
        "icon": "./" + SIMGE,
        "documentationUrl": DEPO + "/tree/main/" + CIKTI + "#readme",
        "supportUrl": DEPO + "/issues",
        "privacyPolicyUrl": GIZLILIK,
    }
    dosyalar[".claude-plugin/plugin.json"] = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    dosyalar[".mcp.json"] = json.dumps({"mcpServers": {AD: {"type": "http", "url": MCP_URL}}}, indent=2) + "\n"
    dosyalar["README.md"] = readme(surum, paket_surumu, len(beceriler), len(rehberler) + 11, sorted(notlar))
    dosyalar["LICENSE"] = _oku(kok / "LICENSE")
    dosyalar["LICENSE-APACHE-2.0-THIRD-PARTY.txt"] = _oku(paket / "LICENSE-APACHE-2.0-THIRD-PARTY.txt")
    dosyalar["ATTRIBUTION.md"] = rehberi_dizine_uyarla("ATTRIBUTION.md", _oku(paket / "ATTRIBUTION.md"))

    cikti = {yol: metin.encode("utf-8") for yol, metin in dosyalar.items()}
    simge = _simge_png()
    cikti["logo.png"] = simge
    cikti[SIMGE] = simge
    return cikti


def _normal(yol: str, veri: bytes) -> bytes:
    return veri if Path(yol).suffix in IKILI else veri.replace(b"\r\n", b"\n")


def _farklar(hedef: Path, beklenen: Dict[str, bytes]) -> List[str]:
    sorunlar = []
    mevcut = {p.relative_to(hedef).as_posix() for p in hedef.rglob("*") if p.is_file()} if hedef.exists() else set()
    for yol in sorted(set(beklenen) - mevcut):
        sorunlar.append("eksik: %s/%s" % (CIKTI, yol))
    for yol in sorted(mevcut - set(beklenen)):
        sorunlar.append("fazla: %s/%s" % (CIKTI, yol))
    for yol in sorted(set(beklenen) & mevcut):
        if _normal(yol, (hedef / yol).read_bytes()) != _normal(yol, beklenen[yol]):
            sorunlar.append("paketten farklı: %s/%s" % (CIKTI, yol))
    return sorunlar


def denetle(kok: Path = KOK) -> List[str]:
    return _farklar(kok / CIKTI, uret(kok))


def surum_denetle(taban: str, kok: Path = KOK) -> List[str]:
    """Eklenti `taban` commit'indekinden farklıysa sürümü de artmış olmalı: kurulu kopyalar ve Claude dizini
    güncellemeyi sürümden anlar, aynı sürümle gelen değişiklik avukatın bilgisayarına inmez."""
    def git(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(kok), *args], capture_output=True)

    if git("rev-parse", "--verify", "--quiet", taban + "^{commit}").returncode:
        raise EklentiHata("taban commit okunamadı: %s" % taban)
    eski = git("show", "%s:%s/.claude-plugin/plugin.json" % (taban, CIKTI))
    if eski.returncode:
        return []   # tabanda eklenti yok: ilk sürüm
    fark = git("diff", "--quiet", taban, "--", CIKTI).returncode
    if fark not in (0, 1):
        raise EklentiHata("git diff çalışmadı: %s" % taban)
    if fark == 0 and not git("ls-files", "--others", "--exclude-standard", "--", CIKTI).stdout.strip():
        return []
    e, y = json.loads(eski.stdout)["version"], mevcut_surum(kok)
    if y is None or _sayi(y) <= _sayi(e):
        return ["eklenti %s'e göre değişti ama sürümü artmadı (%s → %s); "
                "`python ArthurLegal-setup/yayin/eklenti_uret.py` sürümü kendisi artırır" % (taban[:12], e, y)]
    return []


def yaz(kok: Path = KOK) -> Tuple[int, str]:
    """Klasörü paketten yeniden üretir; içerik değiştiyse sürümü bir artırır. (dosya sayısı, sürüm) döner."""
    hedef = kok / CIKTI
    dosyalar = uret(kok)
    eski = mevcut_surum(kok)
    if eski and _farklar(hedef, dosyalar):
        dosyalar = uret(kok, yeni_surum(eski, paket_dizini(kok)[1]))
    if hedef.exists():
        shutil.rmtree(hedef)
    for yol, veri in dosyalar.items():
        dosya = hedef / yol
        dosya.parent.mkdir(parents=True, exist_ok=True)
        dosya.write_bytes(veri)
    return len(dosyalar), json.loads(dosyalar[".claude-plugin/plugin.json"])["version"]


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")   # Windows konsolu (cp1254) Türkçe dışı işaretleri yazamaz
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--denetle", action="store_true", help="yalnız denetle, yazma")
    ap.add_argument("--taban", metavar="REF", help="--denetle ile: eklenti bu commit'tekinden farklıysa sürümü artmış mı")
    a = ap.parse_args(argv)
    try:
        if a.denetle:
            sorunlar = denetle() + (surum_denetle(a.taban) if a.taban else [])
            for s in sorunlar:
                print(s)
            print("eklenti: " + ("paketle aynı, sürüm %s" % mevcut_surum() if not sorunlar
                                 else "%d sorun" % len(sorunlar)))
            return 1 if sorunlar else 0
        sayi, surum = yaz()
        print("yazılan dosya: %d (%s/), sürüm %s" % (sayi, CIKTI, surum))
        return 0
    except EklentiHata as e:
        print("hata: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
