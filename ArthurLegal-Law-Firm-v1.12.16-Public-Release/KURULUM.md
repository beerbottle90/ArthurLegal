# Arthur Hukuk Bürosu Asistanı — Kurulum Rehberi

**Versiyon:** 1.12.16 | **Güncelleme:** 2026-12-24

---

## Gereksinimler

| Gereksinim | Açıklama |
|---|---|
| Claude.ai hesabı | Pro veya Team plan (Projects özelliği için) |
| Arthur MCP | `https://arthurlegal-mcp.fly.dev/mcp`: tek connector, Türkiye dâhil dokuz ülke ve AİHM, auth yok (Adım 4) |
| TR Legal MCP | yargi-mcp-pro connector — yalnız AİHM, KİK, Sayıştay, Reklam Kurulu, KDK, TBB, HSK için (isteğe bağlı, Adım 4d) |
| Doktrin / sözleşme emsali | Arthur'da araç yok (11.12.2026'dan beri): WebFetch, `lex-scholar-rehberi.md` ve `resourcecontracts-rehberi.md`; ayrı kurulum gerekmez. |
| ArthurMask | Belgeleri bilgisayarınızda maskeleyen yerel gizlilik kapısı; Windows 10/11 64 bit + Claude Desktop (önerilir, isteğe bağlı, Adım 5) |

---

## Adım 1 — Claude.ai Project oluşturun

