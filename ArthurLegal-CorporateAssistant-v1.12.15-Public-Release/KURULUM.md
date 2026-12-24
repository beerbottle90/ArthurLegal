# Claude.ai Projects – Kurulum Rehberi

## Arthur Corporate Assistant v1.12.15

Çok yargı çevreli (multi-jurisdiction) 12-eklenti kurumsal hukuk asistanı.
Claude.ai Projects üzerinde çalışır.

**İçerik:** 12 birleşik skill dosyası · 57 referans (yargı çevresi rehberleri, tapu-kadastro dâhil) · 7 ajan · company-profile şablonu
**MCP connector:** 5'e kadar: **Arthur** (tek uçta Türkiye dâhil dokuz ülke ve AİHM + tapu-kadastro) · **CourtListener** · OpenCaseLaw.ch, Fedlex ve TR Legal (isteğe bağlı)
(Arthur dışındakiler isteğe bağlıdır)
**Yerel gizlilik kapısı:** ArthurMask (isteğe bağlı, önerilir; Windows 10/11 64 bit + Claude Desktop, Adım 5)

> Rehberi olan **yargı çevrelerinin** tam listesi ve her birinin kaynak yolu sistem talimatının bölüm 6'daki kaynak
> tablosundadır; Arthur MCP tek uçta araçla dokuz ülkeyi (Türkiye, Almanya içtihadı, Fransa, İtalya, İsviçre, Avusturya, Hollanda, Birleşik Krallık, ABD federal) ve AİHM'i verir.

---

## Adım 1 — Yeni Proje Oluştur

1. https://claude.ai/projects → **+ New Project**
2. **İsim:** `TR Legal Assistant` (veya şirketinize özel bir isim)
3. **Açıklama (opsiyonel):** "Multi-jurisdiction in-house hukuk asistanı: 12 pratik alan, araçla 9 ülke ve AİHM, 5 MCP connector'a kadar"

---

## Adım 2 — System Prompt'u Yapıştır

1. **Project → Settings → Custom Instructions**
2. `SYSTEM_PROMPT.md` dosyasının tüm içeriğini kopyalayıp yapıştırın
3. Save.

> Not: SYSTEM_PROMPT.md yaklaşık **56K karakterdir** (v1.12.7). Yapıştırdıktan sonra metnin sonuna kadar
> kaydedildiğini kontrol edin; kendi eklemelerinizi yaparken karakter sayısını gözetin.

---

## Adım 3 — Knowledge Dosyalarını Yükle

`knowledge/` klasörünün altında **104 dosya** var (4 kategori):

```
knowledge/
  skills/      ← 12 dosya (birleşik skill kitapçıkları — legal-research dâhil)
  references/  ← 84 dosya (TR mevzuat, yargı çevresi ve MCP rehberleri, arthur-mask-rehberi.md)
  agents/      ← 7 dosya (periyodik ajan tanımları)
  company-profile.md
```

> ⚠️ **Claude.ai Projects yükleme kısıtlaması:** Tüm dosyaları tek seferde sürüklemek
> çalışmıyor. **Klasör başına bir toplu sürükleme** yapın.

### Yükleme adımları

Project → **+ Add content** → **Files** ekranını açık tutun.

1. `knowledge/skills/` klasörünü aç → `Ctrl+A` (12 dosya) → sürükle → bekle
2. `knowledge/references/` klasörünü aç → `Ctrl+A` (84 dosya) → sürükle → bekle
3. `knowledge/agents/` klasörünü aç → `Ctrl+A` (7 dosya) → sürükle → bekle
4. `knowledge/company-profile.md`'yi ayrıca sürükle

> **İpucu:** Her yüklemeden sonra dosyaların listede göründüğünü teyit et.
> Boyut limiti aşılırsa yalnızca kullandığın pratik alanın skill dosyasını yükle.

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

## Adım 4b — Ek MCP connector'ları (isteğe bağlı)

Üç ayrı connector: İsviçre içtihadı + İsviçre mevzuatı + ABD içtihadı. İsviçre için birincil yol Arthur'un `ch_` araçlarıdır (Adım 4); 4b-1 ve 4b-3 atıf ağı, kanun yolu zinciri ve değişiklik geçmişi için isteğe bağlı ek kaynaktır.

### 4b-1 · OpenCaseLaw.ch — İsviçre İçtihadı

Swiss OR sözleşmeleri, ICC/Swiss tahkim kararları için.

