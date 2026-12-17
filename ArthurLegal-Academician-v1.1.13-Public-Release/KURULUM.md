# Kurulum: Arthur Academician Assistant v1.1.13

> Türkçe kurulum rehberi. English → [INSTALLATION.md](INSTALLATION.md)
>
> Hedef ortam: [Claude.ai Projects](https://claude.ai/projects) (web).
> Süre: ~15 dakika.

> **Windows ve Mac'te tek dosyayla:** Windows'ta [ArthurLegal-Kurulum.exe](https://github.com/beerbottle90/ArthurLegal/releases/latest/download/ArthurLegal-Kurulum.exe),
> Mac'te [ArthurLegal-Kurulum.pkg](https://github.com/beerbottle90/ArthurLegal/releases/latest/download/ArthurLegal-Kurulum.pkg) (macOS 11 ve sonrası)
> dosyasını indirip çalıştırın ve **Modülleri seçin** ekranında **Akademisyen**'i işaretleyin. Paket Claude
> Desktop'a kendiliğinden bağlanır; aşağıdaki adımlar (proje, talimat, dosya yükleme) gerekmez ve güncellemeler
> arka planda gelir. Resimli anlatım: [ana sayfanın indirme bölümü](https://github.com/beerbottle90/ArthurLegal#indir).
> Aşağıdaki elle kurulum claude.ai web içindir.

---

## Adım 1 — Claude.ai Project oluştur

1. [claude.ai](https://claude.ai) → sol menü → **Projects** → **Create Project**
2. Proje adı: `Arthur Academician` (veya tercihiniz)
3. Açıklama: `Hukuk akademisyeni araştırma & yazım asistanı`

## Adım 2 — Custom Instructions'a sistem talimatlarını yapıştır

1. Projede **Set custom instructions** (veya ⚙️ → Instructions)
2. [`SYSTEM_PROMPT.md`](SYSTEM_PROMPT.md) dosyasının **tamamını** kopyalayıp yapıştır
3. Kaydet

> ⚠️ Başlıktaki alıntı bloğunu ("Bu metin claude.ai → …") dahil etmek zararsızdır.

## Adım 3 — Knowledge dosyalarını yükle

Projede **Add content / Upload** → `knowledge/` altındaki dosyaları yükle:

```
knowledge/
├─ akademisyen-profili.md      ← önce bunu doldur (Adım 4)
├─ skills/      (8 dosya)
├─ references/  (24 dosya)
└─ agents/      (4 dosya)
```

Toplu yükleme yapabiliyorsanız klasörü olduğu gibi sürükleyin. Yükleme sırası önemsizdir.

## Adım 4 — Profilini doldur

[`knowledge/akademisyen-profili.md`](knowledge/akademisyen-profili.md) dosyasını yüklemeden
**önce** kendi bilgilerinizle doldurun. Paket tüm alanları `[DOLDUR]` yer tutucusuyla gelir.

En kritik dört alan:

| Alan | Neden kritik |
|---|---|
| **Doktora tarihi** | Doçentlik puanlamasında "doktora sonrası" eşiği buna bağlı |
| **Atıf stili** | Klasik TR tam-dipnot / OSCOLA / Bluebook — çıktının biçimini belirler |
| **Rol bayrakları** (hakem / editör / panelist / jüri) | Gizlilik kuralının devreye girmesi için |
| **Başvuru dönemi ÜAK PDF'i teyidi** | Bu "Evet" olmadan doçentlik puanı kesin sunulmaz |

## Adım 5 — MCP bağlayıcılarını ekle (isteğe bağlı ama önerilir)

Claude.ai → **Settings → Connectors** üzerinden ekleyin:

| Sunucu | Ne için | Zorunlu mu |
|---|---|---|
| **Arthur MCP** (`arthurlegal-mcp.fly.dev/mcp`, auth yok; Türkiye `tr_` önekiyle) | TR mevzuat, gerekçe, Yargıtay/Danıştay/AYM, Resmî Gazete, 8 düzenleyici kurum, semantik arşiv; ayrıca yedi yabancı ülke (`de_` Almanya içtihadı, `fr_`, `it_`, `ch_`, `at_`, `nl_`, `us_`) ve AİHM (`echr_`); doktrin için Arthur'da araç yok, DOAJ, Crossref ve OpenAlex WebFetch (`akademik-api-rehberi.md`) | TR çalışması için evet |
| TR Legal MCP (yargi-mcp-pro, OAuth) | Yalnız AİHM, KİK, Sayıştay, Reklam Kurulu, KDK, TBB, HSK | Hayır |
| **CourtListener** | ABD içtihadı (karşılaştırmalı hukuk) | Hayır |
| **Fedlex** | İsviçre federal mevzuatı | Hayır |
| **OpenCaseLaw.ch** | İsviçre içtihadı + doktrin köprüsü | Hayır |

> **Paket kullanmadan doğrudan bağlanmak.** Aynı uç, Arthur paketi yüklemeden herhangi bir MCP
> istemcisinde tek başına çalışır (Streamable HTTP, auth yok):
> - **Claude (claude.ai / Claude Desktop):** Settings → Connectors → Add custom connector, URL `https://arthurlegal-mcp.fly.dev/mcp`
> - **Claude Code:** `claude mcp add --transport http arthurlegal https://arthurlegal-mcp.fly.dev/mcp`
> - **Cursor, VS Code gibi JSON yapılandırmalı istemciler:** `{"mcpServers": {"arthurlegal": {"url": "https://arthurlegal-mcp.fly.dev/mcp"}}}`
> - **Yalnız yerel (stdio) sunucu başlatan istemciler:** komut olarak `npx -y mcp-remote https://arthurlegal-mcp.fly.dev/mcp`
>
> Bağlandıktan sonra `status` aracını çağırın. Ayrıntı: [github.com/beerbottle90/arthurlegal-mcp](https://github.com/beerbottle90/arthurlegal-mcp#use-it-directly)

Bağlayıcı yoksa asistan çalışır ama **atıf yapamaz** — her dayanağı
`UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` etiketiyle işaretler ve sizden manuel doğrulama ister.
Bu, kuralın gereğidir: çekilemeyen bilgi uydurulmak yerine işaretlenir; model yine de hata yapabilir.

> **API anahtarı gerekmez.** Crossref, OpenAlex, Semantic Scholar, DOAJ, ORCID ve
> HUDOC, WebFetch üzerinden anahtarsız kullanılır; AB hukuku (EUR-Lex) WebFetch ile,
> `eu-legislation-rehberi.md`'deki CELLAR adımlarıyla gelir; Arthur MCP'de AB aracı yok. Bu paket hiçbir anahtar gömmez.

## Adım 6 — Dene

Projede şunu yaz:

```
/yayin-etigi:uyz-beyani
```

Asistan sana araç sürümü, tarih ve kullanım kapsamını sorup hedef mecraya
(TÜBİTAK / TR Dizin / uluslararası dergi / tez) uygun beyan metnini üretmeli.

Sonra şunu dene:

```
/arastirma-tasarim:etik-kurul-triyaji
```

Çalışmanızın etik kurul izni gerektirip gerektirmediğini sorularla belirlemeli.

---

## Sık karşılaşılanlar

**Asistan atıf yapmıyor, "UYARI: veri çekilemedi" diyor.**
Beklenen davranış. MCP bağlayıcısı yoksa veya kaynak çekilemediyse asistan çekemediğini uydurmak yerine UYARI satırıyla işaretler; model yine de hata yapabilir.
Bağlayıcıyı ekleyin veya kaynağı kendiniz doğrulayın.

**Hakemlik yaptığım makaleyi yapıştırdım, reddetti.**
Doğru davranış. Değerlendirme altındaki müsveddenin ÜYZ araçlarına girilmesi gizlilik
ihlalidir (TÜBİTAK ÜYZ Rehberi § 2.2.1; NIH NOT-OD-23-149; NSF; Elsevier; ICMJE).
`/hakemlik-editorluk:hakem-rubrigi` kullanın — müsvedde olmadan rapor iskeleti üretir.

**Doçentlik puanımı hesaplamıyor.**
Profilde "Başvuru dönemi ÜAK PDF'i teyit edildi mi?" alanı `Evet` olmalı. Ölçütler
dönemden döneme değişir; asistan bayat tablodan kesin sonuç vermez.

**Benzerlik oranım %18, sorun var mı?**
Asistan bu soruya eşik vermez ve vermemelidir. Evrensel bir yüzde eşiği **yoktur**;
eşiği kurumunuz/derginiz belirler. `/yayin-etigi:benzerlik-yorumu` raporu **nitel**
okur: hangi eşleşme alıntı, hangisi sorunlu.

**Çıktı dili yanlış.**
`akademisyen-profili.md` → `Çıktı dili` alanını sabitleyin.

---

## Güncelleme

Yeni sürümde `SYSTEM_PROMPT.md` ve `knowledge/` dosyalarını değiştirin;
`akademisyen-profili.md` dosyanızı **koruyun** (kendi verinizdir).
Sürüm notları → [CHANGELOG.md](CHANGELOG.md)
