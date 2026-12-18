"""Arthur arayüzü (MCP Apps): görünümleri birleştirir, masa aracını tanımlar.

Uzak uç (arthurlegal-mcp) ve yerel AL sunucusu (arthurlegal-yerel) aynı modülü kullanır; ikisi de
yalnız standart kütüphaneyle çalışır.

    from al_arayuz import kaynaklar, arac_meta, masa_araci, masa_cevabi

- ``kaynaklar()``: her ``ui://`` görünümü, MCP ``resources/list`` ve ``resources/read`` için.
- ``arac_meta(ad)``: aracın ``_meta``'sı. Masanın iç araçları dışında her araç masayı açar: Claude masada çalışırken
  her adım masada canlı görünür; masa açılmamış sohbette aynı görünüm kart ya da tek satırlık adım şerididir.
  ``kart_meta(ad)``: eski kart eşlemesi (yalnız madde ve içtihat), Claude dizini profili için.
- ``masa_araci()``: ``al_masasi`` aracının tanımı. Cevabı ``masa_cevabi(...)`` kurar.
- ``baslangic_araci()``: ``al_masada_basla``; Claude soruyu alır almaz masaya yazar, masa çalışmayı başlatır.
- ``teslim_araci()``: ``al_masaya_yaz``; Claude sohbet kutusuna yazılan sorunun cevabını masaya teslim eder.
  Cevabı ``teslim_cevabi(girdi, masa)`` kurar; masa cevabı araç girdisinden (yazıldıkça) okur, sunucu saklamaz.
  Cevapla birlikte dosya da gelebilir (``dosyalar``, 3.5.0): bilgisayardaki kurulum kaydeder, masa açar ve indirir;
  dosyayı ``al_dosya`` modülü kurar, masa ``dosya_araci()`` (``al_dosya``) ile açtırır ve indirir.
- ``model_onerisi()``, ``model_degerlendir(ad)``, ``model_kurali()``: ölçüme dayalı model ve effort önerisi
  (``ortak/tasarim/model-onerisi.json``). Claude model adını ``al_masasi`` ve ``al_masada_basla`` girdisinde bildirir.
- ``gecmis_araci()`` ve ``Gecmis(klasor)``: masa geçmişi (``al_gecmis``); silme ve temizleme ayrı araçta
  (``gecmis_sil_araci()``, ``al_gecmis_sil``), ikisi de ``gecmis_cagir`` ile yürür. Yalnız yerel AL sunucusu klasör
  verir; uzak uç geçmiş tutmaz, masa orada oturumluk listeyle çalışır.

Görünümler ``ortak/gorunumler/*.html`` şablonlarıdır. Ortak tasarım ve kod tek geçişte gömülür:
``/*AL:CSS*/`` ``/*AL:JS*/`` ``/*AL:KARTLAR*/`` ``/*AL:ATIF*/`` ``/*AL:ISTEK*/`` ``/*AL:MD*/`` ``/*AL:MODEL*/``
``<!--AL:ARMA-->`` ``<!--AL:DONNA-->``.
Gömülen içerik yeniden taranmaz; bir dosyanın kendi yorumunda yer tutucu adı geçse de bozulmaz.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import threading
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

try:   # masada dosya (3.5.0): kopyada al_arayuz.py'nin yanında; eski kopyada yoksa dosya alanı kapalı
    import al_dosya
except ImportError:   # pragma: no cover
    al_dosya = None

SURUM = "3.8.1"

# ortak/ bu dosyanın bir üstünde (depo) ya da yanında (dağıtım paketi).
_BURASI = os.path.dirname(os.path.abspath(__file__))
ORTAK = os.environ.get("AL_ARAYUZ_ORTAK") or next(
    (p for p in (os.path.join(_BURASI, "ortak"), os.path.join(os.path.dirname(_BURASI), "ortak"))
     if os.path.isdir(p)),
    os.path.join(os.path.dirname(_BURASI), "ortak"),
)

MIME = "text/html;profile=mcp-app"
# Görünümün kum havuzu yalnız sabit sürümlü MCP Apps istemcisini yükleyebilir; yazı tipi cihazın.
META = {"ui": {"csp": {"resourceDomains": ["https://unpkg.com"]}, "prefersBorder": False}}

# ui:// adresi -> (şablon, başlık, açıklama)
GORUNUMLER = {
    "ui://arthurlegal/madde-karti.html": ("madde-karti.html", "Mevzuat madde kartı",
                                          "tr_mevzuat_madde_getir sonucunu Arthur kartıyla gösterir."),
    "ui://arthurlegal/ictihat-karti.html": ("ictihat-karti.html", "İçtihat kartı",
                                            "tr_ictihat_ara sonucunu künyeleriyle listeler; metin kartta açılır."),
    "ui://arthurlegal/masa.html": ("masa.html", "Arthur Masası",
                                   "Arthur'un tek panelli yüzü: modüller solda, iş adımları ortada."),
}

MASA_URI = "ui://arthurlegal/masa.html"
# Claude Desktop'ta bütün araçlar masayı açar ve masa her çağrıyı Sohbet ekranında bir adım olarak çizer (bir aracın
# kendi kartı masanın yerine geçebilirdi). 14.11.2026'dan beri Claude Desktop pencerelerin kendiliğinden tam ekrana
# geçmesini reddediyor: tam ekranda kullanıcının açtığı pencere kalır. O pencere işi sohbetin ortak deposundan ve
# bilgisayardaki kurulumdan (CanliMasa, al_masa_durumu) okur. Masanın kendi çağırdığı iç araçlar görünüm açmaz.
GORUNUMSUZ = frozenset({"al_gecmis", "al_gecmis_sil", "al_modul_ac", "al_dil", "al_guncelleme", "al_masa_durumu", "al_dosya"})

# Ev sahibi (16.11.2026, K3/K25). ChatGPT arayüzlü her araç çağrısını yeni bir sekmede (masaüstü) ya da yeni bir kartta
# (web) açar; OpenAI de görünümün yalnız onu gösterecek araca bağlanmasını ister. Bu yüzden:
#   claude            bugünkü düzen: her araç masayı açar (en yeni pencere masadır).
#   chatgpt-masaustu  yalnız al_masasi; soru, adımlar ve cevap kurulumun belleğinden (CanliMasa) al_masa_durumu ile gelir.
#   chatgpt-web       al_masasi ve al_masaya_yaz: her cevap sohbette kendi masa kartıdır, sunucu hiçbir şey tutmaz (K15).
EV_CLAUDE = "claude"
CHATGPT_MASAUSTU = "chatgpt-masaustu"
CHATGPT_WEB = "chatgpt-web"
EVLER = (EV_CLAUDE, CHATGPT_MASAUSTU, CHATGPT_WEB)


def ev_chatgpt(ev: Optional[str]) -> bool:
    return ev in (CHATGPT_MASAUSTU, CHATGPT_WEB)


def ev_tani(istemci: Any) -> Optional[str]:
    """MCP initialize'daki clientInfo.name'den ev sahibi: ChatGPT/Codex "chatgpt", Claude "claude", bilinmiyorsa None."""
    ad = str((istemci or {}).get("name") or "") if isinstance(istemci, dict) else str(istemci or "")
    if re.search(r"codex|openai|chatgpt", ad, re.I):
        return "chatgpt"
    if re.search(r"claude|anthropic", ad, re.I):
        return "claude"
    return None
# Eski kartlar: Claude dizini profili (talimatsız, masasız) yalnız bu iki aracı kartla gösterir.
KART_GORUNUMU = {
    "tr_mevzuat_madde_getir": "ui://arthurlegal/madde-karti.html",
    "tr_ictihat_ara": "ui://arthurlegal/ictihat-karti.html",
}

_PARCALAR = {
    "CSS": ("tasarim", "al.css"),
    "JS": ("tasarim", "al.js"),
    "KARTLAR": ("tasarim", "kartlar.js"),
    "ATIF": ("tasarim", "atif.js"),
    "ISTEK": ("tasarim", "istek.js"),
    "MD": ("tasarim", "md.js"),
    "MODEL": ("tasarim", "model-onerisi.json"),
    "AKIS": ("tasarim", "is-akislari.json"),
    "YENILIK": ("tasarim", "yenilikler.json"),
    "ARMA": ("tasarim", "arma.svg"),
    "DONNA": ("tasarim", "donna.svg"),
}
_YER_TUTUCU = re.compile(r"/\*AL:([A-Z]+)\*/|<!--AL:([A-Z]+)-->")

# Masanın ekranları; al_masasi(bolum=...) bunlardan biriyle açılır.
EKRANLAR = ("sohbet", "mevzuat", "ictihat", "hesap", "akislar", "izleme", "gecmis", "tapu", "beyin", "mask", "uyap", "donna", "mcp",
            "model")

# Kurulumun kimliği (T051, "Kimsiniz?"): yerel sunucu moduller.json'daki seçimi masa verisiyle gönderir. Avukat olmayan
# iki kimlikte (Profesyonel, Bireysel) masa UYAP Dashboard'u ve avukata özgü ekranları sol panelden çıkarır, Sohbet
# başlığının altında bilgilendirme satırını ve ücretsiz adli yardım bağlantısını gösterir. Alan yoksa (eski kurulum, uzak
# uç) masa bugünkü avukat davranışıyla açılır.
KIMLIKLER = ("avukat", "sirket", "adliye", "akademisyen", "profesyonel", "bireysel")


def kimlik_gecerli(kimlik: Any) -> str:
    """Bilinen bir kimlik kodu ya da boş dizgi (bilinmeyen değer tahmin edilmez, masa avukat davranışında kalır)."""
    k = str(kimlik or "").strip().lower()
    return k if k in KIMLIKLER else ""


def _oku(*yol: str) -> str:
    with open(os.path.join(ORTAK, *yol), encoding="utf-8") as fh:
        return fh.read()


# Dil. Arayüz üç dillidir: Türkçe (kaynak), Azerbaycanca, İngilizce. Görünüm kodunda metin cev("...") / cevN("...")
# ile yazılır; Türkçe metin sözlüğün anahtarıdır (tasarim/dil-az.json, dil-en.json). Ekrana veri olarak gelen
# metinler (model önerisi dosyası) de anahtardır. Mevzuat, karar metni ve Claude'un cevabı çevrilmez.
DILLER = ("tr", "az", "en")
_CEV = re.compile(r'\bcevN?\(\s*"((?:[^"\\]|\\.)*)"')
_CEV_SABIT = re.compile(r"\bdata-cev>([^<]+)<")   # görünümün sabit HTML metni
_CEVN = re.compile(r'\bcevN\(\s*"((?:[^"\\]|\\.)*)"')   # tablo ve sabit: ekrana yazılırken çevrilir
_DIL_YERI = "/*AL:DIL*/"
_SOZLUK: Optional[Dict[str, Dict[str, str]]] = None


def dil_gecerli(dil: Any) -> str:
    """Bilinen bir dil kodu ya da boş dizgi (bilinmeyen değer tahmin edilmez)."""
    d = str(dil or "").strip().lower()[:2]
    return d if d in DILLER else ""


def dil_anahtarlari(kod: str) -> List[str]:
    """Görünüm kodunda cev()/cevN() ile işaretlenmiş Türkçe metinler, geçiş sırasıyla ve yinelenmeden."""
    out: Dict[str, None] = {}
    for m in _CEV.finditer(kod):
        out.setdefault(json.loads('"%s"' % m.group(1)), None)
    for m in _CEV_SABIT.finditer(kod):
        out.setdefault(m.group(1), None)
    return list(out)


def tablo_anahtarlari(kod: str) -> List[str]:
    """cevN() ile işaretli metinler: tanımlandığı yerde değil, ekrana yazılırken çevrilir (cevVeri)."""
    out: Dict[str, None] = {}
    for m in _CEVN.finditer(kod):
        out.setdefault(json.loads('"%s"' % m.group(1)), None)
    return list(out)


def veri_anahtarlari() -> List[str]:
    """Kodda işaretli olmayan ama ekrana yazılan veri metinleri: model önerisi dosyasındaki açıklamalar."""
    o = model_onerisi()
    out: Dict[str, None] = {o["cumle"]: None}
    if o.get("kurucu_notu"):   # kurucuların cümlesi, kesin cümlenin hemen altında; ChatGPT'de çizilmez (A77)
        out.setdefault(o["kurucu_notu"], None)
    if o.get("cumle_chatgpt"):   # ChatGPT yüzeylerindeki nötr cümle (K14)
        out.setdefault(o["cumle_chatgpt"], None)
    for a in o["aileler"]:
        if a.get("uyari"):
            out.setdefault(a["uyari"], None)
    for s in o["senaryolar"]:
        out.setdefault(s["ad"], None)
        out.setdefault(s["ornek"], None)
    for p in o["planlar"]:
        out.setdefault(p["not"], None)
    out.setdefault(o["olcum"]["ozet"], None)
    for h in o["olcum"]["hucreler"]:
        out.setdefault(h["not"], None)
        out.setdefault(h["olcum"], None)
    # Hesap kartlarında sunucudan (hesap_kalemleri ve hesap sonucu) Türkçe gelen metinler (Ö18).
    for m in hesap_metinleri():
        out.setdefault(m, None)
    return list(out)


_HESAP_METINLERI: Optional[List[str]] = None


def hesap_metinleri() -> List[str]:
    """Hesap kartlarının işlem, kutu, seçenek ve kalem adları (araclar/hesap_metinleri.py arthurlegal-mcp'den yazar).
    Tarihler {0}, {1} kalıbındadır; masa ekrana yazarken aynı kuralla eşler (hesapCev)."""
    global _HESAP_METINLERI
    if _HESAP_METINLERI is None:
        _HESAP_METINLERI = json.loads(_oku("tasarim", "hesap-metinleri.json"))["metinler"]
    return _HESAP_METINLERI


def sozluk() -> Dict[str, Dict[str, str]]:
    """{"az": {türkçe: karşılık}, "en": {...}}. Dosyası olmayan dil boş sözlüktür: metin Türkçe kalır."""
    global _SOZLUK
    if _SOZLUK is None:
        _SOZLUK = {}
        for dil in DILLER[1:]:
            try:
                _SOZLUK[dil] = json.loads(_oku("tasarim", "dil-%s.json" % dil))
            except OSError:
                _SOZLUK[dil] = {}
    return _SOZLUK


def dil_araci() -> Dict[str, Any]:
    """Masanın dili bu bilgisayarda kalıcıdır: kullanıcı bayraklardan seçince masa bu aracı çağırır, kurulum saklar
    ve masa sonraki sohbetlerde o dilde açılır. Uzak uçta araç yoktur: orada seçim sohbet başınadır (Claude her
    sohbette masaya yeni tarayıcı deposu verir)."""
    return {
        "name": "al_dil",
        "title": "Arthur Masası dili",
        "description": (
            "Arthur Masası'nın dilini bu bilgisayarda kalıcı olarak ayarlar ya da okur: tr (Türkçe), az "
            "(Azerbaycanca), en (İngilizce). Kullanıcı masanın sağ üstündeki bayraklardan dil seçince masa kendisi "
            "çağırır; kullanıcı masanın dilini değiştirmenizi isterse siz de çağırabilirsiniz. dil verilmezse kayıtlı "
            "dili döndürür."),
        "inputSchema": {"type": "object", "properties": {"dil": {"type": "string", "enum": list(DILLER)}}},
        "annotations": {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": True,
                        "openWorldHint": False},
    }


def dil_cevabi(girdi: Dict[str, Any], kayitli: Any, kaydet: Any = None) -> Dict[str, Any]:
    """al_dil'in cevabı. girdi dil taşıyorsa kaydet(dil) çağrılır (çağıran diske yazar); bilinmeyen dil hatadır."""
    istenen = (girdi or {}).get("dil")
    if istenen is None or istenen == "":
        return {"dil": dil_gecerli(kayitli) or None, "diller": list(DILLER)}
    dil = dil_gecerli(istenen) if str(istenen).strip().lower() in DILLER else ""
    if not dil:
        raise ValueError("dil: tr, az ya da en olmalı")
    if kaydet is not None:
        kaydet(dil)
    return {"dil": dil, "diller": list(DILLER), "kaydedildi": kaydet is not None}


def gorunum(sablon: str) -> str:
    """Şablonu ortak parçalarla birleştirir. Bilinmeyen yer tutucu hatadır, sessizce kalmaz. Sözlükten yalnız o
    görünümde geçen metinlerin karşılıkları gömülür (AL:DIL)."""
    metin = _oku("gorunumler", sablon)
    onbellek: Dict[str, str] = {}

    def koy(m: "re.Match[str]") -> str:
        ad = m.group(1) or m.group(2)
        if ad == "DIL":
            return _DIL_YERI
        if ad not in _PARCALAR:
            raise KeyError("bilinmeyen yer tutucu: %s (%s)" % (ad, sablon))
        if ad not in onbellek:
            onbellek[ad] = _oku(*_PARCALAR[ad]).strip()
        return onbellek[ad]

    birlesik = _YER_TUTUCU.sub(koy, metin)
    if _DIL_YERI not in metin:
        return birlesik
    veri = veri_anahtarlari() if "/*AL:MODEL*/" in metin else []
    anahtarlar = dil_anahtarlari(birlesik) + veri
    gomulen: Dict[str, Any] = {dil: {a: s[a] for a in anahtarlar if a in s} for dil, s in sozluk().items()}
    # Ekrana yazılırken çevrilen metinler (cevVeri yalnız bunlara bakar).
    gomulen["_veri"] = list(dict.fromkeys(tablo_anahtarlari(birlesik) + veri))
    # "</" betik bloğunu erken kapatmasın.
    return birlesik.replace(_DIL_YERI, json.dumps(gomulen, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))


def kaynaklar(alan: Optional[str] = None) -> List[Dict[str, Any]]:
    """Her görünüm: uri, ad, mimeType, açıklama, _meta ve birleşmiş HTML (text).

    alan: görünümün kendine ait kökeni (MCP Apps ui.domain). OpenAI dizini ister (ChatGPT web); verilmezse yazılmaz."""
    meta = META
    if alan:
        meta = {"ui": dict(META["ui"], domain=alan)}
    out = []
    for uri, (sablon, ad, aciklama) in GORUNUMLER.items():
        out.append({"uri": uri, "name": ad, "mimeType": MIME, "description": aciklama,
                    "_meta": meta, "text": gorunum(sablon)})
    return out


def _meta(uri: str) -> Dict[str, Any]:
    # Düz "ui/resourceUri" anahtarı, bazı ev sahiplerinin hâlâ okuduğu eski yazım.
    return {"ui": {"resourceUri": uri}, "ui/resourceUri": uri}


def arac_meta(arac: str, ev: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Claude'da masanın iç araçları dışında her araç masayı açar; ChatGPT'de yalnız masa (ve web'de teslim) açar."""
    if not arac or arac in GORUNUMSUZ:
        return None
    if ev == CHATGPT_MASAUSTU and arac != "al_masasi":
        return None
    if ev == CHATGPT_WEB and arac not in ("al_masasi", "al_masaya_yaz"):
        return None
    return _meta(MASA_URI)


def kart_meta(arac: str) -> Optional[Dict[str, Any]]:
    """Masasız profil (Claude dizini) için eski kartlar: yalnız madde ve içtihat."""
    uri = KART_GORUNUMU.get(arac)
    return _meta(uri) if uri else None


# Claude Desktop'ta aynı sohbette iki masa olabilir: bilgisayardaki kurulumun (arthurlegal-yerel) ve uzak bağlayıcının
# (arthurlegal-mcp). Beyin, ArthurMask ve UYAP yalnız yereldeki masada çalışır; açıklama Claude'u ona yönlendirir.
MASA_ORTAM_NOTU = {
    "masaustu": (" Bu, bilgisayardaki Arthur kurulumunun masasıdır: Beyin, ArthurMask ve UYAP Dashboard burada "
                 "çalışır. Sohbette uzak arthurlegal-mcp bağlayıcısı da varsa masayı bu araçla açın."),
    "uzak": (" Bu bilgisayarda Arthur kuruluysa (sohbette arthurlegal-yerel sunucusu bağlıysa) masayı onun "
             "al_masasi aracıyla açın: sorgu geçmişi, Beyin, ArthurMask ve UYAP Dashboard yalnız oradaki masada "
             "çalışır. Bu masa web ve telefon içindir; arthurlegal-yerel bağlıyken çağrılırsa masayı açmaz, sizi "
             "oradaki masaya yönlendirir."),
}

# Uzak bağlayıcının masası geçmişi saklayamaz: Claude masa pencerelerine her sohbette yeni bir tarayıcı deposu verir
# (10.11.2026 ölçümü: 14 günde 29 ayrı köken), uzak uç da hiçbir sorguyu saklamaz. Kalıcı geçmiş yalnız bilgisayardaki
# kurulumun diskindedir. İki masa aynı sohbetteyken hangisinin açılacağı modelin seçimine bırakılmaz: kararı uzak uç
# verir, arthurlegal-yerel bağlıysa masayı açmaz, Claude'u oraya gönderir.
#
# "Bağlı" olmak yetmeyebilir: Claude Desktop'ta bir sunucunun araçları tek tek kapatılabilir ve kapalı kalır
# (10.11.2026: bir bilgisayarda arthurlegal-yerel bağlı, 127 aracından 119'u, al_masasi dahil, 02.11'den beri kapalıydı;
# masa bu yüzden hep uzaktan açılmıştı). Klasik arayüz kurulumunda da yerelde masa yoktur. Devir bu durumda çıkmaza
# girmemeli: not Claude'a masayı uzakta_kal=true ile burada açmasını söyler, masa da aynı sohbette ikinci kez
# devretmez (masa.html DEVIR_KAYDI) ve kullanıcıya araç menüsünü gösterir.
YEREL_SUNUCU = "arthurlegal-yerel"
_YEREL_SUNUCU = re.compile(r"arthur\s*legal[\s_()-]*yerel")
# 24.11.2026: Claude Desktop açılırken bilgisayardaki sunucular araç listesine birkaç saniye geç girer; o arada istenen
# masa uzaktan açıldı ve sohbet sonuna kadar orada kaldı (geçmiş görünmedi). Yerel araç listeye girince sonraki soru
# oraya geçer: not, masanın bu sohbette nereden açıldığına değil yerel aracın listede olup olmadığına bakar.
UZAK_ARAC_NOTU = (" Araç listenizde arthurlegal-yerel sunucusunun aynı adlı aracı varsa bu aracı değil onu çağırın; "
                  "masa bu sohbette uzak bağlantıdan açılmış olsa bile (uygulama yeni açıldığında bilgisayardaki "
                  "sunucu birkaç saniye geç gelir). Sorgu geçmişi, Beyin ve dosyalar yalnız oradaki masada kalıcıdır.")
YONLENDIRME_NOTU = (
    "Masa bu bağlantıdan AÇILMADI: bu bilgisayarda Arthur kurulu (arthurlegal-yerel bağlı). Şimdi, kullanıcıya "
    "bir şey sormadan, arthurlegal-yerel sunucusunun al_masasi aracını aynı bolum, baglayicilar ve model ile çağırın; bu "
    "sohbette al_masada_basla, araştırma araçları ve al_masaya_yaz için de arthurlegal-yerel sunucusunu kullanın. "
    "Sorgu geçmişi, Beyin, ArthurMask ve UYAP Dashboard yalnız oradaki masada çalışır. arthurlegal-yerel'in "
    "al_masasi aracı araç listenizde YOKSA (sunucu bağlı olsa da araçları kapalı olabilir; araçlarınız bir araç arama aracıyla sonradan yükleniyorsa, yokluğuna karar vermeden önce 'arthurlegal-yerel al_masasi' diye arayın) beklemeyin ve kullanıcıya "
    "sormayın: hemen bu aracı uzakta_kal=true ile yeniden çağırın, sonra kullanıcıya tek cümleyle şunu söyleyin: "
    "Claude'un araç menüsünde arthurlegal-yerel'in araçları kapalı olabilir; açınca masa bu bilgisayardan açılır ve geçmiş kalıcı olur.")
# 15.11.2026 (üçüncü tur): devir artık Claude'un bağlantı listesine bağlı değil. Claude listeye arthurlegal-yerel'i
# her zaman yazmıyor; güncellemeden sonra masa uzaktan açılıp geçmiş "kayboluyordu" (diskteki kayıtlar yerindeydi).
# Liste yereli bağlı göstermese de uzak uç önce yereli dener: Claude araç listesinde yerel al_masasi'yi görüyorsa onu
# çağırır, göremiyorsa (web, telefon, kurulum yok, araçlar kapalı) bu aracı uzakta_kal=true ile hemen yeniden çağırır.
YOKLAMA_NOTU = (
    "Masa bu bağlantıdan henüz AÇILMADI: önce bilgisayardaki Arthur kurulumu denenir. Araç listenizde "
    "arthurlegal-yerel sunucusunun al_masasi aracı VARSA şimdi, kullanıcıya bir şey sormadan, onu aynı bolum, "
    "baglayicilar ve model ile çağırın; bu sohbette al_masada_basla, araştırma araçları ve al_masaya_yaz için de "
    "arthurlegal-yerel sunucusunu kullanın (sorgu geçmişi yalnız orada kalıcıdır). O araç araç listenizde YOKSA (web, "
    "telefon, Arthur kurulu değil ya da araçları kapalı; araçlarınız bir araç arama aracıyla sonradan yükleniyorsa, yokluğuna karar vermeden önce 'arthurlegal-yerel al_masasi' diye arayın) beklemeyin ve kullanıcıya bir şey söylemeyin: hemen bu "
    "aracı aynı girdilerle ve uzakta_kal=true ile yeniden çağırın.")
YEREL_KAPALI_NOTU = (
    " arthurlegal-yerel bağlı ama masa bu uzak bağlantıdan açıldı. Oradaki al_masasi aracı araç listenizde olmadığı "
    "için buradan açtıysanız kullanıcıya tek cümleyle söyleyin: Claude'un araç menüsünde arthurlegal-yerel'in araçları kapalı olabilir; açınca masa bu bilgisayardan açılır ve geçmiş kalıcı olur.")


def yerel_durumu(baglayicilar: Any) -> Optional[str]:
    """Claude'un listesinde bilgisayardaki kurulum: "bagli", listede ama sorunlu ("sorunlu") ya da yok (None)."""
    yerel = [o for o in baglayicilari_duzenle(baglayicilar) if _YEREL_SUNUCU.search(o["ad"].lower())]
    if any(o["durum"] == "bagli" for o in yerel):
        return "bagli"
    return "sorunlu" if yerel else None


def yerel_bagli(baglayicilar: Any) -> bool:
    """Claude'un bildirdiği listede bilgisayardaki kurulum (arthurlegal-yerel) bağlı mı."""
    return any(o["durum"] == "bagli" and _YEREL_SUNUCU.search(o["ad"].lower())
               for o in baglayicilari_duzenle(baglayicilar))


# --------------------------------------------------------------------------- model ve effort
# Ne sunucu ne masa Claude'un modelini ya da effort'unu değiştirebilir: MCP'de ve MCP Apps'te böyle bir yol yoktur,
# kısayolun açtığı bağlantı da yalnız metin taşır. Yapılabilen şudur: Claude kendi model adını al_masasi ve
# al_masada_basla girdisinde bildirir; sunucu bunu ölçüme dayalı öneriyle (ortak/tasarim/model-onerisi.json)
# karşılaştırır; masa sonucu gösterir, ölçümde yetersiz kalan modelde Claude kullanıcıya bir kez söyler. Effort'u model
# de göremez: yalnız hatırlatılır. Claude son seçimi hatırladığı için kullanıcının bir kez seçmesi yeter.
MODEL_DUZEYLERI = ("onerilen", "yeterli", "dusuk", "bilinmiyor")
MODEL_GIRDISI = {"type": "string", "description": (
    "Bu sohbette çalışan Claude modelinin adı, kendi bilginizde yazdığı gibi (ör. 'Claude Opus 5.5'). Masa "
    "kullanıcıya Arthur'un önerdiği modelle çalışıp çalışmadığını gösterir. Bilmiyorsanız boş bırakın, "
    "tahmin etmeyin.")}
_MODEL_ONERISI: Optional[Dict[str, Any]] = None
# Masa üç dillidir. Claude kullanıcının yazdığı dili bildirir; masa o dilde açılır, kullanıcı sağ üstten değiştirir.
DIL_GIRDISI = {"type": "string", "enum": ["tr", "az", "en"], "description": (
    "Kullanıcının bu sohbette yazdığı dil: tr (Türkçe), az (Azerbaycanca) ya da en (İngilizce). Masa bu dilde açılır; "
    "kullanıcı masanın sağ üstündeki bayraklardan değiştirebilir. Emin değilseniz boş bırakın.")}


def model_onerisi() -> Dict[str, Any]:
    """Önerilen ve en az model/effort, aileler, kullanım senaryoları ve ölçüm özeti (masa aynı dosyayı gömer)."""
    global _MODEL_ONERISI
    if _MODEL_ONERISI is None:
        _MODEL_ONERISI = json.loads(_oku("tasarim", "model-onerisi.json"))
    return _MODEL_ONERISI


def _efor_adi(efor: str) -> str:
    return next((e["ad"] for e in model_onerisi()["eforlar"] if e["id"] == efor), efor)


def model_degerlendir(ad: Any) -> Dict[str, str]:
    """Claude'un bildirdiği ad -> {ad, aile, duzey}. Boş ya da tanınmayan ad "bilinmiyor"dur; ad tahmin edilmez."""
    metin = _kisalt(ad if isinstance(ad, str) else "", 60)
    katli = _katla(metin)
    for a in model_onerisi()["aileler"]:
        if any(k in katli for k in [a["aile"]] + list(a.get("takma") or [])):
            return {"ad": metin, "aile": a["aile"], "duzey": a["duzey"]}
    return {"ad": metin, "aile": "", "duzey": "bilinmiyor"}


def _onerilen_metni() -> str:
    """Kısa öneri: "minimum Claude Opus 5.5, effort Medium / High". Tavsiyedir, bağlayıcı değildir (dosyadaki `cumle`)."""
    o = model_onerisi()["onerilen"]
    eforlar = " / ".join(_efor_adi(e) for e in (o["efor"], o.get("efor_ust")) if e)
    return "minimum Claude %s, effort %s" % (o["model"], eforlar)


def model_notu(model: Dict[str, str]) -> str:
    """al_masasi notuna eklenir: yalnız ölçümde yetersiz kalan modelde, Claude kullanıcıya bir kez söylesin diye."""
    if model.get("duzey") != "dusuk":
        return ""
    aile = next((a for a in model_onerisi()["aileler"] if a["aile"] == model.get("aile")), {})
    return (" MODEL: bu sohbet %s ile çalışıyor. %s. Kullanıcıya bu cevabınızda bir kez, tek cümleyle söyleyin: "
            "yazma kutusundaki model menüsünden %s seçmesi tavsiye edilir, bağlayıcı değildir (masa tam ekrandaysa menü "
            "görünmez: masanın Model ve effort ekranındaki 'Model menüsünü göster' düğmesi masayı küçültür); Claude seçimi "
            "hatırlar, bir kez seçmek yeter. İşi bu yüzden reddetmeyin ya da ertelemeyin; süreyi ve başvuru yolunu "
            "yazmadan önce ilgili maddeyi resmî metinden okuyun."
            % (model.get("ad") or "önerilenin altında bir model",
               aile.get("uyari") or "Arthur'un ölçümünde bu model sınıfı zor sorularda daha çok ağır hata yaptı",
               _onerilen_metni()))


def model_kurali() -> str:
    """Sunucu talimatına eklenen kısa kural (masa açılmayan sohbetler ve klasik arayüz için)."""
    o = model_onerisi()
    dusuk = ", ".join(a["ad"].split()[0] for a in o["aileler"] if a["duzey"] == "dusuk")
    return ("MODEL. Arthur'un ölçüme dayalı tavsiyesi (bağlayıcı değildir): %s. %s ile çalışıyorsanız ilk "
            "cevabınızda bir kez, tek cümleyle söyleyin (kullanıcı yazma kutusundaki model menüsünden "
            "değiştirebilir; Claude seçimi hatırlar), sonra işe devam edin; işi bu yüzden reddetmeyin. "
            "Effort'u göremezsiniz, sormayın."
            % (_onerilen_metni(), dusuk or "Daha düşük bir model"))


def masa_araci(ortam: Optional[str] = None) -> Dict[str, Any]:
    """ortam: "masaustu" (yerel AL sunucusu), "uzak" (arthurlegal-mcp), "dizin" (Claude dizini profili: teslim
    aracı yok, yönlendirme yok) ya da "openai" (OpenAI dizini profili: teslim var, yönlendirme ve model alanı yok;
    ChatGPT modelleri ölçülmedi, K7). Verilmezse ortam notu eklenmez."""
    teslim = "" if ortam == "dizin" else (
        " " + kurallar(ortam)["ilk"] + " Sonra araştırma, en son al_masaya_yaz.")
    tanim = _masa_tanimi(ortam, teslim)
    if ortam == "uzak":
        # Yönlendirme kararı listeye bakar: uzak uçta liste zorunludur (bilinmiyorsa boş liste).
        sema = tanim["inputSchema"]
        sema["properties"]["baglayicilar"]["description"] += (
            " arthurlegal-yerel bağlıysa mutlaka yazın: masa o zaman bu bilgisayardaki kurulumdan açılır.")
        sema["properties"]["uzakta_kal"] = {
            "type": "boolean", "default": False,
            "description": ("Yalnız şu iki durumda true: arthurlegal-yerel sunucusunun al_masasi aracı araç "
                            "listenizde yoksa (web, telefon, Arthur kurulu değil ya da sunucu bağlı olsa da "
                            "araçları kapalı; araçlar bir arama aracıyla sonradan yükleniyorsa önce arayın) ya da "
                            "kullanıcı masayı açıkça bu uzak bağlantıdan istiyorsa. Verilmezse masa önce "
                            "bilgisayardaki kurulumdan açılmayı dener.")}
        sema["required"] = ["baglayicilar"]
    return tanim


def _masa_tanimi(ortam: Optional[str], teslim: str) -> Dict[str, Any]:
    tanim = _masa_govdesi(ortam, teslim)
    if ortam not in ("dizin", "openai"):   # dizin profilleri: model alanı ve cümlesi yok
        tanim["description"] = tanim["description"].replace(_BAGLAYICI_CUMLESI, _BAGLAYICI_CUMLESI + _MODEL_CUMLESI, 1)
        tanim["inputSchema"]["properties"]["model"] = dict(MODEL_GIRDISI)
    if ortam != "dizin":   # Claude dizini profili başvurudaki tanımla aynı kalır
        tanim["inputSchema"]["properties"]["dil"] = dict(DIL_GIRDISI)
    return tanim


_BAGLAYICI_CUMLESI = "ekranlarında kullanıcının bağlı sunucularını gösterir ve bunu yalnız sizden öğrenebilir."
_MODEL_CUMLESI = " model'e kendi model adınızı yazın: masa bunu da yalnız sizden öğrenebilir."


def modelsiz(tanim: Dict[str, Any]) -> Dict[str, Any]:
    """Aracın ChatGPT'deki tanımı (K14): model alanı ve onu isteyen cümle çıkar. Bilgisayardaki sunucu ChatGPT'ye
    bağlandığında al_masasi ve al_masada_basla için kullanır (uzak /openai/mcp profili zaten modelsizdir)."""
    t = json.loads(json.dumps(tanim))
    t.get("inputSchema", {}).get("properties", {}).pop("model", None)
    t["description"] = t.get("description", "").replace(_MODEL_CUMLESI, "")
    return t


def _masa_govdesi(ortam: Optional[str], teslim: str) -> Dict[str, Any]:
    return {
        "name": "al_masasi",
        "title": "Arthur Masası",
        "description": (
            "Arthur Masası'nı açar: mevzuat ve atıf teyidi, içtihat, ArthurTapu, Beyin (hafıza), "
            "ArthurMask, UYAP Dashboard, Donna ve kaynak durumu tek panelde. Kullanıcı 'Arthur'u aç', "
            "'masayı aç', 'AL Masası' ya da bir modülün adını söyleyip onu açmak istediğinde çağırın. "
            "bolum ile belirli bir ekranda açılır. Her açılışta baglayicilar'ı doldurun: masa MCP'ler ve Donna "
            "ekranlarında kullanıcının bağlı sunucularını gösterir ve bunu yalnız sizden öğrenebilir."
            + MASA_ORTAM_NOTU.get(ortam or "", "") + teslim
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "bolum": {"type": "string", "enum": list(EKRANLAR),
                          "description": "Açılış ekranı; boşsa sohbet."},
                "tam_ekran": {"type": "boolean", "default": True,
                              "description": "Masa tam ekran açılmayı istesin mi."},
                "baglayicilar": {
                    "type": "array", "maxItems": BAGLAYICI_AZAMI,
                    "description": (
                        "Bu sohbette erişebildiğiniz MCP sunucuları ve bağlı uygulamalar (Gmail, Google Calendar, "
                        "Slack, Notion, arthurlegal-yerel, arthur-mask ...): her sunucu bir kez, araç adı değil sunucunun "
                        "adı. Giriş isteyen ya da "
                        "hata veren sunucuyu o durumla yazın. Bilmiyorsanız boş liste verin, uydurmayın."),
                    "items": {
                        "type": "object",
                        "properties": {
                            "ad": {"type": "string"},
                            "durum": {"type": "string", "enum": list(BAGLAYICI_DURUMLARI), "default": "bagli"},
                        },
                        "required": ["ad"],
                    },
                },
            },
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False},
    }


# Claude'un bildirdiği bağlı sunucular (MCP'ler ekranı). Masa bu listeyi ev sahibinden alamaz, yalnız Claude bilir.
BAGLAYICI_AZAMI = 60
BAGLAYICI_DURUMLARI = ("bagli", "giris-gerekli", "hata")


def baglayicilari_duzenle(liste: Any) -> List[Dict[str, str]]:
    """Tekil ad (büyük/küçük harf ve Türkçe harf farkı gözetilmez), bilinen durum, sınırlı uzunluk; bozuk öğe atlanır."""
    out: List[Dict[str, str]] = []
    gorulen = set()
    for o in liste if isinstance(liste, list) else []:
        if isinstance(o, str):
            o = {"ad": o}
        if not isinstance(o, dict):
            continue
        ad = _kisalt(o.get("ad"), 80)
        if not ad or _katla(ad) in gorulen:
            continue
        gorulen.add(_katla(ad))
        out.append({"ad": ad, "durum": o.get("durum") if o.get("durum") in BAGLAYICI_DURUMLARI else "bagli"})
        if len(out) >= BAGLAYICI_AZAMI:
            break
    return out


# Cevap asla kaybolmaz (23.11.2026). Önceki kural sohbete yalnız "Cevap masada." yazdırıyordu; bir kullanıcı ilk masa
# penceresinde kaldı, cevap yeni pencereye gitti ve hiçbir yerde görünmedi. Sunucu cevabın ekranda göründüğünü bilemez:
# sohbete cevabın kısa özeti de yazılır, tamamı masada ve geçmiştedir. Teslim aracının tanımı, notu ve masanın notu
# bu cümleyi kullanır.
SOHBET_OZETI = ("sonra sohbete cevabın iki üç cümlelik özetini yazın ve tamamının masada olduğunu söyleyin; cevabın "
                "tamamını sohbete ikinci kez yazmayın. al_masaya_yaz hata verirse cevabın tamamını sohbete yazın.")

# Masa açıkken sohbet kaydı masanın arkasında kalır: kullanıcı soruyu, çalışmayı ve cevabı masada görür. Kural
# masanın bir notuna bağlı değildir (Claude Desktop o notu modele iletmeyebiliyor): masa bir kez açıldıysa geçerlidir.
# Masada dosya (3.5.0, 23.11.2026, kullanıcı: "Claude herhangi bir dosya üretir ve indirmem için bana getirirse bu
# dosyalar AL masasında gözükmüyor, chat'e geçmek gerekiyor"). Claude'un kod ortamında ürettiği dosya yalnız sohbetin
# indirme kartında durur; masa açıkken dosya teslimle gelir ve masada açılır, indirilir.
DOSYA_KURALI = ("Kullanıcı dosya isterse (Word, Excel, CSV) içeriğini al_masaya_yaz'ın dosyalar alanına yazın: dosya "
                "masada açılır ve indirilir; kod ortamında ayrıca üretmeyin.")

# İlk araç (T007, 25.11.2026). Masa sohbeti okuyamaz; soruyu yalnız al_masada_basla'dan öğrenir ve ondan önce yapılan
# adımları göstermez. Bir kullanıcı soru işaretsiz bir istekte ("tablo hazırla") netleştirme sorularını yalnız sohbette
# gördü, masa boş kaldı; ölçümde (T008 tur 1) Opus önce hafızaya ve geçmişe baktı. Kural her yerde bu cümledir:
# sunucu talimatları, al_masasi tanımı ve notu, al_masada_basla tanımı ve iki notu, masa.html'in notu (TESLIM_NOTU).
ILK_ARAC_KURALI = (
    "Bu sohbette Arthur Masası açıldıysa (al_masasi çağrıldıysa) kullanıcının her mesajında, soru işareti olmasa da "
    "(soru, tablo ya da belge hazırlama gibi bir istek, devam sorusu, netleştirme sorusuna verilen cevap), ilk araç "
    "çağrınız al_masada_basla olur: arthurlegal_talimat, hafiza_baslangic, al_gecmis, araştırma araçları ve arthur-uyap, "
    "arthur-tapu, arthur-mask gibi öteki sunucuların araçlarından önce ve netleştirme sorusu sormadan önce; ondan önce "
    "yalnız araç arama aracı gelebilir.")
# /openai/mcp profilinin İngilizce talimatı için (arthurlegal-mcp server.py). O profilde yerel araçlar yoktur, adları
# bu yüzden geçmez.
ILK_ARAC_KURALI_EN = (
    "Once al_masasi has opened the desk in this chat, al_masada_basla is your first tool call on every user message, "
    "with or without a question mark (a question, a request such as preparing a table or a document, a follow up, an "
    "answer to a clarifying question): before any other tool, including the tools of other servers, and before any "
    "clarifying question; only a tool search that loads your tools may come before it.")
# Netleştirme sorusu (T007): sorular masaya al_masada_basla'nın sorular alanıyla gider, sohbette de kısaca yazılır
# (cevap asla kaybolmaz, 23.11.2026); eski "sohbete yalnız 'Sorular masada.'" ile not arasındaki çelişki kalktı.
# r2 (T008 tur 2): Opus Medium yeterli istekte ilk çağrıda soru sordu, talimatı ve hafızayı hiç okumadan turu bitirdi.
# Soru kararı okumadan sonradır: ikinci al_masada_basla aynı soruyla aynı çalışmayı sürdürür (masa.html calismaBaslat,
# CanliMasa.basla), adımlar kalır, sorular kart olur.
NETLESTIRME_KURALI = (
    "İlk çağrıda sorular alanını boş bırakın. Netleştirme sorusuna ancak arthurlegal_talimat'ı, hafızayı ve istekte "
    "adı geçen kaynağı (ör. UYAP) okuduktan sonra karar verin; yalnız orada bulamadığınız ve cevabı değiştiren bir "
    "olgu için sorun (ör. hangi proje, taahhüdün tarihi, tarafın sıfatı). Soracaksanız al_masada_basla'yı aynı soru ve "
    "planla yeniden, bu kez sorular alanıyla çağırın (en çok 3 soru, her birine 2 ile 4 seçenek): masa aynı işi sürdürür "
    "ve soruları kart olarak gösterir. Sonra araştırmaya başlamadan sohbete aynı soruları seçenekleriyle kısaca yazıp "
    "turu bitirin; soruyu yalnız sohbete yazmayın. Olgular yeterliyse soru sormadan işi teslim edin.")

TESLIM_KURALI = (
    ILK_ARAC_KURALI + " Sonra araştırın, cevabın tamamını al_masaya_yaz ile teslim edin; " + SOHBET_OZETI + " "
    + DOSYA_KURALI)

# Uzak uç (/mcp, /openai/mcp; T007 r3, kod QA r1). Uzak uçta arthurlegal_talimat, hafiza_baslangic ve al_gecmis yoktur:
# uzak metinler yalnız uzak uçta olan araçları adlandırır. Anlam yerel kuralla aynıdır; ortam "uzak" ya da "openai".
ILK_ARAC_KURALI_UZAK = ILK_ARAC_KURALI.replace(
    "arthurlegal_talimat, hafiza_baslangic, al_gecmis, araştırma araçları ve arthur-uyap, arthur-tapu, arthur-mask gibi "
    "öteki sunucuların", "araştırma araçları ve öteki sunucuların")
NETLESTIRME_KURALI_UZAK = NETLESTIRME_KURALI.replace(
    "arthurlegal_talimat'ı, hafızayı ve istekte adı geçen kaynağı (ör. UYAP)",
    "sohbette verilen bilgiyi ve istekte adı geçen kaynağı")
TESLIM_KURALI_UZAK = TESLIM_KURALI.replace(ILK_ARAC_KURALI, ILK_ARAC_KURALI_UZAK)
SORULAR_ALANI = ("Netleştirme soruları; ilk çağrıda boş, talimat ve hafıza okunduktan sonra ikinci çağrıda ve yalnız "
                 "orada bulunamayan, cevabı değiştiren olgu için.")
SORULAR_ALANI_UZAK = SORULAR_ALANI.replace("talimat ve hafıza", "istekte adı geçen kaynak")
UZAK_ORTAMLAR = ("uzak", "openai")


def kurallar(ortam: Optional[str] = None) -> Dict[str, str]:
    """Ortama göre kural metinleri: yerel (masaüstü, varsayılan) ya da uzak uç."""
    if ortam in UZAK_ORTAMLAR:
        return {"ilk": ILK_ARAC_KURALI_UZAK, "netlestirme": NETLESTIRME_KURALI_UZAK, "teslim": TESLIM_KURALI_UZAK,
                "sorular": SORULAR_ALANI_UZAK}
    return {"ilk": ILK_ARAC_KURALI, "netlestirme": NETLESTIRME_KURALI, "teslim": TESLIM_KURALI,
            "sorular": SORULAR_ALANI}


# Kurulum sağlığı (kalite süreci 4, 18.11.2026). Bilgisayardaki kurulumun paketi (sistem talimatı ve bilgi dosyaları)
# yüklenemiyorsa yerel sunucu bunu masa verisine koyar (arthurlegal_durum'daki paket_durumu); masa her ekranın başında
# kapatılamaz bir uyarı ve onarım adımlarını gösterir. Olayda paket hiç yüklenmemişti, asistan iki hafta çekirdek
# kurallarla çalıştı ve kimse fark etmedi. Uzak uç bu alanı hiç vermez: onun paketi yoktur.
PAKET_SORUNLARI = ("surum", "secim", "uyusmazlik")
PAKET_NOTU = (" PAKET: bu bilgisayardaki Arthur paketi yüklenemiyor; masa kullanıcıya onarım adımlarını "
              "gösteriyor. Cevaptan önce arthurlegal_talimat'ı çağırın: çekirdek kuralları ve cevabın başına aynen "
              "yazılacak onarım cümlesini verir.")


def paket_uyarisi(paket: Any) -> Optional[Dict[str, Any]]:
    """Yerel sunucunun bildirdiği paket sorunu, masanın uyarısı için; sorun yoksa ya da bozuksa None.

    paket: {"sorun": PAKET_SORUNLARI'ndan biri, "yeniden_acmak_yeter": bool, "adres": kurulum sayfası (https),
        "adimlar": {dil: {"kapat_ac": ..., "kurulum": ...}}}. Adımlar sunucudandır, çünkü işletim sistemini (Windows'ta
        sistem tepsisi, macOS'ta Cmd+Q), uygulamayı (Claude Desktop, ChatGPT) ve kurulum türünü (genel, büroya özel)
        o bilir. kapat_ac yalnız yeniden açmak yetiyorsa kalır; metinler kısaltılır, bilinmeyen alan alınmaz."""
    if not isinstance(paket, dict) or paket.get("sorun") not in PAKET_SORUNLARI:
        return None
    yeter = paket.get("yeniden_acmak_yeter") is True
    out: Dict[str, Any] = {"sorun": paket["sorun"], "yeniden_acmak_yeter": yeter, "adimlar": {}}
    adres = paket.get("adres")
    if isinstance(adres, str) and adres.startswith("https://") and len(adres) <= 300:
        out["adres"] = adres
    adimlar = paket.get("adimlar") if isinstance(paket.get("adimlar"), dict) else {}
    for dil in DILLER:
        a = adimlar.get(dil)
        if not isinstance(a, dict) or not isinstance(a.get("kurulum"), str) or not a["kurulum"].strip():
            continue
        adim = {"kurulum": _kisalt(a["kurulum"], 300)}
        if yeter and isinstance(a.get("kapat_ac"), str) and a["kapat_ac"].strip():
            adim["kapat_ac"] = _kisalt(a["kapat_ac"], 300)
        out["adimlar"][dil] = adim
    return out


def masa_cevabi(ortam: str, yetenekler: List[str], moduller: Dict[str, Dict[str, str]],
                bolum: Optional[str] = None, baglayicilar: Any = None, yerele_devret: bool = False,
                model: Any = None, dil: Any = None, ev: Optional[str] = None, paket: Any = None,
                kimlik: Any = None) -> Dict[str, Any]:
    """al_masasi'nin cevabı: masa neyin çalıştığını buradan bilir.

    ortam: "masaustu" (yerel AL sunucusu) ya da "uzak" (web ve telefon).
    moduller: {"tapu": {"durum": "hazir" | "claude" | "masaustu" | "kurulu-degil"}, ...}
    baglayicilar: Claude'un bildirdiği bağlı sunucular (al_masasi girdisi); verilmediyse alan yok.
    yerele_devret: uzak uç, listede arthurlegal-yerel bağlıysa masayı açmaz; cevap "yonlendir" taşır ve not Claude'u
        bilgisayardaki masaya gönderir (çağıran, kullanıcı uzakta_kal demediyse True verir). Claude dizini profili
        vermez: orada araç başka sunucuya yönlendirmez.
    model: Claude'un bildirdiği model adı (al_masasi girdisi). Verildiyse cevap "model" taşır ({ad, aile, duzey});
        ölçümde yetersiz kalan modelde not Claude'a kullanıcıyı bir kez uyarmasını söyler. Verilmediyse alan yok.
    dil: masanın açılacağı dil ("tr", "az", "en"): Claude'un bildirdiği ya da kurulumun dili. Bilinmeyen değer
        yok sayılır; kullanıcı bu sohbette masadan dil seçtiyse masa onu kullanır.
    ev: ev sahibi (EVLER). ChatGPT'deyse cevap "ev": "chatgpt" taşır: masa adları ve ekranları ona göre kurar; Claude
        modellerine göre yazılmış model notu eklenmez (ChatGPT modelleri ölçülmedi, K7).
    paket: yerel sunucunun paket sorunu (paket_uyarisi). Sorun varsa cevap "paket" taşır ve not Claude'a söyler;
        sorun yoksa (ya da uzak uçta) alan yok.
    kimlik: kurulumun kimliği (KIMLIKLER, yerel sunucu gönderir). Geçerliyse cevap "kimlik" taşır; masa avukat olmayan
        kimlikte avukata özgü ekranları gizler. Verilmediyse ya da bilinmiyorsa alan yok (avukat davranışı).
    """
    out: Dict[str, Any] = {
        "surum": SURUM,
        "ortam": ortam,
        "yetenekler": sorted(set(yetenekler)),
        "moduller": moduller,
        "not": "Masa açıldı. Kullanıcı masada çalışırken yaptığı işi size Arthur Masası notlarıyla bildirir.",
    }
    if ev_chatgpt(ev):
        out["ev"] = "chatgpt"
    # Teslim aracı olmayan uçta (Claude dizini profili) kural söylenmez; cevap sohbette kalır.
    if "al_masaya_yaz" in out["yetenekler"]:
        out["not"] = "Masa açıldı. " + kurallar(ortam)["teslim"] + out["not"][len("Masa açıldı."):]
    if baglayicilar is not None:
        out["baglayicilar"] = baglayicilari_duzenle(baglayicilar)
    if "al_gecmis" in out["yetenekler"]:
        out["not"] += (" Masadaki işlerin geçmişi (%d gün, o anki sonuçlarıyla) bu bilgisayarda tutulur; kullanıcı "
                       "masada daha önce baktığı bir şeyi sorarsa al_gecmis ile bakabilirsiniz." % GECMIS_GUN)
    if bolum in EKRANLAR:
        out["bolum"] = bolum
    if dil_gecerli(dil):
        out["dil"] = dil_gecerli(dil)
    if kimlik_gecerli(kimlik):
        out["kimlik"] = kimlik_gecerli(kimlik)
    # ChatGPT'de model göstergesi yok (K14): modeller ölçülmedi ve modelin kendi beyanı güvenilir değildir (17.11.2026
    # canlı denemede 5.6 Terra kendini "GPT-5" bildirdi). Tanımlarda da alan yoktur (modelsiz).
    if model is not None and not ev_chatgpt(ev):
        out["model"] = model_degerlendir(model)
        if "al_masaya_yaz" in out["yetenekler"]:   # dizin profili: gösterge var, talimat yok
            out["not"] += model_notu(out["model"])
    uyari = paket_uyarisi(paket)
    if uyari:
        out["paket"] = uyari
        out["not"] += PAKET_NOTU
    if ortam == "uzak":
        yerel = yerel_durumu(baglayicilar)
        ana_uc = "al_masaya_yaz" in out["yetenekler"]   # dizin profili başka sunucudan söz etmez, devretmez
        # Claude yereli "bağlı" bildirdiyse kesin devir; hiç bildirmediyse yoklama (önce yerel denenir). Yereli
        # sorunlu bildirdiyse (hata, giriş gerekli) masa burada açılır.
        if yerele_devret and (yerel == "bagli" or (yerel is None and ana_uc)):
            out["yonlendir"] = {"sunucu": YEREL_SUNUCU, "arac": "al_masasi"}
            out["not"] = YONLENDIRME_NOTU if yerel == "bagli" else YOKLAMA_NOTU
            if yerel != "bagli":
                out["yoklama"] = True
        elif yerel == "bagli" and ana_uc:
            out["not"] += YEREL_KAPALI_NOTU
    return out


# --------------------------------------------------------------------------- soru, çalışma ve cevap masada
# Masa yalnız kendi aracının girdisini görür; sohbete yazılan soruyu ve cevabı okuyamaz. Claude soruyu al_masada_basla
# ile yazar, araştırırken her araç masayı açar (adım), cevabı al_masaya_yaz ile verir; ev sahibi her çağrıda masayı yeni
# bir pencerede açar ve pencereler çalışmayı bu kaynağın tarayıcı deposunda paylaşır. Sunucu hiçbirini saklamaz.
class TeslimHatasi(ValueError):
    """Eksik ya da bozuk teslim; çağıran isError olarak döndürür."""


def baslangic_araci(ortam: Optional[str] = None) -> Dict[str, Any]:
    tanim = _baslangic_tanimi(ortam)
    if ortam == "uzak":
        tanim["description"] += UZAK_ARAC_NOTU
    return tanim


def _baslangic_tanimi(ortam: Optional[str] = None) -> Dict[str, Any]:
    k = kurallar(ortam)
    return {
        "name": "al_masada_basla",
        "title": "Soruyu Arthur Masası'na yaz",
        "description": (
            k["ilk"] + " Masa soruyu ve 'çalışıyor'u hemen gösterir, ardından yaptığınız her araç çağrısı "
            "masada canlı bir adım olur; bundan önce yapılan adım masada görünmez. Araştırmayı bitirince cevabı "
            "al_masaya_yaz ile teslim edin. Masa açılmadıysa çağırmayın. Birden çok adımlı işte plan'ı yazın (masada "
            "planlanan adımlar olarak görünür). " + k["netlestirme"] + " Kullanıcının seçimi sonraki mesajla gelir; "
            "o zaman bunu özgün soru ve planla yeniden çağırıp araştırın. Gereksiz soru sormayın: olgular yeterliyse "
            "doğrudan araştırın."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "soru": {"type": "string", "description": "Kullanıcının sorusu, kendi sözleriyle."},
                "plan": {"type": "array", "maxItems": PLAN_AZAMI, "items": {"type": "string"},
                         "description": "Yapacağınız araştırmanın adımları, kısa ve sırayla (ör. 'TBK m. 352'yi getir')."},
                "sorular": {
                    "type": "array", "maxItems": SORU_AZAMI,
                    "description": k["sorular"],
                    "items": {"type": "object", "properties": {
                        "soru": {"type": "string"},
                        "secenekler": {"type": "array", "minItems": 2, "maxItems": 4, "items": {"type": "string"}},
                        "onerilen": {"type": "integer", "minimum": 0,
                                     "description": "Önerdiğiniz seçeneğin sırası (0'dan); öneriniz yoksa vermeyin."}},
                        "required": ["soru", "secenekler"]}},
                "model": dict(MODEL_GIRDISI),
                "masa": dict(MASA_NO_GIRDISI)},
            "required": ["soru"],
        },
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True,
                        "openWorldHint": False},
    }


