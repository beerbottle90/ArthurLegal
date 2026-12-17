# US Legislation (GovInfo MCP + WebFetch) — Kullanım Rehberi

## Önce Arthur MCP `us_` araçları: tam metin (09.12.2026'dan beri, T100)

Federal Register ve United States Code metni Arthur MCP'nin `us_` araçlarıyla, resmî kaynaktan sorgu anında gelir;
aşağıdaki GovInfo MCP ve WebFetch yolları yalnız bu araçlar görünmüyor ya da cevap vermiyorsa kullanılır. Code of
Federal Regulations (CFR) için Arthur aracı yok (10.12.2026'da kaldırıldı, T105, A150; dönüş şartı A137): CFR
anahtarsız GovInfo bağlantı servisinden WebFetch ile gelir (aşağıda "CFR: anahtarsız GovInfo bağlantı servisi").

| Araç | Ne yapar |
|---|---|
| `us_search_federal_register`, `us_get_federal_register_document` | Federal Register (kural, kural taslağı, duyuru, başkanlık belgesi): arama, sonra belgenin künyesi (ör. 91 FR 75462), tarihleri, kurumu, özeti ve tam metni |
| `us_search_uscode`, `us_get_uscode_section` | United States Code: govinfo araması, atıfla bölüm metni (son yıllık baskı, `edition` ve `current_through`) |

Akış:
1. Kaynağın kendi sözcükleriyle (İngilizce, üç ile altı sözcük) ara: kanun ya da kuralın bölüm başlığındaki terimler, terim
   olarak yerleşmiş ifadeler ("safe harbor", "late payment fee"), kurumun kendi yazımı. Sorunun Türkçe ifadesini
   çevirip aramak yetmez. Hiçbir başlık cevap vermiyorsa ikinci ve üçüncü bir ifadeyle yeniden ara.
2. En ilgili iki üç sonucun tam metnini ilgili getirme aracıyla oku ve cevabı yalnız bu metinlere dayandır. Uzun metin
   pencerelerle gelir: `offset` = `next_offset` ile devam et.
3. Atıfta aracın verdiği künyeyi ve metnin tarihini yaz (`text_date`, `edition`). Araç `baski_uyarisi` döndürürse
   (yıllık baskı, sonraki değişiklikler işlenmemiş olabilir) o satırı aynen yaz.
4. İçtihat bu araçlarda yoktur: bir mahkeme kuralı iptal etmiş ya da durdurmuş olabilir. Cevapta "içtihat bu araçla
   denetlenmedi" de; ABD kararı için `courtlistener-rehberi.md`. Kanun tasarıları (Congress.gov) da yoktur.
5. Kural taslağı (proposed rule) hukuk değildir; sonraki bir kural öncekini kaldırmış olabilir, atıfta söyle.
6. Araç `uyari` döndürürse (kaynak cevap vermedi) o satırı aynen yaz, boşluğu model bilgisiyle doldurma.

Atıf: aracın künyesi ve metin tarihi, ör. `[US Code, 15 U.S.C. 1, govinfo, baskı YYYY]`,
`[Federal Register, 91 FR 75462, GG.AA.YYYY]`.

## CFR: anahtarsız GovInfo bağlantı servisi (WebFetch)

CFR bölümünün metni GovInfo'nun bağlantı servisinden gelir; API anahtarı gerekmez:

```
GET https://www.govinfo.gov/link/cfr/{başlık}/{kısım}?sectionnum={bölüm}&year=mostrecent&link-type=xml
örnek (42 CFR 482.12): https://www.govinfo.gov/link/cfr/42/482?sectionnum=12&year=mostrecent&link-type=xml
```

1. Servis en son yıllık baskının bölüm XML'ine yönlendirir (`CFR-{yıl}-title{başlık}-vol{cilt}-sec{kısım}-{bölüm}.xml`).
   11.12.2026 denemesinde 42 CFR 482.12 tam XML geldi; baskı tarihi `2025-10-01`.
2. Baskı tarihi XML'deki `DATE` alanındadır. CFR yıllık baskıdır: baskıdan sonraki değişiklikler işlenmemiş olabilir.
   Cevapta baskı yılını yaz (ör. "CFR 2025 baskısı, 01.10.2025").
3. Bölüm numarası bilinmiyorsa Federal Register araması (`us_search_federal_register`) ilgili kuralın CFR atıfını
   verir; atıf kurmak için tahmin yürütme.
4. Atıf: `[US CFR, 42 CFR 482.12, GovInfo yıllık baskı GG.AA.YYYY, erişim GG.AA.YYYY]`.
5. Metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.govinfo.gov/` satırını aynen yaz; eCFR
   (`ecfr.gov`) otomatik istemciyi engeller, WebFetch yolu olarak kullanılmaz.

---

> **Resmi MCP server VAR** — *GovInfo MCP* (`https://api.govinfo.gov/mcp`; araçlar `searchGovInfo`,
> `describePackageOrGranule`), ABD Government Publishing Office (GPO) tarafından işletilir. Ocak 2026'dan beri **public preview**. Bu rehber hem MCP
> hem WebFetch fallback prosedürünü tanımlar.
>
> **Durum:** ✅ Aktif. **api.data.gov API anahtarı gerekir** (ücretsiz).
> Anahtar güvenli ortam değişkeninde tutulur (`GOVINFO_API_KEY`) — bu rehbere
> veya paylaşılan dosyalara **asla** yazılmaz. Birincil yargı çevresi
> Türkiye'dir; bu kaynak yalnızca ABD hukuku temas eden işlerde kullanılır
> (bkz. `karsilastirmali-hukuk-rehberi.md`).

