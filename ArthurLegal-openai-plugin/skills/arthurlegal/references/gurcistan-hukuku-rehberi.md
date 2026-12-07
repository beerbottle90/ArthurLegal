# Gürcistan Hukuku — Kullanım Rehberi (web erişimi yöntemi)

> **Custom MCP server YOK** — Gürcistan hukuku için resmi yasama veri tabanı
> `matsne.gov.ge` web erişimi ile kullanılır. Bu rehber, modelin `web erişimi` aracını
> Gürcü mevzuatıyla birlikte kullanma prosedürünü tanımlar.
>
> **Durum:** ✅ Açık erişim — API anahtarı gerekmez. **Dil:** Gürcüce (KA) birincil;
> **İngilizce (EN) ve Rusça (RU) çeviriler** birçok kanun için mevcut.
>
> **[Müvekkil] neden gerekli?** Gürcistan, bölgedeki enerji işlemleri için **BTC (Bakü-Tiflis-Ceyhan ham petrol)**
> ve **SCP (Güney Kafkasya Boru Hattı — gaz, TANAP besleyicisi)** boru hatlarının
> **transit ülkesidir**.
> Transit anlaşmaları, enerji lisansları, gümrük, çevre
> izinleri ve istihdam Gürcü hukukunu doğrudan ilgilendirir.

---

## Kaynak haritası