def baslangic_cevabi(girdi: Dict[str, Any], masa: Dict[str, Any]) -> Dict[str, Any]:
    """al_masada_basla'nın cevabı: masanın durumu (Sohbet ekranında) ve sıradaki adımın hatırlatması."""
    soru = girdi.get("soru")
    if not isinstance(soru, str) or not soru.strip():
        raise TeslimHatasi("soru boş olamaz: kullanıcının sorusunu yazın.")
    k = kurallar(masa.get("ortam"))
    out = dict(masa)
    out["bolum"] = "sohbet"
    out["basla"] = {"soru": _kisalt(soru, 200)}
    plan, sorular = plan_ve_sorular(girdi)
    if plan:
        out["basla"]["plan"] = plan
    if sorular:
        out["basla"]["sorular"] = sorular
    # Kullanıcı sohbet içinde model değiştirmiş olabilir: masa güncel kalır. ChatGPT'de model göstergesi yok (K14).
    if isinstance(girdi.get("model"), str) and masa.get("ev") != "chatgpt":
        out["model"] = model_degerlendir(girdi["model"])
    if sorular:
        out["not"] = ("Sorular masada. Araştırmaya başlamayın; sohbete soruları seçenekleriyle kısaca yazıp (masada da "
                      "seçilebilir) turu bitirin. "
                      "Kullanıcının seçimi sonraki mesajla gelir; o zaman al_masada_basla'yı özgün soru ve planla yeniden "
                      "çağırıp araştırın, cevabı al_masaya_yaz ile teslim edin.")
    else:
        out["not"] = ("Soru masada. Şimdi araştırın (her araç çağrısı masada adım olarak görünür); bitince cevabın "
                      "tamamını al_masaya_yaz ile teslim edin, " + SOHBET_OZETI + " " + k["netlestirme"])
    # Kural bir sonraki mesaj için de hatırlatılır (T007): seçim cevabı ve devam sorusu da önce masaya yazılır.
    out["not"] += " Sonraki mesajda da: " + k["ilk"]
    return out


