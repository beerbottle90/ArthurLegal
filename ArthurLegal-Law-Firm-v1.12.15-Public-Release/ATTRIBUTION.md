# Atıf: Arthur Claude Law Firm Assistant v1.12.15

## Yapı

| Rol | Kim |
|---|---|
| **Author** (kod & içerik üretimi) | Claude (Anthropic) — Opus 4.7 (`claude-opus-4-7`) |
| **Designer** (proje tasarımı & domain bilgisi) | Ertuğ Demir |
| **Knowledge base** (temel hukuk asistanı paketi) | Anthropic — [claude-for-legal](https://github.com/anthropics/claude-for-legal) (Apache 2.0) |
| **Kardeş paket** | Arthur Claude Corporate Assistant v1.12.11 (in-house tarafı; aynı metodoloji) |

## Türk Mevzuat & Yargı entegrasyonu

Bu paketin Türk hukuku entegrasyonu **Arthur MCP**'nin Türkiye backend'i
[`arthur-tr-hukuk-mcp`](https://github.com/beerbottle90/arthurlegal-mcp/tree/master/arthur-tr-hukuk-mcp) (MIT) üzerinden çalışır:
`arthurlegal-mcp.fly.dev/mcp`, `tr_` öneki, auth yok. Yargıtay, Danıştay, BAM, yerel mahkeme,
KYB (Bedesten), AYM, Uyuşmazlık Mahkemesi, 12 tür mevzuat, Resmî Gazete ve sekiz düzenleyici
kurum (Rekabet, EPDK, SPK, BDDK, KVKK, BTK, GİB, Sigorta Tahkim).

Resmî uçların hangi adreste ve hangi biçimde konuştuğu bilgisi
[saidsurucu](https://github.com/saidsurucu)'nun açık kaynak `yargi-mcp` ve `mevzuat-mcp`
projelerinden (MIT) alınmıştır; transport, adaptörler ve yerel indeks arthur-tr-hukuk-mcp'de yeniden
yazılmıştır. Ayrıntı: arthur-tr-hukuk-mcp reposundaki `ATTRIBUTION.md`.

`konu` süzgeci (v1.9.0) arthur-tr-hukuk-mcp'nin içinde koşan yerel bir modeldir: karakter n-gramı üzerinde lojistik regresyon ve gerekçeli kurallar. Yalnız kamuya açık Resmî Gazete fihristinden eğitildi; üçüncü taraf model, veri kümesi veya müvekkil verisi içermez. Etiketler Claude ile damıtıldı, sınav kümeleri elle ve gerekçeli etiketlendi. Eğitim ve ölçüm kodu ayrı bir depodadır; pakete yalnız çıkarım girer.

**TR Legal MCP (yargi-mcp-pro)** — `yargi-mcp-pro-production.up.railway.app/mcp`, OAuth 2.0
(WorkOS), saidsurucu'nun ücretli sunucusu — bu pakette **isteğe bağlı ikinci connector**dır ve
yalnız Arthur MCP'nin taşımadığı kaynaklar (AİHM, KİK, Sayıştay, Reklam Kurulu, KDK, TBB,
HSK) için kullanılır.


## Kaynak katmanı sunucuları (Arthur MCP'nin eski ve güncel arka uçları, auth yok)

Barındırılan Arthur MCP'nin (`arthurlegal-mcp.fly.dev`) arka uçlarıdır. 11.12.2026'dan beri bunlardan Arthur'da yalnız `de_` öneki açık; doktrin ve sözleşme emsali araçları kalktı, bu kaynaklar WebFetch ile okunur (`lex-scholar-rehberi.md`, `resourcecontracts-rehberi.md`); e-qanun arka ucu T105'te bağlantıdan çıktı. Kodları depoda duruyor; public upstream
API'leri sarar. Kaynakları:
[`eqanun-api`](https://github.com/beerbottle90/arthurlegal-mcp/tree/master/eqanun-api) ·
[`lex-scholar-api`](https://github.com/beerbottle90/arthurlegal-mcp/tree/master/lex-scholar-api) ·
[`resourcecontracts-api`](https://github.com/beerbottle90/arthurlegal-mcp/tree/master/resourcecontracts-api)
· [`de-eli-mcp`](https://github.com/matematicsolutions/de-eli-mcp).

- **e-qanun** (Arthur'da aracı ve rehberi yok, 17.12.2026): upstream `api.e-qanun.az`, Azerbaycan Cumhuriyeti **Adalet
  Bakanlığı** (Ədliyyə Nazirliyi) resmî mevzuat veritabanı. Hükümet portalı,
  kamu erişimine açık.

- **LexScholar** (11.12.2026'dan beri Arthur'da aracı yok; doktrin WebFetch ile, `lex-scholar-rehberi.md`): on açık erişim indeksini federe eder. Her upstream kendi
  lisansına tabidir ve **yükümlülükler veriyle birlikte taşınır**:

  | İndeks | İşletmeci | Lisans / kısıt |
  |---|---|---|
  | **DOAJ** | DOAJ (Infrastructure Services for Open Access) | Metadata **CC0**; `robots.txt` **`ai-train=no`** → getir-ve-atıf-ver uyumlu, **model eğitimi hayır** |
  | **DergiPark** | **TÜBİTAK ULAKBİM** | Resmî **OAI-PMH** ucu (`dergipark.org.tr/api/public/oai/`); sitenin `/search` yolu `robots.txt` ile kapalıdır ve **kazınmaz** |
  | **SciELO** | SciELO / FAPESP | Açık erişim, koleksiyon bazlı |
  | **HAL** | CCSD (CNRS, Fransa) | Açık arşiv |
  | **Dialnet** | Universidad de La Rioja | `dc:rights`: çoğaltma için **açık yazılı izin** şart → **yalnız keşif/atıf** |
  | **OpenAIRE** | OpenAIRE AMKE (AB) | Açık metadata |
  | **Law Review Commons** | bepress / Elsevier | `robots.txt` `/do/` yolunu kapatır; içerik **öğrenci editörlü** (hakemli değil) |
  | **OpenAlex** | OurResearch | CC0; anonim kullanım **ölçülü** (~100 arama/gün) |
  | **Crossref** | Crossref | Metadata açık |
  | **Unpaywall** | OurResearch | Açık erişim çözücü |

- **ResourceContracts** (11.12.2026'dan beri Arthur'da aracı yok; WebFetch, `resourcecontracts-rehberi.md`): upstream `api.resourcecontracts.org`.
  İçerik **CC BY-SA 4.0**, **Natural Resource Governance Institute (NRGI)** ve
  **Columbia Center on Sustainable Investment (CCSI)** tarafından; Dünya Bankası,
  OpenOil ve ALSF katkısıyla. **Atıf + share-alike zorunludur.** Kardeş
  veritabanı: `api.openlandcontracts.org`.

> Bu paket bu kaynakları **getirir ve atıf verir**; hiçbirinin içeriğini yeniden
> yayımlamaz veya model eğitiminde kullanmaz. Bu arka uçlar
> `arthurlegal-mcp.fly.dev` üzerinde barındırılır; paket yalnız kullanım prosedürünü tanımlar.
>
> ⚠️ **Av. K. m. 36:** bu kaynaklara giden her sorgu (WebFetch dahil) public aramadır; müvekkil bilgisi
> gönderilmez.

## Üçüncü-taraf veri kaynakları

- **Resmî yaptırım listeleri** (OFAC SDN, AB konsolide liste, UK OFSI, BM konsolide liste) — kamuya açık, anahtar gerekmez (WebFetch). Müvekkil intake'inde yaptırım taraması için.
- **UYAP Avukat Portalı** (`uyap.gov.tr`) — avukatın kendi oturumu; dosya takip, e-tebligat, vekalet sunum.
- **KEP** (BTK lisanslı KEP sağlayıcı) — kullanıcı oturumu; müvekkil yazışmaları + ihtarname + mahkeme tebligat.
- **TÜRKPATENT** (`turkpatent.gov.tr`) — public marka/patent/tasarım arama (WebFetch).
- **EUIPO + WIPO** — public AB ve uluslararası marka arama.
- **MERSİS** (`mersis.gov.tr`) — public şirket sicili (UBO + conflict check için).
- **TKGM Parsel Sorgu** (`parselsorgu.tkgm.gov.tr`) — herkese açık parsel verisi (bilgi amaçlı; malik, şerh, rehin içermez), ArthurTapu (`tkgm-mcp`, MIT) üzerinden canlı ve hız sınırlı; tasarım: `arthurlegal-mcp/tkgm-mcp/docs/MANIFESTO.md`.
- **OpenStreetMap Nominatim** — yer adı araması (`tkgm_yer_bul`); © OpenStreetMap katkıcıları, ODbL.

## Hukuk bürosuna özel referanslar

Bu pakette yeni olarak (Corporate paketinde olmayan) 9 hukuk bürosu spesifik referans dosyası yer alır:

| Referans | Konu | Kanun dayanağı |
|---|---|---|
| `aaut-rehberi.md` | Avukatlık Asgari Ücret Tarifesi | Av. K. m. 164-168 |
| `vekalet-uyap-rehberi.md` | Vekalet türleri + UYAP sunum | Av. K. m. 41/56/171/174 + HMK m. 74-77 + TBK m. 512 + CMK m. 149-150 |
| `mesleki-sir-rehberi.md` | Avukatlık mesleki sır | Av. K. m. 36 + TBB MK m. 36-37 + CMK m. 154 + HMK m. 249 |
| `conflict-check-rehberi.md` | Çıkar çatışması yasaklılık | Av. K. m. 38 + TBB MK m. 35-36 |
| `cmk-gorevli-rehberi.md` | CMK görevli atama yönetimi | CMK m. 91/100/102/130/147/150-156/268 + Av. K. m. 35 |
| `baro-islemleri-rehberi.md` | Baro koordinasyonu | Av. K. m. 17-67 + m. 134-158 |
| `ucret-sozlesmesi-rehberi.md` | Avukatlık ücret sözleşmesi | Av. K. m. 41/163-168/171/174 + VUK m. 236 + GVK m. 94 + DVK m. 24 |
| `kep-etebligat-rehberi.md` | KEP + e-Tebligat | 5070 sayılı K. + TBK m. 117 + 7201 sayılı K. m. 7/A |
| `masak-kimlik-tespit-rehberi.md` | Avukatın MASAK yükümlülükleri (kapsam, kimlik tespiti, gerçek faydalanıcı, şüpheli işlem) | 5549 sayılı K. m. 2-4, 8, 13-14 + Tedbirler Yönetmeliği m. 4-7, 17/A, 22, 26/A, 28-29 + TCK m. 282 |

## ArthurMask kurulum dosyası (v1.8.0)

ArthurMask, Arthur'un GitHub'daki [`arthur-mask` sürümüne](https://github.com/beerbottle90/ArthurLegal/releases/tag/arthur-mask) eklenen `ArthurMask-Kurulum.exe` kurulum
dosyasıyla dağıtılan yerel gizlilik kapısıdır. ArthurMask'in kendisi bu paketle aynı
**ArthurLegal Proprietary Non-Commercial License** kapsamındadır: açık kaynak, ticari olmayan kullanım; bağlayıcı metin [LICENSE](LICENSE) dosyasıdır. Kaynak kodu
[beerbottle90/arthur-mask](https://github.com/beerbottle90/arthur-mask) adresinde incelenebilir.

Kurulum dosyası aşağıdaki üçüncü taraf açık kaynak bileşenleri içerir. Bu bileşenler kendi
lisanslarına tabidir. Tam lisans metinleri ve atıf bildirimleri kurulum klasöründe
(`%LOCALAPPDATA%\Programs\ArthurMask\belgeler`) `ATTRIBUTION.md` dosyası ve `ucuncu-taraf-lisanslari` klasörüyle
birlikte gelir ve kaldırılamaz.

| Bileşen | Lisans |
|---|---|
| Microsoft Presidio | MIT |
| spaCy | MIT |
| GLiNER ve `urchade/gliner_multi_pii-v1` modeli | Apache-2.0 |
| mDeBERTa-v3 tokenizer | MIT |
| PyTorch | BSD-3-Clause |
| Hugging Face Transformers | Apache-2.0 |
| RapidOCR | Apache-2.0 |
| PaddleOCR PP-OCRv6 modelleri | Apache-2.0 |
| ONNX Runtime | MIT |
| pypdfium2 | Apache-2.0 / BSD-3-Clause |
| pypdf | BSD-3-Clause |
| Pillow | MIT-CMU |
| NumPy | BSD-3-Clause |
| cryptography | Apache-2.0 / BSD |
| Model Context Protocol Python SDK | MIT |
| PyYAML | MIT |
| Python | PSF License |

## Lisans

Bu paket **bir bütün olarak** ArthurLegal Proprietary Non-Commercial License
kapsamındadır — bkz. [LICENSE](LICENSE). **Ticari kullanım yasaktır.** In-house
counsel'ın, hukuk bürosu çalışanının ve gerçek kişinin kişisel kullanımı ile bu
kullanımlar için bizzat yapılan veya üçüncü kişiye yaptırılan geliştirmeler
ticari kullanım sayılmaz. Tüm hakları saklıdır.

Paketin türetildiği üçüncü taraf bilgi tabanı (Anthropic `claude-for-legal`)
**Apache License 2.0** altındadır. İlgili lisans ve atıf bildirimi
[LICENSE-APACHE-2.0-THIRD-PARTY.txt](LICENSE-APACHE-2.0-THIRD-PARTY.txt)
dosyasında korunmuştur ve kaldırılamaz. Çelişki hâlinde, o bileşenler bakımından
Apache 2.0 geçerlidir.

## Kişisel veri ve mesleki sır uyarısı

Bu paket halka açık sürümünde **gerçek kişi/şirket/müvekkil verisi içermez**. Tüm gerçek-kişi isimleri rol-bazlı yer-tutucularla (`[Yönetici Ortak]`, `[Kıdemli Ortak A]`, `[Müvekkil takma adı]`, `[KOBİ Üretici]` vb.) değiştirilmiştir. Büro örneği (`Arthur Hukuk Bürosu`) tamamen kurgusaldır.

⚠️ **Avukatlık K. m. 36 hatırlatma:** Paketi kendi büronuza uyarladığınızda doldurduğunuz **gerçek müvekkil verileri** sizin ve büronuzun **mesleki sır + KVKK sorumluluğundadır**. Matter klasörlerini **cross-matter izoleli** tutmak zorundasınız (Müvekkil A'nın bilgisi Müvekkil B'nin dosyasına asla sızmamalı). Paylaşmadan önce gözden geçirin.
## Üst kaynak sürüm izi ve değişiklik bildirimi (Apache-2.0 md. 4)

| Alan | Değer |
|---|---|
| Üst kaynak | [anthropics/claude-for-legal](https://github.com/anthropics/claude-for-legal), Apache-2.0 (kök `LICENSE`; üst kaynakta `NOTICE` dosyası yok) |
| Türetme | Mayıs 2026. Türetilen kesin commit belgelenmemiştir (arthurlegal-ai-roundtable, rapor 01). |
| Son karşılaştırma | `4a6c651889c97cc9140580363c73e0eb17379c2b` (üst kaynak main, 2026-07-23; 2026-09-23 itibarıyla ilerlememiş) |
| Lisans metni | `LICENSE-APACHE-2.0-THIRD-PARTY.txt` |

Üst kaynaktan uyarlanıp **değiştirilen** dosyalar (her birinin başında değişiklik bildirimi vardır):

- `knowledge/skills/commercial-legal__skills.md`
- `knowledge/skills/corporate-legal__skills.md`
- `knowledge/skills/employment-legal__skills.md`
- `knowledge/skills/ip-legal__skills.md`
- `knowledge/skills/litigation-legal__skills.md`
- `knowledge/skills/privacy-legal__skills.md`
- `knowledge/skills/regulatory-legal__skills.md`
- `knowledge/agents/commercial-legal__deal-debrief.md`
- `knowledge/agents/commercial-legal__playbook-monitor.md`
- `knowledge/agents/commercial-legal__renewal-watcher.md`
- `knowledge/agents/corporate-legal__dataroom-watcher.md`
- `knowledge/agents/employment-legal__leave-tracker.md`
- `knowledge/agents/ip-legal__ip-renewal-watcher.md`
- `knowledge/agents/regulatory-legal__reg-change-monitor.md`

Değişikliklerin niteliği: Türkçeye çeviri, Türk hukukuna uyarlama, Arthur MCP araç yönlendirmesi, yeni skill'ler ve tek kitapçık biçimine dönüştürme; ajanlarda Türkçeye yeniden yazım ve Türk hukukuna uyarlama. Diğer bütün dosyalar Arthur'a özgüdür.
