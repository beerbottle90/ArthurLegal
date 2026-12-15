# legal-research-kaynak-secimi

Bir hukuki soru icin hangi kaynaga gidilecegini belirler. Kaynak hiyerarsisi, 100 saniye arac limiti, gizlilik siniri ve "arac ne tutmuyor" kontrolu. Diger legal-research skill'lerinden once calistirilir.

# Kaynak Seçimi — Yönlendirme Matrisi

## Amaç

Yanlış kaynağa gitmek iki şekilde zarar verir: (1) 100 saniyelik araç limitine
takılıp **hiçbir şey** döndürmez, (2) ikincil bir kaynağı birincilmiş gibi
sunmaya yol açar. Bu skill, aramadan önce hangi araca gidileceğini belirler.

## 1. Kaynak hiyerarşisi — çelişki hâlinde sıralama

```
BİRİNCİL (mevzuat, içtihat)  >  EMSAL (imzalı sözleşme)  >  DOKTRİN (akademik)
```

- Bir sonucun **dayanağı** yalnız birincil kaynak olabilir.
- Bir emsal sözleşmedeki kloz, **bir tarafın müzakere sonucudur** — hukukun emri
  değil. "Piyasa böyle" demek, "hukuk böyle" demek değildir.
- Doktrin **argümandır, otorite değildir.** Mevzuatla çelişirse birincil kaynak
  üstündür — çelişkiyi **raporla**, makale lehine sessizce çözme.

## 2. Yönlendirme tablosu