1. **Customize → Connectors → + Add custom connector**
2. **Name:** `OpenCaseLaw.ch`
3. **URL:** `https://mcp.opencaselaw.ch/sse`
4. Auth bölümünü **boş bırak** (auth yok)

**Kapsam:** 1 milyonun üzerinde BGer/BVGer/26 kanton kararı, Fedlex mevzuat entegrasyonu (CC0).

### 4b-2 · CourtListener — ABD İçtihadı

**Resmi MCP sunucusu vardır ve Anthropic connector dizininde listelidir** —
custom connector eklemek gerekmez:

1. **Customize → Connectors → Browse Connectors**
2. Listeden **CourtListener**'ı seç → **Add**
3. CourtListener hesabına yetki ver — **OAuth 2.0** (Dynamic Client Registration;
   ön-kayıt ve API anahtarı gerekmez)

**Kapsam:** ABD federal/eyalet mahkeme kararları, PACER dosyaları, atıf ağı,
sözlü duruşma kayıtları ve **citation verification**. Free Law Project işletir.

> ⚠️ **Citation verification zorunludur.** Bir ABD kararına atıf yapılacaksa önce
> CourtListener'da doğrulanır (karar var mı, citation doğru mu, overrule edilmiş
> mi). Doğrulanmayan karar `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` ile işaretlenir, asla
> `[CourtListener]` etiketi almaz. Ayrıntı: `courtlistener-rehberi.md`.

### 4b-3 · Fedlex — İsviçre Mevzuatı

Verbatim madde metni ve değişiklik geçmişi için; Anthropic connector dizininde:

1. **Customize → Connectors → Browse Connectors**
2. Listeden **Fedlex**'i seç → **Add**

**Kapsam:** İsviçre federal mevzuatı — madde metni, kanun tam metni, değişiklik
listesi, başlığa göre arama. Tahkim ve Swiss OR işlerinde madde metninin
verbatim gerekmesi hâlinde OpenCaseLaw.ch entegrasyonuna göre daha doğrudandır.

> İsviçre madde metni bu connector'lar olmadan da Arthur'un `ch_get_article` aracıyla Fedlex'ten gelir (Adım 4);
> `fedlex.admin.ch` sayfaları WebFetch'e metin döndürmez, araç cevap vermezse UYARI satırı yazılır. Bkz. `switzerland-caselaw-rehberi.md`.

---

## Adım 4c — Connector gerektirmeyen yargı çevreleri

Aşağıdakiler WebFetch veya doğrudan API ile otomatik çalışır:

| Yargı | Auth | Rehber |
|---|---|---|
| 🇺🇸 US Mevzuat (GovInfo) | Ücretsiz API key | `us-legislation-rehberi.md` |
| 🇩🇪 Almanya | Yok | `germany-legislation-rehberi.md` |
| 🇫🇷 Fransa | Yok | `france-legislation-rehberi.md` |
| 🇮🇹 İtalya | Yok | `italy-legislation-rehberi.md` |

> AB ve öteki ülkeler için Arthur'da kaynak yok (17.12.2026): metni kullanıcı verir, gelmezse UYARI satırı yazılır. 🇩🇪 Almanya'da içtihat için `de_` araçları (Adım 4) var; kanun maddesi gesetze-im-internet.de'den, bağlanmazsa dejure.org'dan gelir.
>
> 🇺🇸 **ABD içtihadı bu tabloda değildir** — CourtListener MCP connector'ı ile
> gelir (Adım 4b-2). 🇨🇭 **İsviçre**, 🇦🇹 **Avusturya** ve 🇳🇱 **Hollanda** Arthur'un `ch_`, `at_` ve `nl_` araçlarıyla gelir (Adım 4); İsviçre için 4b-1 ve 4b-3 isteğe bağlı ektir.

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

ArthurMask, şirket belgelerini (sözleşme, yazışma, ihtarname, dava evrakı) Claude'a vermeden önce **kendi bilgisayarınızda**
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
> ArthurMask takma adlandırma yapar, anonim hâle getirmez; KVKK, ticari sır ve gizlilik
> yükümlülükleri kullanıcıda ve şirkette kalır.

---

## Adım 6 — company-profile.md'yi Doldur

`knowledge/company-profile.md` dosyasındaki `[DOLDUR]` alanlarını şirketinize özgü bilgilerle tamamlayın:

