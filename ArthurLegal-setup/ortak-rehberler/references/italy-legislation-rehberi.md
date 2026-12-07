# İtalya Mevzuatı & İçtihadı — Kullanım Rehberi (v1.7.0)

> **Erişim tipi:** yalnız bağlantı (07.12.2026). WebFetch yolu yok.
> **{{AL_KURUM}} bağlamı:** İtalyan enerji şirketleri (ENI, Enel), Avrupa M&A karşı tarafı

---

## Durum: yalnız bağlantı (07.12.2026)

Bu yargı çevresinde Arthur metin getirmez. 07.12.2026 canlı denemesinde Normattiva sayfası açıldı ama madde metni sayfaya JavaScript ile sonradan yükleniyor: URN adresi yalnız içindekileri verdi (Codice civile m. 2043 metni sayfada yoktu), madde yükleyicisi oturumsuz 500 döndü; açık veri arama ucu 409 ile engellendi; Anayasa Mahkemesi araması sonuçsuz form, Yargıtay massimario 403, idare yargısı adresi 404, Italgiure zaman aşımı. Bu yüzden çevre "Rehberle" kapsam listesinden çıktı (karar A111); bu dosya yalnız bağlantı ve kavramsal not olarak durur.

Soru bu çevreye dokunduğunda model:
1. Resmî bağlantıyı verir:
   * Mevzuat: https://www.normattiva.it/
   * Anayasa Mahkemesi: https://www.cortecostituzionale.it/
   * Yargıtay: https://www.cortedicassazione.it/
   * İdare yargısı: https://www.giustizia-amministrativa.it/
2. Şu satırı aynen yazar: `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.normattiva.it/`
3. Kullanıcıdan ilgili kanun maddesini ya da karar metnini sohbete yapıştırmasını ister; analizi yalnız yapıştırılan metne dayandırır.
4. Model bilgisinden madde metni ya da karar alıntısı yazmaz; WebFetch ile bu portalları denemez, sayfa açılsa bile metin gelmediyse "açıldı" demez.

AB kaynaklı İtalyan yükümlülükleri (yönetmelik, direktif) için `eu_` araçları çalışır (`eu-legislation-rehberi.md`).

Aşağıdaki notlar bağlam içindir, kaynak değildir.

---


## 1. Normattiva OpenData — İtalyan Mevzuatı

**Resmi İtalyan konsolide mevzuat platformu.** URN adresi kullanıcıya bağlantı olarak verilir
(07.12.2026: adres yalnız içindekileri gösteriyor, madde metni tarayıcıda yükleniyor):
`https://www.normattiva.it/uri-res/N2Ls?urn:nir:{tip}:{tarih};{numara}`

**{{AL_KURUM}} için kritik İtalyan mevzuatı:**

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
[IT Mevzuat — kullanıcı sağladı — {Kanun adı} Art.{no} — GG.AA.YYYY]
[Corte Cost. — kullanıcı sağladı — Sentenza n.{no}/{YIL} — GG.AA.YYYY]
[Cass. — kullanıcı sağladı — Sez.{daire} — n.{no}/{YIL} — GG.AA.YYYY]
Metin yapıştırılmadıysa: {kanun adı + madde} ardından UYARI satırı.
```

---

## {{AL_KURUM}} için özel notlar

- **ENI/Enel** ile M&A veya JV — **D.Lgs. 231/2001** şirket cezai sorumluluğu önemli
- **TUF (58/1998)** — Borsa Milano'da kote İtalyan şirketleri için içeriden öğrenenlerin ticareti kuralları
- İtalya **GDPR uygulama otoritesi Garante** en aktif AB DPA'larından biri
- **Avrupa Enerji Şartı (ECT)** davalarında İtalyan tahkim precedenti: CourtListener + ICSID

*Son güncelleme: 29.05.2026 — v1.7.0. 07.12.2026 canlı denemesiyle yalnız bağlantıya çevrildi (A111, T091).*
