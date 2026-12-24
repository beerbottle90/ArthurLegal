# İtalya Mevzuatı & İçtihadı — Kullanım Rehberi (v1.7.0)

> **Erişim tipi:** mevzuat Arthur MCP `it_` araçlarıyla, Normattiva resmî açık verisinden tam metin (09.12.2026, T101); içtihat yalnız bağlantı. WebFetch yolu yok.
> **[ŞİRKET ADI] bağlamı:** İtalyan enerji şirketleri (ENI, Enel), Avrupa M&A karşı tarafı

---

## Durum: mevzuat tam metin, içtihat yalnız bağlantı (09.12.2026)

**Mevzuat (Arthur MCP `it_`).** Üç araç Normattiva'nın resmî açık verisinden (Istituto Poligrafico e Zecca dello Stato, CC BY 4.0) çalışır:

| Araç | Ne yapar |
|---|---|
| `it_search_articles` | Hukuki sorunun cevabı olan maddeyi bulur: Normattiva'nın resmî "Codici" koleksiyonundaki yürürlükteki kanunnameler (Codice civile, penale, di procedura civile e penale, del consumo, privacy ve ötekiler), Costituzione, L. 300/1970 (Statuto dei lavoratori), L. 392/1978 (kira) ve D.lgs. 23/2015 için madde düzeyinde dizin; başlık ve metinde arar, ilgiye göre sıralar. Her sonuç `match_quality` taşır. |
| `it_get_article` | Bir maddenin tam metni, Normattiva'dan canlı: URN ile (aramadan), kanunname ve madde ile (`code="codice civile"`, `article="2043"`) ya da işlem türü, tarih ve numarayla; bugün yürürlükteki metin (varsayılan), `in_force_on` tarihindeki ya da ilk yayımlanan metin (`original=true`). Normattiva cevap vermezse dizindeki metin derleme tarihi ve UYARI satırıyla gelir (`mode: "index"`). |
| `it_search_acts` | İşlem düzeyinde arama (dizin dışındaki kanunlar için); sonuçlar ilgiye göre değil tarihe göre gelir, yıl ve işlem türüyle daraltılır. |

Akış:
1. Soruyu bir kanunun kullanacağı İtalyanca terimlere çevir (ör. "risarcimento per fatto illecito", "diritto di recesso", "disdetta") ve `it_search_articles` ile ara; ilk sonuçların başlık ve kesitlerini oku. İlk ifade isabet etmezse ikinci ve üçüncü bir ifadeyle yeniden ara.
2. `match_quality: "weak"` sonucu cevap diye sunma: başlık ve metni soruyla karşılaştır; cevap vermiyorsa "dizinde bu soruya madde bulunamadı" de ve başka sözcüklerle ara. Önce yanıttaki `notes` alanını oku: kuralı bir AB tüzüğünde olan soru (ör. GDPR m. 33 ve 34) için not AB kaynağını gösterir; Arthur AB metnini getirmez, metin kullanıcıdan istenir.
3. Seçilen maddeyi `it_get_article(urn)` ile aç ve cevabı yalnız bu metne dayandır. URN'yi kendin kurma; aramadan al. Kanunname maddelerinin URN'si onaylayan kararnamenin ek numarasını taşır (Codice civile m. 2043: `urn:nir:stato:regio.decreto:1942-03-16;262:2~art2043`).
4. Atıfta aracın `citation` ve `source_url` alanlarını aynen kullan; `mode: "index"` ise derleme tarihini ve UYARI satırını yaz.
5. Araç hata ya da `found: false` dönerse metni model bilgisinden yazma; aracın UYARI satırını ve bağlantısını aynen ver.

**İçtihat (yalnız bağlantı).** Anayasa Mahkemesi, Yargıtay ve idare yargısı kararları için Arthur'da araç yok. 07.12.2026 canlı denemesinde Anayasa Mahkemesi araması sonuçsuz form, Yargıtay massimario 403, idare yargısı adresi 404, Italgiure zaman aşımı verdi (karar A111). Karar sorusunda model:
1. Resmî bağlantıyı verir:
   * Anayasa Mahkemesi: https://www.cortecostituzionale.it/
   * Yargıtay: https://www.cortedicassazione.it/
   * İdare yargısı: https://www.giustizia-amministrativa.it/
2. Şu satırı aynen yazar: `UYARI: veri çekilemedi, teyidiniz gerekli: <ilgili bağlantı>`
3. Kullanıcıdan karar metnini sohbete yapıştırmasını ister; analizi yalnız yapıştırılan metne dayandırır.
4. Model bilgisinden karar alıntısı yazmaz; WebFetch ile bu portalları denemez.