| Soru | Araç | Rol | Rehber |
|---|---|---|---|
| TR kanun / yönetmelik / CBK metni | Arthur MCP (`tr_`) (mevzuat) | BİRİNCİL | `mevzuat-mcp-rehberi.md` |
| TR yargı / Kurul kararı | Arthur MCP (`tr_`) (yargı) | BİRİNCİL | `yargi-mcp-rehberi.md` |
| AZ mevzuatı (statü doğrulanmaz) | e-qanun.az web erişimi (Arthur'da araç yok) | BİRİNCİL | `azerbaycan-hukuk-rehberi.md` |
| AZ Anayasa Mahkemesi kararı | web erişimi (constcourt / CODICES) | BİRİNCİL | `azerbaycan-hukuk-rehberi.md` |
| CH mevzuat (Fedlex resmî metni) ve içtihat | Arthur MCP (`ch_`); isteğe bağlı ek: OpenCaseLaw.ch MCP | BİRİNCİL | `switzerland-caselaw-rehberi.md` |
| US federal ve IT mevzuatı | Arthur MCP (`us_`, `it_`) | BİRİNCİL | `us-legislation-rehberi.md (bu eklentide yok: kullanıcı API anahtarı ister)`, `italy-legislation-rehberi.md` |
| İmzalı PSA ve JOA emsali, kloz karşılaştırması | api.resourcecontracts.org web erişimi (Arthur'da araç yok) | EMSAL | `resourcecontracts-rehberi.md` |
| Türk akademik doktrini | DOAJ web erişimi, kullanıcının verdiği DergiPark makalesi (Arthur'da araç yok) | İKİNCİL | `lex-scholar-rehberi.md` |
| Yabancı ve karşılaştırmalı doktrin | DOAJ, Crossref, OpenAlex web erişimi (Arthur'da araç yok) | İKİNCİL | `lex-scholar-rehberi.md` |
| Yaptırım / PEP / UBO taraması | Resmî yaptırım listeleri (PEP için tarama hizmeti) | STOP-RULE | `yaptirim-tarama-rehberi.md` |
| Halka açık şirket açıklaması | KAP / e-ŞİRKET web erişimi | BİRİNCİL | `kap-esirket-webfetch-rehberi.md` |
| **DE içtihadı** | **de-eli MCP** (`de_`) | **BİRİNCİL** | `de-eli-mcp-rehberi.md` |
| DE kanun maddesi | gesetze-im-internet.de, yedek dejure.org web erişimi (Arthur'da araç yok) | BİRİNCİL | `germany-legislation-rehberi.md` |
| NL içtihadı ve mevzuatı | Arthur MCP (`nl_`); yedek web erişimi | BİRİNCİL | `nl-rechtspraak-mcp-rehberi.md`, `hollanda-hukuku-rehberi.md` |
| PL mevzuatı | web erişimi (Arthur'da araç yok) | BİRİNCİL | `polonya-hukuku-rehberi.md` |
| AT mevzuatı ve OGH, VwGH, VfGH içtihadı | Arthur MCP (`at_`, RIS); yedek RIS web erişimi | BİRİNCİL | `at-ris-mcp-rehberi.md`, `avusturya-hukuku-rehberi.md` |
| IE Act'leri (madde düzeyi) | Irish Statute Book ELI web erişimi (Arthur'da araç yok) | BİRİNCİL | `irlanda-hukuku-rehberi.md` |
| FI mevzuatı | Finlex web erişimi (Arthur'da araç yok) | BİRİNCİL | `finlandiya-hukuku-rehberi.md` |
| ES konsolide mevzuatı | BOE web erişimi (Arthur'da araç yok) | BİRİNCİL | `ispanya-hukuku-rehberi.md` |
| **ABD atıfı doğrulama (uydurma savunması)** | **CourtListener** | **ZORUNLU GEÇİŞ** | `abd-atif-dogrulama-rehberi.md` |
| **TR kanun maddesi doğrulama (teslim öncesi, belge gövdesi dâhil)** | **Arthur MCP `tr_mevzuat_madde_getir`** | **ZORUNLU GEÇİŞ** | `mevzuat-mcp-rehberi.md` bölüm 9 |
| **Karşı taraf kimliği (LEI, ana ortak)** | **GLEIF API web erişimi** (Arthur'da araç yok) | **TARAMA ÖN ADIMI** | `gleif-rehberi.md` |
| UK mevzuatı | legislation.gov.uk web erişimi (Arthur'da araç yok) | BİRİNCİL | `uk-legislation-rehberi.md` |
| AB tüzük/direktif/ABAD kimlikleme | CELLAR üç adımı web erişimi (Arthur'da araç yok) | BİRİNCİL | `eurlex-cellar-rehberi.md` |
| JP mevzuatı (as-of-date) | e-Gov API v2 web erişimi (Arthur'da araç yok) | BİRİNCİL | `japan-egov-api-rehberi.md` |
| FR mevzuatı ve Anayasa Konseyi kararları | Arthur MCP (`fr_`) | BİRİNCİL | `france-legislation-rehberi.md` |
| AİHM kararı | Arthur MCP (`echr_`) | BİRİNCİL | `echr-hudoc-rehberi.md` |
| ABD şirket beyanı / imzalı sözleşme eki | SEC EDGAR | EMSAL | `edgar-rehberi.md` |
| Dış aktarım öncesi PII maskeleme | Presidio deseni | ZORUNLU GEÇİŞ | `pii-redaksiyon-rehberi.md` |

**Birden çok araç uygunsa: açıklaması en net olan EN DAR aracı seç.**

## 3. ⏱️ 100 saniye kuralı

Her araç çağrısı 100 saniyede iptal edilir ve iptal edilen çağrı **hiçbir şey
döndürmez.**

- Tek çağrıya "kanunu bul + öncü kararları özetle + resmî URL'leri topla"
  yaptırma. **Tek yargı çevresi, tek mesele, makul `limit`.**
- Tam metni her zaman `offset` / sayfa penceresiyle sayfala.
- İptal olursa **aynı sorguyu tekrarlama** — böl, sonra **hangi kısmın
  kapsanmadığını söyle.** Kısmi cevabı tam gibi sunma.
- **Özel araç ve açık API > genel web arama.** Arthur araçları ve açık API'ler (web erişimi)
  kaynağı doğrudan sorgular ve saniyeler içinde döner; genel web arama sohbeti sayfa
  gezer ve bu limite rutin olarak takılır (25.07.2026 ölçümünde aynı karşılaştırmalı
  soru web aramasında iki kez 100 saniyede iptal edildi). Genel web aramasına yalnız
  hiçbir araç ya da açık API o kaynağı kapsamıyorsa git;
  o durumda da genel web araması yalnız avukat bunu istediğinde ya da Arthur
  Masası'ndaki “Genel web” anahtarı açıkken yapılır (anahtar varsayılan kapalıdır).
  Web kaynakları cevapta resmî kaynaklardan ayrı, “Web kaynakları” başlığı altında listelenir.

## 4. Araçların NE TUTMADIĞI — kapsam dürüstlüğü

| Araç | Tutmaz |
|---|---|
| e-qanun.az (web erişimi) | **AZ içtihadı** (yalnız mevzuat) |
| Literatür uçları (DOAJ, Crossref, web erişimi) | Kanun ve karar **resmî metni** (yalnız hukuk *hakkında* literatür) |
| ResourceContracts API (web erişimi) | Mevzuat, içtihat, **gizli sözleşmeler** |
| Arthur MCP (`tr_`) | Yabancı hukuk |

Güney Afrika ve pek çok yabancı **birincil** kaynak için connector
**yoktur** (Almanya'da mevzuat için de araç yok; yol `germany-legislation-rehberi.md`). Bu durumda: "resmî metin çekilmedi" de, literatürü **şerh/yorum**
olarak atıfla — resmî kaynağa bakılmış gibi **ima etme**.

## 5. 🔒 Meslek sırrı sınırı: açık kaynak uçları PUBLIC

Doktrin (DOAJ, Crossref, OpenAlex), sözleşme emsali (ResourceContracts) ve LEI (GLEIF)
uçları **kamuya açık kaynak aramalarıdır** ve web erişimi ile üçüncü kişinin sunucusuna gider.
**Avukatlık Kanunu m. 36** (sır saklama yükümlülüğü) ve
`../arthurlegal/references/mesleki-sir-rehberi.md` bu aramalar bakımından da geçerlidir.
Bunlara **gönderilmez**:

- Müvekkil adı, dosya numarası, dosya özeti
- Gizli sözleşme taslağı veya kloz metni
- Müzakere pozisyonu, ücret/eşik bilgisi
- Karşı taraf adının somut bir dosyayla birlikte geçtiği herhangi bir ifade
- Kişisel veri (KVKK)

Arama sorgusu **soyut hukuki kavram** olmalıdır ("stabilization clause cost
recovery cap", "mücbir sebep uyarlama"), **dosya alıntısı değil**.
Bir arama, karşı tarafa veya üçüncü kişiye vekâlet ilişkisini ele verebilecek
kadar belirginse **yapma** — kavramı soyutlaştır.

## 6. Çıktı

Bu skill tek başına bir iş ürünü üretmez. Çıktısı, çağıran skill'in formatına
girer ve şunu içerir:

- **Seçilen kaynak(lar)** + neden (hiyerarşideki yeri)
- **Kapsanmayan** ne varsa açıkça (hangi araç neyi tutmuyor)
- İptal/boş dönen çağrı olduysa **kapsam daralması notu**
