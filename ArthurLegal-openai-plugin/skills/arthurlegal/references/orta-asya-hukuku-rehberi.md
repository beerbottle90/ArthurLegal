# Orta Asya Hukuku (Kazakistan + Özbekistan) — Kullanım Rehberi

> **Custom MCP server YOK.** Özbekistan için **lex.uz** (resmi, direkt belge URL'leri
> web erişimi ✅); Kazakistan için resmi **adilet.zan.kz** belge ucu `https://adilet.zan.kz/api/documents/by-ngr/{kod}`
> (JSON tam metin; robots.txt `model-User`'a açıkça izin veriyor).
>
> **Durum (canlı deneme 07.12.2026):** UZ lex.uz `/docs/{id}` ✅ sunucu-render (Medeni Kanun
> m. 14 doğru) · UZ arama SPA ⚠️ · KZ adilet sayfası JS kabuğu (site 04.12.2026'da yenilendi),
> belge ucu ✅ (Medeni Kanun m. 917 geldi; TLS hatası artık yok) · KZ prg.kz ticari, kısmi ücretsiz ⚠️
> · iki ülkede de karar yolu yok.
>
> **Ne zaman gerekir?** Kazakistan ya da Özbekistan karşı taraflı JV, arama veya enerji işi varsa:
> Orta Asya karşı tarafları ile JV/arama anlaşmalarında yerel hukuk katmanı bu rehberden kurulur.

---

## Kaynak haritası

| Kaynak | Ülke | Tür | Durum | Dil |
|--------|------|-----|-------|-----|
| lex.uz/docs/{id} | 🇺🇿 | Resmi ulusal mevzuat DB (Adalet Bak.) | ✅ direkt URL sunucu-render | UZ/RU/EN (belgeye göre) |
| lex.uz arama | 🇺🇿 | Arama arayüzü | ⚠️ SPA — web erişimi'te boş kabuk | 4 dil |
| adilet.zan.kz `/api/documents/by-ngr/{kod}` | 🇰🇿 | Resmi hukuki bilgi sistemi, belge ucu | ✅ JSON tam metin (07.12.2026); `/rus/docs/{kod}` sayfası JS kabuğu | KZ/RU (+kısmi EN) |
| prg.kz (İS Paragraf) | 🇰🇿 | Ticari DB (18,6M belge) | ⚠️ kısmi ücretsiz (Anayasa + temel kodlar) | RU/KZ |
| aifc.kz / AIFC Court | 🇰🇿 | AIFC common-law rejimi + mahkeme | `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` | EN |
| WIPO Lex (wipo.int/wipolex/en/members) | her ikisi | IP + temel kanun çevirileri | ✅ ana giriş | EN |

---

## 1. Özbekistan — lex.uz (BİRİNCİL ✅)

**Erişim pattern'ı:** Arama SPA olduğundan iki adımlı çalış:
1. Google/Bing ile `site:lex.uz [kanun adı RU/UZ]` → belge ID'sini bul
2. `https://lex.uz/docs/{id}` direkt web erişimi — tam metin sunucu-render gelir ✅
   (dil varyantı: `https://lex.uz/ru/docs/{id}` · `https://lex.uz/en/docs/{id}` çeviri varsa)

```
web erişimi:
  URL: https://lex.uz/ru/docs/{id}
  prompt: "[madde no] maddesinin tam metnini çıkar; yürürlük durumunu belirt"
```

Dikkat: `lex.uz/docs/20596` 1992 Anayasasıdır; sayfanın üstünde "Ҳужжат янги таҳрирда қабул қилинган"
(belge yeni metinle kabul edildi) notu var. Yürürlükteki metin 2023 Anayasasıdır (lex.uz kimliği
doğrulanmadı; `site:lex.uz` aramasıyla bulunur). 20596 güncel Anayasa diye kullanılmaz.
Doğrulanmış örnek (07.12.2026): Medeni Kanun RU = `lex.uz/ru/docs/111181` ✅ (m. 14 doğru geldi).

**[Müvekkil]-kritik UZ mevzuatı:**

| Konu | Kanun | Not |
|------|-------|-----|
| **PSA rejimi** | "Mahsulot taqsimotiga oid bitimlar to'g'risida" / «О соглашениях о разделе продукции» (2001) | Özbekistan PSA'larının zemini `UYARI: veri çekilemedi, teyidiniz gerekli: https://lex.uz/` |
| Yer altı kaynakları | Yer osti boyliklari to'g'risida (Subsoil K.) | arama/üretim lisansları |
| Yatırım | Investitsiyalar va investitsiya faoliyati (ZRU-598, 2019) | yatırımcı korumaları, stabilizasyon |
| Döviz | Valyuta tartibga solish | repatriasyon/konvertibilite |
| Tahkim | UNCITRAL model bazlı tahkim kanunu + NY Konv. tarafı ✅ | TIAC (Taşkent) kurumsal seçenek |

## 2. Kazakistan — adilet.zan.kz (resmi) + fallback'ler

**adilet.zan.kz:** Resmi ve ücretsiz. Site 04.12.2026'da yenilendi: `https://adilet.zan.kz/rus/docs/{kod}`
sayfası artık JS kabuğu, web erişimi boş döner. robots.txt'nin `model-User`'a izin verdiği belge ucu
tam metni JSON olarak verir (07.12.2026: Medeni Kanun `K990000409_` m. 917 geldi):

```
web erişimi:
  URL: https://adilet.zan.kz/api/documents/by-ngr/{kod}
  prompt: "[madde no] maddesinin tam metnini ve belgenin yürürlük durumunu çıkar"
```

Örnek kodlar: `K990000409_` = Medeni Kanun (Özel Kısım), `K1700000125` = Subsoil Code 2017.
Yanıt büyük olabilir (Medeni Kanun 1,5 MB); model aracında kesilip kesilmediği doğrulanmadı:
istenen madde yanıtta yoksa "bulunamadı" denmez, UYARI satırı yazılır. Tek istek, istekler arası en az 2 sn.

**Fallback sırası:**
1. Belge ucu çalışmazsa kullanıcıdan adilet metnini yapıştırmasını iste
2. prg.kz ücretsiz bölümü (Anayasa + temel kodlar; ötesi paywall ⚠️)
3. Model bilgisi → `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` etiketi zorunlu

**[Müvekkil]-kritik KZ mevzuatı:**

| Konu | Kanun | Not |
|------|-------|-----|
| **Yer altı kodu** | "О недрах и недропользовании" Kodeksi (No. 125-VI, 27.12.2017) | arama/üretim sözleşme rejimi (eski PSA'lar grandfathered) |
| Girişimcilik Kodu | Predprinimatelskiy kodeks (2015) | yatırım sözleşmeleri, devlet destekleri |
| Medeni Kanun | Grajdanskiy kodeks | sözleşme genel hükümleri |
| Yerel içerik | Subsoil Code içinde local content yükümlülükleri | Kazak devlet şirketiyle (ör. KazMunayGaz) işbirliklerinde kritik |
| **AIFC rejimi** | AIFC Constitutional Statute (2015) | Astana'da **İngiliz common law adacığı**: AIFC Court + IAC tahkim — KZ taraflı sözleşmede dispute resolution alternatifi `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` |

## 3. Atıf formatları

- `[UZ Mevzuat — lex.uz/docs/{id} — {kanun adı} — GG.AA.YYYY]` (fiilen çekildiyse)
- `[KZ Mevzuat — adilet.zan.kz — {kanun} — GG.AA.YYYY]` (belge ucundan ya da kullanıcı metninden)
- Çekilemeyen her şey → `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>`

## 4. Pratik notlar

- Her iki ülke **NY Konvansiyonu tarafı**; tenfiz ayağı için ``commercial-legal-governing-law-review` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-governing-law-review.md`)` Adım 5.
- KazMunayGaz/Uzbekneftegaz **devlet şirketleri** — sözleşmede sovereign immunity feragati ve
  devlet onay şartlarını kontrol et (PSA/JV işlerinde ``energy-finance-jv-agreement-review` iş akışı (`arthurlegal-enerji-ve-proje-finansmani` becerisi, `../arthurlegal-enerji-ve-proje-finansmani/references/energy-finance-jv-agreement-review.md`)`).
- **Karar yolu yok:** rehberde iki ülke için de mahkeme kararı yolu yoktur. Karar gerekiyorsa
  `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` yazılır, kullanıcıdan karar metni istenir.
- Yaptırım taraması: her iki ülke karşı tarafında RU bağlantılı ortak/UBO riski yüksek —
  resmî listelerde tarama zorunlu (`yaptirim-tarama-rehberi.md`).

---

*Test: 12.06.2026 — lex.uz/docs ✅ · lex.uz arama SPA ⚠️ · adilet.zan.kz web erişimi TLS ❌ ·
prg.kz kısmi ⚠️. Sürüm: v1.11.0.*
*Canlı deneme 07.12.2026: lex.uz/ru/docs/111181 ✅ · 20596 eski Anayasa · adilet sayfası JS kabuğu,
belge ucu `/api/documents/by-ngr/{kod}` ✅ · TLS hatası yok.*
