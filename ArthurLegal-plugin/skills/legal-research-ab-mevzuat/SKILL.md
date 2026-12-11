---
name: legal-research-ab-mevzuat
description: >
  AB enstrumanlarini ve ABAD kararlarini EUR-Lex Cellar uzerinden KESIN olarak
  kimlikler (CELEX/ELI); metin CELLAR uc adimiyla WebFetch'ten cekilir.
user-invocable: true
---

# AB Mevzuatı ve ABAD İçtihadı (EUR-Lex Cellar)

## Ne zaman kullanılır

Bir AB tüzüğü, direktifi veya ABAD kararı **kesin olarak kimliklenmeli**;
konsolidasyon ve tadil zinciri önemli; ya da bir ulusal ölçütün hangi AB
enstrümanını uyguladığı soruluyor.

## Yöntem

Arthur MCP'deki AB araçları 10.12.2026'da kaldırıldı (T105, A150; dönüş şartı A137). Yol `eurlex-cellar-rehberi.md`:

1. **CELEX numarasını** bul: SPARQL araması (`https://publications.europa.eu/webapi/rdf/sparql`); CELEX uydurulmaz.
2. **Metni CELLAR üç adımıyla çek** (`https://publications.europa.eu/resource/celex/{CELEX}` → dil manifestation'ı →
   `/DOC_1`) — EUR-Lex `legal-content` sayfaları WebFetch'te metin döndürmez.
3. Yürürlüğü ve konsolidasyon durumunu SPARQL künyesinden kontrol et.
4. Metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://eur-lex.europa.eu/`

## Sert kurallar

**Konsolide olmayan bir metin yürürlükteki sürüm gibi sunulmaz.** Atıfta CELEX
kimliği, konsolidasyon durumu ve erişim tarihi birlikte verilir.

**Yaptırım rotası değildir.** Bir yaptırım enstrümanının OJ referansı, o kişinin
**güncel listede olduğu** anlamına gelmez — güncel listeleme resmî konsolide listeden
(`yaptirim-tarama-rehberi.md`) doğrulanır.

Ulusal uygulama ölçütleri ayrı korpustur (Almanya için → `alman-hukuku`).

Lisans: içerik CC BY 4.0, metadata CC0.

## Atıf

`[EUR-Lex — CELEX {no} — {konsolidasyon durumu} — çekim: GG.AA.YYYY]`

## Bilgi tabanı

`eurlex-cellar-rehberi.md` · `eu-legislation-rehberi.md`
