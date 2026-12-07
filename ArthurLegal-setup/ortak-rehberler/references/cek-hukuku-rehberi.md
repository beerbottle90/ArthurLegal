# Çek Cumhuriyeti Hukuku: Kullanım Rehberi (mevzuat ve mahkeme kararları canlı)

> **{{AL_KURUM}} neden gerekli?** Çek Cumhuriyeti AB üyesi; Çek hukukunu governing law seçen
> sözleşmeler, Çek şirket yapıları (s.r.o. / a.s.), Prague ICC/SAC tahkimi, Çek enerji
> sektörü (ČEZ, PRE, RWE CZ) karşı taraf due diligence ve AB mevzuat uyumu referansı.

---

## Durum: mevzuat ve alt derece mahkeme kararları canlı, yüksek mahkemeler yalnız bağlantı (07.12.2026)

**Canlı araçlar.** Arthur MCP üç araçla resmî açık veriden metni sorgu anında getirir (v3.7.0, A112; 07.12.2026'da `/mcp` ve `/openai/mcp` araç listesinde üçü de var):

| Araç | Kaynak | Ne yapar |
|---|---|---|
| `cz_get_act` | e-Sbírka (İçişleri Bakanlığı, Kanunlar Derlemesi), açık veri SPARQL ucu | Yıl ve numarayla kanun (89/2012 Sb. için `year=2012`, `number=89`): resmî künye, bütün sürümler ve yürürlük tarihleri, bugün (ya da `in_force_on` tarihinde, ya da adı verilen `version`) yürürlükte olan sürüm, ELI ve e-Sbírka bağlantısı; kanunun tamamı ya da tek paragraf (`paragraph="2910"`). Açık veri her sürümün metnini taşımaz; taşımıyorsa cevap bunu uyarıyla söyler. |
| `cz_court_decisions_by_date` | rozhodnuti.justice.cz (Adalet Bakanlığı açık verisi) | Bir günde yayımlanan ilçe (okresní), bölge (krajský) ve vrchní mahkeme kararları, sayfa başına 100; o sayfada mahkeme adı, anahtar kelime ve atıf yapılan hüküm (`provision='89/2012'`) ile süzülür. Kaynakta serbest metin araması yok. Her kayıt esas no, mahkeme, ECLI, konu ve `decision_id` taşır. |
| `cz_get_court_decision` | aynı kaynak | `decision_id` ile kararın anonimleştirilmiş tam metni (başlık, hüküm, gerekçe); uzun metin dilimlerle gelir. |

Akış:
1. Kanun maddesi: `cz_get_act(year, number, paragraph)`; atıfta aracın `citation` alanını (ör. "89/2012 Sb., § 2910, ve znění účinném od 1. 1. 2026") ve `source_url` bağlantısını aynen kullanın. Derlenmiş sürüm bilgilendirme amaçlıdır (informativní znění); bağlayıcı metin Sbírka zákonů'de yayımlanandır, bunu aracın notu gibi kullanıcıya söyleyin.
2. Mahkeme kararı: tarih bilinmeden arama yapılamaz; kullanıcıdan karar ya da yayım tarihini alın, `cz_court_decisions_by_date` ile süzün, `cz_get_court_decision` ile metni okuyun.
3. Araç hata ya da `found: false` döndürürse metni model bilgisinden yazmayın; aracın `uyari` satırını ve bağlantısını aynen verin.

**Yüksek mahkemeler (yalnız bağlantı).** Anayasa Mahkemesi (NALUS), Yargıtay (Nejvyšší soud) ve Yüksek İdare Mahkemesi (Nejvyšší správní soud) kararları için Arthur'da araç yok; NALUS form gönderimi istiyor (07.12.2026, karar A111). Bu kararlarda model:
1. Resmî bağlantıyı verir: https://nalus.usoud.cz/
2. Şu satırı aynen yazar: `UYARI: veri çekilemedi, teyidiniz gerekli: https://nalus.usoud.cz/`
3. Kullanıcıdan karar metnini sohbete yapıştırmasını ister; analizi yalnız yapıştırılan metne dayandırır.
4. Model bilgisinden karar alıntısı yazmaz; WebFetch ile portalı denemez.

Arthur MCP bağlı değilse (araçlar görünmüyorsa) mevzuat için de aynı dört adım uygulanır, bağlantı https://e-sbirka.gov.cz/ olur.

Eski rehberin dayandığı üçüncü kişi bağlayıcısı (`sbirka-mcp.fastmcp.app`, Arthur'un değil) 07.12.2026'da 401 döndü; Arthur bu bağlayıcıyı kurmaz ve önermez, resmî kaynağı kendi `cz_` araçlarıyla okur (A112, A113).

Aşağıdaki notlar bağlam içindir, kaynak değildir.

---

## Kapsanan mevzuat türleri

| Çekçe | Türkçe |
|-------|--------|
| Zákony | Kanunlar (parlamento) |
| Ústavní zákony | Anayasal kanunlar |
| Nařízení vlády | Hükümet yönetmelikleri |
| Vyhlášky ministerstev | Bakanlık kararnameleri |
| Nálezy Ústavního soudu | Anayasa Mahkemesi kararları |
| Mezinárodní smlouvy | Uluslararası anlaşmalar |

---

## Örnek kanun numaraları

Kanunlar `{numara}/{yıl} Sb.` biçiminde anılır (ör. 89/2012 Sb. Medeni Kanun, 90/2012 Sb. Şirketler Kanunu).
Metin için `cz_get_act(year={yıl}, number={numara})`. Bağlantı kalıbı: `https://e-sbirka.gov.cz/eli/cz/sb/{yıl}/{numara}` (kullanıcı tarayıcıda açar).

---

## {{AL_KURUM}} için önemli Çek kanunları

| Konu | Çekçe Ad / Numara | {{AL_KURUM}} Bağlantısı |
|------|-------------------|-----------------|
| **Sözleşme hukuku** | Zákon č. 89/2012 Sb. (Nový OZ) | Governing law CZ seçilmişse |
| **Şirket hukuku** | Zákon č. 90/2012 Sb. (ZOK) | Çek s.r.o. / a.s. yapısı |
| **Enerji** | Zákon č. 458/2000 Sb. | ČEZ, PRE, RWE CZ ile tedarik |
| **Tahkim** | Zákon č. 216/1994 Sb. | Prague seated tahkim (SAC/ICC) |
| **Kişisel Veri** | GDPR + zákon č. 110/2019 Sb. | Çek KVKK eşdeğeri |
| **Rekabet** | Zákon č. 143/2001 Sb. | Piyasa davranışı |
| **Vergi (KV)** | Zákon č. 586/1992 Sb. | Çek kurumlar vergisi + TP |
| **Yabancı yatırım taraması** | Zákon č. 34/2021 Sb. (prověřování zahraničních investic) | Çek'e yabancı sermaye |

---

## Atıf disiplini

- `cz_get_act` ile: `[CZ Mevzuat, Arthur (e-Sbírka), {aracın citation alanı}, GG.AA.YYYY]`
- `cz_get_court_decision` ile: `[CZ Mahkeme, Arthur (rozhodnuti.justice.cz), {mahkeme}, {esas no}, {ECLI}, GG.AA.YYYY]`
- `[CZ Mevzuat — kullanıcı sağladı (e-Sbírka) — Zákon č. {no}/Sb. § {madde} — GG.AA.YYYY]`
- `[CZ Anayasa Mah. — kullanıcı sağladı (NALUS) — Nález {ref} — GG.AA.YYYY]`

**Asla:** Araçla çekilmemiş ya da kullanıcının yapıştırmadığı Çek mevzuatını `[CZ Mevzuat]` etiketiyle gösterme;
`UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` kullan.

---

## Sınırlamalar

- **Yalnızca Çekçe:** Tam metin çeviri modele kalır; kritik metinlerde `[review]` ekle.
- **WebFetch yok:** resmî portal JavaScript kabuğu; metin yalnız `cz_` araçlarıyla ya da kullanıcıdan gelir.
- **Karar araması tarihe bağlı:** kaynakta serbest metin araması yok; Anayasa Mahkemesi, Yargıtay ve Yüksek İdare Mahkemesi kararları kapsam dışı.
- **Güncellik:** e-Sbírka resmî kaynaktır; aracın döndürdüğü sürüm tarihini, kullanıcının yapıştırdığı metinde de tarihini belirt.

---

## Versiyon disiplini

- Bu rehber **v1.2.0** (*Sırbistan + Çek Cumhuriyeti Entegrasyonu*) ile eklendi.
- 07.12.2026 canlı denemesi: üçüncü kişi bağlayıcısı 401, portal yeni adreste JS kabuğu; yalnız bağlantıya çevrildi (A111, T091).
- 07.12.2026, v3.7.0: Arthur'un kendi `cz_` araçları (e-Sbírka açık verisi ve rozhodnuti.justice.cz) canlıda; mevzuat ve alt derece mahkeme kararları canlı, yüksek mahkemeler yalnız bağlantı (A112).

---

*Son güncelleme: 07.12.2026, v3.7.0 `cz_` araçları.*