PLAN_AZAMI = 6
SORU_AZAMI = 3

# Masa numarası (23.11.2026). Bilgisayardaki kurulum Claude Desktop'taki bütün sohbetlerin araç çağrılarını görür; açık
# masa işi kurulumdan okur (CanliMasa) ve yalnız kendi sohbetininkini alır. Kurulum her masa açılışına bir numara verir
# (al_masasi cevabında canli_masa); masa notunda Claude'a söyler, Claude soruyu ve cevabı o numarayla yazar.
MASA_NO_GIRDISI = {"type": "integer", "minimum": 1, "description": (
    "Arthur Masası'nın numarası: masanın notunda (\"Bu masanın numarası N\") ya da al_masasi cevabında "
    "(canli_masa) yazıyorsa aynen yazın; yoksa vermeyin.")}


def masa_no(girdi: Any) -> int:
    """Girdideki geçerli masa numarası; yoksa ya da bozuksa 0."""
    m = (girdi or {}).get("masa") if isinstance(girdi, dict) else None
    return m if isinstance(m, int) and not isinstance(m, bool) and 0 < m < 1_000_000 else 0


def plan_ve_sorular(girdi: Dict[str, Any]) -> "tuple[List[str], List[Dict[str, Any]]]":
    """al_masada_basla girdisindeki plan ve netleştirme soruları, temizlenmiş. Bozuk öğe atlanır, hata değildir:
    masa soruyu her durumda gösterir. Sınırlar: plan 6 adım, 3 soru, soru başına 2-4 seçenek."""
    plan = []
    for p in girdi.get("plan") or []:
        if isinstance(p, str) and p.strip():
            plan.append(_kisalt(p.strip(), 140))
        if len(plan) == PLAN_AZAMI:
            break
    sorular: List[Dict[str, Any]] = []
    for s in girdi.get("sorular") or []:
        if not isinstance(s, dict) or not isinstance(s.get("soru"), str) or not s["soru"].strip():
            continue
        secenekler = [_kisalt(x.strip(), 120) for x in (s.get("secenekler") or [])
                      if isinstance(x, str) and x.strip()][:4]
        if len(secenekler) < 2:
            continue
        o: Dict[str, Any] = {"soru": _kisalt(s["soru"].strip(), 200), "secenekler": secenekler}
        oner = s.get("onerilen")
        if isinstance(oner, int) and not isinstance(oner, bool) and 0 <= oner < len(secenekler):
            o["onerilen"] = oner
        sorular.append(o)
        if len(sorular) == SORU_AZAMI:
            break
    return plan, sorular


