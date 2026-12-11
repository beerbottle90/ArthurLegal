# Almanya Mevzuatı & İçtihadı — Kullanım Rehberi (v1.8.4)

> ✅ **Alman hukuku için Arthur MCP `de_` araçları VAR:** `de-eli-mcp-rehberi.md`. Mevzuat araması ve
> NeuRIS'teki kanun metni, federal mahkeme içtihadı (`de_case_search`), eyalet mahkemeleri (`de_oldp_*`) ve
> parlamento belgeleri (DIP) aynı uçtan gelir.
>
> ⛔ **Kanun adıyla arama ve kanun maddesi getiren iki araç ile federal mahkeme RII'sinin iki aracı 10.12.2026'da
> kaldırıldı** (T105, A150; dönüş şartı A137). NeuRIS'te çekirdek kanun (BGB, HGB, StGB, ZPO gibi) yoksa
> `de_search` gesetze-im-internet.de bağlantısını verir. **Kanun maddesi için yol, sırayla:**
> 1. Önce resmî site web erişimi: `https://www.gesetze-im-internet.de/{kısaltma}/__{paragraf}.html`
>    (kısaltma küçük harf, ör. `bgb/__622.html`; bölüm 1c).
> 2. Site bağlanmazsa **zorunlu yedek** `https://dejure.org/gesetze/{KISALTMA}/{paragraf}.html` (bölüm 1);
>    atıfta dejure yazılır.
> 3. İkisi de gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.gesetze-im-internet.de/`
>
> Atıfta metnin hangi siteden geldiği yazılır: `[DE Mevzuat, kanun, paragraf, gesetze-im-internet.de ya da dejure.org, GG.AA.YYYY]`.


> **Erişim tipi:** Arthur MCP `de_` araçları (mevzuat araması, NeuRIS metni, içtihat); kanun maddesi web erişimi (yukarıdaki sıra)
> **Auth:** Yok
> **Kapsam:** Tüm Alman federal mevzuatı + BGH/BVerfG kararları
> **[Müvekkil] bağlamı:** Alman karşı taraflar (M&A, enerji), [BORU HATTI PROJESİ] AB bağlantısı, Alman şirket hukuku
>
> ⚠️ **ERİŞİM NOTU (30.08.2026 yeniden test):** Burada **iki ayrı sorun** var, karıştırma:
>
> 1. **`api.rechtsinformationen.bund.de` diye bir host hiç var olmadı** — NXDOMAIN
>    (dns.google: "Non-existent domain"). Bu bir egress engeli değil, **yanlış hostname'di**.
>    Doğru NeuRIS host'u: **`testphase.rechtsinformationen.bund.de`** ✅ (bölüm 2).
> 2. **`gesetze-im-internet.de` aralıklı erişim, bağlanmazsa dejure:** 30.08.2026'da bağlanmadı, 10.12.2026'da
>    açıldı, 11.12.2026 01:45'te yine bağlantıyı reddetti (`ECONNREFUSED`). Bu yüzden dejure.org adımı zorunludur
>    (bölüm 1). `rechtsprechung-im-internet.de` robots.txt ile otomatik istemciye kapalıdır; federal mahkeme
>    kararı için `de_case_search` (NeuRIS) kullanılır.
>
> **Çalışan kaynaklar (11.12.2026 sırası):**
> 1. **Arthur MCP `de_` araçları** — mevzuat araması, NeuRIS metni, içtihat (`de-eli-mcp-rehberi.md`) ✅
> 2. **`gesetze-im-internet.de`** — kanun maddesi, resmî kaynak (bölüm 1c); erişim aralıklı
> 3. **`dejure.org`** — kanun maddesinde zorunlu yedek; mevzuat + içtihat çapraz-referans, resmî değil (bölüm 1) ✅
> 4. **`testphase.rechtsinformationen.bund.de`** — NeuRIS REST, auth yok (bölüm 2) ✅
> 5. **`bundestag/gesetze` raw GitHub** — tüm kanunlar Markdown, resmî değil (bölüm 1a) ✅
> AB-türevli Alman hukuku için CELLAR üç adımıyla Almanca metin (`lang:DEU`, `eurlex-cellar-rehberi.md`); EUR-Lex `legal-content` yolları web erişimi'te metin döndürmez.

---

## 1. dejure.org — Federal Mevzuat + İçtihat (kanun maddesinde zorunlu yedek: gesetze-im-internet.de bağlanmazsa)

**Bağımsız Alman hukuk portalı. Auth yok. web erişimi ile tam metin döndürür (08.06.2026 test ✅:
BGB § 433 tam metin + 5.672 ilgili mahkeme kararı).**

```
GET https://dejure.org/gesetze/{KISALTMA}/{madde}.html
```

**[Müvekkil] için kritik Alman mevzuatı:**

| Mevzuat | Kısaltma | Örnek madde URL |
|---|---|---|
| BGB (Türk TBK eşdeğeri) | `BGB` | `https://dejure.org/gesetze/BGB/433.html` (satış sözl.) |
| HGB (Türk TTK eşdeğeri) | `HGB` | `https://dejure.org/gesetze/HGB/1.html` |
| AktG (Anonim şirket) | `AktG` | `https://dejure.org/gesetze/AktG/1.html` |
| GmbHG (Ltd şirket) | `GmbHG` | `https://dejure.org/gesetze/GmbHG/1.html` |
| EnWG (Enerji sektörü) | `EnWG` | `https://dejure.org/gesetze/EnWG/1.html` |
| GWB (Rekabet hukuku) | `GWB` | `https://dejure.org/gesetze/GWB/1.html` |
| UWG (Haksız rekabet) | `UWG` | `https://dejure.org/gesetze/UWG/1.html` |
| BDSG (Alman veri koruma) | `BDSG` | `https://dejure.org/gesetze/BDSG/1.html` |
| InsO (İflas) | `InsO` | `https://dejure.org/gesetze/InsO/1.html` |
| ZPO (Medeni yargılama) | `ZPO` | `https://dejure.org/gesetze/ZPO/1.html` |

