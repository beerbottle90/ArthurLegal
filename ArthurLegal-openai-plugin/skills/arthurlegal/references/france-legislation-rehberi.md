# Fransa Mevzuatı & İçtihadı — Kullanım Rehberi (v1.7.0)

> **Erişim tipi:** web erişimi (GET) — Légifrance HTML erişimi auth gerektirmez
> **Auth:** Légifrance ve Judilibre API'leri için PISTE kaydı ArthurLegal sunucusundadır; kullanıcı kayıt yapmaz, anahtar görmez
> **Kapsam:** Fransız kodlar, yasalar, Cour de cassation kararları
> **[Müvekkil] bağlamı:** Fransız karşı taraflar (Total/TotalEnergies, Paris arbitrajı), ICC Paris

---

## 0. Önce ArthurLegal'in canlı araçları (`fr_`)

Fransız hukuku ArthurLegal MCP'de resmî kaynaktan canlı sorgulanır (Türk mevzuatı ve içtihadı gibi, yerel kopya yok):

| Araç | Kaynak | Ne verir |
|---|---|---|
| `fr_get_article` | Légifrance API | Kanunname maddesi: `code="Code civil", num="1240"` ya da LEGIARTI kimliği; yürürlük tarihleri, sürümler, `as_of` ile o tarihteki metin |
| `fr_search_codes` | Légifrance API | Yürürlükteki kanunnamelerde madde düzeyinde Fransızca arama; isteğe bağlı kanunname ve tarih |
| `fr_search_constit`, `fr_get_constit_decision` | Légifrance API | Anayasa Konseyi (Conseil constitutionnel) kararları, CONSTEXT kimliğiyle tam metin |
| `fr_search_case_law`, `fr_get_case_decision` | Judilibre API | Yargıtay (Cour de cassation), istinaf (cours d'appel), ilk derece (tribunaux judiciaires), ticaret ve iş mahkemeleri; ilgiye göre sıralı, takma adlı (pseudonymisé) metin |

Kurallar:
* Her sonuçtaki `citation`, `url` ve `licence` satırı birebir kullanılır. Légifrance metni resmî yayın değildir; resmî metin Journal officiel'dedir. Judilibre kararında mahkeme, daire, yer ve tarih ile "Cour de cassation açık verisi, son güncelleme" satırı yazılır.
* Fransız hukuku hâkim ve zabıt kâtibi kimliğinin uygulamalarını değerlendirmek, karşılaştırmak ya da öngörmek için kullanılmasını suç sayar (COJ L111-13, CJA L10). Hâkim adına göre arama, gruplama ya da analiz yapılmaz; araçlar bu alanları döndürmez.
* Danıştay (Conseil d'État) ve idare mahkemeleri bu araçlarda yoktur: ArianeWeb (`https://www.conseil-etat.fr/arianeweb/`) ve idari yargı açık verisi (`https://opendata.justice-administrative.fr/`) bağlantısı verilir (bkz. bölüm 4).
* Araç `configured: false` ya da hata dönerse cevap ezberden yazılmaz; dönen `UYARI: veri çekilemedi, teyidiniz gerekli: ...` satırı aynen yazılır, ardından aşağıdaki web erişimi yolları denenebilir.

---

## 1. Légifrance — HTML Erişimi (Kayıt Gerektirmez)

Bireysel madde veya kanun metni için:

```
GET https://www.legifrance.gouv.fr/codes/section_lc/{KOD_ID}/{BOLUM_ID}
```

**[Müvekkil] için kritik Fransız mevzuatı:**

| Mevzuat | URL |
|---|---|
| Code civil (tüm metin) | `https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006070721/` |
| Code de commerce | `https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000005634379/` |
| Code du travail | `https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006072050/` |
| Code de l'énergie | `https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000023983208/` |
| Code de la propriété intellectuelle | `https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006069414/` |
| RGPD (FR uygulama) | `https://www.legifrance.gouv.fr/loda/id/JORFTEXT000037085952/` |

**Belirli madde çekimi** (LEGIARTI numarasıyla):
```
web erişimi("https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000032040777/",
         "Code civil m.1103 sözleşmelerin bağlayıcı gücü")
```
2016 reformundan (Ordonnance 2016-131, yürürlük 01.10.2016) önce bu ilke m. 1134'teydi. LEGIARTI numarası
maddenin sürümüne bağlıdır: numarayı ezberden yazma, madde sayfasından al ve "en vigueur" ibaresini kontrol et.

---

## 2. Légifrance DILA REST API (PISTE — Ücretsiz Kayıt Sonrası)

> Bu çağrıları `fr_` araçları ArthurLegal sunucusunda kendi PISTE uygulamasıyla yapar. Aşağıdaki adımlar yalnız kendi sunucusunu kuran ya da araçların neyi çağırdığını görmek isteyen için kayıttır.

**Kurulum:** https://piste.gouv.fr → Kayıt → Uygulama oluştur → Client ID + Secret al

Token alma (OAuth2):
```
POST https://oauth.piste.gouv.fr/api/oauth/token
Content-Type: application/x-www-form-urlencoded
grant_type=client_credentials&client_id={ID}&client_secret={SECRET}&scope=openid
```

Token ile arama:
```
POST https://api.piste.gouv.fr/dila/legifrance/lf-engine-app/consult/lawId
Authorization: Bearer {token}
Content-Type: application/json
{"id":"LEGITEXT000006070721"}
```

---

## 3. Judilibre — Cour de cassation Kararları

**Fransa'nın açık temyiz mahkemesi API'si. PISTE kaydı sonrası erişim; ArthurLegal'de `fr_search_case_law` ve `fr_get_case_decision` bu API'yi sunucuda çağırır.**

```
GET https://api.piste.gouv.fr/cassation/judilibre/v1.0/search?query={sorgu}&type=arret
Authorization: Bearer {token}
```

**Kayıt gerektirmeden arama** (PISTE olmadan HTML):
```
web erişimi("https://www.courdecassation.fr/recherche-judilibre?expression={sorgu}",
         "Enerji sözleşmesi force majeure Fransız Yargıtay kararları")
```

---

## 4. Conseil d'État (İdare Mahkemesi)

```
web erişimi("https://www.conseil-etat.fr/fr/decisions-de-justice#",
         "Enerji lisansı iptal kararları")
```

Karar arama: `https://www.conseil-etat.fr/fr/recherche?q={sorgu}`

Resmî içtihat araması ArianeWeb'dir: `https://www.conseil-etat.fr/arianeweb/`. İdare mahkemelerinin açık verisi: `https://opendata.justice-administrative.fr/`. Bunlar için ArthurLegal'de canlı araç yoktur; kullanıcıya bağlantı verilir.

---

## 5. LEGI Bulk Download (Tüm Kodlar — Ücretsiz)

Tüm konsolide kodları indirmek için (setup amaçlı):
- `https://www.data.gouv.fr/datasets/legi-codes-lois-et-reglements-consolides`

---

## Atıf formatı

```
[FR Mevzuat — Code civil Art.{no} / {Kanun adı} — Légifrance — GG.AA.YYYY]
[Cass. — {Daire} — {Karar no/tarih} — GG.AA.YYYY]
[CE — {Daire} — {Karar no} — GG.AA.YYYY]
```

---

## [Müvekkil] için özel notlar

- TotalEnergies (Paris merkezli) ile olası işbirliği veya rakip pozisyonlarda **droit français** klozları
- **ICC Tahkim Kuralları** Paris merkezli — Fransız PACI (Arbitration) hukuku uygulanabilir
- **Code de l'énergie** — Fransız enerji lisansları ve piyasa erişimi
- Fransız şirketler için KBIS (ticaret sicil belgesi) kamuya açık: `https://data.inpi.fr/`

*Son güncelleme: 29.05.2026 — v1.7.0. Légifrance HTML + PISTE API + Judilibre entegrasyonu.*
*Rehber revizyonu 02.12.2026: canlı `fr_` araçları (Légifrance ve Judilibre, ArthurLegal sunucusu üzerinden) bölüm 0'a yazıldı; araçlar sunucuda etkinleşene kadar UYARI satırı döner. Danıştay için ArianeWeb bağlantısı.*
