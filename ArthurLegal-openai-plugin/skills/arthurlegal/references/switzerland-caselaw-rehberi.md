# İsviçre Hukuku & İçtihadı — Kullanım Rehberi (v1.7.0)

> **Erişim tipi:** BİRİNCİL yol Arthur MCP `ch_` araçları (6 araç, 13.12.2026'dan beri, T115; bölüm 0). İsteğe bağlı
> ek kaynaklar: OpenCaseLaw.ch MCP (42 araç) ve fedlex-connector MCP, kullanıcı kendisi bağladıysa; Fedlex web erişimi
> **Auth:** Yok; bütün kaynaklar açık
> **Kapsam:** federal mevzuatın resmî metni (Fedlex); 1 milyonun üzerinde İsviçre federal ve kanton kararı (OpenCaseLaw açık verisi)
> **[Müvekkil] bağlamı:** ICC/Swiss arbitration, İsviçre holdingler, Swiss OR sözleşmeleri

---

## 0. Arthur MCP `ch_` araçları: BİRİNCİL yol

**Bağlantı:** Bu araçlar Arthur MCP bağlantısıyla gelir (önek `ch_`); ayrı connector eklenmez. Mevzuat Fedlex'ten
(Federal Şansölyelik, resmî yayın platformu), içtihat ve madde metninde arama OpenCaseLaw'dan (CC0 açık veri, resmî
yayın değil) okunur; anahtar gerekmez, yerel dizin yoktur.

| Araç | Kaynak | Ne yapar |
|---|---|---|
| `ch_search_laws` | Fedlex | Sistematik Derleme'de (SR) başlık, kısaltma (OR, ZGB, DSG) ya da SR numarasıyla (220, 235.1) arar; künye ve resmî bağlantı verir, metin vermez |
| `ch_get_law` | Fedlex | Bir federal metnin künyesi, yürürlüğü, tarihli sürümleri (ileri tarihliler dahil) ve resmî bağlantısı |
| `ch_get_article` | Fedlex | SR numarası ve madde numarasıyla maddenin **resmî** metni, bugün yürürlükteki sürüm (ya da `as_of` günü); ileri tarihli sürüm kullanılmaz, `upcoming_versions` ile ayrıca listelenir |
| `ch_search_articles` | OpenCaseLaw | Bütün federal kanun maddelerinin **metninde** iki üç Almanca, Fransızca ya da İtalyanca terimle arar; metni `ch_get_article` ile oku |
| `ch_search_decisions` | OpenCaseLaw | Federal Mahkeme (`court="bger"`), Federal İdare Mahkemesi (`bvger`), Federal Ceza Mahkemesi (`bstger`) ve kanton mahkemelerinde tam metin arama; `leading_only` ile resmî BGE derlemesine alınanlar |
| `ch_get_decision` | OpenCaseLaw | Kararın tam metni, hazır atıf dizeleri, atıf yaptığı maddeler ve mahkemenin kendi bağlantısı (`source_url`) |

Kurallar:
1. Madde için önce `ch_search_articles` ya da `ch_search_laws`, sonra `ch_get_article`; `citation`'ı `Fassung vom` tarihiyle
   birebir yaz. `upcoming_versions` varsa metnin o tarihte değişeceğini söyle.
2. Karar OpenCaseLaw kopyasından gelir: www.bger.ch otomatik isteklere güvenlik duvarıyla cevap verir ve Arthur onu
   aşmaz. Her kararın `source_url` ve `kaynak_notu` alanını ver, avukata atıftan önce mahkeme sayfasını kontrol etmesini
   söyle. `citation_string_de` (ya da `_fr`, `_it`) birebir kopyalanır; esas numarası kurulmaz.
3. Almanca, Fransızca ve İtalyanca metinler eşit derecede resmîdir; İngilizce başlıklar bilgi amaçlı çevirilerdir.
4. Kaynağa ulaşılamazsa cevaptaki `uyari` satırı yazılır, boşluk doldurulmaz (mevzuat ya da içtihat):
   `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.fedlex.admin.ch/`
   `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.bger.ch/`

Aşağıdaki OpenCaseLaw.ch ve fedlex-connector bağlayıcıları üçüncü taraf ek kaynaklardır: atıf ağı
(`find_citations`), kanun yolu zinciri ve öncü kararlar gibi `ch_` araçlarında olmayan işler için, kullanıcı bağladıysa.

---

## 1. OpenCaseLaw.ch MCP — İsviçre İçtihadı (isteğe bağlı ek kaynak)

**MCP endpoint: `https://mcp.opencaselaw.ch/sse`** ✅ (30.08.2026 test)
**42 MCP aracı, CC0 lisans, günlük güncelleme, auth yok.**

