---
name: legal-research-karsi-taraf-kimlik
description: >
  Karsi tarafin KIM oldugunu (LEI, tescilli unvan, yargi cevresi, ana ortaklik
  zinciri) yaptirim taramasindan ONCE sabitler. Sira degismez.
user-invocable: true
---

# Karşı Taraf Kimlik Çözümleme ve Tarama (GLEIF → Resmî Yaptırım Listeleri)

## Ne zaman kullanılır

Yeni karşı taraf KYC dosyası; imza öncesi kontrol; grup yapısı soruları ("kimin
iştiraki?", "nihai ana ortak kim?"); **her yaptırım taramasının ön adımı olarak.**

## Sıra sabittir: önce kimlik, sonra listeler

Serbest metin unvanla yaptırım taraması **hem yanlış pozitif** (aynı adlı
şirketler) **hem yanlış negatif** (transliterasyon kayması — AZ/RU/CN adlarında
belirgin) üretir. Taraf önce tescilli kimliğine indirgenir, sonra taranır.

## Araçlar

Arthur'da GLEIF aracı yok (11.12.2026, A171): GLEIF REST API `api.gleif.org` WebFetch ile
(`gleif-rehberi.md`) + resmî yaptırım listeleri (WebFetch; `yaptirim-tarama-rehberi.md`). Kayıt
gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://search.gleif.org/`.

## Yöntem

1. **Kimlik çözümle:** `GET https://api.gleif.org/api/v1/autocompletions?field=fulltext&q={unvan}` →
   yargı çevresi ve adresi eşleşen adayı seç → `GET .../lei-records/{lei}` ile
   kayıt statüsünü kontrol et (LAPSED kayıtta veri bayat olabilir).
2. **Grubu haritala:** `GET .../lei-records/{lei}/direct-parent` ve `.../ultimate-parent`
   (doğrudan ve nihai ana ortak). Hem sözleşme
   tarafını hem nihai ana ortağı **ayrı ayrı** tara.
3. **Tara:** doğrulanmış unvan + yargı çevresi + sicil no ile resmî yaptırım listeleri
   (OFAC SDN, AB, UK OFSI, BM).
4. **Raporla:** `[GLEIF — LEI {lei} — çekim: GG.AA.YYYY] (MCP kullanılmadı)` +
   `[Yaptırım listesi — {liste} — {taraf} — çekim: GG.AA.YYYY]`

## Sert sınırlar (her raporda beyan edilir)

- **GLEIF Level 2 = muhasebe konsolidasyonu ana ortaklığı, gerçek kişi UBO DEĞİL.**
  MASAK/AML gerçek faydalanıcı tespiti yerel sicil veya beyan ister.
- **LEI yokluğu ≠ şirket yokluğu.** Kapsam düzenlenmiş işlemlere eğiktir.
- **İlişki kaydının yokluğu bağımsızlık kanıtı değildir.**
- Yaptırım çıktısı, aleyhe işlemden önce **insan uyum incelemesinden** geçer.

## Bilgi tabanı

`gleif-rehberi.md` · `yaptirim-tarama-rehberi.md`