def teslim_araci(ortam: Optional[str] = None) -> Dict[str, Any]:
    tanim = _teslim_tanimi()
    if ortam == "uzak":
        tanim["description"] += UZAK_ARAC_NOTU
    return tanim


def _teslim_tanimi() -> Dict[str, Any]:
    # Özellik sırası akışı belirler: soru ve adımlar cevaptan önce yazılır, masa onları önce gösterir.
    adim = {"type": "object", "properties": {
        "durum": {"type": "string", "enum": list(_GECMIS_ADIM), "default": "tamam"},
        "metin": {"type": "string"}}, "required": ["metin"]}
    kaynak = {"type": "object", "properties": {
        "baslik": {"type": "string"},
        "atif": {"type": "string", "description": "Araç yanıtındaki citation, birebir."},
        "url": {"type": "string", "description": "Araç yanıtındaki source_url, birebir; yoksa boş."}},
        "required": ["baslik"]}
    bicimler = list(al_dosya.BICIMLER) if al_dosya else ["docx", "xlsx", "csv", "md", "txt", "html"]
    dosya = {"type": "object", "properties": {
        "ad": {"type": "string", "description": "Dosyanın adı (ör. 'Kira ihtarnamesi taslağı'); uzantı biçimden gelir."},
        "bicim": {"type": "string", "enum": bicimler, "description": (
            "docx (Word), xlsx (Excel), csv, md (Markdown), txt, html. PDF yok: Word'de PDF olarak kaydedilir.")},
        "icerik": {"type": "string", "description": (
            "Dosyanın tamamı. docx, html, md ve txt için Markdown (# başlık, paragraf, liste, **kalın**, tablo, "
            "> alıntı); xlsx ve csv için Markdown tablo (her tablo ayrı sayfa) ya da noktalı virgüllü satırlar.")}},
        "required": ["ad", "bicim"]}
    return {
        "name": "al_masaya_yaz",
        "title": "Cevabı Arthur Masası'na yaz",
        "description": (
            "Arthur Masası bu sohbette açıldıysa (al_masasi çağrıldıysa) kullanıcının sorusuna verdiğiniz cevabı "
            "masaya teslim eder. Masa cevabı Sohbet ekranında, yaptığınız adımlar ve kaynaklarla gösterir; cevaptaki "
            "kanun maddesi atıflarını resmî metinden kendisi teyit eder. Soruyu önce al_masada_basla ile yazın, "
            "araştırmayı bitirince bunu bir kez çağırın; " + SOHBET_OZETI + " Masa açılmadıysa çağırmayın, cevabı "
            "sohbette verin."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "soru": {"type": "string", "description": "Kullanıcının sorusu, kendi sözleriyle."},
                "adimlar": {"type": "array", "items": adim, "maxItems": 30, "description": (
                    "Cevabı hazırlarken yaptıklarınız, sırayla ve kısa: hangi kaynağa baktınız, ne buldunuz "
                    "(ör. 'TBK m. 344 resmî metinden getirildi', 'Yargıtay'da 12 karar tarandı, 3'ü ilgili'). "
                    "Veri çekilemeyen adım hata ya da uyar.")},
                "cevap": {"type": "string", "description": (
                    "Cevabın tamamı, Markdown: ## başlık, madde işaretli ve numaralı liste, **kalın**, tablo, > alıntı. "
                    "Atıfları araç yanıtındaki citation ile birebir yazın; veri çekilemediyse UYARI satırını koyun.")},
                "kaynaklar": {"type": "array", "items": kaynak, "maxItems": 40, "description": (
                    "Dayandığınız mevzuat ve kararlar. Bağlantı uydurmayın.")},
                "dosyalar": {"type": "array", "items": dosya, "maxItems": 5, "description": (
                    "Kullanıcı dosya istediyse (Word, Excel, CSV, Markdown, metin, HTML) dosyanın içeriği. Masa dosyayı "
                    "cevabın altında gösterir: bilgisayardaki kurulum Belgeler içindeki ArthurLegal klasörüne kaydeder, kullanıcı "
                    "masadan açar ya da indirir. Dosyayı kod ortamında ayrıca üretmeyin. Dosyayı zaten sohbette "
                    "ürettiyseniz ve içeriğini yazamıyorsanız yalnız ad ve biçim verin: masa dosyanın sohbette "
                    "olduğunu söyler. cevap alanına dosyanın kısa tanıtımını yazın.")},
                "masa": dict(MASA_NO_GIRDISI),
            },
            "required": ["soru", "cevap"],
        },
        # Salt okur işareti bilinçli: araç cevabı kullanıcının kendi masasına (ve yerelde masa geçmişine) yazar, dışarı
        # bir şey göndermez ve hiçbir kaydı silmez. Her cevap bu araçla teslim edildiği için False olsaydı istemci her
        # cevapta onay sorabilirdi.
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True,
                        "openWorldHint": False},
    }