> ⚠️ **REST/web erişimi yedeği YOK.** v1.5.0'a kadar burada
> `https://mcp.opencaselaw.ch/api/` diye bir REST endpoint'i yazıyordu — **böyle bir
> şey yok**: `/api`, `/api/v1/search`, `/api/v1/decisions`, `/openapi.json`, `/docs`
> yollarının **hepsi 404** (30.08.2026 doğrulandı). Yalnızca `/sse` yaşıyor.
> Bu connector eklenmemişse İsviçre içtihadı bölüm 0'daki `ch_search_decisions` ve `ch_get_decision` ile okunur;
> onlara da ulaşılamazsa tahmin yürütme, aşağıdaki adımları izle.

Kapsam:
- Federal Yüksek Mahkeme (BGer/TF) — tüm daireler
- Federal İdare Mahkemesi (BVGer)
- Federal Ceza Mahkemesi (BStGer)
- Tüm 26 kanton mahkemeleri
- Fedlex mevzuat entegrasyonu

**MCP araçları (seçili):**
- `search_decisions` — anahtar kelime/konu araması (dosya numarasıyla da)
- `get_decision` — belirli kararın tam metni
- `find_leading_cases` — konuya ya da kanun maddesine (`law_code` + `article`) göre en çok atıf alan kararlar
- `find_citations` — atıf ağı (kararın andıkları ve kararı ananlar)
- `find_appeal_chain` — kanun yolu zinciri (alt ve üst derece kararları)
- Tahkim için ayrı araç yoktur; tahkim kararları `search_decisions` ile aranır

**Ne `ch_` araçlarına ne bu connector'a ulaşılamıyorsa:**

1. **Söyle:** "Arthur'un İsviçre araçlarına ulaşılamadı; ek kaynak olarak OpenCaseLaw.ch connector'ı eklenebilir:
   Settings → Connectors → Add custom connector → `https://mcp.opencaselaw.ch/sse`,
   auth: None."
2. **İsviçre *mevzuatı*** için birincil yol `ch_get_article`'dır (bölüm 0); ek kaynak fedlex-connector MCP (bölüm 2a).
   Fedlex `eli/cc` sayfaları web erişimi'te içerik vermez (bölüm 2 erişim notu).
3. **AB-türevli İsviçre uygulaması** için EUR-Lex karşılaştırması yapılabilir
   (Arthur AB metnini getirmez; metin kullanıcıdan).
4. ⚠️ **BGE/BGer atıfını asla elle kurma.** R1 kuralı: atıf dizesi yalnızca `cite` aracının
   döndürdüğü `citation_string` (`citation_string_de` / `_fr` / `_it`) alanından birebir kopyalanır. Connector yokken
   "muhtemelen BGE 4A_..." tarzı tahmin **yasaktır**.

---

## 2. Fedlex — İsviçre Federal Mevzuatı

**Federal Şansölye resmi platformu. SPARQL + doğrudan URI. Auth yok.**

> ⚠️ **ERİŞİM NOTU (08.06.2026 test):** Fedlex `eli/cc/...` sayfaları **SPA (JavaScript)** —
> doğrudan web erişimi "yalnızca JS-özellikli tarayıcıda erişilebilir" uyarısı döndürüyor,
> içerik gelmiyor. **Mevzuat için birincil yol Arthur'un `ch_get_article` aracıdır** (bölüm 0, Fedlex resmî metni).
> İsteğe bağlı ek kaynaklar:
> 1. **fedlex-connector MCP** (aşağıda 2a) — Fedlex'i SPARQL üzerinden sarmalayan hosted
>    connector, DE/FR/IT mevzuat tam metni ✅
> 2. **OpenCaseLaw.ch MCP** — içtihat + bağlı mevzuat (zaten çalışıyor ✅)
> Fedlex doğrudan `eli/cc` URI yalnızca JS-özellikli erişimde yedek.

### 2a. fedlex-connector MCP — İsviçre Mevzuatı (hosted, kurulum kolay)

İsviçre federal mevzuatını (Classified Compilation — SR/RS) Fedlex SPARQL üzerinden
sunan hosted MCP. **Kurulum yok — sadece connector ekle.** DE/FR/IT madde/kanun arama.
Endpoint canlı (08.06.2026 ✅).

- **masaüstü uygulaması:** `model mcp add --transport http Fedlex-Connector https://mcp.fedlex-connector.ch`
- **model.ai Projects:** Customize → Connectors → + Add → URL: `https://mcp.fedlex-connector.ch`
  (auth yok)
