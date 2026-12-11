---
name: contract-drafting-mal-alim-sozlesmesi
description: >
  Mal alımı ya da çerçeve tedarik sözleşmesini sıfırdan kurar: uzun form iskelet, çerçeve ile
  sipariş emri ilişkisi, teslim yeri ve Incoterms 2020 kuralı, muayene ve kabul, ayıp ihbarı,
  mülkiyet ve hasarın geçişi, sipariş bazında fesih; standart kloz seti ve ticari karar listesiyle.
  Örneklerden yararlanır, birebir kopyalamaz; açık değerler [DOLDUR] ile işaretli, Word'e hazır.
user-invocable: true
---

# Mal Alımı ve Çerçeve Sözleşme Hazırlama

> Sıfırdan taslak kurar. Kullanıcı şablon ya da emsal verirse ondan türetilir (`/arthurlegal:contract-drafting-belge-turet`). Her çıktı **TASLAK**: avukat okur ve onaylar, karşı tarafa avukat gönderir.
> Yapı ve ifade için `${CLAUDE_PLUGIN_ROOT}/references/redline-konvansiyonlari-rehberi.md` okunur: bölüm 5 (standart kloz seti), 7 (örneklerden yararlanma), 8 (iskelet), 9 (karar listesi), 10 (sık hatalar), 11 (yazım ve Word düzeni). Oradaki ifade örnektir; birebir aktarılmaz, işe göre yeniden kurulur. Öncelik: kullanıcının şablonu, sonra `firm-profile.md` ve büro playbook'u, sonra rehber.

## ADIM 0: Netleştirme

Eksik bilgiyi **seçenekli sorularla** sorun; bilinmeyen değer uydurulmaz, `[DOLDUR: ...]` bırakılır.

1. **Taraf:** alıcı mı, satıcı (tedarikçi) mı? Rehberdeki örnekler alıcı ya da iş sahibi lehinedir; karşı tarafı temsil ediyorsanız pozisyonları ters kurun.
2. **Yapı:** tek seferlik alım mı, çerçeve sözleşme ve ona bağlı sipariş emirleri mi?
3. **Teslim:** teslim yeri ve Incoterms 2020 kuralı; yurt dışından alımda gümrük ve ithalat işlemleri kimde?
4. **Taraflar tacir mi?** Tacirler arası satışta ayıp ihbarı süreleri kanundan gelir (ADIM 3).
5. **Dil:** Türkçe, İngilizce ya da iki dilli (iki sütunlu tablo).
6. **Müvekkil bilgisi:** taraf ve iş bilgisi müvekkile özgüyse önce ArthurMask ile maskeleyin; etiketleri (`{{KİŞİ-01}}`) koruyun.

## ADIM 1: İskelet

Rehber bölüm 8 madde 1'deki uzun form sırası. Kısa sipariş koşulları isteniyorsa `/arthurlegal:contract-drafting-satinalma-sartnamesi`. Türe özgü maddeler (rehber bölüm 8 madde 3.a):

- **Çerçeve ve sipariş emri:** siparişin verilmesi ve teyidi, çerçeve hükümlerinin her siparişe uygulanması, sipariş ile çerçeve arasındaki öncelik.
- **Teslim:** teslim yeri, Incoterms 2020 kuralı ve adres; kısmi teslimin kabul edilip edilmeyeceği.
- **Muayene ve kabul:** muayene yeri, süresi ve yöntemi, kabul tutanağı, ayıp ihbarının süresi ve biçimi.
- **Mülkiyet ve hasarın geçişi:** Incoterms kuralıyla aynı ana bağlanır; iki hüküm arasında çelişki bırakılmaz.
- **Fesih:** tek siparişin feshi ile çerçevenin bütününün feshi ayrı yazılır.

## ADIM 2: Standart klozlar ve ticari kararlar

1. Rehber bölüm 5'teki on dokuz maddelik seti tek tek kontrol edin; bu işte uygulanmayanı `[KULLANILMADI]` diye işaretleyin, sessizce atlamayın.
2. Rehber bölüm 9'daki karar listesinden açık kalanları (bedel, ödeme, avans, teminat, ceza koşulu ve tavanı, garanti, fesih süreleri) kullanıcıya sorun ya da `[DOLDUR: ...]` bırakın. Rehberdeki oranlar örnektir, öneri değildir.
3. Ayıp ihbarı süresini sözleşmede açıkça yazın; tacirler arası satışta kanuni süreyi (ADIM 3) çekmeden süre yazmayın.

## ADIM 3: Madde doğrulama kapısı

