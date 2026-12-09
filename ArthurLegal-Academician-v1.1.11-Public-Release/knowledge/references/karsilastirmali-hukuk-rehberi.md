# Karşılaştırmalı Hukuk Rehberi (Kaynak Erişimi)

---

## Yöntem uyarısı — önce bu

Karşılaştırma, **fonksiyonel muadil** (functional equivalent) kurulmadan yapılamaz.

Sorulacak soru: *"Türk hukukundaki X ile karşılaştırdığım yabancı Y, aynı toplumsal
işlevi mi görüyor?"*

Kurumsal bağlamı (yargı yapısı, usul, kültürel kabul, uygulama pratiği) tartışmadan
yabancı çözüm **ithal edilemez**. Aksi 🟠 yöntem hatasıdır ve hakem oradan vurur.

---

## Kaynak haritası

| Hukuk düzeni | Kaynak | Erişim | Etiket |
|---|---|---|---|
| **Türkiye** | Arthur MCP (`tr_`) (Mevzuat + Yargı) | MCP | `[Arthur TR — …]` / `[Arthur TR — …]` |
| **İsviçre — mevzuat** | Fedlex MCP | MCP | `[Fedlex — SR no — …]` |
| **İsviçre — içtihat + doktrin** | OpenCaseLaw.ch MCP | MCP | `[OpenCaseLaw.ch — …]` |
| **ABD** | CourtListener MCP (resmî) | MCP | `[CourtListener — …]` |
| **Avrupa Birliği** | Arthur MCP (`eu_`): `eu_search_eu_law` → `eu_get_document_text` (CELEX no) | MCP | `[EUR-Lex — CELEX — …]` |
| **AİHM** | HUDOC (App. no) | WebFetch | `[HUDOC — App. no — …]` |
| **Almanya — mevzuat + içtihat** | Arthur MCP (`de_`): `de_gesetz_ara` → `de_norm_getir` (madde); içtihat `de_rii_case_search`, `de_oldp_case_search` | MCP | aracın döndürdüğü `citation` / `source_url` |
| **Almanya — şerh ve doktrin** | Beck-online / juris | **Abonelik, API yok** | `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` |
| **Birleşik Krallık — mevzuat** | Arthur MCP (`uk_`): `uk_search_legislation` → `uk_get_section` | MCP | aracın döndürdüğü `citation` / `source_url` |
| **Birleşik Krallık — içtihat** | BAILII | Açık, API yok | `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` |
| **Avusturya, İrlanda, Finlandiya, İspanya, Fransa, İtalya, ABD (federal mevzuat), Japonya, Azerbaycan; Hollanda yalnız içtihat** | Arthur MCP (`at_`, `ie_`, `fi_`, `es_`, `fr_`, `it_`, `us_`, `jp_`, `az_`, `nl_`); Polonya için Arthur'da araç yok | MCP | aracın döndürdüğü `citation` / `source_url` |
| **Kanada** | CanLII | Açık, ücretsiz API | `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` |

---

## OpenCaseLaw.ch — özel değeri

İsviçre içtihadına ek olarak **doktrin ↔ karar köprüsü** sunar: bir kararı hangi bilimsel
eserlerin andığını, bir kanun maddesi hakkında hangi şerhlerin yazıldığını bulabilirsiniz.
Karşılaştırmalı çalışma için nadir bir imkândır.

Ayrıca katı anti-halüsinasyon kuralları vardır: atıf dizeleri araçtan **verbatim** kopyalanır,
kendiniz kurmazsınız. Bu paketin atıf disipliniyle birebir örtüşür.

---

## Türk hukukçusu için tipik eksenler

| Eksen | Neden |
|---|---|
| **İsviçre** | TMK/TBK kaynağı; doğrudan iktibas ilişkisi |
| **Almanya** | Ticaret, ceza, usul; doktrin ağırlığı |
| **Fransa** | İdare hukuku geleneği |
| **AB** | Rekabet, veri, tüketici, enerji mevzuatı uyumu |
| **AİHM** | Anayasa m. 90/5; bireysel başvuru |
| **ABD** | Sermaye piyasası, şirketler hukuku; yöntem çeşitliliği |

---

## Dil

Hukuk terimlerinin çevirisi **fonksiyoneldir**, sözlükten değil:
`Treu und Glauben` ↔ dürüstlük kuralı · `bonne foi` ↔ iyiniyet/dürüstlük (bağlama göre)

Yanlış terim eşlemesi, karşılaştırmayı baştan sakatlar. Terimi ilk geçtiği yerde
**orijinal diliyle** parantez içinde verin.

---

## Atıf

Yabancı kaynağa atıf, o hukuk düzeninin **kendi atıf usulüyle** yapılır (Almanya için
Alman usulü, ABD için Bluebook), ancak derginin kuralı üstündür.

→ `atif-stilleri-uluslararasi-rehberi.md`

---

## Çeviri intihali — 🔴

Yabancı bir eseri çevirip atıfsız kullanmak **intihaldir** ve benzerlik araçları bunu
**yakalayamaz**. Çeviri yaptığınız her pasajda kaynağı gösterin.

→ `benzerlik-raporu-rehberi.md`

---

## İlgili

`akademik-api-rehberi.md` · `ticari-veritabani-rehberi.md` · `yargi-mcp-rehberi.md`