| Kaynak | Tür | İçerik | Dil | Öncelik |
|--------|-----|--------|-----|---------|
| matsne.gov.ge | web erişimi (sunucu HTML ✅) | Tüm Gürcü mevzuatı, konsolide sürümler | KA + EN + RU | P0 — mevzuat |
| matsne.gov.ge `/en/` | web erişimi | İngilizce resmi çeviriler | EN | P0 — [Müvekkil] odağı |
| RAAEY (Yunanistan'la kıyas için bkz. enerji) | — | — | — | — |

---

## 1. matsne.gov.ge — Resmi Yasama Bülteni (საქართველოს საკანონმდებლო მაცნე)

**Kaynak Kurum:** Gürcistan Adalet Bakanlığı — Yasama Bülteni (LEPL)
**URL:** `https://matsne.gov.ge`
**Lisans:** Hükümet portalı, kamu erişimi açık
**İçerik:** Kanunlar, cumhurbaşkanlığı/hükümet kararnameleri, bakanlık emirleri, konsolide metinler
**Format:** Sunucu-render HTML (SPA değil) — web erişimi tam metin döndürür ✅. PDF + .doc export de var.
**Hız:** robots.txt `Crawl-delay: 10` istiyor: matsne'ye iki istek arasında en az 10 sn beklenir,
aynı anda tek istek. 07.12.2026 denemesinde Medeni Kanun m. 992 EN ve KA doğru ve güncel geldi.

### URI şeması

```
https://matsne.gov.ge/ka/document/view/{id}        ← Gürcüce
https://matsne.gov.ge/en/document/view/{id}        ← İngilizce resmi çeviri
https://matsne.gov.ge/ru/document/view/{id}        ← Rusça
https://matsne.gov.ge/en/document/download/{id}/{ver}/en/pdf   ← PDF indir
```

Her belge sayfası üst köşede `ქარ | ENG | РУС` dil geçişi sunar; konsolide
(değişiklik işlenmiş) sürümler tarih bazlı listelenir.

### web erişimi kullanımı

```
web erişimi:
  URL: https://matsne.gov.ge/en/document/view/{id}
  prompt: "Gürcistan [kanun adı] tam metnini, yürürlük tarihini ve son
           konsolide sürümünü çıkar. Transit/enerji/lisans maddelerine odaklan."
```

---

## 2. [Müvekkil] için kritik Gürcü mevzuatı

| Konu | Kanun | matsne ID | [Müvekkil] bağlantısı |
|------|-------|-----------|------------------|
| **Petrol & Gaz** | Law of Georgia on Oil and Gas (1999) | `18424` | BTC/SCP transit, upstream lisans |
| **Elektrik & Doğal Gaz (mülga)** | Law on Electricity and Natural Gas (1997) | `31744` | matsne kaydında geçerlilik sonu 27.12.2019; yalnız tarihsel işlemler için. Güncel çerçeve alt satırdaki kanundur |
| **Enerji & Su Temini** | Law on Energy and Water Supply (2019) | `4747785` | Yeni enerji çerçeve kanunu, GNERC düzenleme |
| **Çevre Etki İzni (mülga)** | Law on Environmental Impact Permits | `20206` | matsne kaydında "Expiration Date 01/01/2018": yürürlükte değil, yalnız tarihsel işlemler için. Yerine geçen Çevresel Değerlendirme Kanunnamesidir (Environmental Assessment Code; matsne kimliği doğrulanmadı, arama ile bulunur) |
| **Demiryolu Kodu** | Railway Code of Georgia | `14404` | Ham petrol demiryolu taşıma (alternatif) |

> ID bilinmiyorsa: `https://matsne.gov.ge/en/document/view/` ana sayfasından arama
> veya Google `site:matsne.gov.ge/en {kanun adı}` ile bul.

---

## 3. GNERC — Enerji Düzenleyici (referans)

Gürcistan Ulusal Enerji ve Su Temini Düzenleme Komisyonu (GNERC):
`https://gnerc.org/en` — lisanslar, tarifeler, düzenleyici kararlar (İngilizce).
Boru hattı/gaz dağıtım lisans şartları için kullanılabilir.

---

## 4. Tipik kullanım pattern'ları

### 4.1 BTC/SCP transit anlaşması incelemesi

```
ADIM 1: web erişimi matsne /en/document/view/18424 (Petrol ve Gaz Kanunu)
        → transit boru hattı tanımı, devlet hakları, lisans rejimi
ADIM 2: ÇED yükümlülükleri: Çevresel Değerlendirme Kanunnamesi (matsne'de arama ile;
        20206 sayılı eski Çevre Etki İzni Kanunu 01.01.2018'de yürürlükten kalktı)
ADIM 3: Atıf → [GE Mevzuat — matsne.gov.ge — {kanun} — GG.AA.YYYY]
```

### 4.2 Gaz dağıtım lisansı

```
ADIM 1: Enerji ve Su Temini Kanunu (4747785); 27.12.2019 öncesi işlemler için eski Elektrik ve Doğal Gaz Kanunu (31744)
ADIM 2: GNERC lisans şartları (gnerc.org/en)
ADIM 3: Türk hukuku ile kıyas gerekiyorsa → EPDK rehberi
```

---

## 5. Atıf disiplini

- `[GE Mevzuat — matsne.gov.ge — {kanun adı} — GG.AA.YYYY]` — matsne'den çekilen mevzuat
- `[GE Mevzuat — matsne.gov.ge/en — {kanun} (EN çeviri) — GG.AA.YYYY]` — İngilizce resmi çeviri
- `[GE Düzenleme — GNERC — {karar/lisans} — GG.AA.YYYY]` — enerji düzenleyici kararı

**Dil notu:** İngilizce çeviri "resmi" olsa da Gürcüce metin esastır; kritik hükümlerde
`[review]` + Gürcü hukuk çevirisi teyidi öner. Çeviri eski olabilir — konsolide tarih kontrol et.

---

## 6. Sınırlamalar

- **İngilizce çeviri her kanunda yok** veya güncel olmayabilir — Gürcüce metin bağlayıcı.
- **İçtihat sınırlı:** matsne mevzuat odaklı; Gürcü mahkeme kararları için ayrı portal
  (supremecourt.ge) 07.12.2026'da "test modunda", kararlar sayfası boş: karar yolu yok.
  Karar gerekiyorsa `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.supremecourt.ge/`
  yazılır ve kullanıcıdan karar metni istenir. Ticari uyuşmazlık çoğunlukla tahkim (sözleşme seçimi).
- **Transit anlaşmaları gizli:** BTC/SCP devletlerarası anlaşmaları (host government agreement)
  matsne'de tam yayımlanmamış olabilir — [Müvekkil] iç arşivi + dış vekil gerekir.

---

## Versiyon disiplini

- Bu rehber **v1.9.0** (*Boru Hattı Koridoru*) ile eklendi (18. yargı çevresi).
- matsne.gov.ge erişimi 08.06.2026'da test edildi ✅ (Petrol&Gaz + Elektrik&Gaz kanunları EN).
- 07.12.2026 canlı denemesi: Medeni Kanun (31702) EN ve KA, 18424 ve 4747785 (son konsolide 28.10.2026)
  geldi; 20206 mülga; Crawl-delay 10 eklendi; Yüksek Mahkeme karar sayfası boş.

---

*Son güncelleme: 08.06.2026 — v1.9.0. matsne.gov.ge web erişimi (KA/EN/RU); BTC/SCP transit odaklı.*
