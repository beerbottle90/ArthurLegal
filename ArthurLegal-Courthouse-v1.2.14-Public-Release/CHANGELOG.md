# Değişiklik Günlüğü

[Keep a Changelog](https://keepachangelog.com/tr-TR/1.1.0/) formatına uygundur.
Semver: [Semantic Versioning 2.0](https://semver.org/lang/tr/).

---

## [1.2.14] · 2026-12-24 · *Birleşik Krallık Araçla*

> **Bakım sürümü.** Sistem talimatı değişti (yabancı kaynak tablosu); elle kurulumda yeniden yapıştırın.

### Değişti
1. **Birleşik Krallık hukuku araçla.** Arthur MCP'nin `uk_` araçları (5): legislation.gov.uk'ta metin araması ve resmî madde metni, metne işlenmemiş değişikliklerin listesi; Supreme Court, Employment Appeal Tribunal ve Upper Tribunal kararları tam metin. Court of Appeal ve High Court kararları araçta yoktur: resmî arama bağlantısı ve UYARI satırı yazılır, "içtihat kısmen kontrol edildi" denir.

Değişen dosyalar: `ATTRIBUTION.md`, `KURULUM.md`, `README.md`, `SYSTEM_PROMPT.md`, `VERSION.md`; `knowledge/` altında 1 dosya.

## [1.2.13] · 2026-12-18 · *Kaynağı Kalmayan Ülkeler*

> **Bakım sürümü.** Sistem talimatı değişti (yabancı kaynak tablosu); elle kurulumda yeniden yapıştırın. Bilgi dosyaları değişti.

### Değişti
1. **Kaynağı kalmayan ülkeler.** Arthur'da kaynağı kalmayan yargı çevrelerinin (AB, Birleşik Krallık, Japonya, Rusya, Azerbaycan, Çin, Sırbistan dahil) rehber yolları `connector-saglik-fallback-rehberi.md` ve sistem talimatından çıktı. Bu ülkelerde metni kullanıcı verir; metin yoksa UYARI satırı yazılır, adres tahminle kurulmaz.

Değişen dosyalar: `ATTRIBUTION.md`, `KURULUM.md`, `README.md`, `SYSTEM_PROMPT.md`, `VERSION.md`; `knowledge/` altında 3 dosya.

## [1.2.12] · 2026-12-17 · *İsviçre İçtihadı Arthur'da*

> **Bakım sürümü.** Sistem talimatı değişti (İsviçre içtihadı yolu ve atıf biçimi); elle kurulumda yeniden yapıştırın. Bilgi dosyaları değişti.

### Değişti
1. **İsviçre içtihadı.** Karşılaştırmalı içtihatta İsviçre kararları Arthur MCP'nin `ch_search_decisions` ve `ch_get_decision` araçlarıyla (kaynak OpenCaseLaw açık verisi, mahkemenin kendi bağlantısıyla); atıf aracın `citation_string_de` (ya da `_fr`, `_it`) alanı birebir.
2. **Türkiye araç sayısı.** `yargi-mcp-rehberi.md` ve `connector-saglik-fallback-rehberi.md`'de `tr_` 26 araç.

Değişen dosyalar: `ATTRIBUTION.md`, `INSTALLATION.md`, `KURULUM.md`, `README.md`, `SYSTEM_PROMPT.md`, `VERSION.md`; `knowledge/` altında 2 dosya.

## [1.2.11] · 2026-12-12 · *Metni Getiren Kaynaklar*

> **Bakım sürümü.** Sistem talimatında yalnız sürüm satırları değişti; yeniden yapıştırmak gerekmez. Bilgi dosyaları değişti.

### Değişti
1. **Araç rehberi.** `yargi-mcp-rehberi.md` Arthur MCP'nin güncel araçlarına göre: tam metin getirmeyen araçlar kaldırıldı.
2. **Kaldırılan araçlara atıflar.** Bağlantı sağlığı, karar anonimleştirme, yargıda yapay zekâ ve karşı görüş rehberlerinde kalkan araçların yerine resmî kaynağa WebFetch, metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: <resmî adres>` satırı; doktrin açık uçlardan WebFetch ile, atıfa `(MCP kullanılmadı)` düşülür.

Değişen dosyalar: `ATTRIBUTION.md`, `KURULUM.md`, `README.md`, `SYSTEM_PROMPT.md` (sürüm satırları), `VERSION.md`; `knowledge/` altında 5 dosya.

## [1.2.10] · 2026-12-07 · *Ürün Adı Arthur*

> **Bakım sürümü.** Sistem talimatı değişti (ürün adı); elle kurulumda yeniden yapıştırın. Bilgi dosyaları değişti.

### Değişti
1. **Ürün adı Arthur.** Sistem talimatında, bilgi dosyalarında ve belgelerde ürün adı Arthur, araç sunucusu Arthur MCP, tapu aracı ArthurTapu oldu; atıf etiketlerindeki ad da Arthur. Talimatın kuralları ve iş akışları aynı.

Değişen dosyalar: `SYSTEM_PROMPT.md`, `README.md`, `KURULUM.md`, `VERSION.md`, `ATTRIBUTION.md`, `ARTHUR-MASK.md`; `knowledge/` altında adın geçtiği 56 dosya.

## [1.2.9] · 2026-12-07 · *19 Kurum Kaynağı*

> **Bakım sürümü.** Sistem talimatında yalnız sürüm satırları değişti; talimat metni 1.2.8 ile aynı, yeniden yapıştırmak gerekmez. Bilgi dosyaları değişti.

### Değişti
1. **Kurum kaynakları.** `knowledge/references/yargi-mcp-rehberi.md` kurum ve kurul kararlarında bugün 19 kaynağı anlatır: TİHEK, TBB Disiplin Kurulu, RTÜK, Sayıştay Temyiz Kurulu, Reklam Kurulu, YSK, Kamu Görevlileri Etik Kurulu, HSK, AİHM kararlarının Türkçe çevirileri, TBMM ve Resmî Gazete'den süzülen İBK dizini eklendi. Güncel liste her zaman `tr_kurum_listesi`. Kaynağa özgü statü cevapta söylenir: GİB özelgesi bağlayıcı değildir; TBMM'deki teklif ve rapor yürürlükte değildir, kanun Resmî Gazete'de yayımlanınca yürürlüğe girer.

Değişen dosyalar: `SYSTEM_PROMPT.md` (sürüm satırları), `VERSION.md`, sürüm satırları olan belgeler; `knowledge/references/yargi-mcp-rehberi.md`.

## [1.2.8] · 2026-12-04 · *Lisans (A28)*

> **Bakım sürümü.** Sistem talimatında yalnız sürüm satırları değişti; talimat metni 1.2.7 ile aynı. `LICENSE` değişti.

### Değişti
1. **Lisans.** `LICENSE` §2'ye (e) kendi işi için kullanım eklendi ve §9 yenilendi (A28): avukat olmayan kullanıcı yalnız kendi işi hakkında genel bilgi alır; önemli bir işte önce baroya kayıtlı bir avukata danışır ya da koşulları varsa baronun ücretsiz adli yardımına başvurur. §5'te "açık kaynak lisansı" ifadesi "OSI onaylı açık kaynak lisansı" oldu (A35).
2. **ArthurMask satırı.** `ATTRIBUTION.md`, `ARTHUR-MASK.md` ve `arthur-mask-rehberi.md` ArthurMask'i "açık kaynak, ticari olmayan kullanım" olarak anlatır; bağlayıcı metin `LICENSE` dosyasıdır (A35).

Değişen dosyalar: `LICENSE`, `SYSTEM_PROMPT.md` (sürüm satırları), `README.md`, `KURULUM.md`, `VERSION.md`, `ATTRIBUTION.md`, `ARTHUR-MASK.md`; rehber `arthur-mask`.

## [1.2.7] · 2026-12-02 · *ArthurMask Mac'te de; Gerekçe Etiketi; Haftalık Denetim Düzeltmeleri*

> **Bakım sürümü.** Sistem talimatı değişti (ArthurMask bölümü madde 4, sürüm satırları); elle kurulumda yeniden yapıştırın.

### Değişti
1. **ArthurMask Mac'te de.** Sistem talimatının hatırlatma notu "Claude Desktop; Windows ya da Apple Silicon Mac" der; `ARTHUR-MASK.md`, `KURULUM.md`, `arthur-mask-rehberi.md`, `hakimlik-etigi-rehberi.md`, `karar-yayim` kitapçığı ve iki gereksinim tablosu Mac'i (Apple Silicon, macOS 14 ve sonrası) söyler.
2. **Gerekçede mevzuat etiketi.** `gerekce-yazim-rehberi.md` ve `hukuk-hakim` kitapçığı etiketi sistem talimatındaki biçimle yazar: `[ArthurLegal TR — kanun m. X — GG.AA.YYYY]`.
3. **Arşiv kapsamı.** `yargi-mcp-rehberi.md`: sabit belge ve kurum sayıları kalktı, kapsam `status` çıktısından okunur; `tr_` 24 araç.
4. **Kısayol adları.** README ve KURULUM'daki kısayol adlarında tire yerine orta nokta ("ArthurLegal · …"), kurulumun koyduğu adlarla aynı.
5. **Komut haritası bağlantısı.** KURULUM'daki "Komut haritası" başlığının önünde sabit çapa; README bağlantısı başlıktaki sürüm değişse de kırılmaz.
6. README'deki mutlak "uydurmaz" ifadesi kaldırıldı: çekilemeyen bilgi UYARI satırıyla işaretlenir, model yine de hata yapabilir (TBB rehberi).

Değişen dosyalar: `SYSTEM_PROMPT.md`, `README.md`, `KURULUM.md`, `ARTHUR-MASK.md`, `ATTRIBUTION.md`, `VERSION.md`; kitapçıklar `hukuk-hakim`, `karar-yayim`; rehberler `arthur-mask`, `gerekce-yazim`, `hakimlik-etigi`, `makul-sure`, `sure-ve-adli-tatil`, `yargi-mcp`.

## [1.2.6] — 2026-11-18 — *İçtihat Araştırma Disiplini; `tr_ictihat_ara` İlgiye Göre Sıralar*

> **Bakım sürümü.** Sistem talimatı değişti (Üretim ilkeleri madde 3, sürüm satırları); elle kurulumda yeniden yapıştırın. Araç adları ve `sort` değerleri `arthur-tr-hukuk-mcp` 0.8.0'a göredir.

### Eklendi
1. **İçtihat araştırma disiplini (sistem talimatı, Üretim ilkeleri madde 3).** Bir hukuki soruya içtihatla cevap verirken: soru mahkemenin kendi diliyle ve en az üç farklı ifadeyle aranır, bulunan kararın kalıp cümlesi tırnak içinde yeniden aratılır; taslağın vardığı ya da kullanıcının istediği sonucu destekleyen kararla yetinilmez, aksi yöndeki karar ayrıca aranır ve yazılır ("şunu çürüt" isteğinde bile önce karşı görüşün doğru olup olmadığı aranır); "karar bulunamadı" denirken kaç sorgu yapıldığı, hangi ifadelerin kullanıldığı ve kaç adaydan kaçının okunduğu yazılır, bulunamaması yokluk sayılmaz; kıyasla ya da genel hükümden varılan sonuç yerleşik içtihat gibi sunulmaz; süreye bağlı işte (kanun yolu incelemesi, itiraz, tutukluluk incelemesi) gerekçe taslağı teyit edilmemiş bir önermeye dayandırılmadan önce bu İnceleyen notunda açıkça söylenir.

### Değişti
1. **`tr_ictihat_ara` sıralaması.** Araç sonuçları ilgiye göre sıralar (`sort="ilgi"`, varsayılan); güncel uygulama için aynı sorgu `sort="yeni"` ile yinelenir, `sort="eski"` en eski kararı öne alır. Önceki sürümlerde arama tarihe göre sıralıydı ve konuyu çözen eski tarihli karar ilk sayfada çıkmayabiliyordu. `yargi-mcp-rehberi.md` (bölüm 1 ve 2) ve `yargi-arastirma` kitapçığı (`emsal-tarama`, adım 5).
2. **`tr_ictihat_semantik_ara` keşif aracı değildir.** `mevzuat-mcp-rehberi.md` bu aracı `tr_ictihat_ara` ile eşdeğer gösteriyordu. Keşif `tr_ictihat_ara` ile yapılır; `tr_ictihat_semantik_ara` yalnız bulunan kısa listeyi (ilk 5 ile 10 karar) soruya göre yeniden sıralar ve okumadığı adayı yanıttaki `uyari` ile söyler.
3. Değişen dosyalar: `SYSTEM_PROMPT.md`, `README.md`, `KURULUM.md`, `ATTRIBUTION.md`, `VERSION.md`; `yargi-mcp-rehberi.md`, `mevzuat-mcp-rehberi.md`, `yargi-arastirma__skills.md`.

## [1.2.5] — 2026-11-10 — *Haftalık Denetim Düzeltmeleri; Hesap Kartlarında Faiz ve İşçilik Alacağı*

> **Bakım sürümü.** Sistem talimatı değişti; elle kurulumda yeniden yapıştırın. Madde metinleri `tr_mevzuat_madde_getir` ile çekilerek teyit edildi.

### Düzeltildi
1. **Sistem talimatı.** Tapu araçları Claude Desktop yerel kurulumunda ayrı ArthurLegal Tapu modülündedir ve öneksizdir (claude.ai connector'ında `tkgm_`). Courthouse modülü Windows ya da macOS kurulumunda gelir; ArthurMask Windows'ta ve Mac'te (Apple Silicon, macOS 14 ve sonrası) çalışır.
2. `idari-yargi-yapisi-rehberi.md`: `tr_ictihat_ara` idari yargıda yalnız Danıştay kararlarını getirir; idare mahkemesi ve bölge idare mahkemesi kararları bu araçta yoktur, boş sonuç "karar yok" demek değildir. Danıştay dairesi tahmin edilmez, arama sonucundan okunur; 1. Daire idari dairedir.
3. `ced-rehberi.md`: ÇED Yönetmeliği araması `types=["KKY"]` ile yapılır.
4. Yürürlük tarihleri geçen değişiklikler "yürürlüğe girdi" olarak işlendi: CMK m. 231/5-14 hakkındaki AYM iptal kararı (30.09.2026), HMK m. 362/1-a'nın kamulaştırma bedelinin tespiti davaları yönünden iptali (20.10.2026), 7589 sayılı Kanun'un HMK m. 149 ile TMK m. 440 ve 444 değişiklikleri (31.10.2026). Dosyalar: `istinaf-temyiz-rehberi.md`, `izleyici-rehberi.md`, `ceza-mahkemeleri` ve `sulh-hukuk` profilleri, `ceza-hakim` ve `vergi-kalem` kitapçıkları.
5. `mevzuat-mcp-rehberi.md`: madde metni tek çağrıda `tr_mevzuat_madde_getir(number=…, madde_no=…)` ile çekilir (en çok 10 maddelik liste); madde ağacı yolu yedektir.
6. `yargi-mcp-rehberi.md`: Rekabet ve EPDK arşivi karar metnini de taşır; arşivin son tarama tarihi `status` çıktısından okunur.
7. `karsi-gorus-rehberi.md` ve `ictihat-ve-aym-izleyici`: içtihadı birleştirme kararları için `tr_resmi_gazete_tara` yolu eklendi.
8. `kanun-kisaltmalar.md`: bulunmayan bir kanun satırı çıkarıldı, SPK tebliğ numarası düzeltildi (II-23.3); örnek karar künyeleri yer tutucuya çevrildi (künye uydurulmaz).
9. `damga-vergisi-rehberi.md`: şirket içi onay tablosu yerine yargısal denetime uygun istisna kontrolü; `hukuk-kalem` kitapçığında harç hesabı `harc-gider-rehberi.md` ve `hesap_yargi_harci` aracına yönlendirildi.
10. `ARTHUR-MASK.md`, `ATTRIBUTION.md` ve `arthur-mask-rehberi.md`: ArthurMask'in pakete geldiği sürüm Courthouse v1.0.2 olarak düzeltildi. `KURULUM.md`: ArthurLegal MCP bağlantısı yalnız elle kurulumda eklenir (kurulum dosyası araçları kendisi getirir).

### Değişti
1. **ArthurLegal MCP 132 araç.** Hesap kartlarına faiz dökümü (`hesap_faiz`) ve işçilik alacağı (`hesap_iscilik_alacagi`: kıdem ve ihbar tazminatı, brüt ön hesap) eklendi. Tutarı ve oranı araç hesaplar; aracın tazelik satırı aynen yazılır.
2. `connector-saglik-fallback-rehberi.md`: yabancı hukukta önce ArthurLegal MCP'nin ülke önekli araçları (`uk_`, `eu_`, `de_`, `jp_`, `az_`), WebFetch yedek yol.

## [1.2.4] — 2026-10-29 — *OpenSanctions Satırı Çıkarıldı*

> **Bakım sürümü.** Sistem talimatında yalnız sürüm satırları değişti.

### Kaldırıldı
1. `connector-saglik-fallback-rehberi.md`: OpenSanctions API satırı (anahtar, ortam değişkeni, kabuk çağrısı) tablodan çıkarıldı.

## [1.2.3] — 2026-10-26 — *ÖTV Davasında Yargı Yolu; Bakım*

> **Bakım sürümü.** Sistem talimatında yalnız sürüm satırları değişti.

### Düzeltildi
1. `otv-rehberi.md`: ÖTV mahsup ve iade reddine karşı dava ilk derecede vergi mahkemesinde açılır; Danıştay temyiz aşamasıdır (bölüm başlığı "Dava hazırlığı (vergi mahkemesi)").
2. `yargi-mcp-rehberi.md` ve `yargi-arastirma` skill'i: `tr_ictihat_semantik_ara` tarih aralığının iki ucunu da alır (`date_from`, `date_to`).
3. Sistem talimatı altbilgisindeki sürüm tarihi.

## [1.2.2] — 2026-10-12 — *Madde Atfı Örneği Genel Dille*

> **Bakım sürümü.** Sistem talimatında yalnız sürüm satırları değişti.

### Değişti
1. `mevzuat-mcp-rehberi.md` bölüm 9: örnek hata belirli bir belge yerine genel bir buluş klozu üzerinden anlatılıyor; örneğe SMK m. 120'nin "tam hak talebi" şartı eklendi (6769 m. 120/1, canlı metinle teyitli).
2. Bu değişiklik günlüğündeki eski bir giriş aynı örneği artık genel dille anlatıyor.

## [1.2.1] — 2026-10-07 — *Madde Atfı Düzeltmeleri; OpenSanctions Anahtarı Çıkarıldı*

> **Yama sürümü.** 24 ve 25.09.2026'da roundtable laboratuvarında yapılan madde atfı denetiminden, 1.2.0'da hâlâ
> eksik olan düzeltmeler bu sürümle geldi. Laboratuvarın aynı denetimde önerdiği ÇED, özelge, harç, idari yargı yapısı,
> İYUK, VUK, hukuk kalemi ve idari kalem düzeltmeleri 1.2.0'da daha ayrıntılı biçimde zaten vardı; o metinler korundu.

### Güvenlik

1. `knowledge/references/connector-saglik-fallback-rehberi.md`: OpenSanctions satırındaki API anahtarı çıkarıldı;
   anahtar bir ortam değişkeninden okunur.

### Düzeltildi

1. `knowledge/references/damga-vergisi-rehberi.md`: nispi vergiye tabi kâğıtlarda yalnız bir nüsha vergilenir, maktu
   vergide her nüsha ayrı (DVK m. 5); taraflar vergi dairesine karşı müteselsilen sorumludur (DVK m. 24); beyan ve
   ödeme süresi DVK m. 22'ye göre yazıldı.
2. `knowledge/references/hmk-rehberi.md`: HMK m. 297 başlığı (hükmün kapsamı, gerekçe dâhil).
3. `knowledge/references/kanun-kisaltmalar.md`: 4628 sayılı Kanun hâlâ yürürlükte; depolama eklemesi 7417 sayılı
   Kanunla (7257 değil); KGK dayanağı 660 sayılı KHK (6537 değil); 7406 numarasında kanun bulunamadı, işaretlendi.
4. `knowledge/skills/ceza-hakim__skills.md`: HAGB şartları CMK m. 231/5-6.
5. `knowledge/skills/hukuk-hakim__skills.md`: çekişmeli vakıa HMK m. 187, ispat yükü m. 190, uyuşmazlık noktalarının
   tespiti m. 140/1.

## [1.2.0] — 2026-10-06 — *Adliye Dalgası: İstinaf, Ortak Araştırma ve Karar Yayımı; Mahkeme Profilleri ve İzleyiciler*

> **Özellik sürümü.** 8 plugin 12'ye, 28 skill 56'ya çıktı. Mahkeme türüne göre 10 profil, 7 izleyici ve 11 yeni
> referans eklendi. Paket ArthurLegal Windows kurulumunun modül ekranında Courthouse seçilerek tek dosyadan kurulur
> (Setup 2.5.0). Metne giren her kanun maddesi resmî metinden çekildi ve başlık ve içerikle karşılaştırıldı.

### Eklendi

1. Dört yeni plugin (14 skill):
   - `istinaf-hakim`: `hukuk-on-inceleme`, `hukuk-esas-karar`, `ceza-istinaf-inceleme`, `idari-istinaf`.
   - `istinaf-kalem`: `dosya-kabul-kontrol`, `geri-cevirme`, `karar-sonrasi-islemler`.
   - `yargi-arastirma`: `ictihat-dogrulama`, `karsi-gorus-taramasi`, `emsal-tarama`, `aym-aihm-standart-kontrolu`.
   - `karar-yayim`: `anonimlestirme`, `sade-dil-ozeti`, `karar-kunye-ozeti`.
2. Mevcut sekiz plugin'e 14 skill:
   - `hukuk-hakim`: `ara-karar`, `bilirkisi-raporu-denetimi`, `dava-sarti-kontrolu`.
   - `hukuk-kalem`: `durusma-tutanagi`, `istinaf-gonderme-kontrol`, `kesinlesme-serhi`.
   - `ceza-hakim`: `tutukluluk-incelemesi`, `gerekce-denetimi`.
   - `ceza-kalem`: `durusma-tutanagi`, `kanun-yolu-gonderme`.
   - `idari-hakim`: `ara-karar-bilgi-belge`. `idari-kalem`: `kanun-yolu-gonderme`.
   - `vergi-hakim`: `vergi-ceza-degerlendirme`. `vergi-kalem`: `dosya-tekemmul`.
3. `knowledge/profiles/`: 10 mahkeme türü profili (asliye hukuk, asliye ticaret, iş, aile, tüketici, sulh hukuk,
   icra hukuk, asliye ve ağır ceza, sulh ceza hâkimliği, idare ve vergi mahkemeleri). Her profil görev ve yetkiyi,
   usul akışını, kritik süreleri, sık usul risklerini, kalem iş akışını ve veri hassasiyetini taşır. Talimat,
   `mahkeme-profili.md`'deki mahkeme türüne göre ilgili profili okur; tür belli değilse sorar.
4. `knowledge/agents/`: 7 izleyici (`durusma-hazirlik`, `tutukluluk-inceleme-izleyici`,
   `kanun-yolu-kesinlesme-izleyici`, `bilirkisi-rapor-izleyici`, `mevzuat-degisiklik-izleyici`,
   `ictihat-ve-aym-izleyici`, `makul-sure-izleyici`). Tetik ifadeleri talimattaki tablodadır. Girdi, kullanıcının verdiği
   ya da kalemin UYAP'tan dışa aktardığı listedir; liste yoksa izleyici liste uydurmaz, UYARI satırı yazar.
5. 11 yeni referans: `arabuluculuk-dava-sarti-rehberi`, `gerekceli-karar-hakki-rehberi`, `ictihat-dogrulama-rehberi`,
   `istinaf-temyiz-rehberi`, `izleyici-rehberi`, `karar-anonimlestirme-rehberi`, `karsi-gorus-rehberi`,
   `makul-sure-rehberi`, `sade-dil-rehberi`, `sure-ve-adli-tatil-rehberi`, `yargida-yapay-zeka-rehberi`.
6. Kurulum: ArthurLegal Windows kurulumunda (Setup 2.5.0) modül ekranından Courthouse seçilir. Paket, araştırma
   bağlantısı, ArthurLegal Tapu ve ArthurMask tek dosyadan kurulur; masaüstüne Courthouse, Tapu ve ArthurMask simgeleri
   gelir. `KURULUM.md` önce bu yolu anlatır; elle kurulum ikinci yol olarak duruyor.

### Değişti

1. `SYSTEM_PROMPT.md`: 12 plugin haritası ve komut listesi; "Mahkeme türü profilleri" ve "İzleyiciler" bölümleri;
   içtihat künyesi doğrulaması (künye araçla bulunmadan yazılmaz); süre haritası resmî metinden yeniden çekilen
   maddelerle. Tapu bileşeni kurulu değilse parsel bilgisi üretilmez, UYARI satırı yazılır.
2. `README.md` baştan yazıldı: en üstte indirme düğmesi, resimli kurulum adımları ve paketin Türkçe anlatımı.
   `KURULUM.md`, `VERSION.md`: 12 plugin mimarisi, komut haritası, Windows kurulumu, 1.1.1'den geçiş notları.
3. Mevcut sekiz plugin dosyasında başlıktaki skill sayısı, İçindekiler ve alt not yeni skill'lere göre güncellendi.
   Yeni İçindekiler satırlarında mülga maddeyi içine alan aralıklar açık liste olarak yazıldı: CMK m. 291, 293, 296,
   297 (m. 295 mülga); İYUK m. 45, 46, 48 (m. 47 mülga).
4. Dört referans mahkeme bakışıyla ve çekilen metne göre baştan yazıldı: `cmk-rehberi`, `vuk-rehberi`, `ced-rehberi`,
   `gib-ozelge-rehberi`. Avukat ya da şirket bakışlı cümleler tarafsız dile çevrildi: `iyuk-rehberi`, `hmk-rehberi`,
   `tapu-kadastro-rehberi`, `arthur-mask-rehberi`. Beş dosyadaki BOM kaldırıldı.
5. `izleyici-rehberi.md` "Girdi" ve beş izleyici: girdi, kullanıcının verdiği ya da kalemin UYAP'tan dışa aktardığı
   liste; liste yoksa uydurulmaz, UYARI satırı yazılır. İzleyici UYAP'a bağlanmaz.
6. UYAP'taki kayda bakılması gereken UYARI satırı, "UYAP'ta dosyadan" yerine UYAP'ın resmî giriş yollarını sayar:
   "UYAP'taki kendi ekranınız (adliyede UYAP; dışarıda VPN ile vpn.uyap.gov.tr ya da UYAP Mobil)". Girişler, kimin için
   oldukları ve kaynakları `uyap-rehberi.md`'de: adliye ağındaki UYAP, e-imzalı VPN, UYAP Mobil; şifre işlemleri
   https://sifre.uyap.gov.tr. Kurum Portal ve öteki portallar hâkim, savcı ve kalem için değildir.

### Düzeltildi

1. `idari-kalem` › `dosya-tekemmul`: cevap süresi ve uzatması İYUK m. 16/1'e bağlanmıştı; doğrusu m. 16/3. m. 16/5
   işlem dosyasının gönderilmesine ilişkindir.
2. `vergi-hakim` › `vergi-karar`: "VUK m. 29-30" yerine m. 29, 30 ve mükerrer m. 30 (idarece tarh ayrı maddededir).
3. `vergi-hakim` › `tarhiyat-degerlendirme`: idarece tarh mükerrer m. 30'dadır; süresinde verilmeyen beyanname re'sen
   tarh sebebidir (m. 30/2-1).
4. `idari-hakim` › `ivedi-yargilama`: İYUK m. 20/A/1 listesi kanundaki gibi yazıldı. "Doğal kaynak/maden" listede
   yoktu; ihale işlemleri ve 6306 s.K. uyarınca alınan Cumhurbaşkanı kararları eksikti.
5. `idari-hakim` › `ehliyet-husumet`: İYUK m. 11'deki üst makama başvuru isteğe bağlıdır; idari merci tecavüzü
   (m. 15/1-e) özel kanunda zorunlu idari başvuru öngörülen ayrı bir hâldir.
6. `hukuk-kalem` › `tebligat`: Tebligat K. m. 21/2'nin şartı ve sonucu düzeltildi; adres kayıt sistemindeki adrese
   çıkarma m. 10/2'ye bağlandı.
7. `hukuk-kalem` › `harc-hesabi`: "HMK m. 150 muhtıra" yerine Harçlar K. m. 32 ve 30 ile HMK m. 150/4-5.
8. `ceza-hakim` › `hukum-taslagi`: masumiyet karinesi fıkrasıyla yazıldı (AY m. 38/4, AİHS m. 6/2).
9. `SYSTEM_PROMPT.md` süre haritası: İYUK m. 20/A satırı metne göre yazıldı (nihai karara karşı tebliğden itibaren
   15 gün içinde temyiz). 1.1.1'de yalnız "doğrudan Danıştay" yazıyordu; süre ve kanun yolu türü eksikti.
10. `idari-hakim` › `ivedi-yargilama` ve `idari-kalem` › `idari-tebligat`: aynı düzeltme. İvedi yargılamada istinaf yok
    (İYUK m. 45/8); nihai karara tebliğden itibaren 15 gün içinde temyiz (m. 20/A/2-g). İvedi yargılama yalnız ÇED'e
    özgü değildir (m. 20/A/1).
11. `iyuk-rehberi`: dava açma süresi Danıştay ve idare mahkemesinde 60, vergi mahkemesinde 30 gün (m. 7); 7331 s.K.
    notu m. 7'den kaldırıldı (değişiklik m. 11/2'dedir). Üst makama başvuruda süre kaldığı yerden işler (m. 11/1, 11/3).
    m. 20/A kapsamı 20/A/1'e göre yazıldı; 1.1.1'deki "kamu ihale Danıştay (m. 24)" ifadesinin ne İYUK m. 20/A ve 24'te
    ne Danıştay K. m. 24'te karşılığı var, kaldırıldı. İvedi yargılamada kanun yolu 10. maddedeki gibi, temyiz üzerine
    verilen karar kesin (m. 20/A/2-i). Dilekçe reddi m. 15/1-d (inceleme m. 14/3, tekrarında m. 15/5); "süre durmaz"
    yerine m. 15/1-a ve m. 9/1. Genel yetki işlemi yapan idari merciin bulunduğu yer (m. 32, 32/2). Kanun yararına temyiz
    m. 51 (m. 54 mülga). Yargılama gideri m. 31. Israr kararı m. 50/3 ve 50/5. Danıştay K. m. 24/1 (m. 30 mülga).
12. `idari-yargi-yapisi-rehberi`: idare mahkemesinde dava açma süresi 30 değil 60 gün (vergi mahkemesinde 30); Danıştay
    K. m. 24/1; İDDK ve VDDK görevi Danıştay K. m. 38 ve İYUK m. 50/3, 50/5'e göre.
13. `vuk-rehberi`: pişmanlık ve ıslah m. 371 (1.1.1'de m. 376); izahat (özelge) m. 413 (1.1.1'de "m. 369 mukteza";
    m. 369 yanılma ve görüş değişikliğidir); m. 376 cezada indirimdir. Kaçakçılık cezaları m. 359 fıkralarına göre
    (1.1.1'de tek aralık "3-5 yıl"); kovuşturma şartı m. 367. İnceleme süreleri m. 140/6'ya göre. "Beyan (m. 116 vd.)"
    kaldırıldı (m. 116 vergi hatasıdır); TCK m. 281 ile saklama süresinin uzadığı iddiası kaldırıldı, saklama 5 yıl
    (m. 253).
14. `gib-ozelge-rehberi`: özelge dayanağı m. 413 (iki yerde m. 369 yazıyordu). Doğrulanmamış ortalama süre, tebliğ
    numarası ve "30 gün" dava süresi kaldırıldı; süre İYUK m. 7'ye göre.
15. `ced-rehberi`: ivedi yargılamada kanun yolu m. 20/A/2'ye göre. Çekilemeyen 2872 s.K. madde numaraları ve Danıştay
    daire eşlemesi kaldırıldı; hüküm numarasız anılıp UYARI satırı bırakıldı.
16. `cmk-rehberi`: m. 104, 148/3-4, 216, 253/19, 254, 255 ve hukuka aykırılık tanımı (m. 288/2) metne göre; "m. 141-144"
    yerine m. 141, 142; 7499 s.K. için metindeki kabul tarihi. Doğrulanmamış Yargıtay daire tablosu ve örnek künye
    kaldırıldı. "CGK kararları bağlayıcıdır" yerine: direnme üzerine verilen CGK kararına direnilemez (CMK m. 307/4);
    bağlayıcı olan içtihadı birleştirme kararlarıdır (2797 s.K. m. 45).
17. `harc-gider-rehberi`: eksik harcın dayanağı Harçlar K. m. 30 ve 32 (HMK m. 150 değil); HMK m. 150/4-5 ayrıca yazıldı;
    "haksız çıkan taraf" yerine "aleyhine hüküm verilen taraf" (HMK m. 326/1).
18. `vergi-yargisi-rehberi`: VUK m. 29, 30 ve mükerrer m. 30.
19. `yurutmenin-durdurulmasi-rehberi`: itiraz mercii ve 7 günlük süre İYUK m. 27/7'ye göre; ivedi yargılamada ve merkezî
    sınav davalarında itiraz yolu yok (m. 20/A/2-e, 20/B/1-d).
20. `yargi-mcp-rehberi`: karar numarasıyla aramada boşluklu biçim (`"2024 4785"`); eğik çizgili arama hata veriyor.
    Gerçek görünümlü örnek künyeler yer tutucuya çevrildi.

## [1.1.1] — 2026-09-27 — *Canlı Veri Uyarısı: Çekilemeyen Bilgi Açıkça Yazılır*

> **Yama sürümü.** Yalnız talimat ve etiket metni değişti; araçlar, skill sayıları ve kaynaklar aynı.

### Değişti

1. `SYSTEM_PROMPT.md` kural 3: Canlı veri uyarısı. Bir hukuki bilgi kural setindeki yolla (araç ya da tanımlı yedek yol) çekilemediyse çıktı artık köşeli ayraçlı etiket yerine açıkça `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` yazar. Bağlantı, aracın döndürdüğü adres ya da sistem talimatındaki tablodan resmî giriş sayfasıdır; uydurulmaz. Eski etiketler (`[model bilgisi — doğrulayın]`, `[doğrulayın]`, `[UYAP/Lexpera — manuel doğrulayın]` ve İngilizce skill'lerdeki `[verify]` türevleri) çıktıda bu satıra döner. Resmî teyit bağlantıları tablosu eklendi.
2. `knowledge/` altındaki eski Türkçe etiketler uyarı satırına çevrildi.

## [1.1.0] — 2026-09-23 — *Tapu: TKGM Parsel Sorgu'dan Canlı Parsel; Araç Haritası Canlı Uçla Eşitlendi*

> **Özellik sürümü.** ArthurLegal MCP artık tapu-kadastro araçlarını (`tkgm_`, 17 araç) taşır: kullanıcı sohbette
> il, ilçe, mahalle ile ada/parsel, bir koordinat ya da yer adı söyler; parsel TKGM Parsel Sorgu'nun herkese açık
> verisinden canlı gelir, dosya indirme adımı yoktur. Türkiye backend'inin adı `arthur-tr-hukuk-mcp` oldu (eski
> ArthurLegalTR), sürümü 0.5.0. Uç 121 araç, 16 backend.

### Eklendi

1. `knowledge/references/tapu-kadastro-rehberi.md`: canlı parsel akışı, sohbet başına onay kartı, claude.ai'de `tkgm_`
   önekli ve Claude Desktop'ta öneksiz araç adları, hız sınırı (dakikada en çok 30 istek), disiplin ve atıf kalıbı.
2. `SYSTEM_PROMPT.md`: "Knowledge'da olmayan bilgi" listesine taşınmaz/parsel satırı (`tkgm_`).

### Değişti

1. `mevzuat-mcp-rehberi.md`, `yargi-mcp-rehberi.md`: araç adları ve örnek çağrı parametreleri 23.09.2026'da
   Türkiye 0.5.0'ın canlı şemasıyla karşılaştırıldı.

### Düzeltildi

1. `yargi-mcp-rehberi.md`: EPDK örneğindeki `category` kuruma özel süzgeçtir, `params={"category": …}` içinde verilir.
2. Önceki sürümdeki ad değişikliği bazı notlarda "(arthur-tr-hukuk-mcp, eski adı arthur-tr-hukuk-mcp)" yazdırmıştı;
   doğrusu "eski adı ArthurLegalTR".
3. `gib-ozelge-rehberi.md`, `otv-rehberi.md`: GİB aramasında `phrase` diye süzgeç yoktur; arama metni gitmiyor,
   sonuç süzülmeden dönüyordu. Örnekler `query` ile yazıldı.

---

## [1.0.5] — 2026-09-22 — *Madde Doğrulama Kapısı; Yanlış Madde Atıfları Düzeltildi*

> **Düzeltme sürümü.** Belge gövdesinde bir buluş hakkı işverene bağlanıp "SMK m. 120" diye atıf yapılabiliyordu. SMK m. 120
> "Çalışanın önalım hakkı"dır: işveren iflas eder ve iflas idaresi, işverenin tam hak talebinde bulunduğu buluşu işletmeden
> ayrı devretmek isterse hak çalışanındır.
> Kök neden: belge gövdesine yazılan madde numaraları atıf disiplininin dışında kalıyordu, bir maddeyi okumak iki çağrı ve
> büyük bir madde ağacı gerektiriyordu ve bilgi dosyalarındaki bazı madde haritaları yanlıştı. Talimat metni değişti.

### Değişti

1. `SYSTEM_PROMPT.md` (Üretim ilkeleri): **madde doğrulama kapısı.** Not, sözleşme, protokol, dilekçe veya dosya gövdesinde geçen her
   kanun maddesi bu sohbette çekilmiş olmalı; maddeye yüklenen içerik (hakkın sahibi, şart, süre, sonuç) başlık ve metinle
   örtüşmeli; çekilemeyen madde gövdeye numarasıyla yazılmaz. İnceleme notunda "Madde kontrolü:" cümlesi. Doğrulama çağrıları
   "en az çağrı" kuralına tabi değildir; Bedesten hız kuralı bir tempo kuralıdır, doğrulanacak madde sayısına sınır değildir.
2. `knowledge/references/mevzuat-mcp-rehberi.md`: bölüm 9 (madde doğrulama kapısı); tek çağrılı madde okuma
   (`tr_mevzuat_madde_getir(number="6769", madde_no="120")`, araç şemasında görünüyorsa; görünmüyorsa ağaç yolu);
   `tr_mevzuat_icinde_ara` madde numarasıyla madde bulma yolu değildir.

### Düzeltildi

1. Bilgi dosyalarında resmî güncel metinle (Bedesten, 21.09.2026) karşılaştırılıp bağımsız ikinci denetimden geçen **67 yanlış madde atfı** düzeltildi (kritik 15, yüksek 20, orta 21, düşük 11). Örnekler: "CMK m.130 dosya erişimi" → m.153 (müdafiin dosyayı inceleme yetkisi); "TTK m.222 ticari defterler" → HMK m.222; HMK m.119/2 istisna bentleri; HMK m.269 ile 278 bilirkişi madde haritası; TTK m.5/A zorunlu arabuluculuk kapsamı (7445 s.K.).
2. `smk-rehberi.md` (Law Firm, Corporate): m. 5/1 ve m. 6 bentleri, m. 29 ve 30 ile 149 ile 151 (ceza m. 30'dadır), m. 156,
   m. 101 (koruma süresi), m. 18 ve 20 itiraz süreleri resmî metne göre düzeltildi; **Çalışan buluşları (SMK m. 113 ile 122)**
   bölümü eklendi. `ip-advisory.md`: m. 115 ile 118 faydalı model değil çalışan buluşu hükümleridir.

### Bilinen açık

- İdari yargı ve vergi dosya gruplarındaki 130 bulgu ikinci denetimden geçmediği için uygulanmadı; fikri mülkiyet ve ticaret,
  avukatlık ve büro, iş hukuku ve KVKK grupları henüz denetlenmedi. Madde doğrulama kapısı bu dosyalardaki numaraları da
  çekmeden kullanmayı yasaklar.

### Yükleme

`SYSTEM_PROMPT.md` yeniden yapıştırılır. Project knowledge'da şu dosyalar yenilenir: `knowledge/references/bilirkisilik-rehberi.md`, `knowledge/references/ced-rehberi.md`, `knowledge/references/cmk-rehberi.md`, `knowledge/references/hakimlik-etigi-rehberi.md`, `knowledge/references/hmk-rehberi.md`, `knowledge/references/mevzuat-mcp-rehberi.md`, `knowledge/references/tebligat-7201-rehberi.md`, `knowledge/references/uyap-rehberi.md`, `knowledge/skills/ceza-hakim__skills.md`, `knowledge/skills/ceza-kalem__skills.md`, `knowledge/skills/hukuk-hakim__skills.md`, `knowledge/skills/hukuk-kalem__skills.md`.

---

## [1.0.4] — 2026-09-20 — *İçtihat tarih süzgeci düzeltildi; araştırma rehberleri yenilendi*

> **Düzeltme sürümü.** Bedesten tek taraflı tarih aralığını sessizce yok sayıyordu: yalnız `date_from` verilen içtihat araması
> süzgeçsiz dönüyordu (`+"işe iade"` için 1.048 yerine 52.993 karar) ve hiçbir uyarı gelmiyordu. Türkiye backend'i (ArthurLegalTR)
> 0.4.0 eksik ucu dolduruyor. Talimat metni yalnız sürüm etiketinde değişti. `status` çıktısında `backend_status.tr.version`
> 0.4.0 veya üstü olmalıdır.

### Düzeltildi

- `knowledge/references/yargi-mcp-rehberi.md`: bölüm 3 tarih kuralı (tarih süzgeci verildiğinde dönen kararların tarihine bakılır),
  bölüm 4 yerel arşivin kurum bazında gerçek kapsamı (BDDK, BTK, KVKK, SPK, Sigorta Tahkim'de karar metni; Rekabet'te yalnız
  başlık, metin araması canlı tarafta). Önceki sürümlerle "şu tarihten sonraki kararlar" diye daraltılmış araştırmalar bu gözle
  yeniden değerlendirilmelidir.
- `knowledge/references/mevzuat-mcp-rehberi.md`: `tr_mevzuat_ara` sayfa boyu en çok 20 (50 değil), RG tarih aralığı aynı kusurdan
  düzeltildi, sorgusuz listeleme.

### Eklendi

- `mevzuat-mcp-rehberi.md` bölüm 4: `konu` ön elemesi (`enerji`, `rekabet`, `vergi`, `icra`) ve ölçülmüş sınırları. Sunucuda koşan
  yerel bir modeldir; sorgu üçüncü tarafa gitmez. Kapsam garantisi değildir: yayım teyidinde, süre hesabında ve "düzenleme yok"
  sonucunda kullanılmaz.

### Yükleme

Project knowledge'da şu iki dosyayı yenileyin: `knowledge/references/mevzuat-mcp-rehberi.md`, `knowledge/references/yargi-mcp-rehberi.md`.

---

## [1.0.3] — 2026-09-17 — *Ceza muhakemesi ve amme alacağı süreleri yürürlükteki metne göre düzeltildi*

> **Düzeltme sürümü.** Bilgi dosyalarındaki bazı süreler, değişiklik kanunlarından önceki metne göreydi. Her süre 17.09.2026'da mevzuat.gov.tr'deki yürürlükteki metinle karşılaştırıldı. Talimat metni ve plugin yapısı değişmedi.

### Düzeltildi

| Hüküm | Eski bilgi | Yürürlükteki metin | Değiştiren |
|---|---|---|---|
| CMK m. 273/1 istinaf | 7 gün, tefhim veya tebliğden | **İki hafta**, hükmün gerekçesiyle birlikte tebliğinden | 7499 s.K. (RG 12.03.2024) |
| CMK m. 291/1 temyiz | 15 gün, tefhim veya tebliğden | **İki hafta**, hükmün gerekçesiyle birlikte tebliğinden | 7499 s.K. |
| CMK m. 268/1 itiraz | 7 gün | **İki hafta**, öğrenmeden | 7499 s.K. |
| CMK m. 173/1 KYOK'a itiraz | 15 gün | **İki hafta**, tebliğden | 7499 s.K. |
| 6183 m. 58 ödeme emrine itiraz | 7 gün | **15 gün**, tebliğden | 7061 s.K. (yürürlük 01.01.2018) |

- `knowledge/references/cmk-rehberi.md`: işlem ve süre tabloları, "tipik hatalar". "İstinaf süresini 2 hafta sanmak" uyarısı tersine çevrildi.
- `knowledge/references/sulh-ceza-hakimligi-rehberi.md`: itiraz süresi; itiraz mercii, tutuklama ve adli kontrol kararlarında asliye ceza mahkemesi hâkimi istisnasıyla (m. 268/3-b, 7331 s.K.).
- `knowledge/skills/ceza-kalem__skills.md`: tebligatla başlayan kanun yolu süreleri.
- `knowledge/references/vergi-yargisi-rehberi.md` ve `knowledge/skills/vergi-hakim__skills.md`: ödeme emrine itiraz süresi. Haksız itiraza zam öngören fıkra AYM'nin 21.04.2022 tarihli, E.2021/119, K.2022/48 sayılı kararıyla iptal edildiği için "zam riski" notu kaldırıldı.

### Yükleme

Project knowledge'da yukarıdaki beş dosyayı yenileyin. `SYSTEM_PROMPT.md` yalnız sürüm etiketinde değişti; yeniden yapıştırmak zorunlu değil.

---

## [1.0.2] — 2026-09-13 — *ArthurMask: dosya belgeleri bilgisayardan çıkmadan maskelenir*

> Dava, soruşturma ve kovuşturma dosyalarındaki belgeler Claude'a verilmeden önce kullanıcının kendi Windows bilgisayarında maskelenebilir. Yerel program **ArthurMask 1.0.0**, ArthurLegal GitHub'daki [`arthur-mask` sürümüne](https://github.com/beerbottle90/ArthurLegal/releases/tag/arthur-mask) kurulum dosyası olarak eklendi (`ArthurMask-Kurulum.exe`). Yalnız **Claude Desktop (Windows)** ile çalışır; claude.ai web ve mobilde çalışmaz. Önceki sürümlerde "sonraki hatta gelecek" denen veri maskeleme katmanı budur.

### Eklendi

- **`SYSTEM_PROMPT.md` — ArthurMask bölümü:** `arthur_mask_*` araçlarının kullanımı (belge `arthur_mask_belge_getir` ile çekilir, etiketler harfi harfine korunur, gerçek değer tahmin edilmez, etiket araştırma sorgusuna konmaz, revizyon `arthur_mask_belgeyi_revize_et`, yeni belge `arthur_mask_teslim` ile UDF/Word). Sohbete soruşturma veya kovuşturma dosyasından tanımlanabilir kişisel veri yapıştırılırsa sohbet başına en çok bir kez, işi durdurmayan kısa hatırlatma.
- **`knowledge/references/arthur-mask-rehberi.md`** (referans 23 → 24): kurulum, günlük akış, kırmızı hat, çıkış kapısı ve sızıntı denetimi, kurtarma anahtarı, sorun giderme, sınırlar, araç kuralları.
- **`ARTHUR-MASK.md`:** hâkim ve kalem personeline yönelik adım adım rehber ve SSS (gizlilik veya kısıtlama kararı olan dosyalar dâhil).
- **`KURULUM.md`:** ArthurMask adımı, SSS ve güncelleme notları.
- **`ATTRIBUTION.md`:** ArthurMask kurulum dosyasındaki üçüncü taraf açık kaynak bileşenler.

### Değişti

- Sistem talimatının sürüm başlığı 1.0.2'ye çekildi (önceki paket başlıkta hâlâ 1.0.0 yazıyordu); "maskeleme katmanı sonraki hatta" notları kaldırıldı.
- `VERSION.md` lisans satırı paketin gerçek lisansıyla (Proprietary, Non-Commercial) eşitlendi.

### Sınırlar

- Takma adlandırma anonim hâle getirme değildir; tespit olasılığa dayalıdır. Tarihler ve tutarlar bilinçli olarak maskelenmez; resim, el yazısı, imza, kaşe ve QR kod kapsam dışıdır.
- Maskeleme; KVKK yükümlülüklerinin, soruşturma ve kovuşturma dosyalarına ilişkin gizlilik kurallarının, gizlilik veya kısıtlama kararlarının ve kurumun bilgi güvenliği kurallarının yerine geçmez.

### Yükleme

`SYSTEM_PROMPT.md` yeniden yapıştırılır; `arthur-mask-rehberi.md` Project knowledge'a eklenir. ArthurMask için `KURULUM.md`; Project Claude Desktop'tan açılır.

---

## [1.0.1] — 2026-09-06 — *Türk hukuku ArthurLegal MCP'ye (`tr_`) taşındı*

> Yargı ve mevzuat araçları artık `arthurlegal-mcp.fly.dev/mcp` üzerinden `tr_` önekiyle gelir (auth yok). `yargi-mcp-rehberi.md` ve `mevzuat-mcp-rehberi.md` baştan yazıldı; tüm referanslardaki çağrı örnekleri ve atıf etiketleri (`[ArthurLegal TR — …]`) yeni araçlara çevrildi. KİK, Sayıştay ve AİHM bu connector'da yoktur; isteğe bağlı TR Legal MCP ile kullanılır. Kurulum ve README güncellendi.

---

## [1.0.0] — 2026-06-28 — *ArthurLegal Courthouse — İlk Sürüm (Yargı Mensubu Asistanı)*

> **8/8 plugin kurulu** (her biri 2-5 skill — toplam 28 skill) ve **22 referansın tamamı yargısal/tarafsız çerçevededir** (müşteri-spesifik içerik temizlendi).

### Konum (diğer ArthurLegal paketlerinden farkı)

ArthurLegal Corporate / Law-Firm paketleri **taraf vekili / in-house** (savunucu) perspektifindedir. **Courthouse bunu ters çevirir:** hedef kitle **mahkeme hâkimleri + mahkeme kalem memurluklarıdır**; perspektif **yargısal ve tarafsızdır**.

- **Tarafsızlık + bağımsızlık** (AY m. 138 — kanun + vicdan); "kazanan taraf" yok, iki taraf dengeli analiz edilir.
- **Sıfır-halüsinasyon atıf:** Karara girecek bir dayanak uydurulamaz; her atıf TR Legal MCP'den **verbatim**. Advocacy kullanımından daha katı.
- **"Taslak — hâkim / heyet onayı şart":** Asistan asla karar vermez; gerekçe ve usulü **yapılandırır** (decision-support).

### Eklendi

**Mimari — 4 dal × 2 rol = 8 plugin matrisi (TR adlandırma):**

| Dal | Hâkim | Kalem |
|---|---|---|
| Hukuk (HMK) | `hukuk-hakim` ✅ | `hukuk-kalem` ✅ |
| Ceza (CMK) | `ceza-hakim` ✅ | `ceza-kalem` ✅ |
| İdari (İYUK) | `idari-hakim` ✅ | `idari-kalem` ✅ |
| Vergi (VUK+İYUK) | `vergi-hakim` ✅ | `vergi-kalem` ✅ |

**Spine:**
- `SYSTEM_PROMPT.md` — yargısal/tarafsız reframe + 8-plugin haritası + sıfır-halüsinasyon atıf disiplini + hâkimlik etiği sınırları.
- `knowledge/mahkeme-profili.md` — mahkeme profil şablonu ([DOLDUR]).

**Skill kitapçıkları (8 plugin · 28 skill):**
- `hukuk-hakim` (gerekceli-karar · on-inceleme · delil-degerlendirme · **ihtiyati-tedbir**) — kalıp/şablon
- `hukuk-kalem` (tensip-zapti · tebligat · harc-hesabi)
- `ceza-hakim` (hukum-taslagi · iddianame-degerlendirme · tutuklama-degerlendirme · **hagb-degerlendirme** · **uzlastirma-denetimi**)
- `ceza-kalem` (muzekkere · ceza-tebligat · infaz-evraki)
- `idari-hakim` (idari-karar · yurutmenin-durdurulmasi · ehliyet-husumet · **ivedi-yargilama**)
- `idari-kalem` (dosya-tekemmul · idari-tebligat · **karar-uygulama-takip**)
- `vergi-hakim` (vergi-karar · tarhiyat-degerlendirme · **odeme-emri-itiraz**)
- `vergi-kalem` (vergi-tebligat · vergi-sure-takip · **karar-uygulama-iade**)

**Yeni mahkeme-tarafı referanslar (7):**
`gerekce-yazim-rehberi`, `hakimlik-etigi-rehberi`, `tebligat-7201-rehberi`, `harc-gider-rehberi`, `sulh-ceza-hakimligi-rehberi`, `yurutmenin-durdurulmasi-rehberi`, `vergi-yargisi-rehberi`.

**Ek referans:** `connector-saglik-fallback-rehberi` — dış API/WebFetch jurisdiction connector'larının canlı sağlık durumu + çalışan fallback'leri (2026-06-28 testi). OpenSanctions key gömülü.

**Paylaşılan referanslar (Law-Firm iskeletinden devralındı, 15 dosya):**
`kanun-kisaltmalar`, `mevzuat-mcp-rehberi`, `yargi-mcp-rehberi`, `hmk-rehberi`, `cmk-rehberi`, `iyuk-rehberi`, `idari-yargi-yapisi-rehberi`, `vuk-rehberi`, `gib-ozelge-rehberi`, `otv-rehberi`, `damga-vergisi-rehberi`, `uyap-rehberi`, `bilirkisilik-rehberi`, `kep-etebligat-rehberi`, `ced-rehberi`.

### Yargısal reframe (tamamlandı)

Devralınan 15 paylaşılan referans yargısal/tarafsız çerçeveye uyarlandı; taraf-vekili dili ve **müşteri-spesifik içerik** tamamen temizlendi:
- **Tam yeniden yazım (mahkeme bakışı):** `uyap-rehberi`, `bilirkisilik-rehberi`, `kep-etebligat-rehberi`.
- **Bölüm reframe + müşteri içeriği temizliği:** `hmk`, `idari-yargi-yapisi`, `yargi-mcp`, `kanun-kisaltmalar`, `damga-vergisi`, `otv`, `ced`, `gib-ozelge`, `cmk`.
- Kırık iç linkler (var olmayan dosyalara) düzeltildi.

### Yapılacaklar (sonraki iterasyonlar)

- [ ] Skill derinleştirme (devam): kanun yolu inceleme (istinaf/temyiz), ceza infaz hesabı, hukuk islah, idari tam yargı tazminat hesabı.
- [ ] Karşılaştırmalı hukuk referansları (CourtListener/OpenCaseLaw.ch) gerektiğinde.
- [ ] (v1.4.0 hattı) Veri maskeleme katmanı — dosyalardaki yoğun kişisel/özel nitelikli veri için.

### Atıf

- **Author:** Claude (Anthropic, Opus 4.8 — `claude-opus-4-8`)
- **Designer:** Ertuğ Demir
- **Knowledge base:** Anthropic [claude-for-legal](https://github.com/anthropics/claude-for-legal) (Apache 2.0)