**Belirli paragraf çekimi:**
```
web erişimi("https://dejure.org/gesetze/BGB/242.html",
         "BGB §242 Treu und Glauben maddesinin içeriği + ilgili kararlar")
```

dejure.org her madde sayfasında ilgili BGH/BVerfG kararlarına çapraz-referans verir —
mevzuat + içtihat tek çağrıda.

---

## 1a. bundestag/gesetze — Tüm Alman Kanunları Markdown (raw GitHub ✅)

**En sağlam yöntem.** Tüm Alman federal kanunları Markdown olarak GitHub'da; resmi
gesetze-im-internet.de XML'lerinden üretilmiş. **`raw.githubusercontent.com` erişilebilir
olduğundan bloklu resmi domain'i tamamen baypas eder** (08.06.2026 test ✅: BGB tam metin).

```
GET https://raw.githubusercontent.com/bundestag/gesetze/master/{harf}/{kisaltma}/index.md
```

- `{harf}` = kısaltmanın ilk harfi (küçük), `{kisaltma}` = kanun kısaltması (küçük)
- Örnek: BGB → `.../master/b/bgb/index.md` · HGB → `.../master/h/hgb/index.md`

| Mevzuat | raw URL |
|---|---|
| BGB | `https://raw.githubusercontent.com/bundestag/gesetze/master/b/bgb/index.md` |
| HGB | `https://raw.githubusercontent.com/bundestag/gesetze/master/h/hgb/index.md` |
| AktG | `https://raw.githubusercontent.com/bundestag/gesetze/master/a/aktg/index.md` |
| GmbHG | `https://raw.githubusercontent.com/bundestag/gesetze/master/g/gmbhg/index.md` |
| EnWG | `https://raw.githubusercontent.com/bundestag/gesetze/master/e/enwg_2005/index.md` |
| GWB | `https://raw.githubusercontent.com/bundestag/gesetze/master/g/gwb/index.md` |

> Büyük kanunlar tek dosyada — web erişimi otomatik özetler; belirli § için prompt'ta madde
> numarasını belirt. Kısaltma bilinmiyorsa dejure.org (bölüm 1) veya repo arama kullan.

**Opsiyonel MCP'ler** (masaüstü uygulaması, kurulum isteğe bağlı): `Ansvar-Systems/German-law-mcp`
(gesetze-im-internet sarmalayıcı, 21★) · `wolfgangihloff/rechtsinformationen-bund-de-mcp`
(NeuRIS resmi portal sarmalayıcı). Bunlar da resmi domain'e bağlanır — erişim engeli
varsa bundestag/gesetze raw birincil kalır.

---

## 1b. AB-türevli Alman hukuku — AB metninin Almancası

GDPR (DSGVO), AB direktiflerinin Alman uyumu vb. için AB metninin Almancası `eurlex-cellar-rehberi.md`'deki
CELLAR üç adımıyla (`lang:DEU`) web erişimi'ten alınır; Arthur MCP'de AB aracı yok (10.12.2026).
`eur-lex.europa.eu/legal-content/DE/TXT/...` yolunu web erişimi ile çağırma: metin yerine Resmî Gazete
dizini döner (`eu-legislation-rehberi.md`).

---

## 1c. gesetze-im-internet.de — Resmi Kaynak (kanun maddesinde birincil web erişimi yolu; aralıklı erişim)