def teslim_dosyalari(girdi: Dict[str, Any], klasor: Optional[str] = None) -> "tuple[List[Dict[str, Any]], str]":
    """Teslimdeki dosyalar: (masanın ve geçmişin tutacağı bilgi, Claude'a not). Biçim ya da içerik bozuksa TeslimHatasi.

    klasor: bilgisayardaki kurulumun dosya klasörü. Verilirse dosyalar oraya yazılır ({ad, bicim, boyut, kayit, yol});
        yazılamazsa cevap yine teslim edilir, dosya masada indirilebilir kalır ("hata"). Uzak uç vermez: dosya hiçbir
        sunucuda saklanmaz, masa indirirken içeriği al_dosya ile yeniden kurdurur.
    """
    if girdi.get("dosyalar") is None:
        return [], ""
    if al_dosya is None:
        raise TeslimHatasi("Bu masa dosya teslimini bilmiyor: dosyayı sohbette verin.")
    try:
        dosyalar = al_dosya.dosyalari_duzenle(girdi.get("dosyalar"))
        if klasor:
            try:
                bilgi = al_dosya.kaydet(dosyalar, klasor)
            except OSError as e:
                bilgi = [dict(al_dosya.ozet(d, al_dosya.uret(d["bicim"], d["icerik"]) if d.get("icerik") else None),
                              hata=_kisalt(str(e), 160)) for d in dosyalar]
        else:   # uzak uç: yalnız doğrular ve boyutu söyler, saklamaz
            bilgi = [al_dosya.ozet(d, al_dosya.uret(d["bicim"], d["icerik"], os.path.splitext(d["ad"])[0])
                                   if d.get("icerik") else None) for d in dosyalar]
    except al_dosya.DosyaHatasi as e:
        raise TeslimHatasi("dosyalar: %s" % e) from None
    if not bilgi:
        return [], ""
    kayitli = [b for b in bilgi if b.get("yol")]
    sohbette = [b["ad"] for b in bilgi if b.get("sohbette")]
    if kayitli:
        not_ = (" Dosyalar bu bilgisayara kaydedildi ve masada açılıp indirilebilir: %s. Sohbetteki özette dosyanın "
                "adını ve klasörünü söyleyin." % "; ".join(b["yol"] for b in kayitli))
    elif any(b.get("hata") for b in bilgi):
        not_ = " Dosyalar bilgisayara kaydedilemedi, masadan indirilebilir: %s." % bilgi[0]["hata"]
    elif len(sohbette) < len(bilgi):
        not_ = " Dosyalar masada indirilebilir."
    else:
        not_ = ""
    if sohbette:
        not_ += (" İçeriği yazılmayan dosya (%s) yalnız sohbette: masa kullanıcıya sohbete dönmesini söyler."
                 % ", ".join(sohbette))
    return bilgi, not_


