---
name: legal-research-uk-hukuku
description: >
  Birlesik Krallik mevzuatini ve ictihadini Arthur uk_ araclariyla resmi
  kaynaktan okur: madde duzeyinde metin, islenmemis degisiklikler, Supreme
  Court ve tribunal kararlari.
user-invocable: true
---

# Birleşik Krallık Hukuku

## Ne zaman kullanılır

İngiliz hukuku uygulanacak hukuk seçilmişse; bir Birleşik Krallık kanunu, ikincil düzenlemesi ya da belirli bir maddesi
soruluyorsa; bir hükmün **belirli tarihteki** hâli gerekiyorsa; Supreme Court, Employment Appeal Tribunal ya da Upper
Tribunal kararı aranıyorsa.

## Ne zaman kullanılmaz

AB hukuku için Arthur'da kaynak yok; metin kullanıcıdan. Court of Appeal, High Court, İskoçya ve Kuzey İrlanda kararları
araçta yoktur: aracın verdiği resmî arama bağlantısı ve UYARI satırı yazılır.

## Yöntem

1. **Ara:** `uk_search_legislation(query=..., act=...)`, kanunun kendi İngilizce kelimeleriyle. Kanun biliniyorsa `act` ver.
2. **Oku:** `uk_get_provision(act=..., provision="s 14")`; geçmiş tarih için `as_of`.
3. **Güncelliği söyle:** `amendments_not_in_text` doluysa aracın UYARI satırını aynen yaz.
4. **İçtihat:** `uk_search_caselaw`, sonra `uk_get_decision` ile tam metin; sonuç yoksa taraf adıyla ya da atıfla dene.
5. Metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.legislation.gov.uk/`

## Sert kurallar

**"Yürürlükte" demeden önce aracın alanına bak.** `in_force` boşsa ya da `YALNIZ_ILK_METIN` uyarısı geldiyse yürürlük
durumu bilinmiyordur; böyle yazılır.

**Supreme Court sonucu bütün İngiliz içtihadı değildir.** Court of Appeal ve High Court okunmadıysa "içtihat kısmen
kontrol edildi" denir. Tarafsız atıf aramadan ya da kullanıcıdan birebir alınır, kurulmaz.

## Atıf

`[UK Mevzuat, {kanun ve yıl} {madde}, legislation.gov.uk, metin tarihi GG.AA.YYYY]` ·
`[UK İçtihat, {dava adı}, {tarafsız atıf}, {mahkeme}, GG.AA.YYYY]`

## Bilgi tabanı

`uk-legislation-mcp-rehberi.md`