1. Dosyayı bir metin editöründe açın
2. `[DOLDUR]` etiketli tüm alanları gerçek bilgilerle değiştirin
3. Eski dosyayı projeden silin → güncellenmiş dosyayı yeniden yükleyin

**Alternatif:** Proje chat'inde `/<plugin>:cold-start-interview` yazarak asistanın soruları size yönlendirmesini ve yanıtları company-profile formatına dönüştürmesini sağlayabilirsiniz.

> ⚠️ Gerçek şirket verilerini bu klasörün GitHub kopyasına eklemeyin — sadece yerel kullanım için doldurun.

---

## Adım 7 — İlk Komutu Dene

```
/commercial-legal:nda-review

[NDA metnini yapıştır veya yükle]
```

veya doğrudan:
```
SaaS sözleşmesi inceleyeceğim, vendor olarak biz, customer Avrupa'dan.
Limitation of liability ve KVKK maddelerine odaklan.
```

---

## Kullanılabilir Plugin'ler ve Skill'ler

Her plugin için `knowledge/skills/<plugin>__skills.md` dosyasını açıp `## Icindekiler` bölümüne bakın.

| Plugin | Örnek skill'ler |
|---|---|
| `commercial-legal` | `nda-review`, `governing-law-review`, `saas-msa-review`, `vendor-agreement-review` |
| `corporate-legal` | `closing-checklist`, `board-minutes`, `diligence-issue-extraction`, `tabular-review` |
| `employment-legal` | `internal-investigation`, `termination-review`, `international-expansion`, `leave-tracker` |
| `privacy-legal` | `dsar-response`, `pia-generation`, `dpa-review`, `reg-gap-analysis` |
| `regulatory-legal` | `reg-feed-watcher`, `gap-surfacer`, `policy-diff`, `comments` |
| `ip-legal` | `cease-desist`, `clearance`, `fto-triage`, `portfolio` |
| `litigation-legal` | `isg-incident-response`, `outside-counsel-brief`, `case-intake`, `settlement-eval` |
| `tax-legal` | `tax-litigation-prep`, `kdv-otv-iade-review`, `transfer-pricing-review`, `gib-ozelge-request` |
| `administrative-legal` | `ced-itiraz`, `epdk-proaktif-gorus`, `idari-dava-prep` |
| `energy-finance` | `project-finance-review`, `ma-diligence-energy`, `jv-agreement-review`, `lng-offtake-review` |
| `contract-drafting` | `redline-contract`, `belge-turet`, `versiyon-karsilastir`, `tadil-protokol` |
| `legal-research` **(YENİ)** | `kaynak-secimi`, `az-mevzuat`, `karsilastirmali-doktrin`, `sozlesme-emsali` |

---

## Sınırlamalar (Claude Code'a Kıyasla)

| Özellik | Claude Code | Claude.ai Projects |
|---|---|---|
| `/<plugin>:<skill>` slash command | ✓ resmi | ⚠ simüle (system prompt anlar) |
| **Arthur MCP** (Türkiye dâhil dokuz ülke ve AİHM + tapu-kadastro) | ✓ `claude mcp add` ile (pakette `.mcp.json` yoktur) | ✓ tek custom connector (auth yok) |
| **TR Legal MCP** (isteğe bağlı: AİHM, KİK, Sayıştay…) | ✓ `claude mcp add` ile (pakette `.mcp.json` yoktur) | ✓ custom connector (OAuth) |
| **OpenCaseLaw.ch MCP** | ✓ `claude mcp add` ile (pakette `.mcp.json` yoktur) | ✓ custom connector |
| Araç çağrısı zaman aşımı | uzun | **100 saniye — sabit** |
| Tüm WebFetch kaynakları | ✓ | ✓ |
| Hook'lar (pre/post tool) | ✓ | ✗ |
| Local dosya okuma | ✓ | Drive connector + upload |
| Memory persist (matter workspaces) | ✓ | Sınırlı — knowledge statik |

---

## Sık sorulan sorular

