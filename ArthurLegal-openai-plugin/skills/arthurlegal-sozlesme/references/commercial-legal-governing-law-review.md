# commercial-legal-governing-law-review

Cross-border mega-skill: Sözleşmeden yargı çevrelerini otomatik tespit eder, karşı taraf ülke bazlı risk profili çeker (resmî yaptırım listeleri + ülke rehberi), MÖHUK 5718 / NY Konvansiyonu icra analizini yapar, çoklu yargı çevresi katmanlarını (governing law ≠ arbitration seat ≠ counterparty ülkesi) ayrı ayrı ele alır. Tüm yabancı hukuk sorularında kullan.

# /governing-law-review — Cross-Border Yargı Çevresi & İcra Analizi (v1.8.0)

Birincil yargı çevresi Türkiye'dir. Bu skill yabancı hukuk seçimini analiz eder, Türk hukukunu ikame etmez.
Rehberler: `karsilastirmali-hukuk-rehberi.md` (bağlayıcı) + ilgili yargı çevresi `*-rehberi.md`.

## Precondition

`commercial-legal/PROFIL.md` → `Governing law and venue` bölümünü oku.
Placeholder ise "provisional" modda devam et: varsayılan tercih → Türk hukuku + İstanbul mahkemeleri **veya** kurumsal tahkim (ISTAC ya da ICC). Yabancı hukuk seçimi tercih dışıdır ve aşağıdaki adımlarla ayrıca değerlendirilir.

---

## Adım 0 — Sözleşme tarama: tüm yargı unsurlarını çıkar

Sözleşmeden şunları birebir alıntıla:

| Unsur | Metin |
|---|---|
| Uygulanacak hukuk (governing law) | "[...]" |
| Yetkili mahkeme (jurisdiction/venue) | "[...]" |
| Tahkim klozu — kurum / seat / kural / dil / hakem | "[...]" |
| Karşı taraf tüzel kişinin ülkesi | [tespit et] |
| Asimetri: tek tarafa opsiyon var mı? | [evet/hayır] |
| Birden fazla governing law klozu var mı? | [evet/hayır] |

---

## Adım 1 — Yargı çevresi haritası

Tüm unsurları haritalandır. Farklı katmanlar varsa her biri ayrı analiz gerektirir:

```
Governing law  : [örn. İngiliz hukuku]
Venue/tahkim   : [örn. ICC Paris, seat Cenevre/İsviçre]
Karşı taraf    : [örn. Alman şirket — BGB/HGB]
TR bağlantısı  : [[Müvekkil] taraf — Türk hukuku iş hukuku + vergi uygulanır]
```

**Uyarı — çoklu yargı çevresi tetikleyici:**
Governing law ≠ arbitration seat ≠ counterparty ülkesi ise 🟠 flag koy. Her katman ayrı risk ve Adım 4'te ayrı analiz gerektirir.

---

## Adım 2 — büro-default karşılaştırması

PROFIL.md `Governing law and venue` ile karşılaştır. Severity:

