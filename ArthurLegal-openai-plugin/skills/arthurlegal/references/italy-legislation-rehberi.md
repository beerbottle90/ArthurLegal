# İtalya Mevzuatı & İçtihadı — Kullanım Rehberi (v1.7.0)

> **Erişim tipi:** mevzuat Arthur MCP `it_` araçlarıyla canlı (Normattiva açık veri API'si, 07.12.2026, A112); içtihat yalnız bağlantı. web erişimi yolu yok.
> **[Müvekkil] bağlamı:** İtalyan enerji şirketleri (ENI, Enel), Avrupa M&A karşı tarafı

---

## Durum: mevzuat canlı, içtihat yalnız bağlantı (07.12.2026)

**Mevzuat (canlı).** Arthur MCP iki araçla Normattiva'nın belgelenmiş açık veri API'sinden metni sorgu anında getirir (v3.7.0, A112; 07.12.2026'da `/mcp` ve `/openai/mcp` araç listesinde ikisi de var):

| Araç | Ne yapar |
|---|---|
| `it_search_acts` | İtalyanca serbest metinle ulusal mevzuat araması; işlem türü kodu (`act_type_code`) ve yıl (`year`) ile daraltılır. Sonuçlar ilgiye göre değil tarihe göre gelir (en yeni önce, `order='vecchio'` ile en eski önce); her sonuç künye, Gazzetta Ufficiale sayı ve tarihi, kalıcı Normattiva bağlantısı ve kanun, kanun hükmünde kararname, yasama kararnamesi ve cumhurbaşkanlığı kararnamesi için `it_get_article`'a verilecek URN taşır. |
| `it_get_article` | Bir maddenin derlenmiş metni: bugün yürürlükte olan (varsayılan), `in_force_on` tarihinde yürürlükte olan ya da ilk yayımlanan (`original=true`); maddenin yürürlük tarihleri, Gazzetta Ufficiale künyesi, kalıcı bağlantı ve `citation`. URN ya da işlem türü, tarih ve numara ile çağrılır. |

Akış:
1. Bilinen bir kanunu doğrudan `it_get_article` ile açın (ör. `urn="urn:nir:stato:legge:1990-08-07;241"`, `article="1"`). URN'yi kendiniz kurmayın; emin değilseniz önce `it_search_acts` ile alın (07.12.2026: elle kurulan Codice civile URN'si kayıt döndürmedi).
2. Serbest metin araması çok sonuç verir ve ilgiye göre sıralamaz (07.12.2026: "procedimento amministrativo" 2.179 işlem); yıl ve işlem türüyle daraltın.
3. Atıfta aracın `citation` alanını ve `source_url` bağlantısını aynen kullanın; metin CC BY 4.0 (Istituto Poligrafico e Zecca dello Stato).
4. Araç hata ya da `found: false` döndürürse metni model bilgisinden yazmayın; aracın `uyari` satırını ve bağlantısını aynen verin.

**İçtihat (yalnız bağlantı).** Anayasa Mahkemesi, Yargıtay ve idare yargısı kararları için Arthur'da araç yok. 07.12.2026 canlı denemesinde Anayasa Mahkemesi araması sonuçsuz form, Yargıtay massimario 403, idare yargısı adresi 404, Italgiure zaman aşımı verdi (karar A111). Karar sorusunda model:
1. Resmî bağlantıyı verir:
   * Anayasa Mahkemesi: https://www.cortecostituzionale.it/
   * Yargıtay: https://www.cortedicassazione.it/
   * İdare yargısı: https://www.giustizia-amministrativa.it/
2. Şu satırı aynen yazar: `UYARI: veri çekilemedi, teyidiniz gerekli: <ilgili bağlantı>`
3. Kullanıcıdan karar metnini sohbete yapıştırmasını ister; analizi yalnız yapıştırılan metne dayandırır.
4. Model bilgisinden karar alıntısı yazmaz; web erişimi ile bu portalları denemez.

Arthur MCP bağlı değilse (araçlar görünmüyorsa) mevzuat için de aynı dört adım uygulanır, bağlantı https://www.normattiva.it/ olur.

AB kaynaklı İtalyan yükümlülükleri (yönetmelik, direktif) için `eu_` araçları çalışır (`eu-legislation-rehberi.md`).

Aşağıdaki notlar bağlam içindir, kaynak değildir.

---


## 1. Normattiva OpenData: İtalyan Mevzuatı

**Resmi İtalyan konsolide mevzuat platformu.** Metin `it_get_article` ile gelir; URN adresi kullanıcıya kalıcı bağlantı olarak da verilir
(tarayıcıda madde metni JavaScript ile yüklenir):
`https://www.normattiva.it/uri-res/N2Ls?urn:nir:{tip}:{tarih};{numara}`

**[Müvekkil] için kritik İtalyan mevzuatı:**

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
  (ör. [IT Mevzuat, Arthur (Normattiva), LEGGE 7 agosto 1990, n. 241, art. 1, GG.AA.YYYY])
[IT Mevzuat — kullanıcı sağladı — {Kanun adı} Art.{no} — GG.AA.YYYY]
[Corte Cost. — kullanıcı sağladı — Sentenza n.{no}/{YIL} — GG.AA.YYYY]
[Cass. — kullanıcı sağladı — Sez.{daire} — n.{no}/{YIL} — GG.AA.YYYY]
Metin yapıştırılmadıysa: {kanun adı + madde} ardından UYARI satırı.
```

---

## [Müvekkil] için özel notlar

- **ENI/Enel** ile M&A veya JV — **D.Lgs. 231/2001** şirket cezai sorumluluğu önemli
- **TUF (58/1998)** — Borsa Milano'da kote İtalyan şirketleri için içeriden öğrenenlerin ticareti kuralları
- İtalya **GDPR uygulama otoritesi Garante** en aktif AB DPA'larından biri
- **Avrupa Enerji Şartı (ECT)** davalarında İtalyan tahkim precedenti: CourtListener + ICSID

*Son güncelleme: 29.05.2026, v1.7.0. 07.12.2026 canlı denemesiyle yalnız bağlantıya çevrildi (A111, T091); aynı gün mevzuat `it_` araçlarıyla canlıya alındı (A112, v3.7.0), içtihat yalnız bağlantı.*