**S: Şirket belgesini Claude'a nasıl güvenle veririm?**
A: Claude Desktop (Windows; Mac'te Apple Silicon ve macOS 14 ya da sonrası) kullanıyorsanız belgeyi önce ArthurMask'e bırakın, incelemeyi onaylayın ve yalnız gösterilen komutu sohbete yapıştırın; orijinal belgeyi sohbete eklemeyin. Claude yalnız maskeli metni görür. Maskeleme takma adlandırmadır, anonim hâle getirme değildir ve tespit olasılığa dayalıdır: göndermeden önce maskeli kopyaya bakın, "Claude'a giden" panelini ve sızıntı denetimini kullanın. KVKK, ticari sır, gizlilik sözleşmeleri (NDA) ve şirketin bilgi güvenliği politikasından doğan sorumluluk kullanıcıda ve şirkette kalır. claude.ai web ve mobilde ArthurMask çalışmaz; orada tanımlanabilir kişisel veriyi ve ticari sırrı paylaşmadan önce kendiniz ayıklayın. Ayrıntı: [ARTHUR-MASK.md](ARTHUR-MASK.md).

**S: ArthurMask'i kurmazsam paket çalışır mı?**
A: Evet. ArthurMask isteğe bağlıdır; paket, connector'lar ve skill'ler aynen çalışır.

---

## Güncelleme

Yeni bir sürüm geldiğinde:

1. Değişen dosyaları yerel olarak güncelleyin
2. Claude.ai projesinde ilgili dosyaları silin → güncellenmiş halleri yeniden yükleyin
3. `SYSTEM_PROMPT.md` değiştiyse Custom Instructions'ı güncelleyin

v1.12.14'ten v1.12.15'e geçiş: `SYSTEM_PROMPT.md` değişti (bölüm 6 ve 8: Birleşik Krallık `uk_` araçlarıyla mevzuat ve içtihat), Custom Instructions'a yeniden yapıştırın. Project knowledge'da CHANGELOG'un 1.12.15 girdisindeki dosyalar yenilenir, `knowledge/references/uk-legislation-mcp-rehberi.md` eklenir.

v1.12.13'ten v1.12.14'e geçiş: `SYSTEM_PROMPT.md` değişti (bölüm 6 ve 8: kaynağı kalmayan yargı çevreleri), Custom Instructions'a yeniden yapıştırın. Project knowledge'da CHANGELOG'un 1.12.14 girdisindeki dosyalar yenilenir, silinen dosyalar kaldırılır.

v1.12.12'den v1.12.13'e geçiş: `SYSTEM_PROMPT.md` değişti (bölüm 6 ve 8: İsviçre, Avusturya ve Hollanda araçları, Almanya yalnız içtihat), Custom Instructions'a yeniden yapıştırın. Project knowledge'da CHANGELOG'un 1.12.13 girdisindeki dosyalar yenilenir. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.11'den v1.12.12'ye geçiş: `SYSTEM_PROMPT.md` değişti (bölüm 1, 6, 8 ve 10: metni getirmeyen araçlar Arthur MCP'den kaldırıldı; İrlanda, Alman mevzuatı, akademik doktrin, imzalı sözleşme emsali ve LEI yolları WebFetch), Custom Instructions'a yeniden yapıştırın. Project knowledge'da CHANGELOG'un 1.12.12 girdisindeki dosyalar yenilenir. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.9'dan v1.12.10'a geçiş: `SYSTEM_PROMPT.md` yalnız sürüm satırlarında değişti, yeniden yapıştırmak gerekmez. Project knowledge'da CHANGELOG'un 1.12.10 girdisindeki dosyalar yenilenir. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.5'ten v1.12.6'ya geçiş: haftalık denetim düzeltmeleri paketin büyük bölümüne dokundu (12 skill kitapçığı, 69 rehber, 7 agent ve `company-profile.md`; liste `CHANGELOG.md`'de). Project knowledge'ı bu sürümün `knowledge/` klasörüyle baştan yükleyin. `SYSTEM_PROMPT.md` değişti; yeniden yapıştırın. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.4'ten v1.12.5'e geçiş: bir rehber kaldırıldığı için Project knowledge'ı bu sürümün `knowledge/` klasörüyle baştan yükleyin (üç skill kitapçığı, 12 rehber ve `oss-source-catalog.json` değişti; liste `CHANGELOG.md`'de). `SYSTEM_PROMPT.md`'de bölüm 6'daki yaptırım satırı ve bölüm 13 değişti; yeniden yapıştırın. Yaptırım taraması artık API anahtarı istemez. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.3'ten v1.12.4'e geçiş: Project knowledge'da `knowledge/skills/ip-legal__skills.md` yenilenir. `SYSTEM_PROMPT.md`'de yalnız sürüm satırları değişti; yeniden yapıştırmak gerekmez. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.2'den v1.12.3'e geçiş: değişen dosya çok olduğu için Project knowledge'ı bu sürümün `knowledge/` klasörüyle baştan yükleyin (sekiz skill kitapçığı, yedi ajan, `company-profile.md` ve 25 rehber; liste `CHANGELOG.md`'de). `SYSTEM_PROMPT.md`'de bölüm 8'de bir ifade ve sürüm satırları değişti; yeniden yapıştırmak önerilir. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.12.1'den v1.12.2'ye geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (bölüm 8: connector araç sayısı) ve Project knowledge'da `knowledge/references/mevzuat-mcp-rehberi.md` yenilenir.

v1.12.0'dan v1.12.1'e geçiş: Project knowledge'da şu on dört rehberi yenileyin: `knowledge/references/azerbaycan-hukuk-rehberi.md`, `knowledge/references/ced-rehberi.md`, `knowledge/references/cek-hukuku-rehberi.md`, `knowledge/references/damga-vergisi-rehberi.md`, `knowledge/references/gurcistan-hukuku-rehberi.md`, `knowledge/references/karsilastirmali-hukuk-rehberi.md`, `knowledge/references/redline-konvansiyonlari-rehberi.md`, `knowledge/references/reg-feed-haftalik-sablon.md`, `knowledge/references/sirbistan-hukuku-rehberi.md`, `knowledge/references/turkpatent-rehberi.md`, `knowledge/references/udrp-domain-rehberi.md`, `knowledge/references/uk-legislation-rehberi.md`, `knowledge/references/us-legislation-rehberi.md`, `knowledge/references/yunanistan-hukuku-rehberi.md`. `SYSTEM_PROMPT.md`'de yalnız sürüm satırları değişti; yeniden yapıştırmak gerekmez. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.11.0'dan v1.12.0'a geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (bölüm 4 madde 13: karar künyesi kapısı) ve birçok rehber ile skill kitapçığı değiştiği için `knowledge/` klasörü baştan yüklenir (değişenler `CHANGELOG.md`'de); `knowledge/references/tr-atif-dogrulama-rehberi.md` yenidir. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.10.1'den v1.11.0'a geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (bölüm 5 eklenti tablosu). Project knowledge'da şu dosyaları yenileyin: `knowledge/skills/regulatory-legal__skills.md` (yeni `/regulatory-legal:ai-ajan-onayi`), `knowledge/references/yargi-mcp-rehberi.md` (esas numarasıyla arama), `knowledge/references/epdk-rehberi.md`, `knowledge/skills/administrative-legal__skills.md`, `knowledge/skills/litigation-legal__skills.md` ve `knowledge/skills/tax-legal__skills.md` (örneklerde yer tutucu). Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.10.0'dan v1.10.1'e geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (canlı veri uyarısı). v1.9.1'den v1.10.0'a geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (bölüm 5 ile 8: tapu-kadastro `tkgm_` araçları, Türkiye 0.5.0). Project knowledge'a `knowledge/references/tapu-kadastro-rehberi.md` eklenir; `knowledge/references/yargi-mcp-rehberi.md` ve `knowledge/references/mevzuat-mcp-rehberi.md` yenilenir. Doldurduğunuz `company-profile.md` dosyasını değiştirmeyin; isterseniz mevzuat takip kanallarına ArthurTapu (`tkgm_`) satırını elle ekleyin. Arthur yerel kurulumu (2.1.0) paket dosyalarını kendiliğinden yeniler.

v1.8.0'dan v1.9.0'a geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (bölüm 6 ve 7: `konu` taraması, tarih aralığı, arşiv kapsamı). Project knowledge'da şu beş dosyayı yenileyin: `knowledge/references/mevzuat-mcp-rehberi.md`, `knowledge/references/yargi-mcp-rehberi.md`, `knowledge/references/reg-feed-haftalik-sablon.md`, `knowledge/references/source-catalog.md`, `knowledge/skills/regulatory-legal__skills.md`. Connector adresi değişmedi; bağlandıktan sonra `status` çağırın, `backend_status.tr.version` 0.4.0 veya üstü olmalıdır.

v1.7.0'dan v1.8.0'a geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (yeni bölüm 9, ArthurMask); `knowledge/references/arthur-mask-rehberi.md` Project knowledge'a eklenir. ArthurMask kullanacaksanız Adım 5'i uygulayın ve Project'i Claude Desktop'tan açın. Connector adresleri değişmedi.

---

*Arthur Corporate Assistant v1.12.7 — https://github.com/beerbottle90/ArthurLegal*
