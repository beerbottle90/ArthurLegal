# Yunanistan Hukuku: Kullanım Rehberi (yalnız bağlantı)

> **Erişim:** yalnız bağlantı (07.12.2026). AB kaynaklı mevzuat için CELLAR üç adımı
> (web erişimi, `eu-legislation-rehberi.md`). **Dil:** Yunanca (EL) birincil; RAAEY ve EUR-Lex İngilizce sunar.
>
> **[Müvekkil] neden gerekli?** Yunanistan **TAP (Trans Adriyatik Boru Hattı)** iniş/transit
> noktasıdır — TANAP'tan gelen Azerbaycan gazı TAP üzerinden Yunanistan-Arnavutluk-İtalya
> rotasıyla Avrupa'ya ulaşır. TAP'ın Yunanistan ayağı RAAEY (eski RAE) tarafından düzenlenir.
> Gaz piyasası erişimi, şebeke kodu, kapasite tahsisi ve AB enerji uyumu Yunan hukukunu
> ilgilendirir.

---

## Durum: yalnız bağlantı (07.12.2026)

Bu yargı çevresinde Arthur metin getirmez. 07.12.2026 canlı denemesinde enerji düzenleyicisi RAAEY'in İngilizce sayfaları açıldı ama kanun metni vermiyor; Resmî Gazete araması (`search.et.gr`) yalnız form döndü, Areios Pagos zaman aşımına düştü, Danıştay portalı yönlendirme döngüsüne girdi. Medeni Kanunun (ΑΚ m. 914) konsolide metni için hiçbir yol yok. Bu yüzden çevre "Rehberle" kapsam listesinden çıktı (karar A111); bu dosya yalnız bağlantı ve kavramsal not olarak durur.

Soru bu çevreye dokunduğunda model:
1. Resmî bağlantıyı verir:
   * Resmî Gazete araması: https://search.et.gr/en/
   * Enerji düzenleyicisi RAAEY: https://www.raaey.gr/energeia/en
   * Areios Pagos: https://www.areiospagos.gr/
   * Danıştay: https://www.adjustice.gr/
2. Şu satırı aynen yazar: `UYARI: veri çekilemedi, teyidiniz gerekli: https://search.et.gr/en/`
3. Kullanıcıdan ilgili kanun maddesini ya da karar metnini sohbete yapıştırmasını ister; analizi yalnız yapıştırılan metne dayandırır.
4. Model bilgisinden madde metni ya da karar alıntısı yazmaz; web erişimi ile bu portalları denemez, sayfa açılsa bile metin gelmediyse "açıldı" demez.

RAAEY bağlantısı enerji düzenlemesi sorularında yönlendirme olarak verilebilir; RAAEY sayfası kanun ya da karar metni yerine geçmez.

Aşağıdaki notlar bağlam içindir, kaynak değildir.

---


## Kaynak haritası

| Kaynak | Tür | İçerik | Dil | Öncelik |
|--------|-----|--------|-----|---------|
| raaey.gr/energeia/en | Bağlantı (sayfa açılır, metin değil) | Enerji düzenleme çerçevesi | EN | bağlantı |
| search.et.gr/en | Yalnız bağlantı (form, 07.12.2026) | Tüm Yunan mevzuatı (ΦΕΚ) | EL + EN arayüz | bağlantı |
| EUR-Lex CELLAR | web erişimi, üç adım | AB kaynaklı Yunan uyum mevzuatı | EL + EN | web erişimi |
| greeklawdigest.gr | Bağlantı | İngilizce konu rehberi (tam metin değil) | EN | bağlantı |

---

## 1. RAAEY — Enerji ve Su Düzenleme Kurumu (BİRİNCİL — [Müvekkil] odağı)

**Kaynak Kurum:** Ρυθμιστική Αρχή Αποβλήτων, Ενέργειας & Υδάτων (RAAEY, eski RAE)
**URL:** `https://www.raaey.gr/energeia/en`
**İçerik:** Elektrik, doğal gaz, YEK, petrol düzenleme çerçeveleri; TAP şebeke kodu,
kapasite kararları, uyum programları (İngilizce). Sunucu-render ✅.

Bağlantı: `https://www.raaey.gr/energeia/en/res/framework/`

**TAP:** TAP kapasite ve erişim sorularında RAAEY kararları esastır; karar numarası (ör. TAP Network Code)
07.12.2026'da çerçeve sayfasında görülmedi, doğrulanmadı. Karar metni kullanıcıdan istenir.