def teslim_cevabi(girdi: Dict[str, Any], masa: Dict[str, Any], gecmis: Optional["Gecmis"] = None,
                  dosya_klasoru: Optional[str] = None) -> Dict[str, Any]:
    """al_masaya_yaz'ın cevabı: masanın durumu (masa_cevabi, Sohbet ekranında) ve kısa teslim özeti.

    Cevap metni geri yazılmaz: masa onu araç girdisinden okur, Claude'un bağlamı ikinci kez dolmaz.
    gecmis: yerel sunucunun geçmiş deposu. Verilirse cevap teslim anında (girdi doğrulandıktan sonra) diske yazılır
        ve kaydın kimliği teslim.gecmis_id ile döner; masa atıf teyidini bitirince aynı kaydı tamamlar, ikinci kayıt
        açmaz. Uzak uç vermez: orada hiçbir sorgu saklanmaz.
    dosya_klasoru: dosyaların kaydedileceği klasör (teslim_dosyalari); teslim.dosyalar dosyaların bilgisini taşır,
        içeriğini değil.
    """
    soru, cevap = girdi.get("soru"), girdi.get("cevap")
    if not isinstance(cevap, str) or not cevap.strip():
        raise TeslimHatasi("cevap boş olamaz: cevabın tamamını Markdown olarak yazın.")
    if soru is not None and not isinstance(soru, str):
        raise TeslimHatasi("soru metin olmalı.")
    for alan in ("adimlar", "kaynaklar"):
        if girdi.get(alan) is not None and not isinstance(girdi.get(alan), list):
            raise TeslimHatasi("%s bir liste olmalı." % alan)
    dosyalar, dosya_notu = teslim_dosyalari(girdi, dosya_klasoru)
    out = dict(masa)
    out["bolum"] = "sohbet"
    out["teslim"] = {"soru": _kisalt(soru, 200), "karakter": len(cevap),
                     "adim": len(girdi.get("adimlar") or []), "kaynak": len(girdi.get("kaynaklar") or [])}
    if dosyalar:
        out["teslim"]["dosyalar"] = dosyalar
    kimlik = gecmis.cevap_kaydet(girdi, dosyalar) if gecmis is not None else None
    if kimlik:
        out["teslim"]["gecmis_id"] = kimlik
    out["not"] = ("Cevap masaya teslim edildi. Şimdi sohbete cevabın iki üç cümlelik özetini yazın ve tamamının "
                  "masada olduğunu söyleyin; cevabın tamamını sohbete ikinci kez yazmayın. Masa cevaptaki madde "
                  "atıflarını resmî metinden teyit eder; doğrulanamayan atıf olursa bir sonraki mesajda masa notuyla "
                  "bildirir." + dosya_notu)
    return out


# Masanın dosya düğmeleri (Aç, Klasörde göster, İndir). Yalnız masa çağırır (görünürlük "app"): Claude'un listesinde
# yoktur. uret: içerikten dosya kurar ve verir (uzak uç; hiçbir şey saklanmaz); indir, ac, goster: bilgisayardaki
# kurulumun dosya klasöründeki bir dosya (yalnız o klasör, yalnız bilinen uzantı).
def dosya_araci(ortam: Optional[str] = None) -> Dict[str, Any]:
    islemler = ["uret"] if ortam == "uzak" else ["uret", "indir", "ac", "goster"]
    return {
        "name": "al_dosya",
        "title": "Arthur Masası dosyaları",
        "description": ("Yalnız Arthur Masası kendisi çağırır: teslim edilen dosyayı açar, klasörde gösterir ya da "
                        "indirir. Siz çağırmayın; dosyayı al_masaya_yaz'ın dosyalar alanıyla teslim edin."),
        "inputSchema": {"type": "object", "properties": {
            "islem": {"type": "string", "enum": islemler},
            "ad": {"type": "string", "description": "Dosyanın adı (indir, ac, goster: kayıtlı adı)."},
            "bicim": {"type": "string", "description": "uret: dosyanın biçimi."},
            "icerik": {"type": "string", "description": "uret: dosyanın içeriği."}},
            "required": ["islem"]},
        "annotations": {"readOnlyHint": ortam == "uzak", "destructiveHint": False, "idempotentHint": True,
                        "openWorldHint": False},
        "_meta": {"ui": {"visibility": ["app"]}},
    }


def dosya_uret(girdi: Dict[str, Any]) -> Dict[str, Any]:
    """al_dosya islem=uret: içerikten dosya (base64) ve indirme adı; hiçbir şey saklanmaz. Bozuk istek DosyaHatasi."""
    if al_dosya is None:
        raise ValueError("Bu masa dosya kurmayı bilmiyor.")
    d = al_dosya.dosyalari_duzenle([{"ad": girdi.get("ad"), "bicim": girdi.get("bicim"),
                                     "icerik": girdi.get("icerik")}])[0]
    if d.get("sohbette"):
        raise al_dosya.DosyaHatasi("icerik boş: bu dosya yalnız sohbette.")
    return al_dosya.indirme(d["ad"], d["bicim"], al_dosya.uret(d["bicim"], d["icerik"], os.path.splitext(d["ad"])[0]))