Arthur MCP bağlı değilse (araçlar görünmüyorsa) mevzuat için de aynı dört adım uygulanır, bağlantı https://www.normattiva.it/ olur.

AB kaynaklı İtalyan yükümlülükleri (yönetmelik, direktif) için Arthur'da AB kaynağı yok: AB metni kullanıcıdan istenir, gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://eur-lex.europa.eu/`.

Aşağıdaki notlar bağlam içindir, kaynak değildir.

---


## 1. Normattiva OpenData: İtalyan Mevzuatı

**Resmi İtalyan konsolide mevzuat platformu.** Metin `it_get_article` ile gelir; URN adresi kullanıcıya kalıcı bağlantı
olarak da verilir (tarayıcıda madde metni sonradan yüklenir):
`https://www.normattiva.it/uri-res/N2Ls?urn:nir:{tip}:{tarih};{numara}`

**[ŞİRKET ADI] için kritik İtalyan mevzuatı:**

| Mevzuat | URN |
|---|---|
| Codice Civile (1942) | `urn:nir:stato:regio.decreto:1942-03-16;262` |
| Codice del Commercio (TUF yerine) | — |
| TUF — Finans Kanunu | `urn:nir:stato:decreto.legislativo:1998-02-24;58` |
| Codice del Consumo | `urn:nir:stato:decreto.legislativo:2005-09-06;206` |
| D.Lgs. 231/2001 (Şirket sorumluluğu) | `urn:nir:stato:decreto.legislativo:2001-06-08;231` |
| Decreto Legislativo GDPR uyumu | `urn:nir:stato:decreto.legislativo:2018-08-10;101` |
| Codice del Lavoro (İş kanunu toplamı) | Ayrı arama gerekli |


---

## 2. Corte Costituzionale

Kararlar: `https://www.cortecostituzionale.it/` (bağlantı). 07.12.2026'da HTML araması sonuçsuz form
döndü; SPARQL ucu (`dati.cortecostituzionale.it`) denenmedi.

---

## 3. Corte di Cassazione (Yargıtay) — Sınırlı Erişim

Bağlantılar (07.12.2026'da hiçbiri karar metni vermedi):
- **Italgiure** (tam metin veri tabanı): `https://www.italgiure.giustizia.it/` (zaman aşımı; ücretli olduğu doğrulanmadı)
- **Massimario** (özet kararlar): `https://www.cortedicassazione.it/` (403 güvenlik duvarı)
- **Giustizia Amministrativa** (TAR, Consiglio di Stato): `https://www.giustizia-amministrativa.it/`

---

## 4. MISE / MASE — Enerji Bakanlığı Kararları

İtalyan enerji düzenleyici kararları (bağlantı; 07.12.2026'da denenmedi):
- MASE: `https://www.mase.gov.it/`
- **ARERA** (enerji düzenleyicisi, İtalya'nın EPDK'sı): `https://www.arera.it/`

---

## Atıf formatı

```
it_get_article ile: aracın citation alanı, source_url, GG.AA.YYYY
[IT Mevzuat — kullanıcı sağladı — {Kanun adı} Art.{no} — GG.AA.YYYY]
[Corte Cost. — kullanıcı sağladı — Sentenza n.{no}/{YIL} — GG.AA.YYYY]
[Cass. — kullanıcı sağladı — Sez.{daire} — n.{no}/{YIL} — GG.AA.YYYY]
Metin yapıştırılmadıysa: {kanun adı + madde} ardından UYARI satırı.
```

---

## [ŞİRKET ADI] için özel notlar

- **ENI/Enel** ile M&A veya JV — **D.Lgs. 231/2001** şirket cezai sorumluluğu önemli
- **TUF (58/1998)** — Borsa Milano'da kote İtalyan şirketleri için içeriden öğrenenlerin ticareti kuralları
- İtalya **GDPR uygulama otoritesi Garante** en aktif AB DPA'larından biri
- **Avrupa Enerji Şartı (ECT)** davalarında İtalyan tahkim precedenti: CourtListener + ICSID

*Son güncelleme: 29.05.2026, v1.7.0. 07.12.2026 canlı denemesiyle yalnız bağlantıya çevrildi (A111, T091); 09.12.2026'da mevzuat `it_` araçlarıyla tam metne geçti (A144, T101), içtihat yalnız bağlantı.*