---

## GovInfo nedir?

**GovInfo** (govinfo.gov) — ABD federal devletinin resmi yayın platformu. Federal
mevzuatın, yönetmeliğin ve kongre belgelerinin otantik (dijital imzalı) kaynağı.

**MCP üzerinden erişilen koleksiyonlar:**

| Koleksiyon | İçerik |
|---|---|
| `USCODE` | United States Code — yürürlükteki federal kanunlar (ör. Title 26 IRC, Title 35 Patent, Title 17 Copyright, Title 15 Ticaret) |
| `PLAW` | Public Laws — kabul edilen kanunlar (Statutes at Large) |
| `FR` | Federal Register — günlük resmi gazete (kural taslakları, nihai kurallar, başkanlık belgeleri) |
| `CFR` / `ECFR` | Code of Federal Regulations — yürürlükteki federal yönetmelik |
| `BILLS` / `BILLSTATUS` | Kongre tasarıları ve durumu |
| `COMPS` | Statute Compilations — tadilli birleşik kanun metinleri |

**Bu rehber neden gerekli?**
- **commercial:** ABD ihracat kontrol / yaptırım rejimi (örn. IEEPA, ECRA — OFAC
  taramasının statü zemini), NY hukuku yönetimli sözleşmeler.
- **corporate:** sınır-ötesi M&A, ABD securities (Securities Act / Exchange Act).
- **tax:** Internal Revenue Code (Title 26) — uluslararası vergi, treaty.
- **ip:** 35 USC (patent), 17 USC (copyright), 15 USC (Lanham — marka).
- **regulatory:** Federal Register günlük takip, karşılaştırmalı düzenleme.

---

## Bağlantı — Claude Code

Paketlerde hazır `.mcp.json` yoktur; GovInfo MCP elle eklenir (GPO belgesindeki yapı):

```jsonc
"GovInfo": {
  "type": "http",
  "url": "https://api.govinfo.gov/mcp",
  "headers": { "x-api-key": "${GOVINFO_API_KEY}" }
}
```

`${GOVINFO_API_KEY}` ortam değişkeninden çözümlenir. Kurulum:
- `~/.claude/settings.local.json` → `env` bölümü, **veya**
- OS ortam değişkeni `GOVINFO_API_KEY`

Anahtar **yapılandırma dosyasına açık metin olarak, `CLAUDE.md`'ye veya `SYSTEM_PROMPT.md`'ye yazılmaz.**

## Bağlantı — Claude.ai Projects (WebFetch fallback)

claude.ai Projects custom connector'da header-bazlı API anahtarı yönetimi
sınırlı olabileceğinden, Projects ortamında GovInfo **WebFetch** ile kullanılır.
CFR için anahtar gerekmez (yukarıdaki bağlantı servisi). Öteki koleksiyonlarda GovInfo REST API'si `api_key`
sorgu parametresini destekler:

```
GET https://api.govinfo.gov/collections?api_key={GOVINFO_API_KEY}
GET https://api.govinfo.gov/search?api_key={GOVINFO_API_KEY}   (POST body ile sorgu)
GET https://api.govinfo.gov/packages/{packageId}/summary?api_key={GOVINFO_API_KEY}
```

---

## API anahtarı prosedürü

**Adım 1:** https://www.govinfo.gov/api-signup → `api.data.gov` anahtarı talep
(ücretsiz; aynı anahtar birçok ABD federal API'sinde çalışır).

**Adım 2:** Anahtar e-posta ile gelir → güvenli ortam değişkenine kaydedilir
(`GOVINFO_API_KEY`).

**⚠️ Asla:** Anahtarı repoya commit edilen herhangi bir dosyaya yazma.

---

## Kullanım kalıbı (Claude)

1. Hangi koleksiyon? (statü → `USCODE`, yönetmelik → `CFR` (anahtarsız bağlantı servisi), güncel kural → `FR`).
2. GovInfo MCP (kuruluysa) ya da WebFetch ile `api.govinfo.gov`.
3. Sonucu **otantik GPO metni** olarak işle; package/granule ID'sini not al.
4. Çıktıda atıf etiketi koy.

**Congress.gov yedeği:** Tasarı/yasama süreci ayrıntısı için Congress.gov API
(`api.congress.gov`, aynı `api.data.gov` anahtarı) WebFetch ile kullanılabilir —
GovInfo `BILLSTATUS` yetersiz kalırsa.

---

## Atıf disiplini

ABD mevzuatı oturumda fiilen GovInfo'dan (WebFetch) çekildiyse:

```
[US Legislation — GovInfo — <koleksiyon/atıf> — GG.AA.YYYY]
```

Örnek: `[US Legislation — GovInfo — 35 U.S.C. §101 — 22.05.2026]`,
`[US Legislation — GovInfo — Federal Register 90 FR 12345 — 22.05.2026]`.

Çekmediğin bir ABD statüsünü `[US Legislation]` etiketleyemezsin →
`UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>`. GovInfo **içtihat içermez**; ABD mahkeme
kararları için `courtlistener-rehberi.md`.

---

## Sınırlamalar

- **Public preview** — GovInfo MCP geliştirme aşamasında; araç şeması
  değişebilir. Sorun olursa WebFetch fallback'e geç.
- **api.data.gov kota** — anahtar başına saatlik istek limiti var; toplu işte
  dikkat.
- **İçtihat yok** — yalnızca mevzuat/yönetmelik/kongre belgesi.
- **Eyalet hukuku yok** — GovInfo yalnız **federal**. ABD eyalet kanunu (örn.
  Delaware General Corporation Law, California Civil Code) bu kaynakta değil;
  gerektiğinde web search + `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>`.

---

## Yedek kaynaklar (MCP + WebFetch erişilemezse)

| Kaynak | URL | Not |
|---|---|---|
| GovInfo (web) | https://www.govinfo.gov | Manuel arama |
| eCFR | https://www.ecfr.gov | Yürürlükteki CFR; kullanıcı tarayıcıda açar (otomatik istemciyi engeller) |
| Cornell LII | https://www.law.cornell.edu/uscode | US Code (resmi olmayan ama güvenilir) |
| Congress.gov | https://www.congress.gov | Tasarı / yasama süreci |
| Federal Register | https://www.federalregister.gov | Günlük resmi gazete |

---

## Versiyon disiplini

- Bu rehber **v1.6.0** (*Cross-Border Connectors*) ile eklendi.
- GovInfo MCP public preview olduğundan, araç adları/şeması için GPO'nun resmi
  deposu teyit edilir: `https://github.com/usgpo/api` (`docs/mcp.md`).

---

*Son güncelleme: 22.05.2026 — v1.6.0. GovInfo WebFetch + WebFetch entegrasyon prosedürü; api.data.gov anahtarı env değişkeninde.*

*11.12.2026 (T106): CFR araçları Arthur MCP'den kaldırıldı (T105, A150); CFR anahtarsız GovInfo bağlantı servisinden, yıllık baskı.*