# --------------------------------------------------------------------------- kurulumdan canlı masa
# ChatGPT masaüstünde (K25) arayüzü yalnız al_masasi taşır; Claude Desktop'ta (23.11.2026) tam ekrandaki masa öteki
# araçların pencereleri açılmasa da işi buradan okur. Bilgisayardaki kurulum soruyu, araştırma adımlarını ve cevabı bu
# süreçte bellekte tutar, masa al_masa_durumu ile yoklar. Hiçbiri diske yazılmaz (cevap zaten teslim anında yerel
# geçmişe yazılıyor) ve hiçbir sunucuya gitmez. Uzak uç bunu kullanmaz. Kurulum bütün sohbetlerin işini görür: çalışma
# ve cevap masa numarasını (masa_no) taşır, masa yalnız kendi sohbetinin işini alır.
class CanliMasa:
    ADIM_AZAMI = 40
    SONUC_SINIRI = 30000   # karakter: kartlı adımın sonucu bundan büyükse masaya gitmez, satır özetsiz kalır

    def __init__(self) -> None:
        self._kilit = threading.Lock()
        self._surum = 0
        self._sayac = 0
        self._calisma: Optional[Dict[str, Any]] = None
        self._cevap: Optional[Dict[str, Any]] = None
        # Masanın kaçıncı kez açıldığı: model aynı sohbette al_masasi'yi yeniden çağırırsa eski masa bunu görüp tek
        # satıra iner (iki masa aynı akışı alt alta göstermez, 21.11.2026).
        self._masa = 0
        # En son masanın açıldığı an: numaralar kurulum yeniden başlayınca 1'den başlar; masa, numarasız devam sorusunu
        # alırken numarasının bu açılışa ait olduğunu bununla anlar (dünkü sohbetin 1 numaralı masası, 24.11.2026).
        self._masa_zaman = 0

    @staticmethod
    def _simdi() -> int:
        return int(datetime.now().timestamp() * 1000)

    @staticmethod
    def _girdi_ozeti(girdi: Any) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        for k, v in (girdi.items() if isinstance(girdi, dict) else []):
            if isinstance(v, str) and v.strip():
                out[k] = _kisalt(v, 200)
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                out[k] = v
            elif isinstance(v, list) and v and all(isinstance(x, (str, int)) and not isinstance(x, bool) for x in v):
                out[k] = [_kisalt(x, 40) if isinstance(x, str) else x for x in v[:10]]   # madde_no: ["344", "345"]
            if len(out) >= 8:
                break
        return out

    def _yeni_calisma(self, soru: str = "", plan: Any = None, sorular: Any = None, masa: int = 0) -> Dict[str, Any]:
        self._sayac += 1
        return {"id": "%x-%d" % (self._simdi(), self._sayac), "soru": soru, "plan": plan or [], "sorular": sorular or [],
                "basla": self._simdi(), "bitti": 0, "adimlar": [], "masa": masa}

    def masa_acildi(self) -> int:
        """al_masasi her çağrıldığında: yeni masanın numarası (canli_masa)."""
        with self._kilit:
            self._masa += 1
            self._masa_zaman = self._simdi()
            return self._masa

    def basla(self, girdi: Dict[str, Any]) -> None:
        plan, sorular = plan_ve_sorular(girdi or {})
        soru = _kisalt((girdi or {}).get("soru"), 200)
        masa = masa_no(girdi)
        with self._kilit:
            c = self._calisma
            # Netleştirme sorusundan sonra aynı soru yeniden başlatılırsa (kullanıcı seçimi geldi) aynı çalışma sürer.
            if c and not c["bitti"] and c["soru"] == soru and soru:
                c.update(plan=plan, sorular=sorular)
                if masa:
                    c["masa"] = masa
            else:
                self._calisma = self._yeni_calisma(soru, plan, sorular, masa)
            self._cevap = None
            self._surum += 1

    def adim_basladi(self, arac: str, girdi: Any) -> str:
        """Açık bir soru varken adımı yazar ve kimliğini döndürür; yoksa "" (yazılmaz). Masanın kendi çağrıları
        (atıf teyidi, arama ekranı) cevaptan sonra gelir: yeni çalışma açıp cevabı ekrandan kaldırmamalı."""
        with self._kilit:
            if self._calisma is None or self._calisma["bitti"]:
                return ""
            self._sayac += 1
            kimlik = "a%d" % self._sayac
            adimlar = self._calisma["adimlar"]
            if len(adimlar) < self.ADIM_AZAMI:
                adimlar.append({"id": kimlik, "arac": arac, "girdi": self._girdi_ozeti(girdi), "durum": "suruyor",
                                "zaman": self._simdi()})
            self._surum += 1
            return kimlik

    def adim_bitti(self, kimlik: str, veri: Any = None, hata: Optional[str] = None) -> None:
        with self._kilit:
            if self._calisma is None:
                return
            for a in self._calisma["adimlar"]:
                if a["id"] == kimlik:
                    a["durum"] = "hata" if hata else "bitti"
                    if hata:
                        a["hata"] = _kisalt(hata, 200)
                    elif isinstance(veri, dict):
                        try:
                            if len(json.dumps(veri, ensure_ascii=False)) <= self.SONUC_SINIRI:
                                a["veri"] = veri
                        except (TypeError, ValueError):
                            pass
                    self._surum += 1
                    return

    def teslim(self, girdi: Dict[str, Any], gecmis_id: Optional[str] = None,
               dosyalar: Optional[List[Dict[str, Any]]] = None) -> None:
        """dosyalar: teslimin kaydettiği dosyaların bilgisi (teslim.dosyalar); içerik bellekte tutulmaz."""
        g = girdi or {}
        masa = masa_no(g)
        with self._kilit:
            # Soru masaya yazılmadan teslim edildiyse (ya da bitmiş bir işin ardından) cevap kendi çalışmasını açar.
            if self._calisma is None or (self._calisma["bitti"] and not _ayni_soru(self._calisma["soru"], g.get("soru"))):
                self._calisma = self._yeni_calisma(_kisalt(g.get("soru"), 200), masa=masa)
            self._calisma["bitti"] = self._simdi()
            if masa:
                self._calisma["masa"] = masa
            self._sayac += 1
            self._cevap = {"id": "c%d" % self._sayac, "gecmis_id": gecmis_id, "calisma": self._calisma["id"],
                           "masa": self._calisma.get("masa") or 0,
                           "girdi": {k: g.get(k) for k in ("soru", "adimlar", "cevap", "kaynaklar") if g.get(k) is not None}}
            if dosyalar:
                self._cevap["girdi"]["dosyalar"] = [{k: v for k, v in d.items() if k != "icerik"} for d in dosyalar]
            self._surum += 1

    def durum(self, girdi: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        bilinen = (girdi or {}).get("surum")
        with self._kilit:
            if isinstance(bilinen, int) and bilinen == self._surum:
                return {"surum": self._surum, "degismedi": True, "masa": self._masa, "masa_zaman": self._masa_zaman}
            return {"surum": self._surum, "masa": self._masa, "masa_zaman": self._masa_zaman,
                    "calisma": json.loads(json.dumps(self._calisma)) if self._calisma else None,
                    "cevap": json.loads(json.dumps(self._cevap)) if self._cevap else None}


def canli_araci() -> Dict[str, Any]:
    """al_masa_durumu: yalnız masa çağırır (MCP Apps görünürlüğü "app"); model listesinde görünmemelidir."""
    return {
        "name": "al_masa_durumu",
        "title": "Arthur Masası durumu",
        "description": ("Yalnız Arthur Masası kendisi çağırır: açık masa soruyu, araştırma adımlarını ve cevabı "
                        "bununla gösterir. Siz çağırmayın."),
        "inputSchema": {"type": "object", "properties": {
            "surum": {"type": "integer", "description": "Masanın bildiği son durum sürümü; aynıysa yalnız sürüm döner."}}},
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
        "_meta": {"ui": {"visibility": ["app"]}},
    }


# --------------------------------------------------------------------------- masa geçmişi
# Masada yapılan iş (arama, madde, içtihat, atıf teyidi, Claude'a giden istek) o anki sonucuyla birlikte
# yalnız bu bilgisayarda tutulur. Atıf teyidinde yapıştırılan metin değil, yalnız bulunan atıflar gelir;
# UYAP işi hiç yazılmaz. Günlüğe sorgu metni yazılmaz.
GECMIS_GUN = 90
GECMIS_AZAMI = 2000
GECMIS_KATEGORILER = ("mevzuat", "ictihat", "atif", "claude", "akis")
# Kaydedilmiş iş akışları (kategori "akis") geçmiş değildir: süre ve sayı sınırına girmez, "temizle" onları silmez;
# yalnız kullanıcı tek tek siler.
AKIS_AZAMI = 200
GECMIS_TURLERI = ("mevzuat-liste", "kurum", "madde", "atif", "ictihat", "claude", "cevap", "akis")
_GECMIS_ADIM = ("tamam", "uyar", "hata")
_GECMIS_KAYIT_SINIRI = 600_000   # bayt; anlık sonuç bundan büyükse kayıt sonuçsuz saklanır
_GECMIS_SORGU_SINIRI = 20_000
_GECMIS_KIMLIK = re.compile(r"^\d{8}-\d{6}-[0-9a-f]{6}$")
# Masanın sohbetleri (3.5.3, kullanıcı: "Yeni sohbet" ve önceki sohbetlerin başlıkları): her cevap kaydı masada hangi
# sohbete ait olduğunu taşır ({id, baslik}; kimliği masa üretir). Sohbeti yazılmamış eski cevap kendi başına bir
# sohbettir ("k-" + kayıt kimliği).
_SOHBET_KIMLIK = re.compile(r"^s\d{8}-\d{6}-[0-9a-f]{6}$")
_ESKI_SOHBET = re.compile(r"^k-(\d{8}-\d{6}-[0-9a-f]{6})$")
SOHBET_LISTE_AZAMI = 50
SOHBET_TUR_AZAMI = 40
_KATLA = str.maketrans("İIıŞşĞğÜüÖöÇçÂâÎîÛû", "iiissgguuooccaaiiuu")


GECMIS_OKUMA_ISLEMLERI = ("listele", "getir", "kaydet", "sohbetler", "sohbet")   # al_gecmis
GECMIS_SILME_ISLEMLERI = ("sil", "temizle")                                     # al_gecmis_sil


class GecmisHatasi(ValueError):
    """Geçersiz istek ya da okunamayan kayıt; çağıran isError olarak döndürür."""


def gecmis_araci() -> Dict[str, Any]:
    return {
        "name": "al_gecmis",
        "title": "Arthur Masası geçmişi",
        "description": (
            "Arthur Masası'nda yapılan işlerin bu bilgisayardaki geçmişi (%d gün): mevzuat ve kurum kararı "
            "aramaları, getirilen maddeler, içtihat aramaları, atıf teyitleri, masadan Claude'a gönderilen "
            "istekler ve masaya teslim edilen cevaplar, o anki sonuçlarıyla; ayrıca kullanıcının kaydettiği iş "
            "akışları (kategori akis: süresiz). islem: listele (kategori, ara), getir (id), kaydet (kayit; masa kullanır), sohbetler "
            "(masanın sohbetleri, en yeni önce: kimlik, ad, soru sayısı), sohbet (sohbet: o sohbetin soru ve cevapları, "
            "eskiden yeniye). Kullanıcı masada daha önce baktığı bir şeyi sorarsa listele ve getir ile bakın; kayıttaki sonuç "
            "o günkü haldir, güncel hali için kaynağı yeniden sorgulayın. kaydet'i yalnız kullanıcı isterse çağırın. Kayıt "
            "silmek ve geçmişi temizlemek al_gecmis_sil ile yapılır." % GECMIS_GUN),
        "inputSchema": {
            "type": "object",
            "properties": {
                "islem": {"type": "string", "enum": list(GECMIS_OKUMA_ISLEMLERI), "default": "listele"},
                "sohbet": {"type": "string", "description": "sohbet: sohbetin kimliği (sohbetler listesinden)."},
                "kategori": {"type": "string", "enum": list(GECMIS_KATEGORILER),
                             "description": "listele: yalnız bu tür işler."},
                "ara": {"type": "string", "description": "listele: başlıkta ve adımlarda geçen ifade."},
                "en_fazla": {"type": "integer", "minimum": 1, "maximum": 500, "default": 200},
                "id": {"type": "string", "description": "getir: kaydın kimliği."},
                "kayit": {"type": "object", "description": (
                    "kaydet: {ekran, kategori, tur, baslik, adimlar: [[tamam|uyar|hata, metin]], sorgu, anlik, sohbet: {id, baslik}}.")},
            },
        },
        # kaydet yazdığı için salt okur değil; silmediği için yıkıcı değil.
        "annotations": {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False,
                        "openWorldHint": False},
    }


def gecmis_sil_araci() -> Dict[str, Any]:
    """Masa geçmişinden kayıt silme ve geçmişi temizleme: yıkıcı olduğu için al_gecmis'ten ayrı bir araçtır."""
    return {
        "name": "al_gecmis_sil",
        "title": "Arthur Masası geçmişinden sil",
        "description": (
            "Arthur Masası geçmişinden bir kaydı siler (islem: sil, id) ya da geçmişi temizler (islem: temizle; "
            "kayıtlı iş akışları, kategori akis, silinmez). Geri alınamaz. Yalnız kullanıcı açıkça isterse çağırın; "
            "masadaki Sil ve Geçmişi temizle düğmeleri bu aracı kullanır."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "islem": {"type": "string", "enum": list(GECMIS_SILME_ISLEMLERI)},
                "id": {"type": "string", "description": "sil: kaydın kimliği (al_gecmis listele ya da getir'den)."},
            },
            "required": ["islem"],
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": True,
                        "openWorldHint": False},
    }


def gecmis_cagir(gecmis: "Gecmis", arac: str, g: Dict[str, Any]) -> Dict[str, Any]:
    """al_gecmis ve al_gecmis_sil çağrısını yürütür: her araç yalnız kendi işlemlerini yapar (silme al_gecmis'ten
    yapılamaz, al_gecmis_sil okumaz). Geçersiz istekte GecmisHatasi."""
    islem = g.get("islem") or ("listele" if arac == "al_gecmis" else "")
    izinli = GECMIS_SILME_ISLEMLERI if arac == "al_gecmis_sil" else GECMIS_OKUMA_ISLEMLERI
    if islem not in izinli:
        if arac == "al_gecmis" and islem in GECMIS_SILME_ISLEMLERI:
            raise GecmisHatasi("%s al_gecmis ile yapılmaz; al_gecmis_sil kullanın." % islem)
        raise GecmisHatasi("%s bu işlemi yapmaz: %s (%s)" % (arac, islem or "(boş)", ", ".join(izinli)))
    return gecmis.cagir(dict(g, islem=islem))


def _katla(s: Any) -> str:
    return str(s or "").translate(_KATLA).lower()


def _kisalt(s: Any, n: int) -> str:
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def _ayni_soru(a: Any, b: Any) -> bool:
    """İki soru aynı mı (kısaltılmış biçimiyle de): baştan 150 karakter, büyük-küçük harf ve boşluk farkı sayılmaz."""
    x, y = (_kisalt(v, 200).rstrip("…").lower()[:150] for v in (a, b))
    return bool(x) and x == y