| Durum | Severity |
|---|---|
| Tercih listesinde (playbook'taki tercih; yoksa Türk hukuku + İstanbul mahkemeleri ya da ISTAC/ICC tahkimi) | 🟢 |
| Tercih dışı ama kabul edilebilir (İngiliz hukuku + LCIA/ICC, İsviçre OR + ICC, Fransız hukuku) | 🟡 |
| Asimetrik venue — tek tarafa mahkeme seçim hakkı | 🟠 |
| Karanlık yargı çevresi (belirsiz devlet hukuku, kısıtlı mahkeme erişimi) | 🔴 |
| Rusya, İran, OFAC yaptırım altındaki ülke mahkemesi | 🔴 — dur, [Uyum Direktörü]'e sor |

---

## Adım 3 — Karşı taraf ülke risk profili

Karşı tarafın ülkesine göre iki paralel kontrol:

### 3a. Yaptırım taraması
Karşı taraf tüzel kişiyi resmî yaptırım listelerinde tara (`yaptirim-tarama-rehberi.md`).
Eşleşme varsa → Adım 3b'ye geçme, dur ve [Uyum Direktörü]'e eskalasyon öner.

### 3b. Ülke bazlı mevzuat kontrol
Karşı tarafın hukuku governing law değilse bile taraf yükümlülükleri yerel mevzuata tabi olabilir. İlgili rehberi oku ve bağımlı kanunu önce Arthur MCP'nin ülke önekli aracıyla çek (`fr_`, `it_`, `us_`); aracı olmayan ülkede (Alman mevzuatı ve İrlanda dahil) rehberdeki web erişimi yolu kullanılır, metin gelmezse UYARI satırı:

| Karşı taraf ülkesi | Rehber | Kritik kontrol |
|---|---|---|
| 🇬🇧 İngiltere | legislation.gov.uk web erişimi · `uk-legislation-rehberi.md` | Arbitration Act 1996, UCTA 1977 s.3 |
| 🇺🇸 ABD | `us-legislation-rehberi.md (bu eklentide yok: kullanıcı API anahtarı ister)` + `courtlistener-rehberi.md` | CISG opt-out, UCC Art.2, FAA §2 |
| 🇩🇪 Almanya | Arthur MCP (`de_`) · `de-eli-mcp-rehberi.md`; kanun maddesi `germany-legislation-rehberi.md` | BGB §307 standart şart denetimi, HGB |
| 🇫🇷 Fransa | `france-legislation-rehberi.md` | Code civil m.1171 (haksız şart), m.1442 |
| 🇨🇭 İsviçre | **Arthur MCP `ch_`** (`switzerland-caselaw-rehberi.md`) | IPRG m.178 tahkim sözleşmesi, OR m.19 |
| 🇮🇹 İtalya | `italy-legislation-rehberi.md` | Codice Civile, D.Lgs. 231/2001 |
| 🇯🇵 Japonya | e-Gov web erişimi · `japan-egov-api-rehberi.md` | Companies Act, FEFTA (yabancı taraf ise) |
| 🇳🇱 Hollanda | **Arthur MCP `nl_`** (`nl-rechtspraak-mcp-rehberi.md`; yedek `hollanda-hukuku-rehberi.md` web erişimi) | BW Boek 6 (borçlar), Boek 2 (şirketler); holding yapılarının varsayılan yargı çevresi |
| 🇵🇱 Polonya | **`polonya-hukuku-rehberi.md`** (web erişimi) | Kodeks cywilny, KSH; **akt statüsü** (`obowiązujący`) atıfın parçası |
| 🇦🇹 Avusturya | **Arthur MCP `at_`** (`at-ris-mcp-rehberi.md`; yedek `avusturya-hukuku-rehberi.md` web erişimi) | ABGB, AktG/GmbHG; Konkurrenzklausel için OGH içtihadı |
| 🇮🇪 İrlanda | **`ie-statutebook-mcp-rehberi.md`** | Companies Act 2014; AB içi common law forumu |
| 🇫🇮 Finlandiya | **`finlandiya-hukuku-rehberi.md`** (web erişimi) | Osakeyhtiölaki; iki resmî dil eşit yetkili |
| 🇪🇸 İspanya | **`ispanya-hukuku-rehberi.md`** (web erişimi) | Código Civil, LSC; LNG terminal erişimi (Ley 34/1998) |
| 🇪🇺 AB şirketi | CELLAR üç adımı web erişimi · `eurlex-cellar-rehberi.md` | GDPR, AI Act, NIS2 uyum yükümlülüğü |
| 🇦🇿 Azerbaycan | e-qanun.az web erişimi · `azerbaycan-hukuk-rehberi.md` (statü doğrulanmaz) | Azerbaycan hukuku — özel dikkat |

Çekilen kanunlara `[DE Mevzuat — ...]` / `[UK Legislation — ...]` vb. atıf koy.
Çekemediğin hukuku `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` etiketle.

---

## Adım 4 — İcra-edilebilirlik: governing law connector teyidi

**Governing law**'u fiilen çek:
- İngiliz hukuku → Arthur'da araç yok: `legislation.gov.uk` web erişimi (`uk-legislation-rehberi.md`)
- ABD hukuku → federal mevzuat Arthur MCP `us_` (tam metin, `us-legislation-rehberi.md (bu eklentide yok: kullanıcı API anahtarı ister)`); içtihat `courtlistener-rehberi.md` → citation verification zorunlu
- Alman hukuku → madde metni gesetze-im-internet.de web erişimi, bağlanmazsa dejure.org (`germany-legislation-rehberi.md`), atıfta metnin geldiği site; Arthur'da Alman mevzuatı aracı yok, iki site de gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.gesetze-im-internet.de/`
- Hollanda hukuku → Arthur MCP `nl_`: mevzuat `nl_search_legislation` ve `nl_get_provision`, içtihat `nl_search_caselaw` ve `nl_get_decision` (`nl-rechtspraak-mcp-rehberi.md`); yedek `hollanda-hukuku-rehberi.md` web erişimi
- Polonya hukuku → Arthur'da araç yok (`pl-sejm-mcp-rehberi.md`); web erişimi yolu `polonya-hukuku-rehberi.md`, metin gelmezse UYARI satırı
- Avusturya hukuku → Arthur MCP `at_` (`at-ris-mcp-rehberi.md`); yedek `avusturya-hukuku-rehberi.md` web erişimi ⚠️ Rechtssatz karar değildir
- İrlanda hukuku → Arthur'da araç yok: irishstatutebook.ie web erişimi (`irlanda-hukuku-rehberi.md`), metin gelmezse UYARI satırı ⚠️ varsayılan metin *as enacted*
- Finlandiya hukuku → Arthur'da araç yok: `finlandiya-hukuku-rehberi.md` web erişimi ⚠️ `statute` ≠ `statute-consolidated`
- İspanya hukuku → Arthur'da araç yok: `ispanya-hukuku-rehberi.md` web erişimi ⚠️ konsolide ≠ yayımlandığı hâl
- Fransız hukuku → Arthur MCP `fr_` (kanunname maddesi ve Anayasa Konseyi; `france-legislation-rehberi.md`); adli yargı kararı için araç yok, Judilibre bağlantısı ve UYARI satırı; çekilemezse yerel hukukçu görüşü
- İtalyan hukuku → Arthur MCP `it_` (`it_search_articles` → `it_get_article`; `italy-legislation-rehberi.md`); içtihat yalnız bağlantı
- İsviçre hukuku → `switzerland-caselaw-rehberi.md` → Arthur MCP `ch_` (Fedlex resmî metni, OpenCaseLaw kararları); isteğe bağlı ek OpenCaseLaw.ch MCP ve Fedlex
- AB hukuku → Arthur'da araç yok: CELLAR üç adımı web erişimi (CELEX; `eurlex-cellar-rehberi.md`)
- Türk hukuku → Arthur MCP (`tr_`) (MÖHUK m.24 — hukuk seçimi)
- Listede olmayan ülke: "Arthur'da bu ülkenin kaynağı yok; yerel hukukçu görüşü al."

**Tahkim seat** ayrıca kontrol et: seat ülkesinin tahkim mevzuatı arbitral prosedürü yönetir.
- İsviçre seat → IPRG m.176-194 (`ch_get_article`, SR 291)
- Fransa seat → Code de procédure civile m.1504 vd.
- İngiltere seat → Arbitration Act 1996

---

## Adım 5 — MÖHUK 5718 + NY Konvansiyonu icra analizi (KRİTİK)

Hüküm/karar Türkiye'de icra edilecekse her iki yol için:

### 5a. Yabancı mahkeme kararı — MÖHUK m.50-59
Tenfiz şartları (m.50/1 ve m.54):
1. **Mütekabiliyet** — karşı taraf devleti TR kararlarını tanıyor mu? `[verify]`
2. **Kamu düzeni** — karar TR kamu düzenine aykırı mı? (nişan bozma, faiz vs.)
3. **Savunma hakkı** — yargılamada usul ihlali var mı?
4. **Münhasır yetki** — TR mahkemelerinin münhasır yetkisi söz konusu mu? (taşınmaz, miras)
5. **Kesinleşme** — karar verildiği devletin kanunlarına göre kesinleşmiş mi? (m.50/1)

### 5b. Yabancı hakem kararı — NY Konvansiyonu + MÖHUK m.60-62
NY Konvansiyonu Madde V ret gerekçeleri (m.62 kapıları):
- Tahkim sözleşmesinin geçersizliği
- Usul ihlali / haber verilmeme
- Hakem yetkisi aşımı
- Hakem heyeti / prosedür anlaşmayla uyumsuzluk
- Kamu düzeni (m.V/2b)

**Sonuç formatı:**
```
Türkiye'de icra: [MÜMKÜN / SORUNLU / BELİRSİZ]
Engel riski: [🔴 Yüksek / 🟠 Orta / 🟡 Düşük / 🟢 Yok]
[review] gerektiren: [spesifik şart veya boşluk]
```

---

## Adım 6 — Çoklu yargı çevresi katman analizi

Governing law ≠ seat ≠ counterparty ülkesi ise her katman için:

```
Katman 1 — Governing law [örn. İngiliz hukuku]:
  → Maddi hukuk: sözleşme yorumu, sorumluluk, fesih [Adım 4]
  → Kaynak: legislation.gov.uk web erişimi (`uk-legislation-rehberi.md`)

Katman 2 — Arbitration seat [örn. Cenevre/İsviçre]:
  → Usul hukuku: tahkim yürütmesi, delil, hakem reddi
  → Araç: Arthur MCP `ch_get_article` (SR 291, IPRG m.176-194); isteğe bağlı ek OpenCaseLaw.ch MCP

Katman 3 — Karşı taraf ülkesi [örn. Almanya]:
  → Taraf yükümlülükleri: iş hukuku, veri, rekabet uyumu
  → Kaynak: gesetze-im-internet.de web erişimi, bağlanmazsa dejure.org (`germany-legislation-rehberi.md`)

Katman 4 — Türkiye ([Müvekkil] taraf):
  → İcra ayağı: MÖHUK 5718 / NY Konvansiyonu [Adım 5]
  → Bağlantı noktaları: iş hukuku, vergi, EPDK lisans
```

Çakışma riski: iki governing law aynı anda uygulanabilirse ya da çelişen zorunlu kurallar (mandatory rules) varsa 🔴 flag + `[review]`.

---

## Adım 7 — Severity özeti ve memo

| Kriter | Severity |
|---|---|
| Yaptırım listesi eşleşmesi | 🔴 dur |
| Rusya/İran/OFAC mahkemesi | 🔴 |
| Çakışan mandatory rules | 🔴 |
| MÖHUK tenfiz engeli yüksek | 🔴 |
| Asimetrik venue / tek taraflı seçim | 🟠 |
| Çoklu yargı çevresi — her biri kontrol edildi | 🟡 |
| büro-default dışı ama kabul edilebilir | 🟡 |
| Tercih listesinde | 🟢 |

## Çıktı şablonu

```markdown
GİZLİDİR – HUKUK MÜŞAVİRLİĞİ DAHİLİ ÇALIŞMA NOTU

# Cross-Border Yargı & İcra Analizi — [Sözleşme adı]

## ⚠️ Reviewer note
- **Kaynaklar:** [Arthur MCP (`tr_`) / UK / DE / FR / CH / EU / CourtListener — hangileri çekildi]
- **Governing law:** [...] | **Seat:** [...] | **Karşı taraf ülkesi:** [...]
- **Çoklu katman:** [evet/hayır — kaç katman]
- **Türkiye icra:** [MÜMKÜN / SORUNLU / BELİRSİZ]
- **[review] sayısı:** N

## Bottom line (2 cümle)

## Yargı çevresi haritası

## Karşı taraf risk profili (resmî yaptırım listeleri + ülke rehberi)

## İcra-edilebilirlik bulguları (connector atıflı)

## MÖHUK / NY Konvansiyonu icra analizi

## Çoklu katman özeti (varsa)

## Önerilen kloz / redline
```

PROFIL.md `## Outputs` decision tree ile kapat. Yüksek riskli değişiklik counterparty'ye gitmeden önce avukat/GC onayı şart.

---

## Kaynak katmanı — /legal-research

> Bu plugin'in skill'leri **birincil kaynagi kendileri uretmez**. Mevzuat,
> ictihat, emsal sozlesme veya akademik doktrin gerektiginde asagidaki kaynak
> skill'lerine gec; sonucu bu plugin'in cikti formatina geri tasi.
>
> **Kaynak hiyerarsisi:** BIRINCIL (mevzuat/ictihat) → EMSAL (imzali
> sozlesme) → DOKTRIN (akademik). Cakisma halinde birincil ustundur —
> cakismayi raporla, ikincil kaynak lehine sessizce cozme.
>
> **100 saniye:** her arac cagrisi 100 saniyede iptal edilir ve *hicbir sey*
> dondurmez. Dar sorgu; iptal olursa ayni sorguyu tekrarlama, bol ve hangi kismin
> kapsanmadigini soyle.
>
> **Gizlilik:** doktrin ve emsal sozlesme aramalari (Arthur'da araci yok; web erişimi: DOAJ, Crossref, OpenAlex, api.resourcecontracts.org) kamuya acik kaynaklara gider; gizli taslak, muzakere
> pozisyonu veya kisisel veri **gonderilmez**.

| Ihtiyac | Kaynak skill |
|---|---|
| governing law = Azerbaycan hukuku ise akt lafzi + **yururluk statusu** (`Quvvededir`/`Legv olunmus`) — statusuz akt dayanak yapilmaz | ``legal-research-az-mevzuat` iş akışı (`arthurlegal-arastirma-ve-atif` becerisi, `../arthurlegal-arastirma-ve-atif/references/legal-research-az-mevzuat.md`)` |
| kloz benchmark, yalniz petrol, gaz ve maden sozlesmelerinde (PSA/JOA, imtiyaz) — bir sartin piyasa/agresif/muhafazakar oldugunu imzali emsallerle olc (tahkim, uygulanacak hukuk, sorumluluk tavani); ticari NDA/SaaS/tedarik klozu icin emsal tabani degildir | ``legal-research-sozlesme-emsali` iş akışı (`arthurlegal-arastirma-ve-atif` becerisi, `../arthurlegal-arastirma-ve-atif/references/legal-research-sozlesme-emsali.md`)` |
| sinir-otesi kavramlarda (mucbir sebep, uyarlama, stabilizasyon) karsilastirmali ogreti — **ikincil**, redline gerekcesi olamaz | ``legal-research-karsilastirmali-doktrin` iş akışı (`arthurlegal-arastirma-ve-atif` becerisi, `../arthurlegal-arastirma-ve-atif/references/legal-research-karsilastirmali-doktrin.md`)` |

Rehberler: `../arthurlegal/references/eqanun-mcp-rehberi.md` · `../arthurlegal/references/lex-scholar-rehberi.md` · `../arthurlegal/references/resourcecontracts-rehberi.md` · `../arthurlegal/references/karsilastirmali-hukuk-rehberi.md`

---