1. [claude.ai](https://claude.ai) → **Projects** → **New Project**
2. Projeye bir isim verin (örn. "Büro Asistanı")

---

## Adım 2 — System Prompt yükleyin

1. Project → **Customize** → **Custom Instructions**
2. `SYSTEM_PROMPT.md` dosyasının içeriğini **tamamını** kopyalayıp yapıştırın
3. **Save** edin

---

## Adım 3 — Knowledge dosyalarını yükleyin

Project → **Add Content** → **Upload Files**

Aşağıdaki dosyaları **bu sırayla** yükleyin:

### Önce — Ana profil (zorunlu)
```
knowledge/firm-profile.md
```

### Sonra — Pratik alan profilleri
```
knowledge/profiles/administrative-litigation.md
knowledge/profiles/commercial-advisory.md
knowledge/profiles/corporate-advisory.md
knowledge/profiles/criminal-defense.md
knowledge/profiles/dispute-litigation.md
knowledge/profiles/employment-advisory.md
knowledge/profiles/firm-operations.md
knowledge/profiles/ip-advisory.md
knowledge/profiles/tax-litigation.md
knowledge/profiles/legal-research.md          ← kaynak katmanı (v1.4.0)
```

### Skill dosyaları (tüm plugin'ler)
```
knowledge/skills/administrative-legal__skills.md
knowledge/skills/advocacy-legal__skills.md
knowledge/skills/contract-drafting__skills.md
knowledge/skills/expert-opinion__skills.md
knowledge/skills/legal-research__skills.md          ← kaynak katmanı (v1.4.0)
knowledge/skills/commercial-legal__skills.md
knowledge/skills/corporate-legal__skills.md
knowledge/skills/criminal-defense__skills.md
knowledge/skills/employment-legal__skills.md
knowledge/skills/energy-finance__skills.md
knowledge/skills/firm-operations__skills.md
knowledge/skills/ip-legal__skills.md
knowledge/skills/litigation-legal__skills.md
knowledge/skills/privacy-legal__skills.md
knowledge/skills/regulatory-legal__skills.md
knowledge/skills/tax-legal__skills.md
```

### Agent tanımları (isteğe bağlı — otomatik görevler için)
```
knowledge/agents/commercial-legal__deal-debrief.md
knowledge/agents/commercial-legal__playbook-monitor.md
knowledge/agents/commercial-legal__renewal-watcher.md
knowledge/agents/corporate-legal__dataroom-watcher.md
knowledge/agents/employment-legal__leave-tracker.md
knowledge/agents/ip-legal__ip-renewal-watcher.md
knowledge/agents/regulatory-legal__reg-change-monitor.md
```

### Reference rehberleri (ihtiyaca göre seçin)

**Türk hukuku temel referanslar (önerilir):**
```
knowledge/references/kanun-kisaltmalar.md
knowledge/references/hmk-rehberi.md
knowledge/references/iyuk-rehberi.md
knowledge/references/uyap-rehberi.md
knowledge/references/idari-yargi-yapisi-rehberi.md
knowledge/references/mevzuat-mcp-rehberi.md
knowledge/references/yargi-mcp-rehberi.md
knowledge/references/kvkk-m11-cevap-sablonu.md
knowledge/references/conflict-check-rehberi.md
knowledge/references/masak-kimlik-tespit-rehberi.md
knowledge/references/mesleki-sir-rehberi.md
knowledge/references/karsilastirmali-hukuk-rehberi.md
```

**Kaynak katmanı MCP rehberleri (v1.4.0 — Arthur MCP, Adım 4):**
```
knowledge/references/lex-scholar-rehberi.md         ← akademik doktrin + DergiPark (İKİNCİL)
knowledge/references/resourcecontracts-rehberi.md   ← imzalı PSA/JOA emsali (EMSAL)
```

**ArthurMask (v1.8.0, Adım 5'i kurduysanız önerilir):**
```
knowledge/references/arthur-mask-rehberi.md        ← yerel maskeleme, araç kuralları, sorun giderme
```

**Sektöre göre ek referanslar:**
```
knowledge/references/epdk-rehberi.md          ← Enerji sektörü
knowledge/references/smk-rehberi.md           ← Fikri sınai haklar
knowledge/references/turkpatent-rehberi.md    ← Marka/patent
knowledge/references/istac-rehberi.md         ← Tahkim
knowledge/references/transfer-pricing-rehberi.md ← Transfer fiyatlandırması
knowledge/references/damga-vergisi-rehberi.md ← Vergi
knowledge/references/isg-dava-rehberi.md      ← İş güvenliği davaları
knowledge/references/seveso-buyuk-kaza-rehberi.md ← Büyük endüstriyel kaza
```

**Uluslararası yargı çevreleri (müvekkil portföyüne göre):**
```
knowledge/references/us-legislation-rehberi.md
knowledge/references/courtlistener-rehberi.md
knowledge/references/germany-legislation-rehberi.md
knowledge/references/france-legislation-rehberi.md
knowledge/references/italy-legislation-rehberi.md
knowledge/references/switzerland-caselaw-rehberi.md
knowledge/references/karsilastirmali-hukuk-rehberi.md
```

> **⚠️ Not:** Claude.ai Projects knowledge dosyası limitlerine dikkat edin. Önce temel referansları yükleyin, ihtiyaç halinde ek referanslar ekleyin.

---

## Adım 4 — Arthur MCP Connector Ekle (Türkiye dâhil dokuz ülke ve AİHM, tek uç)

> **Kurulum dosyasıyla (Claude Desktop) kurduysanız bu adımı atlayın.** Yerel köprü (`arthurlegal-yerel`) araştırma araçlarını zaten getirir; aynı uç bir de connector olarak eklenirse araçlar iki kez görünür. Bu adım yalnız claude.ai web ve mobil içindir. Yerel kurulumda tapu araçları, seçildiyse ayrı ArthurTapu (`arthur-tapu`) sunucusundan öneksiz gelir.

**Customize → Connectors → + Add custom connector**

| | |
|---|---|
| **Ad** | `arthurlegal` |
| **URL** | `https://arthurlegal-mcp.fly.dev/mcp` |
| **Auth** | **None** — kimlik doğrulama yok |

Tek uç. Türkiye `tr_`, tapu-kadastro `tkgm_` önekiyle bu connector'ın içindedir; ayrı bir Türk hukuku ya da tapu connector'ı gerekmez. Tapu araçlarının ilk canlı sorgusu sohbet başına bir kez onay kartı gösterir; ayrıntı `knowledge/references/tapu-kadastro-rehberi.md`.

| Önek | Kapsam |
|---|---|
| `tr_` | 🇹🇷 Türkiye: Yargıtay, Danıştay, BAM, yerel, KYB (Bedesten) · AYM · Uyuşmazlık Mah. · 12 tür mevzuat, madde ağacı, gerekçe · Resmî Gazete · 8 düzenleyici kurum (Rekabet, EPDK, SPK, BDDK, KVKK, BTK, GİB, Sigorta Tahkim) · semantik kurum kararı arşivi (güncel sayı `status` → `local_index`) (26 araç) |
| `fr_` | 🇫🇷 Fransa: Légifrance kanunname maddeleri ve Anayasa Konseyi kararları (adli yargı kararı yok) |
| `it_` | 🇮🇹 İtalya: Normattiva mevzuat tam metni (içtihat yalnız bağlantı) |
| `us_` | 🇺🇸 ABD: U.S. Code ve Federal Register tam metni (CFR için araç yok: GovInfo bağlantı servisi, WebFetch; içtihat yok) |
| `ch_` | 🇨🇭 İsviçre: Fedlex resmî madde metni (bugün yürürlükteki sürüm), madde metninde arama, federal ve kanton mahkemesi kararları (OpenCaseLaw açık verisi, mahkeme bağlantısıyla) (6 araç) |
| `at_` | 🇦🇹 Avusturya: RIS mevzuatı (bugün yürürlükteki sürüm, resmî madde metni) ve OGH, VwGH, VfGH içtihadı (5 araç) |
| `nl_` | 🇳🇱 Hollanda: wetten.overheid.nl mevzuat metni araması ve resmî madde metni, rechtspraak.nl içtihadı (4 araç) |
| `uk_` | 🇬🇧 Birleşik Krallık: legislation.gov.uk metin araması ve resmî madde metni, Supreme Court ve tribunal kararları (5 araç) |
| `echr_` | AİHM: HUDOC özgün kararlarında arama ve tam metin (2 araç) |
| `de_` | 🇩🇪 Almanya: federal mahkeme içtihadı (BVerfG/BGH/BAG/BFH/BVerwG; NeuRIS, `de_case_search`), eyalet mahkemeleri (`de_oldp_*`); Bundestag belgeleri ve kanun maddesi için Arthur'da araç yok: gesetze-im-internet.de, bağlanmazsa dejure.org WebFetch (`germany-legislation-rehberi.md`) |
| yok | 🌍 Hukuk doktrini: Arthur'da araç yok; DOAJ, Crossref, OpenAlex WebFetch (`lex-scholar-rehberi.md`) |
| yok | 🌍 İmzalı PSA/JOA sözleşme emsali: Arthur'da araç yok; api.resourcecontracts.org WebFetch (`resourcecontracts-rehberi.md`) |
| yok | 🌍 Tüzel kişi kimliği ve grup yapısı (LEI): Arthur'da araç yok; api.gleif.org WebFetch (`gleif-rehberi.md`) |
| `tkgm_` | 🇹🇷 Tapu-kadastro — TKGM Parsel Sorgu'dan canlı parsel (ada/parsel, koordinat, yer adı), parsel raporu, ölçekli kroki, dayanak köprüsü; dakikada en çok 30 istek, sohbet başına onay kartı |

AB ve öteki ülkeler için Arthur'da kaynak yok (17.12.2026): metni kullanıcı verir, gelmezse UYARI satırı yazılır.

> ⚠️ **Önek zorunlu.** Alttaki sunucularda aynı araç adı birden çok ülkede olabilir. Önek,
> bir ülkenin sorusunun başka ülkenin kaynağıyla cevaplanmasını engeller.
> Araçları önekli adlarıyla çağır: `tr_ictihat_ara`, `de_case_search`, `fr_get_article`.

> ⚠️ **Kimlik doğrulama yok.** Adresi bilen herkes tüm araçları çağırabilir.
> Kamuya açık kaynaklarda arama yaparlar; şirket sırrı, müvekkil adı, müzakere
> pozisyonu veya gizli taslak **gönderilmez**.

**Kapsamı kendin doğrula.** `status` aracı her yargı çevresi için indeks
büyüklüğünü, `index_coverage` aralığını ve semantiğin açık olup olmadığını verir.
Türkiye satırında sekiz kurumun kaçar belgesinin indekslendiği görünür.

**Test:**
```
"TBK m. 6'yı getir"                          → tr_mevzuat_ara + tr_mevzuat_madde_getir
"Yargıtay 9. HD iş kazası kararı"             → tr_ictihat_ara(chamber="H9")
"EPDK lisanssız üretim kararları"             → tr_kurum_karari_ara(kurum="epdk")
"bir bankanın faaliyet izninin kaldırılması"  → tr_semantik_ara(kurum="bddk", mode="semantic")
```

**Kaynak:** `github.com/beerbottle90/arthurlegal-mcp` (Türkiye backend'i: `github.com/beerbottle90/arthurlegal-mcp/tree/master/arthur-tr-hukuk-mcp`) — Fly.io'da barındırılıyor,
indeksler image'a gömülü, semantik arama Voyage AI (`voyage-4-lite`) ile.

> **Paket kullanmadan doğrudan bağlanmak.** Aynı uç, Arthur paketi yüklemeden herhangi bir MCP
> istemcisinde tek başına çalışır (Streamable HTTP, auth yok):
> - **Claude (claude.ai / Claude Desktop):** Settings → Connectors → Add custom connector, URL `https://arthurlegal-mcp.fly.dev/mcp`
> - **Claude Code:** `claude mcp add --transport http arthurlegal https://arthurlegal-mcp.fly.dev/mcp`
> - **Cursor, VS Code gibi JSON yapılandırmalı istemciler:** `{"mcpServers": {"arthurlegal": {"url": "https://arthurlegal-mcp.fly.dev/mcp"}}}`
> - **Yalnız yerel (stdio) sunucu başlatan istemciler:** komut olarak `npx -y mcp-remote https://arthurlegal-mcp.fly.dev/mcp`
>
> Bağlandıktan sonra `status` aracını çağırın. Ayrıntı: [github.com/beerbottle90/arthurlegal-mcp](https://github.com/beerbottle90/arthurlegal-mcp#use-it-directly)

> **Kurulmazsa ne olur?** Paket çalışmaya devam eder: Türkiye dâhil bu 16 yargı çevresi
> WebFetch yoluna düşer (Türkiye'de içtihat araması yapılamaz, AZ'de **statü doğrulanmaz**),
> doktrin ve sözleşme emsali zaten Arthur aracıyla değil WebFetch ile gelir (`lex-scholar-rehberi.md`, `resourcecontracts-rehberi.md`); asistan bunu çıktısında belirtir.

---

## Adım 4a — Yargı çevresi connector'ları (isteğe bağlı)

Müvekkil portföyünüz o yargı çevresine temas ediyorsa ekleyin.

**Anthropic connector dizininden** (custom connector gerekmez —
**Customize → Connectors → Browse Connectors** → seç → **Add**):

| Connector | Auth | Kapsam |
|---|---|---|
| **CourtListener** | OAuth 2.0 (Dynamic Client Registration — ön-kayıt/API key yok) | **ABD içtihadı** — federal/eyalet kararları, PACER dosyaları, atıf ağı, sözlü duruşma, **citation verification** (Free Law Project) |
| **Fedlex** | Yok | **İsviçre federal mevzuatı**: madde metni, kanun tam metni, değişiklik listesi. İsteğe bağlı ek kaynak; birincil yol Arthur'un `ch_` araçlarıdır (Adım 4) |

**Custom connector olarak** (**+ Add custom connector** → *Name* + *URL*):

| Connector | URL | Auth | Kapsam |
|---|---|---|---|
| `OpenCaseLaw.ch` | `https://mcp.opencaselaw.ch/sse` | Yok | İsviçre içtihadı: 1 milyonun üzerinde BGer/BVGer/26 kanton kararı (42 araç, CC0); atıf ağı ve kanun yolu zinciri için isteğe bağlı ek kaynak, karar araması ve metni Arthur'un `ch_` araçlarında da var |

> ⚠️ **Citation verification zorunludur.** Bir ABD kararına atıf yapılacaksa önce
> CourtListener'da doğrulanır (karar var mı, citation doğru mu, overrule edilmiş
> mi). Doğrulanmayan karar `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` ile işaretlenir, asla
> `[CourtListener]` etiketi almaz. Dilekçeye giren her ABD atfı bu kontrolden
> geçer. Ayrıntı: `courtlistener-rehberi.md`.

> İsviçre madde metni bu connector'lar olmadan da Arthur'un `ch_get_article` aracıyla Fedlex'ten gelir (Adım 4);
> `fedlex.admin.ch` sayfaları WebFetch'e metin döndürmez, araç cevap vermezse UYARI satırı yazılır. Bkz. `switzerland-caselaw-rehberi.md`.

**Connector gerektirmeyen yargı çevreleri** (WebFetch/doğrudan API ile otomatik):
🇺🇸 US mevzuat (GovInfo — ücretsiz API key) · AİHM · 🇩🇪 DE · 🇫🇷 FR · 🇮🇹 IT

AB ve öteki ülkeler için Arthur'da kaynak yok (17.12.2026): metni kullanıcı verir, gelmezse UYARI satırı yazılır. 🇩🇪 Almanya'da içtihat için `de_` araçları (Adım 4) var; kanun maddesi gesetze-im-internet.de'den, bağlanmazsa dejure.org'dan gelir.

---

## Adım 4d — TR Legal MCP (isteğe bağlı: AİHM, KİK, Sayıştay, Reklam Kurulu, KDK, TBB, HSK)

Arthur MCP'nin Türkiye backend'i şu kaynakları bilinçli olarak taşımaz, çünkü
resmî uçları güvenilir cevap vermiyor ya da kapsam dışı: **KİK** (EKAP v2 imzalı API 500
döndürüyor), **Sayıştay** (WAF her sorguya 418 veriyor), **TÜRKPATENT** (karar veritabanı yok,
portal reCAPTCHA'lı), **İSTAÇ** (site erişilemez), **AİHM**, **Reklam Kurulu**, **KDK**,
**TBB**, **HSK**. Bunlara ihtiyacınız varsa saidsurucu'nun ücretli **yargi-mcp-pro**
sunucusunu ikinci bir connector olarak ekleyebilirsiniz:

1. **Customize → Connectors → + Add custom connector**
2. **Name:** `TR Legal MCP`
3. **URL:** `https://yargi-mcp-pro-production.up.railway.app/mcp`
4. **Add** → WorkOS izin sayfasında giriş yap / hesap oluştur

Asistan bu connector'ı yalnız yukarıdaki kaynaklar için kullanır (`aihm_ictihat_ara`,
`kurum_karari_ara(kurum="kik" | "sayistay" | "reklam" | "kdk" | "tbb" | "hsk")`); mevzuat,
içtihat ve diğer kurum kararları için `tr_` araçları önceliklidir. Kurulu değilse bu
kaynaklar WebFetch ile çekilir veya çıktıda "çekilmedi" denir; çalışmayan kaynak çalışıyormuş
gibi gösterilmez.

---

## Adım 5 — ArthurMask (önerilir, isteğe bağlı: belgeleri bilgisayarınızda maskeleyin)

ArthurMask, müvekkil belgelerini Claude'a vermeden önce **kendi bilgisayarınızda**
maskeler: adlar, şirketler, TCKN, VKN, IBAN, adres, telefon, e-posta, dosya numarası gibi
bilgiler `{{KİŞİ-01}}`, `{{ŞİRKET-02}}` gibi etiketlere dönüşür, gerçek değerler
bilgisayarınızdaki şifreli kasada kalır. Claude yalnız maskeli metni görür; cevap yine
bilgisayarınızda gerçek adlarla Word veya UDF olarak açılır. Program çevrimdışı çalışır.

> ⚠️ **Yalnız Claude Desktop (Windows; Mac'te Apple Silicon ve macOS 14 ya da sonrası).** claude.ai web sürümünde ve mobil uygulamalarda
> çalışmaz: claude.ai'deki connector'lar Anthropic'in bulutundan çağrılır ve bulut,
> bilgisayarınızdaki programa ulaşamaz. Arthur Project'inizi Claude Desktop'tan açın;
> Project'ler web ile masaüstü arasında ortaktır.

**Gereksinim:** Windows 10 veya 11 (64 bit) ya da Apple Silicon Mac (macOS 14 ya da sonrası) · [Claude Desktop](https://claude.ai/download) ·
yaklaşık 4 GB boş disk · 8 GB RAM önerilir.

1. **İndirin.** **[⬇ ArthurMask kurulum dosyasını indirmek için buraya tıklayın](https://github.com/beerbottle90/ArthurLegal/releases/download/arthur-mask/ArthurMask-Kurulum.exe)** (Windows, yaklaşık 1 GB).
   GitHub hesabı ya da GitHub bilgisi gerekmez: bağlantıya tıklayınca `ArthurMask-Kurulum.exe` dosyası
   doğrudan bilgisayarınızın **İndirilenler** klasörüne iner. İnternet hızınıza göre birkaç dakika sürebilir.
   Tarayıcı "Sakla / Keep" diye sorarsa **Sakla**'yı seçin. İndirme bitince İndirilenler klasöründe dosyaya çift tıklayın.
2. **Çalıştırın.** Kurulum dosyası kod imzalı değildir; SmartScreen **"Windows bilgisayarınızı
   korudu"** derse **Ek bilgi** → **Yine de çalıştır**. Antivirüs dosyayı bir süre tarayabilir.
3. **Kurun.** Yönetici yetkisi gerekmez (`%LOCALAPPDATA%\Programs\ArthurMask`). Kurulum
   `arthur-mask` connector'ını Claude Desktop yapılandırmasına kendiliğinden ekler ve önceki
   yapılandırmanın yedeğini tutar.
4. **Claude Desktop'u yeniden başlatın:** sistem tepsisi simgesi dâhil **tamamen** çıkın, yeniden açın.
5. **Doğrulayın:** Claude Desktop → **Ayarlar → Geliştirici**'de `arthur-mask` çalışıyor
   görünür; sohbette araçlar menüsünde ArthurMask araçları listelenir.
6. **Kurtarma anahtarını saklayın:** ArthurMask → **Kurtarma anahtarı** → yazdırın veya
   güvenli yerde saklayın → **Sakladım**. Anahtarı Claude'a yazmayın.

**Test:** ArthurMask'e bir örnek belge bırakın, incelemeyi onaylayın, gösterilen komutu
(`ArthurMask'teki belge-1'i incele`) Claude Desktop'taki Arthur Project sohbetine
yapıştırın. Orijinal belgeyi sohbete ayrıca eklemeyin.

Günlük kullanım, kırmızı hat, sızıntı denetimi ve sorun giderme: [ARTHUR-MASK.md](ARTHUR-MASK.md).

> **Kurulmazsa ne olur?** Paket aynen çalışır. Asistan, sohbete tanımlanabilir kişisel veri
> yapıştırıldığında sohbet başına bir kez kısa bir hatırlatma yapar; işi durdurmaz.
> ArthurMask takma adlandırma yapar, anonim hâle getirmez; KVKK ve sır saklama sorumluluğu
> avukatta kalır.

---

## Adım 6 — Yaptırım taraması (kurulum gerekmez)

Yaptırım taraması ve KYC resmî listelerden yapılır: OFAC SDN, AB konsolide listesi, UK OFSI, BM konsolide listesi;
Türkiye'de 6415 ve 7262 sayılı Kanunlar uyarınca verilen malvarlığı dondurma kararları. Listeler WebFetch ile çekilir;
API anahtarı, ortam değişkeni ya da ek connector gerekmez. Akış: `knowledge/references/yaptirim-tarama-rehberi.md`
ve `/firm-operations:sanctions-check`.

---

## Adım 7 — Büro profilini doldurun

İlk konuşmada şu komutu çalıştırın:

```
/firm-operations:cold-start-interview
```

Bu komut ~20-30 dakika sürer ve `knowledge/firm-profile.md` içindeki `[DOLDUR]` alanlarını interaktif olarak doldurur. **Tüm diğer plugin'ler bu profilden beslendiği için önce bunu çalıştırın.**

---

## Adım 8 — Pratik alan cold-start'larını çalıştırın

Her aktif pratik alan için:

```
/commercial-legal:cold-start-interview
/corporate-legal:cold-start-interview
/litigation-legal:cold-start-interview
/employment-legal:cold-start-interview
/tax-legal:cold-start-interview
/administrative-legal:cold-start-interview
/ip-legal:cold-start-interview
/criminal-defense:cold-start-interview
/privacy-legal:cold-start-interview
/regulatory-legal:cold-start-interview
```

Kullanmayacağınız pratik alanların cold-start'larını atlamanız sorun değil.

---

## Temel komutlar

| Komut | İşlev |
|---|---|
| `/firm-operations:new-client-intake` | Yeni müvekkil ön sohbet sonrası intake |
| `/firm-operations:conflict-check` | Çıkar çatışması taraması |
| `/firm-operations:masak-kontrol` → `sanctions-check` → `kvkk-aydinlatma` → `fee-agreement` → `vekalet-sablon` → `matter-open` | Yeni müvekkil zincirinin sonraki adımları (intake çıktısı sırayı verir) |
| `/firm-operations:monthly-billing` | Aylık ücret ve tahsilat takibi |
| `/commercial-legal:nda-review` | NDA inceleme |
| `/litigation-legal:case-intake` | Dava dosyası açma |
| `/criminal-defense:cmk-gorev-atama` | CMK atama yönetimi |
| `/<plugin>:cold-start-interview` | Plugin profilini doldurma |

Tüm mevcut komutları görmek için:
```
/<plugin>:
```
(Boş bırakın — asistan o plugin'in tüm skill'lerini listeler)

---

## Sık sorulan sorular

**S: `[DOLDUR]` alanlarını şimdi doldurmak zorunda mıyım?**
A: Hayır. Asistan `[DOLDUR]` gördüğünde sizi cold-start'a yönlendirir. Acil durumda doğrudan çalışmaya başlayabilirsiniz.

**S: Gerçek müvekkil isimlerini firm-profile.md'ye yazmam gerekiyor mu?**
A: HAYIR. Sadece agregat istatistik ve takma ad kullanın. Gerçek müvekkil bilgileri asla knowledge dosyasına yazılmamalıdır (KVKK + mesleki sır).

**S: Müvekkil belgesini Claude'a nasıl güvenle veririm?**
A: Claude Desktop (Windows; Mac'te Apple Silicon ve macOS 14 ya da sonrası) kullanıyorsanız belgeyi önce ArthurMask'e bırakın, incelemeyi onaylayın ve yalnız gösterilen komutu sohbete yapıştırın; orijinal belgeyi sohbete eklemeyin. Claude yalnız maskeli metni görür. Maskeleme takma adlandırmadır, anonim hâle getirme değildir ve tespit olasılığa dayalıdır: göndermeden önce maskeli kopyaya bakın, "Claude'a giden" panelini ve sızıntı denetimini kullanın. KVKK, Av. K. m. 36 sır saklama yükümlülüğü, ticari sır ve gizlilik sözleşmelerinden doğan sorumluluk avukatta kalır. claude.ai web ve mobilde ArthurMask çalışmaz; orada tanımlanabilir müvekkil verisini paylaşmadan önce kendiniz ayıklayın. Ayrıntı: [ARTHUR-MASK.md](ARTHUR-MASK.md).

**S: Knowledge limiti aşılırsa ne yapmalıyım?**
A: Önce temel TR mevzuat referanslarını koruyun; uluslararası yargı referanslarını yalnızca ilgili matter'lar için geçici olarak ekleyip çıkarın.

**S: Asistan "Bu skill bu plugin'de yok" derse ne yapmalıyım?**
A: `/<plugin>:` yazın — asistan o plugin'in tüm mevcut skill'lerini listeler.

---

## Güncelleme notları

Bu versiyon **v1.12.16**'dır. v1.12.15'ten geçiş: `SYSTEM_PROMPT.md` değişti (bölüm 6 ve 8: Birleşik Krallık `uk_` araçlarıyla mevzuat ve içtihat), Custom Instructions'a yeniden yapıştırın. Project knowledge'da CHANGELOG'un 1.12.16 girdisindeki dosyalar yenilenir, `knowledge/references/uk-legislation-mcp-rehberi.md` eklenir. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.14'ten v1.12.15'e geçiş: `SYSTEM_PROMPT.md` değişti (bölüm 4: araştırma disiplini kapıları önceki ayrıntılı metnine döndü; bölüm 6 ve 8: kaynağı kalmayan yargı çevreleri), Custom Instructions'a yeniden yapıştırın. Project knowledge'da CHANGELOG'un 1.12.15 girdisindeki dosyalar yenilenir, silinen dosyalar kaldırılır. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.13'ten v1.12.14'e geçiş: `SYSTEM_PROMPT.md` değişti (sadeleştirilmiş talimat; bölüm 6 ve 8: İsviçre, Avusturya ve Hollanda araçları), Custom Instructions'a yeniden yapıştırın. Project knowledge'da CHANGELOG'un 1.12.14 girdisindeki dosyalar yenilenir. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.12'den v1.12.13'e geçiş: `SYSTEM_PROMPT.md` değişti (bölüm 6 ve 8: metni getirmeyen araçlar Arthur MCP'den kaldırıldı; ABD ve İtalya satırları tam metin verir), Custom Instructions'a yeniden yapıştırın. Project knowledge'da CHANGELOG'un 1.12.13 girdisindeki dosyalar yenilenir. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.10'dan v1.12.11'e geçiş: `SYSTEM_PROMPT.md` yalnız sürüm satırlarında değişti, yeniden yapıştırmak gerekmez. Project knowledge'da CHANGELOG'un 1.12.11 girdisindeki dosyalar yenilenir. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.5'ten v1.12.6'ya geçiş: haftalık denetim düzeltmeleri paketin büyük bölümüne dokundu (16 skill kitapçığı, 72 rehber, 9 profil, 7 agent ve `firm-profile.md`; liste `CHANGELOG.md`'de). Project knowledge'ı bu sürümün `knowledge/` klasörüyle baştan yükleyin. `SYSTEM_PROMPT.md` değişti; yeniden yapıştırın. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.4'ten v1.12.5'e geçiş: bir rehber kaldırıldığı için Project knowledge'ı bu sürümün `knowledge/` klasörüyle baştan yükleyin (dört skill kitapçığı, `firm-profile.md`, iki profil, 14 rehber ve `oss-source-catalog.json` değişti; liste `CHANGELOG.md`'de). `SYSTEM_PROMPT.md`'de bölüm 6'daki yaptırım satırı ve bölüm 13 değişti; yeniden yapıştırın. Yaptırım taraması artık API anahtarı istemez; daha önce bu iş için tanımladığınız ortam değişkenini silebilirsiniz. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.3'ten v1.12.4'e geçiş: Project knowledge'da `knowledge/skills/ip-legal__skills.md` ve `knowledge/profiles/ip-advisory.md` yenilenir. `SYSTEM_PROMPT.md`'de yalnız sürüm satırları değişti; yeniden yapıştırmak gerekmez. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.2'den v1.12.3'e geçiş: değişen dosya çok olduğu için Project knowledge'ı bu sürümün `knowledge/` klasörüyle baştan yükleyin (sekiz skill kitapçığı, yedi ajan, `firm-profile.md`, üç profil ve 26 rehber; liste `CHANGELOG.md`'de). `SYSTEM_PROMPT.md`'de bölüm 8'de bir ifade ve sürüm satırları değişti; yeniden yapıştırmak önerilir. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.1'den v1.12.2'ye geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (bölüm 8: connector araç sayısı) ve Project knowledge'da `knowledge/references/mevzuat-mcp-rehberi.md` ile `knowledge/profiles/legal-research.md` yenilenir.

v1.12.0'dan v1.12.1'e geçiş: Project knowledge'da şu sekiz rehberi yenileyin: `knowledge/references/azerbaycan-hukuk-rehberi.md`, `knowledge/references/cek-hukuku-rehberi.md`, `knowledge/references/epdk-rehberi.md`, `knowledge/references/karsilastirmali-hukuk-rehberi.md`, `knowledge/references/sirbistan-hukuku-rehberi.md`, `knowledge/references/smk-rehberi.md`, `knowledge/references/turkpatent-rehberi.md`, `knowledge/references/udrp-domain-rehberi.md`. `SYSTEM_PROMPT.md`'de yalnız sürüm satırları değişti; yeniden yapıştırmak gerekmez. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.11.0'dan v1.12.0'a geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (bölüm 4 madde 10: karar künyesi kapısı) ve birçok rehber ile skill kitapçığı değiştiği için `knowledge/` klasörü baştan yüklenir (değişenler `CHANGELOG.md`'de); `knowledge/references/tr-atif-dogrulama-rehberi.md` yenidir. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.10.1'den v1.11.0'a geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (bölüm 5 eklenti tablosu). Project knowledge'da şu dosyaları yenileyin: `knowledge/skills/regulatory-legal__skills.md` (yeni `/regulatory-legal:ai-ajan-onayi`), `knowledge/references/yargi-mcp-rehberi.md` (esas numarasıyla arama), `knowledge/skills/administrative-legal__skills.md` ve `knowledge/skills/tax-legal__skills.md` (örneklerde yer tutucu). Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.10.0'dan v1.10.1'e geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (canlı veri uyarısı). Değişiklikler için `CHANGELOG.md` dosyasına bakın.

v1.9.1'den geçiş: `SYSTEM_PROMPT.md` Custom Instructions alanına yeniden yapıştırılır (bölüm 5 ile 8: tapu-kadastro `tkgm_` araçları, Türkiye 0.5.0). Project knowledge'a `knowledge/references/tapu-kadastro-rehberi.md` eklenir; `knowledge/references/yargi-mcp-rehberi.md` ve `knowledge/references/mevzuat-mcp-rehberi.md` yenilenir. Doldurduğunuz `firm-profile.md` ve `profiles/` dosyalarını değiştirmeyin; isterseniz mevzuat takip kanallarına ve kaynak tablolarına ArthurTapu (`tkgm_`) satırını elle ekleyin. Arthur yerel kurulumu (2.1.0) paket dosyalarını kendiliğinden yeniler.

v1.8.1'den geçiş: `SYSTEM_PROMPT.md` Custom Instructions alanına yeniden yapıştırılır (bölüm 6 ve 7: `konu` taraması, tarih aralığı, arşiv kapsamı). Project knowledge'da şu beş dosyayı yenileyin: `knowledge/references/mevzuat-mcp-rehberi.md`, `knowledge/references/yargi-mcp-rehberi.md`, `knowledge/references/reg-feed-haftalik-sablon.md`, `knowledge/references/source-catalog.md`, `knowledge/skills/regulatory-legal__skills.md`. Connector adresi değişmedi; bağlandıktan sonra `status` çağırın, `backend_status.tr.version` 0.4.0 veya üstü olmalıdır.

v1.8.0'dan geçiş: yalnız bilgi dosyaları değişti (CMK kanun yolu süreleri, 7499 s.K.). Project knowledge'da şu beş dosyayı yenileyin: `knowledge/references/cmk-rehberi.md`, `knowledge/references/cmk-gorevli-rehberi.md`, `knowledge/references/dilekce-teknikleri-rehberi.md`, `knowledge/skills/advocacy-legal__skills.md`, `knowledge/skills/criminal-defense__skills.md`. `SYSTEM_PROMPT.md` yalnız sürüm etiketinde değişti; yeniden yapıştırmak zorunlu değil. Connector adresleri değişmedi.

v1.7.0'dan geçiş: `SYSTEM_PROMPT.md` Custom Instructions alanına yeniden yapıştırılır (yeni bölüm 9, ArthurMask); `knowledge/references/arthur-mask-rehberi.md` Project knowledge'a eklenir. ArthurMask kullanacaksanız Adım 5'i uygulayın ve Project'i Claude Desktop'tan açın. Connector adresleri değişmedi.

Destek ve geri bildirim: Projenin GitHub sayfasına issue açın.