class Gecmis:
    """Kayıt başına bir JSON dosyası (<kimlik>.json) ve özetlerin dizini (dizin.json), en yeni önce.

    Kimlik zaman damgasıyla başlar; eskiyen kayıt (``gun``) ve sınırı (``azami``) aşan en eski kayıt her
    yazışta ve listelemede silinir. Yazma geçici dosya + değiştirme ile yapılır: yarım dosya kalmaz.
    """

    def __init__(self, klasor: str, gun: int = GECMIS_GUN, azami: int = GECMIS_AZAMI) -> None:
        self.klasor = klasor
        self.gun = gun
        self.azami = azami
        self._kilit = threading.Lock()

    # ---- dosya ----
    def _yol(self, ad: str) -> str:
        return os.path.join(self.klasor, ad)

    def _yaz(self, ad: str, veri: Any) -> None:
        os.makedirs(self.klasor, exist_ok=True)
        gecici = self._yol(ad + ".yaziliyor")
        with open(gecici, "w", encoding="utf-8") as fh:
            json.dump(veri, fh, ensure_ascii=False, separators=(",", ":"))
        os.replace(gecici, self._yol(ad))

    def _dizin(self) -> List[Dict[str, Any]]:
        try:
            with open(self._yol("dizin.json"), encoding="utf-8") as fh:
                kayitlar = json.load(fh).get("kayitlar")
            if isinstance(kayitlar, list):
                return [k for k in kayitlar if isinstance(k, dict) and _GECMIS_KIMLIK.match(str(k.get("id", "")))]
        except (OSError, ValueError, AttributeError):
            pass
        return self._dizini_kur()

    def _dizini_kur(self) -> List[Dict[str, Any]]:
        """Dizin yoksa ya da bozuksa kayıt dosyalarından yeniden kurulur."""
        out = []
        try:
            adlar = sorted((a for a in os.listdir(self.klasor) if a.endswith(".json") and _GECMIS_KIMLIK.match(a[:-5])),
                           reverse=True)
        except OSError:
            return []
        for ad in adlar:
            try:
                with open(self._yol(ad), encoding="utf-8") as fh:
                    out.append(self._ozet(json.load(fh)))
            except (OSError, ValueError):
                continue
        return out

    @staticmethod
    def _ozet(k: Dict[str, Any]) -> Dict[str, Any]:
        ozet = {a: k.get(a) for a in ("id", "zaman", "ekran", "kategori", "tur", "baslik", "adimlar")}
        ozet["anlik"] = k.get("anlik") is not None
        if isinstance(k.get("sohbet"), dict):
            ozet["sohbet"] = k["sohbet"]
        return ozet

    @staticmethod
    def _sohbet_alani(s: Any) -> Optional[Dict[str, Any]]:
        """Kayıttaki sohbet alanı: geçerli kimlik ve kısaltılmış ad; değilse yok sayılır (kayıt yine yazılır)."""
        if not isinstance(s, dict) or not _SOHBET_KIMLIK.match(str(s.get("id") or "")):
            return None
        alan = {"id": str(s["id"]), "baslik": _kisalt(s.get("baslik"), 120)}
        if s.get("web") is True:   # masanın kaynak anahtarı (T016): Geçmiş'ten açılan sohbet anahtarı korur
            alan["web"] = True
        return alan

    @staticmethod
    def _sohbet_kimligi(k: Dict[str, Any]) -> Optional[str]:
        """Cevap kaydının sohbeti; cevap değilse None. Sohbeti yazılmamış eski cevap kendi başına bir sohbettir."""
        if k.get("kategori") != "claude" or k.get("tur") != "cevap":
            return None
        s = k.get("sohbet")
        if isinstance(s, dict) and _SOHBET_KIMLIK.match(str(s.get("id") or "")):
            return str(s["id"])
        return "k-" + str(k.get("id"))

    def _buda(self, dizin: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        sinir = (datetime.now() - timedelta(days=self.gun)).strftime("%Y%m%d-%H%M%S")
        kalan, silinecek = [], []
        gecmis_sayisi = akis_sayisi = 0
        for k in dizin:
            if k.get("kategori") == "akis":
                tut = akis_sayisi < AKIS_AZAMI
                akis_sayisi += tut
            else:
                tut = k["id"][:15] >= sinir and gecmis_sayisi < self.azami
                gecmis_sayisi += tut
            (kalan if tut else silinecek).append(k)
        for k in silinecek:
            try:
                os.remove(self._yol(k["id"] + ".json"))
            except OSError:
                pass
        return kalan

    # ---- işlemler ----
    def cagir(self, g: Dict[str, Any]) -> Dict[str, Any]:
        islem = g.get("islem") or "listele"
        with self._kilit:
            if islem == "listele":
                return self.listele(g.get("kategori"), g.get("ara"), g.get("en_fazla"))
            if islem == "getir":
                return self.getir(g.get("id"))
            if islem == "kaydet":
                return self.kaydet(g.get("kayit"))
            if islem == "sil":
                return self.sil(g.get("id"))
            if islem == "temizle":
                return self.temizle()
            if islem == "sohbetler":
                return self.sohbetler(g.get("en_fazla"))
            if islem == "sohbet":
                return self.sohbet(g.get("sohbet"))
        raise GecmisHatasi("Bilinmeyen işlem: %s (listele, getir, kaydet, sil, temizle, sohbetler, sohbet)" % islem)

    def _kalan(self) -> List[Dict[str, Any]]:
        dizin = self._dizin()
        kalan = self._buda(dizin)
        if len(kalan) != len(dizin):
            self._yaz("dizin.json", {"surum": 1, "kayitlar": kalan})
        return kalan

    def sohbetler(self, en_fazla: Optional[int] = None) -> Dict[str, Any]:
        """Masanın sohbetleri, en son cevabı en yeni olan önce: kimlik, ad (sohbetin adı ya da ilk sorusu), ilk ve son
        cevabın zamanı, soru sayısı. Yalnız masaya teslim edilen cevaplar (kategori claude, tür cevap) sayılır."""
        gruplar: Dict[str, Dict[str, Any]] = {}
        for k in self._kalan():   # en yeni önce
            sid = self._sohbet_kimligi(k)
            if not sid:
                continue
            g = gruplar.get(sid)
            if g is None:
                g = gruplar[sid] = {"id": sid, "baslik": "", "son": k.get("zaman"), "ilk": k.get("zaman"), "soru_sayisi": 0}
            g["soru_sayisi"] += 1
            g["ilk"] = k.get("zaman")
            s = k.get("sohbet") if isinstance(k.get("sohbet"), dict) else {}
            g["_ad"] = s.get("baslik") or g.get("_ad") or ""
            g["baslik"] = g["_ad"] or _kisalt(k.get("baslik"), 120)   # ad yoksa en eski sorusu kalır
        try:
            n = max(1, min(SOHBET_LISTE_AZAMI, int(en_fazla or 20)))
        except (TypeError, ValueError):
            n = 20
        liste = [{a: v for a, v in g.items() if not a.startswith("_")} for g in gruplar.values()]
        return {"sohbetler": liste[:n], "toplam": len(liste), "saklama_gun": self.gun}

    def sohbet(self, kimlik: Any) -> Dict[str, Any]:
        """Bir sohbetin cevap kayıtları (tam: cevap, adımlar, teyit), eskiden yeniye; en çok SOHBET_TUR_AZAMI."""
        kimlik = str(kimlik or "")
        eski = _ESKI_SOHBET.match(kimlik)
        if not eski and not _SOHBET_KIMLIK.match(kimlik):
            raise GecmisHatasi("Geçersiz sohbet kimliği.")
        kimlikler = [k["id"] for k in self._kalan() if self._sohbet_kimligi(k) == kimlik]
        kayitlar = []
        for kid in reversed(kimlikler[:SOHBET_TUR_AZAMI]):
            try:
                with open(self._yol(kid + ".json"), encoding="utf-8") as fh:
                    kayitlar.append(json.load(fh))
            except (OSError, ValueError):
                continue
        if not kayitlar:
            raise GecmisHatasi("Bu sohbet yok; silinmiş ya da süresi dolmuş olabilir.")
        s = next((k["sohbet"] for k in kayitlar if isinstance(k.get("sohbet"), dict) and k["sohbet"].get("baslik")), None)
        baslik = (s or {}).get("baslik") or _kisalt(kayitlar[0].get("baslik"), 120)
        return {"sohbet": {"id": kimlik, "baslik": baslik}, "kayitlar": kayitlar, "toplam": len(kimlikler),
                "saklama_gun": self.gun}

    def listele(self, kategori: Optional[str] = None, ara: Optional[str] = None,
                en_fazla: Optional[int] = None) -> Dict[str, Any]:
        dizin = self._dizin()
        kalan = self._buda(dizin)
        if len(kalan) != len(dizin):
            self._yaz("dizin.json", {"surum": 1, "kayitlar": kalan})
        secili = [k for k in kalan if not kategori or k.get("kategori") == kategori]
        if ara and str(ara).strip():
            q = _katla(ara)
            secili = [k for k in secili if q in _katla(k.get("baslik")) or
                      any(q in _katla(a[1]) for a in (k.get("adimlar") or []) if isinstance(a, list) and len(a) > 1)]
        try:
            n = max(1, min(500, int(en_fazla or 200)))
        except (TypeError, ValueError):
            n = 200
        return {"kayitlar": secili[:n], "toplam": len(secili), "saklama_gun": self.gun}

    def getir(self, kimlik: Any) -> Dict[str, Any]:
        kimlik = str(kimlik or "")
        if not _GECMIS_KIMLIK.match(kimlik):
            raise GecmisHatasi("Geçersiz kayıt kimliği.")
        try:
            with open(self._yol(kimlik + ".json"), encoding="utf-8") as fh:
                return {"kayit": json.load(fh), "saklama_gun": self.gun}
        except FileNotFoundError:
            raise GecmisHatasi("Bu kayıt yok; silinmiş ya da süresi dolmuş olabilir.") from None
        except (OSError, ValueError):
            raise GecmisHatasi("Kayıt okunamadı.") from None

    def kaydet(self, kayit: Any) -> Dict[str, Any]:
        if not isinstance(kayit, dict):
            raise GecmisHatasi("kayit bir nesne olmalı.")
        ekran = str(kayit.get("ekran") or "")
        if ekran not in EKRANLAR or ekran == "uyap":
            raise GecmisHatasi("Bu ekranın işi geçmişe yazılmaz.")
        kategori, tur = kayit.get("kategori"), kayit.get("tur")
        if kategori not in GECMIS_KATEGORILER or tur not in GECMIS_TURLERI:
            raise GecmisHatasi("Bilinmeyen kategori ya da tür.")
        baslik = _kisalt(kayit.get("baslik"), 300)
        if not baslik:
            raise GecmisHatasi("baslik boş olamaz.")
        adimlar = []
        for a in (kayit.get("adimlar") or [])[:10]:
            if isinstance(a, (list, tuple)) and len(a) >= 2 and a[0] in _GECMIS_ADIM:
                adimlar.append([a[0], _kisalt(a[1], 300)])
        sorgu = kayit.get("sorgu")
        if sorgu is not None and (not isinstance(sorgu, dict) or
                                  len(json.dumps(sorgu, ensure_ascii=False)) > _GECMIS_SORGU_SINIRI):
            raise GecmisHatasi("sorgu bir nesne olmalı ve %d karakteri aşmamalı." % _GECMIS_SORGU_SINIRI)
        simdi = datetime.now().astimezone()
        kimlik = simdi.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(3)
        zaman = simdi.isoformat(timespec="seconds")
        # Kimlik var olan bir kaydı gösteriyorsa o kayıt tamamlanır (teslim anında yazılan cevaba masanın atıf teyidi
        # eklenir): kimlik, zaman ve listedeki yeri değişmez. Bilinmeyen kimlik yok sayılır, yeni kayıt açılır.
        eski = str(kayit.get("id") or "")
        var_olan = None
        if _GECMIS_KIMLIK.match(eski):
            try:
                with open(self._yol(eski + ".json"), encoding="utf-8") as fh:
                    var_olan = json.load(fh)
            except (OSError, ValueError):
                var_olan = None
        if isinstance(var_olan, dict):
            kimlik, zaman = eski, str(var_olan.get("zaman") or zaman)
        tam = {"id": kimlik, "zaman": zaman, "ekran": ekran, "kategori": kategori,
               "tur": tur, "baslik": baslik, "adimlar": adimlar, "sorgu": sorgu, "anlik": kayit.get("anlik")}
        # Sohbet: masanın yazdığı; tamamlanan kayıtta masa yazmadıysa eskisi korunur.
        sohbet = self._sohbet_alani(kayit.get("sohbet"))
        if sohbet is None and isinstance(var_olan, dict):
            sohbet = self._sohbet_alani(var_olan.get("sohbet"))
        if sohbet:
            tam["sohbet"] = sohbet
        if len(json.dumps(tam, ensure_ascii=False).encode("utf-8")) > _GECMIS_KAYIT_SINIRI:
            tam["anlik"] = None
            tam["anlik_kesildi"] = True
        onceki = self._dizin()   # kayıt dosyası yazılmadan önce: yeniden kurulan dizin onu iki kez saymasın
        self._yaz(kimlik + ".json", tam)
        if isinstance(var_olan, dict) and any(k["id"] == kimlik for k in onceki):
            dizin = self._buda([self._ozet(tam) if k["id"] == kimlik else k for k in onceki])
            self._yaz("dizin.json", {"surum": 1, "kayitlar": dizin})
            return {"id": kimlik, "zaman": zaman, "anlik": tam["anlik"] is not None, "saklama_gun": self.gun,
                    "tamamlandi": True}
        dizin = self._buda([self._ozet(tam)] + [k for k in onceki if k["id"] != kimlik])
        self._yaz("dizin.json", {"surum": 1, "kayitlar": dizin})
        return {"id": kimlik, "zaman": tam["zaman"], "anlik": tam["anlik"] is not None, "saklama_gun": self.gun}

    def cevap_kaydet(self, girdi: Dict[str, Any], dosyalar: Optional[List[Dict[str, Any]]] = None) -> Optional[str]:
        """al_masaya_yaz'ın girdisi teslim anında geçmişe yazılır; kaydın kimliği döner, yazılamadıysa None.

        Kalıcılık masanın penceresine bağlı kalmaz: pencere atıf teyidi bitmeden kapansa da cevap geçmiştedir.
        Masa teyidi bitirince aynı kimlikle kaydet çağırır ve kaydı araç adımları ve teyit sonucuyla tamamlar.
        Biçim masanın yazdığıyla aynıdır; teyit henüz yapılmadığı için "teyit" yoktur (None). Dosyaların yalnız bilgisi
        (ad, biçim, boyut, kayıtlı ad) yazılır, içeriği değil: dosya bilgisayardaki ArthurLegal klasöründedir.
        """
        cevap = girdi.get("cevap")
        if not isinstance(cevap, str) or not cevap.strip():
            return None
        soru = _kisalt(girdi.get("soru") if isinstance(girdi.get("soru"), str) else "", 300)
        adimlar = []
        for a in girdi.get("adimlar") if isinstance(girdi.get("adimlar"), list) else []:
            if isinstance(a, dict) and isinstance(a.get("metin"), str) and a["metin"].strip():
                adimlar.append([a.get("durum") if a.get("durum") in _GECMIS_ADIM else "tamam", a["metin"].strip()])
        kaynaklar = []
        for k in girdi.get("kaynaklar") if isinstance(girdi.get("kaynaklar"), list) else []:
            if not isinstance(k, dict):
                continue
            baslik, atif, url = (str(k.get(a) or "").strip() for a in ("baslik", "atif", "url"))
            if baslik or atif:
                kaynaklar.append({"baslik": baslik, "atif": atif,
                                  "url": url if re.match(r"^https?://\S+$", url, re.I) else ""})
        kayit = {"ekran": "sohbet", "kategori": "claude", "tur": "cevap", "baslik": soru or "Claude'un cevabı",
                 "adimlar": adimlar[:10] or [["tamam", "Cevap masaya geldi"]],
                 "sorgu": {"metin": soru} if soru else None,
                 "anlik": {"cevap": cevap, "adimlar": adimlar, "araclar": [], "kaynaklar": kaynaklar, "teyit": None}}
        if dosyalar:
            kayit["anlik"]["dosyalar"] = [{k: v for k, v in d.items() if k != "icerik"} for d in dosyalar]
        try:
            with self._kilit:
                return self.kaydet(kayit)["id"]
        except (GecmisHatasi, OSError):
            return None

    def sil(self, kimlik: Any) -> Dict[str, Any]:
        kimlik = str(kimlik or "")
        if not _GECMIS_KIMLIK.match(kimlik):
            raise GecmisHatasi("Geçersiz kayıt kimliği.")
        dizin = self._dizin()
        kalan = [k for k in dizin if k["id"] != kimlik]
        try:
            os.remove(self._yol(kimlik + ".json"))
            silindi = True
        except FileNotFoundError:
            silindi = len(kalan) != len(dizin)
        self._yaz("dizin.json", {"surum": 1, "kayitlar": kalan})
        return {"silindi": silindi}

    def temizle(self) -> Dict[str, Any]:
        """Geçmişi siler; kaydedilmiş iş akışları kalır."""
        n = 0
        korunan = [k for k in self._dizin() if k.get("kategori") == "akis"]
        koru = {k["id"] + ".json" for k in korunan}
        try:
            adlar = os.listdir(self.klasor)
        except OSError:
            adlar = []
        for ad in adlar:
            if ad in koru:
                continue
            if ad.endswith(".json") and (ad == "dizin.json" or _GECMIS_KIMLIK.match(ad[:-5])):
                try:
                    os.remove(self._yol(ad))
                    n += ad != "dizin.json"
                except OSError:
                    pass
        if korunan:
            self._yaz("dizin.json", {"surum": 1, "kayitlar": korunan})
            return {"silinen": n, "korunan_is_akisi": len(korunan)}
        return {"silinen": n}