Metne yazılacak her kanun maddesini `tr_mevzuat_madde_getir` ile çekin, `citation` alanını birebir kullanın ve maddeye yüklediğiniz içeriği (hakkın sahibi, şart, süre, sonuç) başlık ve metinle eşleştirin. Bu türde sık geçenler (22.11.2026'da resmî metinden okundu; yine çekin):

- TBK m. 208 (yarar ve hasar: kural olarak taşınırda zilyetliğin devrine kadar satıcıda; satılan alıcının isteğiyle ifa yerinden başka yere gönderilirse taşıyıcıya teslimle alıcıya geçer)
- TBK m. 223 (alıcı satılanı imkân bulur bulmaz gözden geçirir ve ayıbı uygun sürede bildirir; bildirmezse kabul etmiş sayılır)
- TTK m. 23/1-c (tacirler arası satışta açık ayıp iki gün içinde, açık olmayan ayıp teslimden sonra sekiz gün içinde incelenip ihbar edilir)

Çekilemeyen madde yazılmaz: `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.mevzuat.gov.tr/`.

## ADIM 4: Son kontrol

Rehber bölüm 10'daki sık hataları tarayın; bölüm 11'e göre yazım ve Word düzenini uygulayın (tanımlı terimler, numaralandırma, imza bloğu, ek listesi, dosya adı). Taslak notları Word yorumu olarak yazılır (yazar Arthur, baş harfler AL).

## Çıktı

```markdown
TASLAK: AVUKAT ONAYI ALINMADAN KARŞI TARAFA GÖNDERİLMEZ

# Mal Alımı ve Çerçeve Sözleşme: [taraflar]

## İnceleyen notu
- Temsil edilen taraf: … · Dil: …
- Açık ticari kararlar: [DOLDUR] listesi
- Madde kontrolü: her atıf resmî metinden okundu ve içerikle eşleşti / çekilemedi (UYARI satırı)

## Taslak metin
[rehber bölüm 8 sırasıyla, bölüm 11 düzeninde]

## Sonraki adımlar
- Kısa sipariş koşulları için `/arthurlegal:contract-drafting-satinalma-sartnamesi`; yabancı tedarikçi için `/arthurlegal:contract-drafting-ingilizce-genel-kosullar`.
- Karşı taraf taslağı döndürünce `/arthurlegal:contract-drafting-versiyon-karsilastir`; düzeltmeleri belgeye işlemek için `/arthurlegal:contract-drafting-redline-contract`.
```

---

## Kaynak katmanı: /legal-research

> Bu plugin'in skill'leri **birincil kaynagi kendileri uretmez**. Mevzuat,
> ictihat, emsal sozlesme veya akademik doktrin gerektiginde asagidaki kaynak
> skill'lerine gec; sonucu bu plugin'in cikti formatina geri tasi.
>
> **Kaynak hiyerarsisi:** BIRINCIL (mevzuat/ictihat) → EMSAL (imzali
> sozlesme) → DOKTRIN (akademik). Cakisma halinde birincil ustundur;
> cakismayi raporla, ikincil kaynak lehine sessizce cozme.
>
> **100 saniye:** her arac cagrisi 100 saniyede iptal edilir ve *hicbir sey*
> dondurmez. Dar sorgu; iptal olursa ayni sorguyu tekrarlama, bol ve hangi kismin
> kapsanmadigini soyle.
>
> **Gizlilik:** doktrin ve emsal sozlesme aramalari (Arthur'da araci yok; WebFetch: DOAJ, Crossref, OpenAlex, api.resourcecontracts.org) kamuya acik kaynaklara gider; gizli taslak, muzakere
> pozisyonu veya kisisel veri **gonderilmez**.

| Ihtiyac | Kaynak skill |
|---|---|
| redline ve fallback pozisyonlari icin imzali emsal kloz metni | `/arthurlegal:legal-research-sozlesme-emsali` |
| AZ hukuku secilmisse emredici hukum kontrolu: akt + statu | `/arthurlegal:legal-research-az-mevzuat` |
| TR kanun maddesi (kloz govdesindeki atiflar dahil): okuma + baslik ve icerik eslestirme | Arthur MCP `tr_mevzuat_madde_getir` · `${CLAUDE_PLUGIN_ROOT}/references/mevzuat-mcp-rehberi.md` bolum 9 |

Rehberler: `${CLAUDE_PLUGIN_ROOT}/references/eqanun-mcp-rehberi.md` · `${CLAUDE_PLUGIN_ROOT}/references/lex-scholar-rehberi.md` · `${CLAUDE_PLUGIN_ROOT}/references/resourcecontracts-rehberi.md` · `${CLAUDE_PLUGIN_ROOT}/references/karsilastirmali-hukuk-rehberi.md` · `${CLAUDE_PLUGIN_ROOT}/references/nl-rechtspraak-mcp-rehberi.md` · `${CLAUDE_PLUGIN_ROOT}/references/pl-sejm-mcp-rehberi.md` · `${CLAUDE_PLUGIN_ROOT}/references/at-ris-mcp-rehberi.md` · `${CLAUDE_PLUGIN_ROOT}/references/ie-statutebook-mcp-rehberi.md` · `${CLAUDE_PLUGIN_ROOT}/references/fi-finlex-mcp-rehberi.md` · `${CLAUDE_PLUGIN_ROOT}/references/es-boe-mcp-rehberi.md`