- **Atıf:** `[CH Mevzuat — Fedlex (fedlex-connector MCP) — SR:{no} Art.{no} — GG.AA.YYYY]`

> **Alternatif (masaüstü uygulaması, self-host):** `Ansvar-Systems/switzerland-law-mcp` — 4.873
> İsviçre federal kanunu, SPARQL census tabanlı, DE/FR/IT. Python self-host.
>
> **Kapsama mantığı:** OpenCaseLaw.ch = **içtihat** (1 milyonun üzerinde karar) · fedlex-connector =
> **mevzuat** (SR/RS). İkisi birlikte İsviçre hukukunu tam kapsar.

```
GET https://www.fedlex.admin.ch/eli/cc/{SR_numarası}/en
GET https://www.fedlex.admin.ch/eli/cc/{SR_numarası}/de
```

**[Müvekkil] için kritik İsviçre mevzuatı:**

| Mevzuat | SR No | Konu |
|---|---|---|
| OR (Obligationenrecht — Borçlar) | `220` | Sözleşme hukuku (Swiss OR) |
| ZGB (Zivilgesetzbuch — Medeni) | `210` | Genel medeni hukuk |
| SchKG (İcra ve İflas) | `281.1` | Alacak takibi |
| IPRG (Uluslararası Özel Hukuk) | `291` | **m.176-194: İsviçre tahkim hukuku (ICC/CAS)** |
| KG (Kartellgesetz — Rekabet) | `251` | Rekabet hukuku |
| GwG (Kara para aklama) | `955.0` | AML uyumu |
| Energiegesetz | `730.0` | Enerji kanunu |
| Elektrizitätsgesetz | `734.0` | Elektrik piyasası |
| DSG (Veri koruma) | `235.1` | İsviçre veri koruma kanunu (nDSG) |

**Örnek: IPRG m.176 (tahkim sözleşmesi geçerlilik):** madde metni `ch_get_article` (SR `291`, madde `176`) ile
alınır. Aşağıdaki adres yalnız JS destekli tarayıcıda açılır; web erişimi içerik vermez:
```
https://www.fedlex.admin.ch/eli/cc/1988/1776_1776_1776/en
```

---

## 3. Fedlex SPARQL — Gelişmiş Mevzuat Araması

```
POST https://fedlex.data.admin.ch/sparql
Content-Type: application/sparql-query
Accept: application/sparql-results+json
```

Veya GET ile URL-encoded sorgu:
```
web erişimi("https://fedlex.data.admin.ch/sparql?query=SELECT+?uri+?title+WHERE+{+?uri+rdfs:label+?title+.+FILTER(LANG(?title)='en')+FILTER(CONTAINS(STR(?title),'energy'))}&format=json",
         "Enerji alanındaki İsviçre kanunlarını listele")
```

---

## 4. BGer (Federal Yüksek Mahkeme) Doğrudan Erişim

Karar arama:
```
web erişimi("https://www.bger.ch/ext/eurospider/live/de/php/aza/http/index.php?lang=de&type=show_document&highlight_docid={DOC_ID}",
         "Karar özeti")
```

BGer kararı referansı formatı: `BGE {cilt} {daire} {sayfa}` (ör. BGE 148 III 105)

---

## Atıf formatı

```
ch_ araçlarında aracın döndürdüğü citation (madde: Fassung vom tarihiyle; karar: citation_string_de, _fr ya da _it)
[CH Mevzuat — {Kanun adı/SR} Art.{no} — Fedlex — GG.AA.YYYY]
[BGer — BGE {cilt} {daire} {sayfa} / {YILI}_{ESAS_NO} — GG.AA.YYYY]
[OpenCaseLaw.ch — {mahkeme} — {karar no} — GG.AA.YYYY]
```

---

## [Müvekkil] için özel notlar

- **Swiss OR** — İsviçre'de kurulan holding yapıları için standart sözleşme hukuku
- **IPRG m.176-194** — ICC Tahkim Kuralları ile birlikte; Geneva seat ICC tahkiminde İsviçre tahkim hukuku uygulanır
- **Swiss GmbH/AG** — [Müvekkil]'ın Avrupa'daki olası holding yapısı için
- **nDSG (yeni DSG)** — Eylül 2023 yürürlüğe girdi; GDPR'a benzer ama ayrı rejim
- **FINMA** (finansal düzenleyici) kararları: `https://www.finma.ch/en/enforcement/`

*Son güncelleme: 15.12.2026. Arthur MCP `ch_` araçları birincil yol (T115); OpenCaseLaw.ch MCP, fedlex-connector ve
Fedlex web erişimi isteğe bağlı ek kaynaklar. Önceki sürüm: 29.05.2026, v1.7.0.*
