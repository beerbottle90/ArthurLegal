---
name: legal-research-alman-hukuku
description: >
  Alman ictihadini de-eli MCP uzerinden okur: NeuRIS (federal mahkeme ictihadi),
  Open Legal Data (16 eyalet). Arthur'da Alman mevzuati (11.12.2026) ve Bundestag
  belgeleri (15.12.2026) araci yok: kanun maddesi gesetze-im-internet.de WebFetch,
  baglanmazsa dejure.org.
user-invocable: true
---

# Alman Hukuku Araştırması (de-eli MCP)

## Ne zaman kullanılır

- Alman kanunu, yönetmeliği veya bir maddesinin yürürlükteki metni sorulduğunda.
- Alman mahkeme kararı arandığında — özellikle BVerfG, BGH, BAG, BFH, BVerwG,
  BSG, BPatG.
- Bir Alman düzenlemesinin **gerekçesi** (Gesetzesbegründung) gerektiğinde: Arthur'da Bundestag aracı yok,
  kullanıcı https://dip.bundestag.de/ adresini açar (Yöntem 4).
- Karşılaştırmalı analizde Almanya yargı çevrelerinden biriyse.
- Alman hukuku uygulanacak hukuk seçilmiş bir sözleşme incelenirken.

## Ne zaman kullanılmaz

- AB düzeyi enstrüman soruluyorsa → `ab-mevzuat` (Cellar). Bir Alman ölçütü AB
  direktifini uyguluyor olsa bile ikisi **ayrı korpustur**.
- Alman **doktrini** isteniyorsa → `karsilastirmali-doktrin` (WebFetch).
  Bu araç birincil kaynak verir, şerh vermez.
- Başka bir yargı çevresinin hukuku için.

## Araçlar (5)

**Mevzuat:** Arthur aracı yok (kanun maddesi 10.12.2026, NeuRIS mevzuat 11.12.2026, A171); yol aşağıda, Yöntem 2.
**İçtihat (federal mahkemeler, NeuRIS beta dilimi):** `de_case_search` · `de_get_decision` · `de_get_decision_text`
**İçtihat (eyaletler + tam metin):** `de_oldp_case_search` · `de_oldp_get_case`
**Parlamento:** Arthur aracı yok (Bundestag DIP araçları 15.12.2026'da kalktı); yol aşağıda, Yöntem 3 ve 4.

## Yöntem

1. **İçtihatta** federal mahkemeler için `de_case_search` (NeuRIS; beta dilimdir, bulunmaması yokluk
   kanıtı değildir). Eyalet mahkemesi veya tam metin taraması gerekiyorsa `de_oldp_*`.
2. **Mevzuatta** madde metni için önce `https://www.gesetze-im-internet.de/{kısaltma}/__{paragraf}.html` WebFetch; site bağlanmazsa zorunlu
   yedek `https://dejure.org/gesetze/{KISALTMA}/{paragraf}.html` (atıfta dejure); ikisi de gelmezse
   `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.gesetze-im-internet.de/`. Atıfta metnin geldiği site yazılır.
3. Yürürlük tarihi tartışmalıysa resmî metni Bundesgesetzblatt'tan teyit ettir; değişiklik
   zinciri Bundestag DIP'te (https://dip.bundestag.de/) izlenir; Arthur'da bunun aracı yok.
4. Gerekçe (Drucksache) gerekiyorsa kullanıcıdan https://dip.bundestag.de/ adresinde bulup metni sohbete yapıştırmasını iste;
   gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://dip.bundestag.de/` yaz, gerekçeyi model bilgisinden yazma.

## Sert kurallar

**Atıf dizesi ASLA kurulmaz.** Her karar yanıtı `ECLI` ve `source_url` taşır;
birebir kullan. Uydurulmuş bir ECLI son derece makul görünür.

**NeuRIS içtihat dilimi BETA'dır.** Bir kararın bulunmaması yok olduğunun kanıtı
değildir; kapsam sınırını cevaba taşı.

**Open Legal Data resmî değildir.** Topluluk agregatörü (ODbL v1.0). Eyalet
içtihadı ve tam metin taraması için kullan; sonuç yük taşıyacaksa resmî kaynaktan
teyit et. Yeniden yayımlanan alıntıda atıf + aynı lisansla paylaşım yükümlülüğü doğar.

## Atıf

```
[DE Mevzuat, {kanun}, {paragraf}, gesetze-im-internet.de ya da dejure.org, GG.AA.YYYY]
[Alman İçtihadı — de-eli MCP — {mahkeme} — {ECLI} — GG.AA.YYYY]
```

## Bilgi tabanı

`de-eli-mcp-rehberi.md` · `germany-legislation-rehberi.md` (kanun maddesi WebFetch yolu)