**Resmi Alman Federal Adalet Bakanlığı platformu.** Kanun maddesi için önce buraya gidilir. Erişim aralıklıdır:
30.08.2026'da bağlanmadı, 10.12.2026'da açıldı (BGB § 622'nin altı fıkrası tam geldi), 11.12.2026 01:45'te yine
`ECONNREFUSED` verdi. **Aralıklı erişim, bağlanmazsa dejure** (bölüm 1); ikisi de gelmezse UYARI satırı.

```
GET https://www.gesetze-im-internet.de/{kısaltma}/__{paragraf}.html
örnek: https://www.gesetze-im-internet.de/bgb/__622.html
```
Kısaltmalar küçük harf: `bgb`, `hgb`, `aktg`, `gmbhg`, `enwg_2005`, `gwb`, `uwg_2004`,
`bdsg_2018`, `inso`, `zpo`.

> **Site bağlanmazsa:** **dejure.org** (bölüm 1), atıfta dejure yazılır. Kısaltma bilinmiyorsa `de_search`
> (NeuRIS) ya da dejure.org kanun listesi. `de_get_text` NeuRIS'teki kanunun tam metnini verir; BGB, HGB, StGB,
> ZPO gibi temel kanunlar NeuRIS'te yoktur.

---

## 2. NeuRIS — Yeni Federal Hukuk Bilgi Sistemi (✅ ÇALIŞIYOR — host düzeltildi)

**BGH, BVerfG ve 4 yüksek mahkeme + federal mevzuat. REST API, auth yok.**

⚠️ **v1.5.0'a kadar burada yazan `api.rechtsinformationen.bund.de` host'u hiç var olmadı**
(NXDOMAIN). Doğru host **`testphase.rechtsinformationen.bund.de`** — de-eli MCP'nin
kendi `source_url` alanı da bu host'u döndürür.

```
GET https://testphase.rechtsinformationen.bund.de/v1/legislation?searchTerm={q}&size=20
GET https://testphase.rechtsinformationen.bund.de/v1/case-law?searchTerm={q}&size=20
```
30.08.2026 test ✅ — `/v1/legislation?searchTerm=Aktiengesetz&size=1` → 200 + ELI'li kayıt;
`/v1/case-law?searchTerm=Kuendigung&size=1` → 200.

Swagger: `https://docs.rechtsinformationen.bund.de/` ✅

> **Önce MCP dene.** `de-eli-mcp-rehberi.md` aynı API'yi sarmalar; `eli_uri` +
> `human_readable_citation` + `source_url` atıf üçlüsünü hazır döndürür. Bu web erişimi yolu
> yalnızca MCP connector'ı yokken kullanılır.

⚠️ **NeuRIS BETA'dır** — mevzuat kümesi eksik (~2.400 akt), içtihat kümesi dar bir dilim.
Federal mahkeme RII araçları 10.12.2026'da kaldırıldı; kapsamlı araştırmada kapsam sınırını cevaba taşı.

**Erişilemezse:** içtihat için dejure.org madde sayfalarındaki karar referansları veya
Open Legal Data (bkz. bölüm 5).

---

## 3. BGH (Federal Yargıtay) Doğrudan Erişim

```
GET https://juris.bundesgerichtshof.de/cgi-bin/rechtsprechung/list.py?Gericht=bgh&Art=en&Datum={YYYY}&Seite={page}
```

Belirli karar metni:
```
web erişimi("https://juris.bundesgerichtshof.de/cgi-bin/rechtsprechung/document.py?Gericht=bgh&Art=en&nr={karar_no}",
         "Kararın özeti")
```

---

## 4. BVerfG (Anayasa Mahkemesi)

```
web erişimi("https://www.bundesverfassungsgericht.de/SharedDocs/Entscheidungen/EN/{YIL}/{YIL}{NO}.html",
         "Kararın özeti")
```

---

## 5. Open Legal Data — Toplu Karar Erişimi

Topluluk destekli REST API, 100.000+ karar:
```
GET https://de.openlegaldata.io/api/cases/?search={query}&court=bgh
```

Auth yok. Format: JSON.

---

## Atıf formatı

```
[DE Mevzuat, {Kanun adı}, {§ veya Art.}, gesetze-im-internet.de ya da dejure.org, GG.AA.YYYY]   (web erişimi; metnin geldiği site)
[DE Mevzuat — {Kanun adı} {§} — NeuRIS testphase — GG.AA.YYYY]        (web erişimi REST)
[BGH — {Esas no/tarih} — GG.AA.YYYY]
[BVerfG — {BVerfGE cilt/sayfa} — GG.AA.YYYY]
```

---

## [Müvekkil] için özel notlar

- Alman enerji şirketleri ile yapılan M&A/JV sözleşmelerinde **Deutsches Recht** klozuna dikkat
- EnWG m.3 vd. — Alman enerji piyasası düzenlemesi [BORU HATTI PROJESİ] için ab-bağlantısı
- **BundesNetzAgentur (BNetzA)** kararları için: `https://www.bundesnetzagentur.de/EN/Areas/Energy/` (web erişimi)
- Alman şirket kurulumunda GmbHG/AktG + Handelsregister (HR): `https://www.unternehmensregister.de/`

*Son güncelleme: 30.08.2026 — v1.8.5. NeuRIS host düzeltmesi: `api.rechtsinformationen.bund.de` NXDOMAIN olduğu tespit edildi, doğru host `testphase.rechtsinformationen.bund.de` ile değiştirildi ve canlı doğrulandı. gesetze-im-internet.de / rechtsprechung-im-internet.de erişilemezliği yeniden doğrulandı. dejure.org birincil. EUR-Lex DE fallback.*

*11.12.2026 (T106): kanun maddesi için gesetze-im-internet.de birincil, dejure.org zorunlu yedek; 30.08 "erişilemez" notu "aralıklı erişim, bağlanmazsa dejure" oldu. Kanun maddesi ve RII araçları Arthur MCP'den kaldırıldı (T105, A150).*