---

## 2. et.gr — Resmi Gazete (Εθνικό Τυπογραφείο / ΦΕΚ)

**Kaynak Kurum:** Ulusal Matbaa (National Printing House)
**URL:** `https://search.et.gr/en/`
**İçerik:** Tüm Yunan kanunları, cumhurbaşkanlığı kararnameleri, bakanlık kararları —
Resmi Gazete (ΦΕΚ — Φύλλο Εφημερίδας της Κυβερνήσεως) tam metni. Ücretsiz
(Law 3861/2010 m.7 gereği). İngilizce arama arayüzü ✅.

Arama form gönderimi istediği için araç dolduramaz; kullanıcı ΦΕΚ'i bulup metni yapıştırır.
Yunan kanun metni Yunancadır; et.gr çeviri sunmaz.

---

## 3. [Müvekkil] için kritik Yunan mevzuatı

| Konu | Kanun | Kaynak | [Müvekkil] bağlantısı |
|------|-------|--------|------------------|
| **Enerji Çerçeve Kanunu** | Law 4001/2011 | et.gr / RAAEY | Gaz piyasası, şebeke erişimi |
| **Enerji Borsası** | Law 4425/2016 | et.gr | Toptan enerji ticareti |
| **TAP Şebeke Kodu** | RAAEY kararı (numara doğrulanmadı) | RAAEY | TAP kapasite/erişim |
| **AB Gaz Direktifi uyumu** | 2009/73/EC ulusal uyum | EUR-Lex + et.gr | Üçüncü taraf erişimi (TPA) |

---

## 4. Tipik kullanım pattern'ı — TAP kapasite/erişim

```
ADIM 1: AB Gaz Direktifi ve ilgili AB metinleri → CELLAR üç adımı, web erişimi (eu-legislation-rehberi.md)
ADIM 2: RAAEY kararı ve Law 4001/2011 → bağlantı + UYARI satırı, metni kullanıcıdan iste
ADIM 3: Atıf → [GR Düzenleme — kullanıcı sağladı (RAAEY) — {karar} — GG.AA.YYYY]
```

---

## 5. Atıf disiplini

- `[GR Düzenleme — kullanıcı sağladı (RAAEY) — {karar/çerçeve} — GG.AA.YYYY]` — enerji düzenleyici
- `[GR Mevzuat — kullanıcı sağladı (et.gr ΦΕΚ {sayı/yıl}) — {kanun} — GG.AA.YYYY]` — Resmi Gazete metni
- `[GR Mevzuat — EUR-Lex — {CELEX} (Yunan uyumu) — GG.AA.YYYY]` — AB-türevli
- `[GR — greeklawdigest — {konu}]` — İngilizce yorum (full-text değil, yönlendirme)

**Dil notu:** Resmi metin Yunancadır; RAAEY İngilizcesi düzenleyici özet, kanun değil.
Bağlayıcı analizde Yunanca ΦΕΚ metni esas — kritik hükümde `[review]`.

---

## 6. Sınırlamalar

- **et.gr tam metin Yunanca:** İngilizce çeviri yok; çeviri modele kalır, kritik metinde
  Yunan hukuk teyidi öner.
- **NOMOS (ticari DB) ücretli:** Kapsamlı içtihat+mevzuat için NOMOS abonelik gerekir.
- **İçtihat sınırlı:** Yunan mahkeme kararları için yapılandırılmış ücretsiz kaynak zayıf;
  Danıştay (Symvoulio tis Epikrateias) portalı 07.12.2026'da yönlendirme döngüsündeydi; Areios Pagos zaman aşımı.
- **TAP odaklı kapsam:** Bu rehber [Müvekkil]'ın TAP ilgisine kalibre — genel Yunan ticari/şirket
  hukuku için EUR-Lex (AB uyumu) + et.gr yeterli ama derinlik sınırlı.

---

## Versiyon disiplini

- Bu rehber **v1.9.0** (*Boru Hattı Koridoru*) ile eklendi (20. yargı çevresi).
- raaey.gr/en ve search.et.gr/en erişimi 08.06.2026'da test edildi ✅.

---

*Son güncelleme: 08.06.2026, v1.9.0. 07.12.2026 canlı denemesiyle yalnız bağlantıya çevrildi (A111, T091).*
