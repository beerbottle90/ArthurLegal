# Kurulum — Arthur Courthouse

**Hedef ortam:** Windows ve Mac'te Claude Desktop (kurulum dosyası) · web'de [Claude.ai Projects](https://claude.ai/projects) (elle kurulum)
**Sürüm:** v1.2.14 · 2026-12-24
**Süre:** kurulum dosyasıyla ~5 dakika (ArthurMask indirmesiyle ~15 dakika) · elle ~10 dakika

> ⚠️ Bu paket **yargı mensupları** (mahkeme hâkimleri + kalem memurlukları) içindir. Tüm çıktılar **taslaktır** ve **hâkim / heyet onayı** gerektirir; hiçbir çıktı yargısal karar yerine geçmez.

## Windows kurulum dosyasıyla (önerilen)

1. **[ArthurLegal-Kurulum.exe](https://github.com/beerbottle90/ArthurLegal/releases/latest/download/ArthurLegal-Kurulum.exe)**
   dosyasını indirin ve çift tıklayın. Edge ya da Windows uyarı verirse resimli anlatım bu paketin
   [README](README.md#kurulum) dosyasında.
2. Kurulum dilini seçin ve lisansı kabul edin.
3. **Modüller** ekranında **Courthouse**'u işaretleyin. **ArthurTapu** (taşınmaz ve parsel bilgisi) ve
   **ArthurMask** (dosya belgelerini bilgisayarda maskeleme) önerilir. Hukuk Bürosu, Kurumsal Asistan ve Akademisyen
   başka meslekler içindir; gerekmiyorsa boş bırakın.
4. **Kur**'a tıklayın. Bitince masaüstünde **Arthur · Courthouse**, **Arthur · Tapu** ve **ArthurMask**
   simgeleri olur.
5. Claude Desktop'ta yeni bir sohbet açıp işi yazın. Claude bir aracı ilk kez kullanırken izin sorarsa
   **Always allow**'u seçin. Proje açmak, talimat yapıştırmak, dosya yüklemek gerekmez; güncellemeler arka planda
   kendiliğinden kurulur.

## Mac kurulum dosyasıyla

**[ArthurLegal-Kurulum.pkg](https://github.com/beerbottle90/ArthurLegal/releases/latest/download/ArthurLegal-Kurulum.pkg)** (macOS 11 ve sonrası; Apple Silicon ve Intel) aynı modülleri kurar. İlk
açılışta macOS dosyayı durdurursa **Sistem Ayarları → Gizlilik ve Güvenlik → Yine de Aç**; resimli anlatım bu
paketin [README](README.md#mac) dosyasında. **Yükleme Türü** ekranında **Courthouse**, **ArthurTapu** ve
**ArthurMask**'i işaretleyip **Sürdür**'e, sonraki sayfada **Yükle**'ye tıklayın. ArthurMask Mac'te Apple Silicon ve macOS 14 ister ve
kurulumdan sonra arka planda iner.

Kurulum dosyası kullanılamıyorsa (claude.ai web ya da kurulum izni olmayan bilgisayar) aşağıdaki elle kurulum
aynı paketi kurar.

## Elle kurulum: 4 adım

1. **Yeni Claude.ai Project oluşturun** — [claude.ai/projects](https://claude.ai/projects) → "+ New Project".
2. **`SYSTEM_PROMPT.md`** içeriğini Custom Instructions alanına yapıştırın.
3. **`knowledge/`** klasöründeki dosyaları Project Knowledge'a sürükle-bırak ile yükleyin.
4. **`knowledge/mahkeme-profili.md`** içindeki `[DOLDUR]` alanlarını kendi mahkemenize göre özelleştirin; "Mahkeme türü" alanı `knowledge/profiles/` altındaki profili seçer (opsiyonel ama önerilir).

## Arthur MCP bağlantısı (yalnız elle kurulumda)

Kurulum dosyasıyla kurduysanız bu adımı atlayın: yerel köprü (`arthurlegal-yerel`) araştırma araçlarını zaten getirir,
aynı uç bir de connector olarak eklenirse araçlar iki kez görünür. Elle kurulumda yargı ve mevzuat araçları için Claude.ai → Settings → Connectors → **Add custom connector**:
ad `arthurlegal`, URL `https://arthurlegal-mcp.fly.dev/mcp`, auth yok. Türk hukuku bu
connector'da `tr_` önekiyle gelir (26 araç: Yargıtay, Danıştay, BAM, yerel, KYB, AYM,
Uyuşmazlık Mahkemesi, mevzuat, Resmî Gazete, 8 düzenleyici kurum, semantik arşiv). Detay:
`knowledge/references/yargi-mcp-rehberi.md` ve `mevzuat-mcp-rehberi.md`. MCP olmadan da
çalışır; ancak güncel içtihat/mevzuat çekimi için MCP şarttır. AİHM, KİK ve Sayıştay bu
connector'da yoktur; gerekiyorsa TR Legal MCP (yargi-mcp-pro, OAuth) ikinci connector olarak
eklenir.

> **Paket kullanmadan doğrudan bağlanmak.** Aynı uç, Arthur paketi yüklemeden herhangi bir MCP
> istemcisinde tek başına çalışır (Streamable HTTP, auth yok):
> - **Claude (claude.ai / Claude Desktop):** Settings → Connectors → Add custom connector, URL `https://arthurlegal-mcp.fly.dev/mcp`
> - **Claude Code:** `claude mcp add --transport http arthurlegal https://arthurlegal-mcp.fly.dev/mcp`
> - **Cursor, VS Code gibi JSON yapılandırmalı istemciler:** `{"mcpServers": {"arthurlegal": {"url": "https://arthurlegal-mcp.fly.dev/mcp"}}}`
> - **Yalnız yerel (stdio) sunucu başlatan istemciler:** komut olarak `npx -y mcp-remote https://arthurlegal-mcp.fly.dev/mcp`
>
> Bağlandıktan sonra `status` aracını çağırın. Ayrıntı: [github.com/beerbottle90/arthurlegal-mcp](https://github.com/beerbottle90/arthurlegal-mcp#use-it-directly)

## ArthurMask (önerilir, isteğe bağlı: dosya belgelerini bilgisayarınızda maskeleyin)

ArthurMask, dava, soruşturma ve kovuşturma dosyalarındaki belgeleri Claude'a vermeden önce
**kendi bilgisayarınızda** maskeler: taraf, şüpheli, sanık, mağdur ve tanık adları, TCKN,
adres, telefon, dosya numarası gibi bilgiler `{{KİŞİ-01}}`, `{{TCKN-01}}` gibi etiketlere
dönüşür; gerçek değerler bilgisayardaki şifreli kasada kalır. Claude yalnız maskeli metni
görür; cevap bilgisayarınızda gerçek adlarla Word veya UYAP editöründe (UDF) açılır. Program
çevrimdışı çalışır.

> ⚠️ **Yalnız Claude Desktop (Windows; Mac'te Apple Silicon ve macOS 14 ya da sonrası).** claude.ai web sürümünde ve mobil uygulamalarda
> çalışmaz: claude.ai'deki connector'lar Anthropic'in bulutundan çağrılır ve bulut,
> bilgisayarınızdaki programa ulaşamaz. Project'inizi Claude Desktop'tan açın; Project'ler
> web ile masaüstü arasında ortaktır.

**Gereksinim:** Windows 10 veya 11 (64 bit) ya da Apple Silicon Mac (macOS 14 ya da sonrası) · [Claude Desktop](https://claude.ai/download) ·
yaklaşık 4 GB boş disk · 8 GB RAM önerilir. Kurumsal bilgisayarlarda yazılım kurma ve harici
yapay zekâ hizmeti kullanma kurum kurallarına tabidir.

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

Günlük kullanım, kırmızı hat, sızıntı denetimi ve sorun giderme: [ARTHUR-MASK.md](ARTHUR-MASK.md).
Knowledge'a `knowledge/references/arthur-mask-rehberi.md` dosyasını da yükleyin.

## İlk kullanım

```text
/hukuk-hakim:gerekceli-karar
[dosya özetini / uyuşmazlığı yapıştır]
```

Bir plugin'in tüm komutlarını görmek için yeni konuşmada sadece `/<plugin>:` yazın (örn. `/hukuk-hakim:`).

<a id="komut-haritasi"></a>

## Komut haritası (v1.2.6)

| Plugin | Skill'ler |
|---|---|
| `/hukuk-hakim:` | gerekceli-karar · on-inceleme · delil-degerlendirme · ihtiyati-tedbir · ara-karar · bilirkisi-raporu-denetimi · dava-sarti-kontrolu |
| `/hukuk-kalem:` | tensip-zapti · tebligat · harc-hesabi · durusma-tutanagi · istinaf-gonderme-kontrol · kesinlesme-serhi |
| `/ceza-hakim:` | hukum-taslagi · iddianame-degerlendirme · tutuklama-degerlendirme · hagb-degerlendirme · uzlastirma-denetimi · tutukluluk-incelemesi · gerekce-denetimi |
| `/ceza-kalem:` | muzekkere · ceza-tebligat · infaz-evraki · durusma-tutanagi · kanun-yolu-gonderme |
| `/idari-hakim:` | idari-karar · yurutmenin-durdurulmasi · ehliyet-husumet · ivedi-yargilama · ara-karar-bilgi-belge |
| `/idari-kalem:` | dosya-tekemmul · idari-tebligat · karar-uygulama-takip · kanun-yolu-gonderme |
| `/vergi-hakim:` | vergi-karar · tarhiyat-degerlendirme · odeme-emri-itiraz · vergi-ceza-degerlendirme |
| `/vergi-kalem:` | vergi-tebligat · vergi-sure-takip · karar-uygulama-iade · dosya-tekemmul |
| `/istinaf-hakim:` | hukuk-on-inceleme · hukuk-esas-karar · ceza-istinaf-inceleme · idari-istinaf |
| `/istinaf-kalem:` | dosya-kabul-kontrol · geri-cevirme · karar-sonrasi-islemler |
| `/yargi-arastirma:` | ictihat-dogrulama · karsi-gorus-taramasi · emsal-tarama · aym-aihm-standart-kontrolu |
| `/karar-yayim:` | anonimlestirme · sade-dil-ozeti · karar-kunye-ozeti |

İzleyiciler komutla değil tetik ifadesiyle çalışır: "sabah tutuklu listesi", "yarının duruşmaları", "kesinleşme kontrolü", "bilirkişi takibi", "mevzuat değişikliği var mı", "AYM iptal kararları", "eski dosyalar". Ayrıntı: `knowledge/references/izleyici-rehberi.md`.

## Sık sorulan sorular

**S: Dosya belgesini Claude'a nasıl güvenle veririm?**
A: Önce kurum kurallarınızın harici bir yapay zekâ hizmetinin kullanılmasına izin verip vermediğini kontrol edin; gizlilik veya kısıtlama kararı bulunan dosyaların içeriği maskeli olsa bile verilmemelidir. İzin varsa ve Claude Desktop (Windows; Mac'te Apple Silicon ve macOS 14 ya da sonrası) kullanıyorsanız belgeyi (UDF, Word, PDF, tarama) önce ArthurMask'e bırakın, incelemeyi onaylayın ve yalnız gösterilen komutu sohbete yapıştırın; orijinal belgeyi sohbete eklemeyin. Maskeleme takma adlandırmadır, anonim hâle getirme değildir ve tespit olasılığa dayalıdır: göndermeden önce maskeli kopyaya bakın ve sızıntı denetimini kullanın. claude.ai web ve mobilde ArthurMask çalışmaz. Ayrıntı: [ARTHUR-MASK.md](ARTHUR-MASK.md).

## Güncelleme notları

Bu sürüm **v1.2.14**'tür. v1.2.13'ten geçiş: `SYSTEM_PROMPT.md` değişti (yabancı kaynak tablosu: Birleşik Krallık içtihat bağlantısı), elle kurulumda yeniden yapıştırın. Project knowledge'da CHANGELOG'un 1.2.14 girdisindeki dosyalar yenilenir.

v1.2.12'den v1.2.13'e geçiş: `SYSTEM_PROMPT.md` değişti (yabancı kaynak tablosu: Arthur'da rehberi olmayan ülkelerde adres tahminle kurulmaz), elle kurulumda yeniden yapıştırın. Project knowledge'da CHANGELOG'un 1.2.13 girdisindeki dosyalar yenilenir.

v1.2.11'den v1.2.12'ye geçiş: `SYSTEM_PROMPT.md` değişti (İsviçre içtihadı Arthur `ch_` araçlarıyla), elle kurulumda yeniden yapıştırın. Project knowledge'da CHANGELOG'un 1.2.12 girdisindeki dosyalar yenilenir. Arthur kurulumu paket dosyalarını kendiliğinden yeniler.

v1.2.10'dan v1.2.11'e geçiş: `SYSTEM_PROMPT.md`'de yalnız sürüm satırları değişti, yeniden yapıştırmak gerekmez. Project knowledge'da CHANGELOG'un 1.2.11 girdisindeki dosyalar yenilenir. Arthur kurulumu paket dosyalarını kendiliğinden yeniler.

v1.2.8'den v1.2.9'a geçiş: `SYSTEM_PROMPT.md` yalnız sürüm satırlarında değişti, yeniden yapıştırmak gerekmez. Project knowledge'da CHANGELOG'un 1.2.9 girdisindeki dosyalar yenilenir. Arthur kurulumu paket dosyalarını kendiliğinden yeniler.

v1.2.4'ten v1.2.5'e geçiş: Project knowledge'ı bu sürümün `knowledge/` klasörüyle baştan yükleyin (dört skill kitapçığı, 11 rehber, iki mahkeme profili, iki izleyici ve `mahkeme-profili.md` değişti; liste `CHANGELOG.md`'de). `SYSTEM_PROMPT.md` değişti; elle kurulumda yeniden yapıştırın. Arthur kurulumu paket dosyalarını kendiliğinden yeniler.

v1.2.3'ten v1.2.4'e geçiş: Project knowledge'da `knowledge/references/connector-saglik-fallback-rehberi.md` yenilenir.

v1.2.2'den v1.2.3'e geçiş: Project knowledge'da `knowledge/references/otv-rehberi.md`, `knowledge/references/yargi-mcp-rehberi.md` ve `knowledge/skills/yargi-arastirma__skills.md` yenilenir.

v1.2.1'den v1.2.2'ye geçiş: Project knowledge'da `knowledge/references/mevzuat-mcp-rehberi.md` yenilenir.

v1.2.0'dan v1.2.1'e geçiş: Project knowledge'da şu yedi dosyayı yenileyin: `knowledge/references/connector-saglik-fallback-rehberi.md`, `knowledge/references/damga-vergisi-rehberi.md`, `knowledge/references/hmk-rehberi.md`, `knowledge/references/kanun-kisaltmalar.md`, `knowledge/skills/ceza-hakim__skills.md`, `knowledge/skills/hukuk-hakim__skills.md`; `SYSTEM_PROMPT.md`'de yalnız sürüm satırları değişti. Arthur yerel kurulumu paket dosyalarını kendiliğinden yeniler.

v1.1.1'den v1.2.0'a geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (12 plugin, profiller, izleyiciler, içtihat künyesi doğrulaması). Project knowledge'a yeni klasörler `knowledge/profiles/` ve `knowledge/agents/` eklenir; `knowledge/skills/` altındaki 12 dosyanın tamamı ve `knowledge/references/` altındaki yeni ve değişen dosyalar yenilenir (liste: [CHANGELOG.md](CHANGELOG.md)). Kurulum dosyasıyla kurulan bilgisayarda bunların hepsini yeni kurulum yapar.

v1.1.0'dan v1.1.1'e geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (canlı veri uyarısı). v1.0.5'ten v1.1.0'a geçiş: `SYSTEM_PROMPT.md` yeniden yapıştırılır (kaynak listesine tapu-kadastro `tkgm_` satırı). Project knowledge'a `knowledge/references/tapu-kadastro-rehberi.md` eklenir; `knowledge/references/yargi-mcp-rehberi.md`, `knowledge/references/mevzuat-mcp-rehberi.md`, `knowledge/references/gib-ozelge-rehberi.md` ve `knowledge/references/otv-rehberi.md` yenilenir.

v1.0.3'ten v1.0.5'e geçiş: yalnız bilgi dosyaları değişti. Project knowledge'da şu iki dosyayı yenileyin: `knowledge/references/mevzuat-mcp-rehberi.md`, `knowledge/references/yargi-mcp-rehberi.md`. `SYSTEM_PROMPT.md` yalnız sürüm etiketinde değişti; yeniden yapıştırmak zorunlu değil. Bağlandıktan sonra `status` çağırın, `backend_status.tr.version` 0.4.0 veya üstü olmalıdır.

v1.0.2'den geçiş (v1.0.3): yalnız bilgi dosyaları değişti (CMK ve 6183 süreleri). Project knowledge'da şu beş dosyayı yenileyin: `knowledge/references/cmk-rehberi.md`, `knowledge/references/sulh-ceza-hakimligi-rehberi.md`, `knowledge/references/vergi-yargisi-rehberi.md`, `knowledge/skills/ceza-kalem__skills.md`, `knowledge/skills/vergi-hakim__skills.md`. `SYSTEM_PROMPT.md` yalnız sürüm etiketinde değişti; yeniden yapıştırmak zorunlu değil.

v1.0.1'den geçiş (v1.0.2): `SYSTEM_PROMPT.md` yeniden yapıştırılır (yeni ArthurMask bölümü); `knowledge/references/arthur-mask-rehberi.md` Project knowledge'a eklenir. ArthurMask kullanacaksanız yukarıdaki adımları uygulayın ve Project'i Claude Desktop'tan açın. Değişiklikler: [CHANGELOG.md](CHANGELOG.md).

## Kişisel veri uyarısı

Mahkeme dosyaları yoğun **kişisel ve özel nitelikli veri** içerir. Bu pakete gerçek dosya verisi yüklemeden önce kurumsal gizlilik kurallarınızı ve veri minimizasyonu ilkesini gözetin. Belgeler Claude'a verilmeden önce ArthurMask ile bilgisayarınızda maskelenebilir (yalnız Claude Desktop; Windows ya da Apple Silicon Mac, macOS 14 ya da sonrası); maskeleme kurum kurallarının ve gizlilik kararlarının yerine geçmez.
