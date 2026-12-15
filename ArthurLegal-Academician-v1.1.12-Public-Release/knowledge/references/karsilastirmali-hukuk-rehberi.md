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
| **İsviçre: mevzuat** | Arthur MCP `ch_get_article` (Fedlex resmî metni, bugün yürürlükteki sürüm); isteğe bağlı Fedlex MCP | MCP | aracın `citation` satırı; Fedlex MCP ile `[Fedlex — SR no — …]` |
| **İsviçre: içtihat + doktrin** | Arthur MCP `ch_search_decisions`, `ch_get_decision` (OpenCaseLaw açık verisi); doktrin köprüsü için isteğe bağlı OpenCaseLaw.ch MCP | MCP | aracın `citation_string_de` alanı; OpenCaseLaw.ch MCP ile `[OpenCaseLaw.ch — …]` |
| **ABD** | CourtListener MCP (resmî) | MCP | `[CourtListener — …]` |
| **Avrupa Birliği** | Arthur'da araç yok: CELLAR WebFetch, CELEX no ile (`eu-legislation-rehberi.md`) | WebFetch | `[EUR-Lex — CELEX — …]`; metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://eur-lex.europa.eu/` |
| **AİHM** | HUDOC (App. no) | WebFetch | `[HUDOC — App. no — …]` |
| **Almanya — mevzuat + içtihat** | Kanun maddesi: gesetze-im-internet.de, bağlanmazsa dejure.org WebFetch (`germany-legislation-rehberi.md`); içtihat Arthur MCP `de_case_search` (federal mahkemeler), `de_oldp_case_search` | WebFetch + MCP | `[DE Mevzuat, kanun, paragraf, gesetze-im-internet.de ya da dejure.org, GG.AA.YYYY]`; içtihatta aracın döndürdüğü `citation` / ECLI |
| **Almanya — şerh ve doktrin** | Beck-online / juris | **Abonelik, API yok** | `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` |
| **Birleşik Krallık — mevzuat** | Arthur'da araç yok: legislation.gov.uk WebFetch (`uk-legislation-rehberi.md`) | WebFetch | `[UK Legislation, tür/yıl s. madde, GG.AA.YYYY]`; metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.legislation.gov.uk/` |
| **Birleşik Krallık — içtihat** | BAILII | Açık, API yok | `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` |
| **Fransa, İtalya, ABD (federal mevzuat)** | Arthur MCP (`fr_`, `it_`, `us_`) | MCP | aracın döndürdüğü `citation` / `source_url` |
| **İrlanda** | Arthur'da araç yok (11.12.2026): Irish Statute Book ELI WebFetch, madde düzeyinde | WebFetch | metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.irishstatutebook.ie/` |
| **Avusturya, Hollanda** | Arthur MCP `at_` (RIS mevzuatı ve içtihadı) ve `nl_` (wetten.overheid.nl mevzuatı, rechtspraak.nl içtihadı), 13.12.2026'dan beri | MCP | aracın döndürdüğü `citation` / ECLI; metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.ris.bka.gv.at/` ya da `https://wetten.overheid.nl/` |
| **Finlandiya, İspanya, Japonya, Azerbaycan, Polonya** | Arthur'da araç yok: resmî portal WebFetch (Finlex, BOE, e-Gov, e-qanun.az, ISAP); Azerbaycan'da yürürlük statüsü doğrulanmaz | WebFetch | metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: <portal adresi>` (https://www.finlex.fi/, https://www.boe.es/, https://laws.e-gov.go.jp/, https://e-qanun.az/, https://isap.sejm.gov.pl/) |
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
