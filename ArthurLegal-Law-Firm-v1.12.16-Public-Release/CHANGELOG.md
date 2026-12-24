# Değişiklik Günlüğü

[Keep a Changelog](https://keepachangelog.com/tr-TR/1.1.0/) formatına uygundur.
Semver: [Semantic Versioning 2.0](https://semver.org/lang/tr/).

---

## [1.12.16] · 2026-12-24 · *Birleşik Krallık Mevzuatı ve İçtihadı*

> **İçerik sürümü.** Sistem talimatı değişti (bölüm 6 ve 8); elle kurulumda yeniden yapıştırın. Bir rehber eklendi, bilgi dosyaları değişti.

### Eklendi
1. **Birleşik Krallık hukuku araçla.** Arthur MCP'nin `uk_` araçları (5): legislation.gov.uk'ta metin araması ve resmî madde metni, metne işlenmemiş değişikliklerin listesi; Supreme Court, Employment Appeal Tribunal ve Upper Tribunal kararları tam metin. Court of Appeal ve High Court kararları araçta yoktur: resmî arama bağlantısı ve UYARI satırı yazılır, "içtihat kısmen kontrol edildi" denir.
2. **Rehber ve skill.** `uk-legislation-mcp-rehberi.md` ve `/legal-research:uk-hukuku`; ticari, şirketler, iş, veri koruma, fikri mülkiyet, uyuşmazlık ve regülasyon skill'lerinde İngiliz hukuku soruları `uk_` araçlarına yönlenir.

Değişen dosyalar: `ATTRIBUTION.md`, `INSTALLATION.md`, `KURULUM.md`, `README.md`, `SYSTEM_PROMPT.md`, `VERSION.md`; `knowledge/` altında 16 dosya.

## [1.12.15] · 2026-12-18 · *Araştırma Disiplini; Kaynağı Kalmayan Ülkeler*

> **Bakım sürümü.** Sistem talimatı değişti (bölüm 4 madde 3, 4, 9, 10, 11, 12; bölüm 6 ve 8); elle kurulumda yeniden yapıştırın. Bilgi dosyaları değişti, bir kısmı silindi.

### Düzeltildi
1. **Araştırma disiplini.** Bölüm 4'teki madde, künye, içtihat ve hazırlık kapıları 1.12.13'teki ayrıntılı metnine döndü ("istisnasız" vurgusu dahil); madde 11'in (g) ve (h) bentleri korundu. 1.12.14'ün sadeleştirilmiş metni araştırma disiplini sınavında iki koşuda 6/10 ve 5/10 aldı, eski metin aynı sunucu ve modelle 8/10, bu sürümün metni 9/10 ve 6/10.

### Değişti
2. **Kaynağı kalmayan yargı çevreleri.** Arthur'da kaynağı kalmayan 19 yargı çevresinin (AB, Birleşik Krallık, Azerbaycan, İspanya, Finlandiya, İrlanda, Japonya, Polonya, Çekya, Orta Asya, İsrail, BAE, Gürcistan, Romanya, Ukrayna, Yunanistan, Rusya, Çin, Sırbistan) rehberleri ve `MCP-ROADMAP.md` çıktı. Bu ülkeler sorulursa metni kullanıcı verir; metin yoksa UYARI satırı yazılır, hafızadan cevap verilmez.

Değişen dosyalar: `ATTRIBUTION.md`, `INSTALLATION.md`, `KURULUM.md`, `README.md`, `SYSTEM_PROMPT.md`, `VERSION.md`; `knowledge/` altında 31 dosya. Silinen dosyalar (Project knowledge'dan da kaldırın): `knowledge/references/MCP-ROADMAP.md`, `knowledge/references/azerbaycan-hukuk-rehberi.md`, `knowledge/references/bae-hukuku-rehberi.md`, `knowledge/references/cek-hukuku-rehberi.md`, `knowledge/references/cin-hukuku-rehberi.md`, `knowledge/references/eqanun-mcp-rehberi.md`, `knowledge/references/es-boe-mcp-rehberi.md`, `knowledge/references/eu-legislation-rehberi.md`, `knowledge/references/eurlex-cellar-rehberi.md`, `knowledge/references/fi-finlex-mcp-rehberi.md`, `knowledge/references/finlandiya-hukuku-rehberi.md`, `knowledge/references/gurcistan-hukuku-rehberi.md`, `knowledge/references/ie-statutebook-mcp-rehberi.md`, `knowledge/references/irlanda-hukuku-rehberi.md`, `knowledge/references/ispanya-hukuku-rehberi.md`, `knowledge/references/israil-hukuku-rehberi.md`, `knowledge/references/japan-egov-api-rehberi.md`, `knowledge/references/japan-legislation-rehberi.md`, `knowledge/references/orta-asya-hukuku-rehberi.md`, `knowledge/references/pl-sejm-mcp-rehberi.md`, `knowledge/references/polonya-hukuku-rehberi.md`, `knowledge/references/romanya-hukuku-rehberi.md`, `knowledge/references/russia-legislation-rehberi.md`, `knowledge/references/sirbistan-hukuku-rehberi.md`, `knowledge/references/uk-legislation-mcp-rehberi.md`, `knowledge/references/uk-legislation-rehberi.md`, `knowledge/references/ukrayna-hukuku-rehberi.md`, `knowledge/references/yunanistan-hukuku-rehberi.md`.

## [1.12.14] · 2026-12-17 · *Sade Talimat; İsviçre, Avusturya, Hollanda*

> **Bakım sürümü.** Sistem talimatı değişti (sadeleştirme; bölüm 4 madde 11 (g) ve (h); bölüm 6 ve 8: İsviçre, Avusturya ve Hollanda araçları); elle kurulumda yeniden yapıştırın. Bilgi dosyaları değişti.

### Değişti
1. **Sade talimat.** Sistem talimatı sadeleşti: araç ayrıntıları ilgili rehberlere taşındı, kurallar gerekçesiyle yazıldı, değişmez kapılar (atıf ve karar künyesi doğrulaması, normlar hiyerarşisi, son gün kuralı, ArthurMask) korundu. İçtihat araştırma disiplinine (g) ve (h) bentleri eklendi.
2. **İsviçre, Avusturya, Hollanda.** Arthur MCP'nin `ch_`, `at_` ve `nl_` araçları birincil yol: İsviçre'de Fedlex resmî madde metni ve OpenCaseLaw açık verisinden federal ve kanton kararları, Avusturya'da RIS mevzuatı ve içtihadı, Hollanda'da wetten.overheid.nl resmî madde metni ve rechtspraak.nl içtihadı. Almanya'da Arthur aracı yalnız içtihat (`de_` 5 araç); kanun maddesi gesetze-im-internet.de yoluyla.
3. **Türkiye araç sayısı.** Rehberlerde `tr_` 26 araç.

Değişen dosyalar: `ATTRIBUTION.md`, `INSTALLATION.md`, `KURULUM.md`, `README.md`, `SYSTEM_PROMPT.md`, `VERSION.md`; `knowledge/` altında 19 dosya.

## [1.12.13] · 2026-12-12 · *Metni Getiren Kaynaklar*

> **Bakım sürümü.** Sistem talimatı değişti (bölüm 6 ve 8: metni getirmeyen araçlar kaldırıldı; ABD ve İtalya satırları tam metin); elle kurulumda yeniden yapıştırın. Bilgi dosyaları değişti.

### Değişti
1. **Kaldırılan araçlar.** Tam metin getirmeyen araçlar Arthur MCP'den kaldırıldı (Polonya, Avusturya, Finlandiya, İspanya, Hollanda mevzuatı ve benzerleri); rehberler kalan araçlara göre. ABD'de Federal Register, CFR ve United States Code, İtalya'da kanun maddesi araçla tam metin gelir.
2. **Kaldırılan araçlara atıflar.** Kalkan araçlara yapılan atıflar onaylı yollara çevrildi: resmî kaynağa WebFetch, metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: <resmî adres>` satırı. Alman kanun maddesi gesetze-im-internet.de'den, bağlanmazsa dejure.org'dan; ABD CFR anahtarsız GovInfo bağlantısıyla.
3. **Belge seti.** İrlanda, Alman mevzuatı, akademik doktrin, imzalı sözleşme emsali ve LEI araçları Arthur MCP'den kalktı, yolları WebFetch; README, kurulum belgeleri ve rehberler bu kapsama ve Arthur'un iddiasına (5 ülke ve AİHM, 22 Türk kurumu) göre.

Değişen dosyalar: `ATTRIBUTION.md`, `INSTALLATION.md`, `KURULUM.md`, `README.md`, `SYSTEM_PROMPT.md`, `VERSION.md`; `knowledge/` altında 51 dosya.

## [1.12.12] · 2026-12-07 · *Ürün Adı Arthur; Yabancı Kaynaklarda Rehberli Katman*

> **Bakım sürümü.** Sistem talimatı değişti (ürün adı; bölüm 6 yönlendirme tablosu); elle kurulumda yeniden yapıştırın. Bilgi dosyaları değişti.

### Değişti
1. **Ürün adı Arthur.** Sistem talimatında, bilgi dosyalarında ve belgelerde ürün adı Arthur, araç sunucusu Arthur MCP, tapu aracı ArthurTapu oldu; atıf etiketlerindeki ad da Arthur. Talimatın kuralları ve iş akışları aynı.
2. **Resmî portalı metin vermeyen ülkeler.** İtalya, Çekya, Romanya, Ukrayna, Yunanistan, BAE ve İsrail rehberleri başta durum bölümüyle yalnız bağlantı verir: resmî bağlantı, `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` satırı, metin kullanıcıdan; çalışmayan WebFetch talimatları çıktı. Sistem talimatının bölüm 6 yönlendirme tablosu buna göre.
3. **Kaynak yolları.** AİHM (Türkiye kararlarının Türkçe çevirisi `tr_kurum_karari_ara(kurum="aihm_ceviri")`), Sırbistan, Gürcistan, Çin (tarihli arşiv uyarısı), Kazakistan ve Özbekistan, Rusya (consultant.ru resmî değil, karar yolu yok) rehberleri canlı denemeye göre güncellendi.
4. **Fransa.** İki rehber `france-legislation-rehberi.md`'de birleşti; `france-dila-rehberi.md` kısa yönlendirme dosyası oldu.

Değişen dosyalar: `SYSTEM_PROMPT.md`, `README.md`, `KURULUM.md`, `INSTALLATION.md`, `VERSION.md`, `ATTRIBUTION.md`, `ARTHUR-MASK.md`, `ARTHUR-MASK-EN.md`; `knowledge/` altında 117 dosya (yabancı rehberler, profiller, ajanlar, beceri kitapçıkları ve adın geçtiği rehberler).

## [1.12.11] · 2026-12-07 · *Kurum ve Kurul Kararı Araştırması, 19 Kaynak*

> **Bakım sürümü.** Sistem talimatında yalnız sürüm satırları değişti; talimat metni 1.12.10 ile aynı, yeniden yapıştırmak gerekmez. Bilgi dosyaları değişti.

### Eklendi
1. **Kurum ve kurul kararı araştırması.** `/administrative-legal:kurum-karari-arastirma`: önce `tr_kurum_listesi` ile güncel kaynak listesi okunur, sonra `tr_kurum_karari_ara` ve `tr_kurum_karari_getir`; sunucudaki bütün kurumlarla çalışır. Claude ve ChatGPT eklentisinde de var.

### Değişti
1. **Kurum kaynakları.** `knowledge/references/yargi-mcp-rehberi.md` kurum ve kurul kararlarında bugün 19 kaynağı anlatır: TİHEK, TBB Disiplin Kurulu, RTÜK, Sayıştay Temyiz Kurulu, Reklam Kurulu, YSK, Kamu Görevlileri Etik Kurulu, HSK, AİHM kararlarının Türkçe çevirileri, TBMM ve Resmî Gazete'den süzülen İBK dizini eklendi. Güncel liste her zaman `tr_kurum_listesi`. Kaynağa özgü statü cevapta söylenir: GİB özelgesi bağlayıcı değildir; TBMM'deki teklif ve rapor yürürlükte değildir, kanun Resmî Gazete'de yayımlanınca yürürlüğe girer.
2. **Düzenleyici izleme.** `regulatory-legal` becerilerinde Sayıştay Temyiz Kurulu ve TBMM teklifleri artık araçla bulunur; teklif yürürlükte değildir, yürürlük yalnız Resmî Gazete'den okunur.

Değişen dosyalar: `SYSTEM_PROMPT.md` (sürüm satırları), `VERSION.md`, sürüm satırları olan belgeler; `knowledge/references/yargi-mcp-rehberi.md`, `knowledge/skills/administrative-legal__skills.md`, `knowledge/skills/regulatory-legal__skills.md`.

## [1.12.10] · 2026-12-04 · *Lisans (A28), Bağlantı Paragrafları, Kurulum Komutları*

> **Bakım sürümü.** Sistem talimatında yalnız sürüm satırları değişti; talimat metni 1.12.9 ile aynı. Bilgi dosyaları ve `LICENSE` değişti.

### Değişti
1. **Lisans.** `LICENSE` §2'ye (e) kendi işi için kullanım eklendi ve §9 yenilendi (A28): avukat olmayan kullanıcı yalnız kendi işi hakkında genel bilgi alır; önemli bir işte önce baroya kayıtlı bir avukata danışır ya da koşulları varsa baronun ücretsiz adli yardımına başvurur. §5'te "açık kaynak lisansı" ifadesi "OSI onaylı açık kaynak lisansı" oldu (A35).
2. **Bağlantı paragrafları.** Yabancı kaynak rehberleri (`at-ris-mcp`, `de-eli-mcp`, `eqanun-mcp`, `es-boe-mcp`, `fi-finlex-mcp`, `ie-statutebook-mcp`, `lex-scholar`, `nl-rechtspraak-mcp`, `pl-sejm-mcp`, `resourcecontracts`) ayrı connector kurulumu anlatmaz: araçlar ArthurLegal MCP bağlantısıyla gelir (yerel kurulum, Claude eklentisi ya da KURULUM Adım 4).
3. **Kurulum komutları.** `abd-atif-dogrulama-rehberi.md`, `echr-hudoc-rehberi.md`, `france-dila-rehberi.md`, `pii-redaksiyon-rehberi.md` ve `references/MCP-ROADMAP.md` üçüncü taraf araçlar için kabuk komutu vermez; kurulum her projenin kendi sayfasına bırakılır (Claude eklentisi dizin incelemesi bulguları).
4. **ArthurMask satırı.** `ATTRIBUTION.md`, `ARTHUR-MASK.md` ve `arthur-mask-rehberi.md` ArthurMask'i "açık kaynak, ticari olmayan kullanım" olarak anlatır; bağlayıcı metin `LICENSE` dosyasıdır (A35).

Değişen dosyalar: `LICENSE`, `SYSTEM_PROMPT.md` (sürüm satırları), `README.md`, `KURULUM.md`, `INSTALLATION.md`, `VERSION.md`, `ATTRIBUTION.md`, `ARTHUR-MASK.md`; rehberler `abd-atif-dogrulama`, `arthur-mask`, `at-ris-mcp`, `de-eli-mcp`, `echr-hudoc`, `eqanun-mcp`, `es-boe-mcp`, `fi-finlex-mcp`, `france-dila`, `ie-statutebook-mcp`, `lex-scholar`, `nl-rechtspraak-mcp`, `pii-redaksiyon`, `pl-sejm-mcp`, `resourcecontracts`; `references/MCP-ROADMAP.md`.

## [1.12.9] · 2026-12-02 · *TBB ve KVKK Rehberleri, Genel Web Kuralı, Fransa Canlı Araçları*

> **Bakım sürümü.** Sistem talimatı değişti (bölüm 6 Fransa satırı; bölüm 8 araç sayıları ve `es_`; bölüm 9 madde 4; sürüm satırları); yeniden yapıştırın. Araç sayıları 02.12.2026'da canlı uçtan okundu: 139 araç, 18 önek.

### Eklendi
1. **TBB rehberi.** Büro yapay zekâ politikası (`/firm-operations:yz-kullanim-politikasi`) TBB Bilişim ve Teknoloji Hukuku Komisyonu'nun "Avukatlar İçin Yapay Zekâ Kullanımı Tavsiye Rehberi"ne (2026) göre tamamlandı: ceza, aile, iş ve göç dosyalarında önyargı denetimi; vergi ve finans hassas alanlar arasında; talep hizmeti imkânsız kılıyorsa işi kabul etmeme ya da vekâleti sona erdirme; saklama süresi sonunda istem, çıktı ve belgelerin silinmesi; lisanslı ve telifli içerik; rehberin beş sorusu; mesleki sorumluluk poliçesi sessizse yazılı netlik.
2. **KVKK avukat rehberi.** Aynı politika KVKK'nın avukatların mesleki faaliyetleri için uygulama rehberine (Temmuz 2026) ve iş yerlerinde üretken yapay zekâ rehberine (05.03.2026) göre revize edildi: yurt içi aktarım (KVKK m. 8), insan incelemesi, özel nitelikli verinin yüklenmemesi ya da maskelenmesi, saklama ve silme (Av. K. m. 39, KVKK m. 7 ve 13), veri ihlalinde 72 saat (Kurulun 2019/10 sayılı kararı), kayıtta sağlayıcı ve ülke.
3. **Genel web kuralı.** Genel web araması yalnız avukat istediğinde ya da Masa'daki "Genel web" anahtarı açıkken yapılır; web kaynakları cevapta resmî kaynaklardan ayrı, "Web kaynakları" başlığı altında listelenir (`legal-research` kitapçığı).
4. **Fransa canlı araçları.** `fr_` araçları (Légifrance ve Judilibre, 6 araç) bölüm 6'daki yönlendirme tablosuna ve bölüm 8'deki araç listesine girdi. Rehberler önce bu araçları anlatır; araç yapılandırılmamışsa dönen UYARI satırı aynen yazılır; hâkim kimliğiyle analiz yapılmaz (`france-legislation-rehberi.md`, `france-dila-rehberi.md`, `karsilastirmali-hukuk-rehberi.md`).

### Değişti
1. **ArthurMask notu (bölüm 9 madde 4).** "Claude Desktop, Windows" yerine "Claude Desktop; Windows ya da Apple Silicon Mac", paketin geri kalanı gibi. README ve `ARTHUR-MASK-EN.md` de Mac'i (Apple Silicon, macOS 14 ve sonrası) söyler.
2. **İspanya.** `es_search_legislation` BOE'de canlı arar (başlıkta, metnin tamamında ya da resmî numarayla); `source="index"` yerel indeks içindir (bölüm 8 madde 10, `es-boe-mcp-rehberi.md`).
3. **Sayılar.** ArthurLegal MCP 139 araç, 18 önek, Türkiye dâhil 13 yargı çevresi; `al_dosya`'yı masa kendisi çağırır: `SYSTEM_PROMPT.md`, README, KURULUM, INSTALLATION, `profiles/legal-research.md`.
4. **Haftalık denetim (W49).** Sabit arşiv sayıları kalktı, kapsam `status` çıktısından okunur ve `tr_` 24 araç (`yargi-mcp-rehberi.md`); ABD içtihadı canlı CourtListener connector'ı ile (`courtlistener-rehberi.md`, `abd-atif-dogrulama-rehberi.md`); Almanya'da `de_` araçları birincil (`germany-legislation-rehberi.md`); İSG davasında faiz ve vekâlet ücreti hesap kartlarıyla (`isg-dava-rehberi.md`); AİHM kapsamı (`eu-legislation-rehberi.md`, `echr-hudoc-rehberi.md`); İsviçre karar sayısı; İspanya, İrlanda, Polonya ve Finlandiya sunucu sürümleri; `legal-research` bölüm 5'te `az_`, `scholar_`, `contracts_` araçları; KKY arama örneği (`commercial-legal`, `employment-legal`).

### Düzeltildi
1. `iyuk-rehberi.md`: ivedi yargılamanın kapsamı İYUK m. 20/A/1'deki altı uyuşmazlık türüyle yazıldı.
2. `hmk-rehberi.md`: SPK'nın bireysel işlemine karşı dava, özel kanunda başka yer gösterilmedikçe işlemi yapan merciin bulunduğu yerdeki idare mahkemesinde açılır (İYUK m. 32).

Değişen dosyalar: `SYSTEM_PROMPT.md`, `README.md`, `KURULUM.md`, `INSTALLATION.md`, `ATTRIBUTION.md`, `VERSION.md`, `ARTHUR-MASK.md`, `ARTHUR-MASK-EN.md`; `profiles/legal-research.md`; kitapçıklar `firm-operations`, `legal-research`, `commercial-legal`, `employment-legal`, `ip-legal`; rehberler `abd-atif-dogrulama`, `arthur-mask`, `courtlistener`, `echr-hudoc`, `es-boe-mcp`, `eu-legislation`, `fi-finlex-mcp`, `france-dila`, `france-legislation`, `germany-legislation`, `hmk`, `ie-statutebook-mcp`, `isg-dava`, `iyuk`, `karsilastirmali-hukuk`, `pl-sejm-mcp`, `switzerland-caselaw`, `yargi-mcp`.

Not: 22.11.2026'da gelen sözleşme yazım rehberi ve on sözleşme türü (`redline-konvansiyonlari-rehberi.md`, `contract-drafting`) 1.12.8 paketindeydi; o sürümün girdisine yazılmamıştı.

## [1.12.8] · 2026-11-23 · *Hazırlık Kapısı: İşe Başlamadan Alan Profili ve Uygun Skill*

> **Bakım sürümü.** Sistem talimatı değişti (bölüm 4 madde 12, bölüm 5 ve 12, sürüm satırları); yeniden yapıştırın.

### Eklendi
1. **Hazırlık kapısı (sistem talimatı, bölüm 4 madde 12).** İlk araştırma, araç çağrısı ya da taslak adımından önce işin pratik alanı bölüm 11'deki haritadan belirlenir ve o alanın profili okunur; on profilin hangi alana ait olduğu maddede tek tek yazılıdır, araştırma işinde ayrıca `profiles/legal-research.md` okunur. İş bölüm 11'deki bir skill'in işine uyuyorsa kullanıcının komut yazması beklenmeden o skill uygulanır. Profil ya da skill okunamazsa İnceleme notunda yazılır. Neden: ölçüm koşusunda asistan profili ve skill'i kendiliğinden açmadan çalıştı; talimat profili yalnız "soru hangi alana giriyorsa" diye anıyordu.

### Değişti
1. Bölüm 5'teki profil satırı ve bölüm 12'deki eksik eşleşme listesi bölüm 4 madde 12'ye bağlandı (tek eşleşme listesi).
2. Değişen dosyalar: `SYSTEM_PROMPT.md`, `README.md`, `KURULUM.md`, `INSTALLATION.md`, `ATTRIBUTION.md`, `VERSION.md`; `profiles/legal-research.md` (yalnız sürüm satırı).

## [1.12.7] — 2026-11-18 — *İçtihat Araştırma Disiplini; `tr_ictihat_ara` İlgiye Göre Sıralar*

> **Bakım sürümü.** Sistem talimatı değişti (bölüm 4 madde 11, bölüm 7, sürüm satırları); yeniden yapıştırın. Araç adları ve `sort` değerleri `arthur-tr-hukuk-mcp` 0.8.0'a göredir.

### Eklendi
1. **İçtihat araştırma disiplini (sistem talimatı, bölüm 4 madde 11).** Bir hukuki soruya içtihatla cevap verirken: soru mahkemenin kendi diliyle ve en az üç farklı ifadeyle aranır, bulunan kararın kalıp cümlesi tırnak içinde yeniden aratılır; istenen sonucu destekleyen kararla yetinilmez, aksi yöndeki karar ayrıca aranır ve yazılır ("şunu çürüt" isteğinde bile önce karşı görüşün doğru olup olmadığı aranır); "karar bulunamadı" denirken kaç sorgu yapıldığı, hangi ifadelerin kullanıldığı ve kaç adaydan kaçının okunduğu yazılır, bulunamaması yokluk sayılmaz; kıyasla ya da genel hükümden varılan sonuç yerleşik içtihat gibi sunulmaz; süreli işte (itiraz, dava, istinaf, temyiz) dilekçe teyit edilmemiş bir önermeye dayandırılmadan önce bu açıkça söylenir.

### Değişti
1. **`tr_ictihat_ara` sıralaması.** Araç sonuçları ilgiye göre sıralar (`sort="ilgi"`, varsayılan); güncel uygulama için aynı sorgu `sort="yeni"` ile yinelenir, `sort="eski"` en eski kararı öne alır. Önceki sürümlerde arama tarihe göre sıralıydı ve konuyu çözen eski tarihli karar ilk sayfada çıkmayabiliyordu. Sistem talimatı bölüm 7 ve `yargi-mcp-rehberi.md` (bölüm 1 ve 2).
2. **`tr_ictihat_semantik_ara` keşif aracı değildir.** Sistem talimatındaki "Tipik sıra" cümlesi ve `mevzuat-mcp-rehberi.md` bu aracı `tr_ictihat_ara` ile eşdeğer gösteriyordu. Keşif `tr_ictihat_ara` ile yapılır; `tr_ictihat_semantik_ara` yalnız bulunan kısa listeyi (ilk 5 ile 10 karar) soruya göre yeniden sıralar ve okumadığı adayı yanıttaki `uyari` ile söyler.
3. Değişen dosyalar: `SYSTEM_PROMPT.md`, `README.md`, `KURULUM.md`, `INSTALLATION.md`, `ATTRIBUTION.md`, `VERSION.md`; `yargi-mcp-rehberi.md`, `mevzuat-mcp-rehberi.md`, `profiles/legal-research.md` (yalnız sürüm satırı).

## [1.12.6] — 2026-11-10 — *Haftalık Denetim Düzeltmeleri; Hesap Kartlarında Faiz ve İşçilik Alacağı*

> **Bakım sürümü.** Sistem talimatı değişti (bölüm 7 ve 8, sürüm satırları); yeniden yapıştırın. Hukuki düzeltmelerde madde metinleri `tr_mevzuat_madde_getir`, AB mevzuatı `eu_get_metadata` ile çekilerek teyit edildi.

### Düzeltildi
1. **Sistem talimatı.** Ticari davalarda dava şartı arabuluculuğun kapsamı TTK m. 5/A/1'deki dava türleriyle yazıldı. Hollanda mevzuat aramasının varsayılan olarak başlıkta çalıştığı, İspanya indeksinin künyeyle birlikte metnin ilk 8.000 karakterini taşıdığı, `az_search_acts` sonucunun yürürlük durumunu (`statusName`) verdiği, Rekabet ve EPDK arşivinde karar metninin de arandığı işlendi. Almanya atıf etiketine `de_norm_getir` biçimi eklendi. Türk hukukunda başlangıç noktası ArthurLegal MCP'nin `tr_` araçlarıdır. Sabit indeks sayıları yerine kapsam `status` aracından okunur. "On beş yargı çevresi" yerine on iki yargı çevresi ve ek kaynaklar. ArthurMask: Windows; Mac'te Apple Silicon ve macOS 14 ve sonrası.
2. **Usul ve süre.** `isg-dava-rehberi.md`: çevre idari para cezasına karşı dava 30 gün içinde idare mahkemesinde (2872 sayılı Kanun m. 25/2); EPDK yaptırımına karşı dava yetkili idare mahkemesinde, özel süre yoksa 60 gün (İYUK m. 7/1). `istac-rehberi.md`: tahkim itirazı şablonu ilk itirazın kabulünü ve davanın usulden reddini ister (HMK m. 116/1-b, 117/1, 413/1). `gib-ozelge-rehberi.md`: özelgeye bağlı uyuşmazlıkta görevli yer vergi mahkemesi, süre 30 gün (İYUK m. 7/1); dava edilebilirlik içtihattan teyit edilir. `iyuk-rehberi.md`: görevsiz ya da yetkisiz mahkemeye açılan davada dosya görevli mahkemeye gönderilir (İYUK m. 15/1-a, m. 9/1).
3. **AB ve yabancı hukuk.** `eu-legislation-rehberi.md`: elektrik ve doğal gaz iç pazarı için yürürlükteki metinler 2019/944 ve 2024/1788 sayılı Direktiflerdir. `sirbistan-hukuku-rehberi.md`: Sırbistan için AB yeterlilik kararı yoktur.
4. **Rehberler ve kitapçıklar.** Avukatlık disiplin cezaları (1136 m. 135), tacirler arası ihbar ve ihtar şekli (TTK m. 18/3), tenfiz şartları (5718 m. 50 ve 54), KDV sorumluluğu ve iade (3065 m. 9, 11, 32), gözaltı süreleri (CMK m. 91), Danıştay'ın ilk derece görevi (2575 m. 24), dava süresi ve yürütmenin durdurulması (İYUK m. 7, 11, 27), ödeme emrine itiraz (6183 m. 58), ilgili kişinin hakları (KVKK m. 11), silah altına alınma ve iş sözleşmesi (4857 m. 31), doğrudan yabancı yatırım (4875 m. 1, 3, 4), marka tecavüzü ve YİDK kararına karşı dava (SMK m. 29, 30, 156), özelge, pişmanlık ve cezada indirim (VUK m. 369, 371, 376, 413), tüzel kişinin ceza sorumluluğu (TCK m. 20 ve 60), İklim Kanunu'nda emisyon ticaret sistemi (7552 m. 9) ve kira sözleşmesinde damga vergisi oranı resmî metne göre düzeltildi.

### Değişti
1. **ArthurLegal MCP 132 araç.** Hesap kartlarına faiz dökümü (`hesap_faiz`: kanuni faiz, ticari işlerde temerrüt faizi, sözleşmedeki sabit oran) ve işçilik alacağı (`hesap_iscilik_alacagi`: kıdem ve ihbar tazminatı, brüt ön hesap) eklendi; `hesap_` öneki 5 araç. Tutarı ve oranı araç hesaplar; cevapta aracın tazelik satırı aynen yazılır.
2. **Araç yönlendirmesi.** Yabancı hukuk rehberleri ve kitapçıklar birincil yol olarak ArthurLegal MCP öneklerini gösterir (`eu_`, `uk_`, `jp_`, `es_`, `at_`, `fi_`, `ie_`, `pl_`, `nl_`, `az_`, `de_`, `gleif_`, `scholar_`, `contracts_`); WebFetch yedek yoldur. Danıştay aramaları `courts=["DANISTAYKARAR"]`, EPDK kararları `tr_kurum_karari_ara(kurum="epdk")`, yönetmelik aramaları `types=["KKY"]` ile yapılır. KİK ve Sayıştay kararlarının ArthurLegal MCP'de bulunmadığı açıkça yazılır.
3. **Bağlantılar ve tutarlılık.** Çalışmayan adresler doğrulanmış adreslerle değiştirildi; pakette bulunmayan dosya ve komutlara atıflar kaldırıldı; sabit araç ve belge sayıları yerine "güncel liste için `status`" yazıldı.
4. **Atıf.** Üst kaynaktan uyarlanan yedi ajana Apache-2.0 md. 4(b) değişiklik bildirimi ve `ATTRIBUTION.md` listesi eklendi.
5. Değişen dosyalar: `SYSTEM_PROMPT.md`, `README.md`, `KURULUM.md`, `INSTALLATION.md`, `ARTHUR-MASK.md`, `ATTRIBUTION.md`; 16 skill kitapçığı, 72 rehber, 9 profil, 7 agent, `firm-profile.md`.

## [1.12.5] — 2026-10-29 — *OpenSanctions API Çıkarıldı; Yaptırım Taraması Resmî Listelerden*

> **Bakım sürümü.** Sistem talimatında bölüm 6'daki yaptırım satırı, bölüm 13 madde 4 ve sürüm satırları değişti.

### Kaldırıldı
1. `opensanctions-rehberi.md` ve OpenSanctions API'sine dayanan bütün talimatlar: API anahtarı, ortam değişkeni, `curl` çağrısı, eşleşme skoru eşikleri. Kurulum rehberlerindeki Adım 6 artık kurulum istemez.

### Değişti
1. Yaptırım taraması resmî listelerden yapılır (`yaptirim-tarama-rehberi.md`): OFAC SDN, AB konsolide listesi, UK OFSI, BM konsolide listesi; Türkiye'de 6415 ve 7262 sayılı Kanunlar kapsamındaki malvarlığı dondurma kararları. Anahtar ya da ek connector gerekmez.
2. `firm-operations` / `sanctions-check`: iş ve sonuç etiketleri aynı (✓ TEMİZ / 🟠 İNCELE / ⛔ HIT). Eşleşme skoru yerine rehberdeki kesin / olası eşleşme ayrımı; çekilemeyen liste UYARI satırıyla yazılır ve temiz sayılmaz; resmî yaptırım listeleri PEP içermediği için PEP kontrolü ayrı satırda.
3. Atıf etiketi: `[Yaptırım listesi — <OFAC SDN / AB / UK OFSI / BM> — <eşleşme yok / kayıt no> — GG.AA.YYYY]`.
4. Yaptırım taramasını anan yerler bu kaynağa yönlendirildi: `commercial-legal`, `energy-finance`, `firm-operations` ve `legal-research` kitapçıkları; `firm-profile.md`; `profiles/firm-operations.md` ve `profiles/legal-research.md`; 14 rehber (`cin-hukuku`, `conflict-check`, `eu-legislation`, `gleif`, `isvicre-emtia-ticareti`, `karsilastirmali-hukuk`, `masak-kimlik-tespit`, `orta-asya-hukuku`, `resourcecontracts`, `russia-legislation`, `sirbistan-hukuku`, `source-catalog`, `uk-legislation`, `ukrayna-hukuku`) ve `oss-source-catalog.json`.
5. README, KURULUM, INSTALLATION ve ATTRIBUTION'daki OpenSanctions satırları resmî yaptırım listelerine çevrildi.

## [1.12.4] — 2026-10-27 — *5651 Değişikliği (1 Kasım 2026)*

> **Bakım sürümü.** Sistem talimatında yalnız sürüm satırları değişti.

### Değişti
1. `ip-legal` / `takedown`: 5651 sayılı Kanunun 7578 sayılı Kanunla değişen ek m. 4'ü ve yeni ek m. 5'i (yürürlük 1.11.2026). Sosyal ağ sağlayıcının 48 saatlik cevap yükümlülüğünde (ek m. 4/3) m. 9 ve 9/A sınırı 1.11.2026'da kalkıyor; telif bildirimine uygulanışı tartışmalı olarak işaretli. Günlük erişimi on milyonu aşan sosyal ağda 5651 kararlarına konu yayının yeniden yayınlanmasını önleme yükümlülüğü (ek m. 4'e eklenen 23. fıkra) ve yurt dışı oyun platformunun Türkiye temsilcisi (ek m. 5/2). Skill 1 Kasım öncesini ve sonrasını ayrı anlatır. Dayanak 7578 m. 22, 23, 27; canlı metinle teyitli.
2. `profiles/ip-advisory.md`: 5651 bölümüne aynı değişikliği anlatan tek satır.

## [1.12.3] — 2026-10-26 — *Altı Kitapçık Türk Hukuku Esaslı; İdari Yargı, İhale ve Ceza Düzeltmeleri*

> **İçerik sürümü.** Sistem talimatında bölüm 8'de bir ifade (`get_act` altı ayrı arka uçta) ve sürüm satırları değişti.

### Değişti
1. ABD kaynaklı altı skill kitapçığı Türk hukuku esaslı Türkçe yeniden yazıldı: `employment-legal`, `privacy-legal`, `commercial-legal`, `corporate-legal`, `ip-legal`, `regulatory-legal` (komut adları aynı; zaten Türkçe olan `governing-law-review` ve `ai-ajan-onayi` aynen kaldı). Her madde atfı mevzuat.gov.tr'den canlı çekilen metinle doğrulandı (yaklaşık 1.250 kayıt); çekilemeyen yerde UYARI satırı var, yargısı tartışmalı noktalar "tartışmalı — içtihadı kontrol et" diye işaretli, değişen tutarlar ve karar numaraları ezberden yazılmadı. Yabancı yargı çevreleri yalnız ArthurLegal MCP önekleriyle (eu_, uk_, de_, nl_, pl_, at_, ie_, fi_, es_, jp_, az_). Bu eklentilerin yedi ajan dosyası da Türkçe.
2. `kvkk-m11-cevap-sablonu.md`: ret istisnaları KVKK m. 28/1 ile m. 28/2 ayrımına göre (suç önleme, alenileştirme, kamu denetimi ve Devletin mali çıkarı m. 28/2'dedir; zararın giderilmesi hakkı saklı); m. 28'de olmayan "mesleki sır" istisnası çıkarıldı; Kurula şikâyet süresi m. 14/1'e göre (cevabı öğrenmeden 30 gün, her hâlde başvurudan 60 gün).
3. `udrp-domain-rehberi.md`: 5651 m. 9'un AYM iptali, maddenin ilk anıldığı satırda da belirtiliyor.
4. `profiles/employment-advisory.md`: işe iade için arabuluculuk süresi "bir ay" (İş K. m. 20/1); `profiles/firm-operations.md`: eklenti sayısı 15; `profiles/legal-research.md` altbilgisi güncel sürümde.

### Düzeltildi
1. İdari yargı (İYUK): dava süresi idare mahkemesinde ve Danıştay'da 60, vergi mahkemesinde 30 gün (m. 7; 4054 m. 55'te özel süre yok); yanlış yargı yerine açılan dava gönderilir (m. 15/1-a), adli yargıdan dönen davada süre (m. 9); KİK davalarında ivedi yargılama, istinaf yok, 15 gün temyiz (m. 20/A, 45/8); vergi davası ilk derecede vergi mahkemesinde, kanun yolu parasal sınırlara bağlı (2576 m. 6; İYUK m. 37, 45/1, 46, ek m. 1); tarhiyata karşı dava tahsili kendiliğinden durdurur (m. 27/4). Etkilenen: `administrative-legal`, `tax-legal`, `idari-yargi-yapisi-rehberi.md`, `otv-rehberi.md`.
2. Kamu ihalesi: önce idareye şikâyet, sonra KİK'e itirazen şikâyet (4734 m. 54-56); iki ayrı dilekçe şablonu.
3. TCK m. 85 cezaları (85/1: 2-6 yıl, 85/2: 2-15 yıl); `isg-dava-rehberi.md`'de TCK m. 89'un 7571 s.K. sonrası cezaları (89/1: 4 ay-2 yıl, 89/4: 9 ay-5 yıl) ve bilinçli taksir m. 22/3.
4. Ticari sır dayanağı TBK m. 396/4 ve TTK m. 55/1-d (`firm-profile.md`).
5. Haftalık denetimin mekanik düzeltmeleri: OpenCaseLaw.ch sayıları (42 araç, 1.050.000+ karar), `get_act` altı arka uçta, arthurlegal-mcp bağlantıları `master` dalına, MASAK adresi, UK rehberi örneği, damga vergisi örnek hesabı, dilekçe rehberinde daire kodu, eski sürüm bağlantıları `arsiv/` altına, `commercial-legal`'de olmayan komut adları.

## [1.12.2] — 2026-10-12 — *Madde Atfı Örneği Genel Dille; Connector Araç Sayısı*

> **Bakım sürümü.** Sistem talimatında bölüm 8'deki araç sayısı ve sürüm satırları değişti; bir rehberdeki örnek hata genel dille anlatılıyor.

### Değişti
1. `mevzuat-mcp-rehberi.md` bölüm 9: örnek hata belirli bir belge yerine genel bir buluş klozu üzerinden anlatılıyor; örneğe SMK m. 120'nin "tam hak talebi" şartı eklendi (6769 m. 120/1, canlı metinle teyitli).
2. `SYSTEM_PROMPT.md` bölüm 8 ve kurulum belgeleri: ArthurLegal MCP 123 araç; `de_` 17 (Alman federal kanun maddesi `de_norm_getir`, kanun adı `de_gesetz_ara`). `knowledge/profiles/legal-research.md`'deki sayı da 123.
3. Bu değişiklik günlüğündeki eski bir giriş aynı örneği artık genel dille anlatıyor.

## [1.12.1] — 2026-10-07 — *Ortak Rehberler Tek Kaynakta*

> **Bakım sürümü.** Sistem talimatında yalnız sürüm satırları değişti. Hukuk Bürosu ile Kurumsal'da aynı adı taşıyıp metni ayrışmış 15 rehber tek metne indirildi. İki paketteki ortak rehberlerin 82'si artık tek kaynaktan üretiliyor (`ArthurLegal-setup/ortak-rehberler/`); bir kopyada yapılan elle düzeltme testte yakalanır. Bilinçli olarak pakete özgü kalanlar: `arthur-mask-rehberi.md` ve `epdk-rehberi.md`.

### Değişti

1. `azerbaycan-hukuk-rehberi.md`: Kurumsal'daki metinle birleştirildi; kaynak tablosundaki öncelik notları güncellendi, örnekler yer tutucuya çevrildi (`[Müvekkil]`, `[Ana ortak / ilişkili taraf]`), çalışan sayısı ve rehber içi eski sürüm etiketleri kaldırıldı.
2. `karsilastirmali-hukuk-rehberi.md`: sınır ötesi kaynak listesine `eqanun-mcp-rehberi.md`, `lex-scholar-rehberi.md` ve `resourcecontracts-rehberi.md` eklendi.
3. `smk-rehberi.md`: UDRP rehberine yönlendiren bozuk cümle düzeltildi.
4. `turkpatent-rehberi.md`, `udrp-domain-rehberi.md`: belirli bir vekil firmasının adı yerine genel ifade ("deneyimli bir marka ve patent vekili", "marka vekili ya da UDRP uzmanı").

### Düzeltildi

1. `epdk-rehberi.md`: rehberin kendisine giden "Detay" satırı çıkarıldı.
2. `sirbistan-hukuku-rehberi.md`, `cek-hukuku-rehberi.md`: rehberin eklendiği sürüm, değişiklik günlüğüyle uyumlu olarak v1.2.0 yazıldı (v1.8.3 yazıyordu).

## [1.12.0] — 2026-10-07 — *Laboratuvar Düzeltmeleri: firm-operations'a 7 Skill, Karar Künyesi Kapısı, Madde Atfı Denetimi*

> **Özellik sürümü.** 24 ve 25.09.2026'da roundtable laboratuvarında yapılan ve ana depoya aktarılmamış düzeltmeler bu sürümle geldi. Madde atıfları o tarihlerde `tr_mevzuat_madde_getir` ile çekildi; çekilemeyen bilgi "(doğrulanmadı)" diye işaretli. Laboratuvar 1.10.0 üzerinde çalıştığı için 1.10.1'in canlı veri uyarısı korundu; yeni metinlerdeki eski etiketler `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` satırına çevrildi.

### Eklendi

1. `firm-operations__skills.md`: `masak-kontrol`, `sanctions-check`, `kvkk-aydinlatma`, `fee-agreement`,
   `vekalet-sablon`, `matter-open`, `monthly-billing`. Profilde ve rehberlerde bu komutlara verilen 9 atıf artık
   gerçek bir skill'e gidiyor (önce boş dönüyordu). Toplam skill: 3 → 10.
2. **Karar künyesi doğrulama:** `tr-atif-dogrulama-rehberi.md` ve `/legal-research:tr-atif-dogrulama`; SYSTEM_PROMPT
   bölüm 4 madde 10 "Karar künyesi kapısı" (madde doğrulama kapısının içtihat karşılığı). Yöntem canlı uçta denendi:
   Bedesten sorgusu "/" kabul etmiyor, esasın sıra kısmı daire ve tarih süzgeciyle aranır; esas, karar ve tarih üçü
   birlikte eşleşmelidir; AYM norm denetimi kararı numarayla değil konuyla bulunur.

### Güvenlik

1. OpenSanctions API anahtarı paketten çıkarıldı (`opensanctions-rehberi.md`, `karsilastirmali-hukuk-rehberi.md`);
   anahtar bir ortam değişkeninden okunur. Önceki sürümlerde yayımlanan anahtar iptal
   edilmelidir. Kullanım kalıbı curl'e alındı (WebFetch POST ve Authorization başlığı gönderemez); skor 0-1 ölçeğinde.

### Düzeltildi

1. **MASAK:** dayanak olarak gösterilen "MASAK Tebliğ Sıra No. 5" basitleştirilmiş tedbirler tebliğidir. Avukat
   yükümlülüğü 5549 m. 2/1-d ve Tedbirler Yönetmeliği m. 4/1-ş'dedir ve yalnız sayılan finansal işlemleri kapsar.
   Muhafaza süresi 5 değil **8 yıl** (5549 m. 8). Gerçek faydalanıcı ölçütü "%25 ve üzeri" değil, %25'i **aşan** pay.
   Açıklama yasağının cezası TCK m. 282/4'te değil, 5549 m. 14/1'de. TCK m. 282 ceza aralıkları metne göre düzeltildi.
2. **Vekâlet:** Av. K. m. 32 mülga; m. 35 müdafilik kuralı içermiyor; HMK m. 74 listesi metinle birebir yapıldı;
   çekilmede 15 gün "önceden bildirim" değil, tebliğden itibaren görevin devamı (m. 41/1); azilde ücretin tamamı
   ödenir (m. 174/2).
3. **Ücret sözleşmesi:** yazılı şekil geçerlilik şartı değil (m. 163/1); yazılı sözleşme yoksa para ile ölçülebilen
   işte %10-20 (m. 164/4); %25'i aşan sözleşme tavan miktarında geçerli (m. 163/2); karşı taraf vekâlet ücreti
   m. 164/5'te ve "aksi kararlaştırılmadıkça" istisnası yok; tevkifatı yalnız GVK m. 94'te sayılan ödeyiciler yapar;
   "damgasız sözleşme delil olmaz" kuralı DVK m. 24'te yok. Damga oranı (binde 9,48, DVK (1) sayılı tablo I/A-1)
   doğrulandı; nispi vergide her nüsha değil **tek nüsha** vergilenir (DVK m. 5). KDV ve tevkifat oranları
   doğrulanmadı olarak işaretlendi. Aynı düzeltmeler `aaut-rehberi.md`'ye de işlendi; `administrative-litigation`
   profilinde karşı taraf vekâlet ücreti atfı m. 164/4'ten m. 164/5'e alındı.
4. **Conflict check:** Av. K. m. 38 için verilen tırnak içi metin kanunda yoktu; bentler (a-f) ve büro çapındaki
   kapsam (m. 38/2) metne göre yazıldı. `conflict-check` tablosundaki bent atıfları düzeltildi.
5. **KVKK ihlal bildirimi:** Kanun "en kısa sürede" der (m. 12/5); "72 saat" Kurul kararına dayanır, künyesi doğrulanmadı.
6. Eski eklenti adları: 8 profil dosyasında var olmayan `/dispute-litigation:`, `/commercial-advisory:` vb. komutlara
   giden 21 atıf güncel komutlara taşındı; `firm-operations` profilinde skill olmayan 4 kalem işaretlendi.
7. **Madde atıfı denetimi (rehber ve profiller):** 32 dosyada metinle çelişen atıflar düzeltildi.
   Bulunanlar: mülga maddelere atıf (İYUK m. 54 ve Danıştay K. m. 30; İş K. m. 77; 2872 m. 21-22; 5651 m. 9 AYM'ce
   iptal), uydurma tırnak içi kanun metinleri, yanlış süreler (damga beyanı: Bakanlıkça belirlenenlerde aylık,
   diğerlerinde 15 gün, DVK m. 22; ÇED para cezası davası 30 gün, 2872 m. 25; İYUK m. 11'de cevapsız kalma süresi 30
   gün), damgada "her nüsha ayrı" kuralının tersi (DVK m. 5) ve azami tutar (DVK m. 14), var olmayan kanun numaraları
   (kanun kısaltmaları tablosunda 7257 ve 6537), yürürlükten kalkan SPK Tebliği II-23.1 → II-23.3. Doğrulanamayan
   kesin iddialar "(doğrulanmadı)" diye işaretlendi.
   Law-Firm'e özgü: `conflict-check-rehberi` (Av. K. m. 38 uydurma alıntı), `cmk-gorevli-rehberi` (Av. K. m. 35;
   gözaltı 24 saat), `mesleki-sir-rehberi` (Av. K. m. 36 ve CMK m. 154 alıntıları), `baro-islemleri-rehberi` (TBB
   Genel Kurulu iki yılda bir, m. 115), `dispute-litigation` (Av. K. m. 38 başlığı: işin reddi), `tax-litigation` (VUK ek m. 1
   ve ek m. 11 yer değiştirmişti; uzlaşılamazsa süre VUK ek m. 7'ye göre gerekirse 15 güne uzar, "süre yeniden
   başlamaz" notu yanlıştı; 7524 sonrası uzlaşma yalnız cezalarda).
8. SYSTEM_PROMPT bölüm 4 madde 5: "privilege" yerine gösterilen ticari sır dayanağı TBK m. 6 ve TTK m. 18 değil,
   TBK m. 396 ve TTK m. 55.
9. **Skill kitapçıkları denetimi (25.09.2026):** 7 kitapçıkta metinle çelişen atıflar düzeltildi.
   - `tax-legal`: vergi uzlaşması 7524 sonrası hukuka göre yeniden yazıldı (uzlaşma yalnız cezalarda; uzlaşılamazsa
     dava süresi VUK ek m. 7'ye göre gerekirse 15 güne uzar; mülga VUK ek m. 4 atfı kaldırıldı); özelge dayanağı VUK
     m. 413; KDVK'da ihracat istisnası m. 11, iade m. 32.
   - `administrative-legal`: İYUK m. 16/3 (savunma süresi ve uzatma), m. 50/3 ve 50/5 (bozmaya uyma/ısrar, İDDK);
     idari para cezasında genel dava süresi 60 gün (İYUK m. 7), çevre cezasında 30 gün (2872 m. 25); dayanak kanun
     idari yargıyı göstermiyorsa yol Kabahatler K. m. 27 (sulh ceza, 15 gün); KİK kararı 20 gün (4734 m. 56).
   - `advocacy-legal` (dava türleri İYUK m. 2), `criminal-defense` (zorunlu müdafilik CMK m. 150/2-3; m. 156 usul
     maddesi), `commercial-legal` (hukuk seçimi MÖHUK m. 24; hakem kararı ret sebepleri MÖHUK m. 62),
     `energy-finance` (birleşme-devralma Tebliğ No: 2010/4), `litigation-legal` (yalnız "(doğrulanmadı)" etiketleri).

### Bakım

1. Bir kopyada kalmış ya da belirli bir tesisi veya şirketi tanımlayan ayrıntılar yer tutucuya çevrildi: `azerbaycan-hukuk-rehberi.md`, `isg-dava-rehberi.md`, `reg-feed-haftalik-sablon.md`, `kap-esirket-webfetch-rehberi.md`, `halka-acik-istirak-kap-rehberi.md`, `seveso-buyuk-kaza-rehberi.md`, `epdk-rehberi.md`, `ced-rehberi.md`, `hmk-rehberi.md`, `idari-yargi-yapisi-rehberi.md`, `istac-rehberi.md`, `kanun-kisaltmalar.md`, `damga-vergisi-rehberi.md`, `administrative-legal__skills.md`, `litigation-legal__skills.md`. Bozuk KAP örnek adresi genel kalıba (`<kap-kimliği>-<şirket-kısa-adı>`) alındı.
2. Hukuk Bürosu ile Kurumsal'daki 64 ortak rehber artık tek kaynaktan üretiliyor (`ArthurLegal-setup/ortak-rehberler/`); bir kopyada yapılan elle düzeltme testte yakalanır.

## [1.11.0] — 2026-10-07 — *Yapay Zekâ Ajanı Onayı; Esas Numarasıyla Arama Düzeltildi*

> **Özellik sürümü.** Yeni skill `/regulatory-legal:ai-ajan-onayi`, bir rehber düzeltmesi ve örneklerde kişi adı temizliği. Araçlar ve kaynaklar aynı; `regulatory-legal` 9 skill'den 10'a çıktı.

### Eklendi

1. `knowledge/skills/regulatory-legal__skills.md`: `/regulatory-legal:ai-ajan-onayi`, yapay zekâ ajanı ya da uygulaması canlıya çıkmadan önce hukuk onayı incelemesi. Ajanı sohbet asistanından kendi başına çalışan ajana uzanan beş özerklik basamağından birine yerleştirir ve altı asgari şartı denetler: güvenilir kaynak, belli sahip, en az yetki, kaynağa izlenebilir çıktı, temel izleme, maliyet takibi. KVKK taraması rol, ilke ve işleme şartı, 7499 sonrası yurt dışına aktarım ve standart sözleşme bildirimi, aydınlatma, otomatik sonuca itiraz ve veri güvenliğini kapsar. Tedarikçi sözleşmesinde model eğitimi, alt işleyenler ve sorumluluk sınırı (TBK m. 115 ve 116) incelenir; AB bağlantısı varsa Regulation (EU) 2024/1689'un 2026/1744 sonrası takvimi uygulanır. Getiri iddiası pilotla sınanır. Sonuç: Uygun, Şartlı uygun, Pilotla sınırlı ya da Uygun değil. Skill, KVKK Kurumunun "Etken Yapay Zekâ (Agentic AI)" (Şubat 2026) belgesindeki insan gözetimi, roller, doğruluk ve girdi manipülasyonu başlıklarına dayanır; madde haritası 07.10.2026'da araçla çekildi.
2. `SYSTEM_PROMPT.md` bölüm 5 eklenti tablosu: `regulatory-legal` satırına yeni skill.

### Düzeltildi

1. `knowledge/references/yargi-mcp-rehberi.md`: esas numarasıyla arama tarifi. Numara yıl ile sıra numarası arasında boşlukla yazılır (`"2024 4785"`); eğik çizgili biçim Bedesten'de "Sadece harf ve rakam içeren aramalar yapılabilir" hatası verir ve sonuç dönmez. Atıf kalıplarındaki örnek numaralar yer tutucuya çevrildi. Düzeltme Courthouse 1.2.0'da vardı; rehber artık dört pakette aynı.
2. Eskalasyon ve koordinasyon örneklerinde kalan kişi adları rol yer tutucusuna çevrildi ([CLCO ADI], [CEO ADI], [CFO ADI]): `knowledge/skills/administrative-legal__skills.md`, `knowledge/skills/tax-legal__skills.md`.

## [1.10.1] — 2026-09-27 — *Canlı Veri Uyarısı: Çekilemeyen Bilgi Açıkça Yazılır*

> **Yama sürümü.** Yalnız talimat ve etiket metni değişti; araçlar, skill sayıları ve kaynaklar aynı.

### Değişti

1. `SYSTEM_PROMPT.md` bölüm 6: Canlı veri uyarısı. Bir hukuki bilgi kural setindeki yolla (araç ya da tanımlı yedek yol) çekilemediyse çıktı artık köşeli ayraçlı etiket yerine açıkça `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` yazar. Bağlantı, aracın döndürdüğü adres ya da sistem talimatındaki tablodan resmî giriş sayfasıdır; uydurulmaz. Eski etiketler (`[model bilgisi — doğrulayın]`, `[doğrulayın]`, `[UYAP/Lexpera — manuel doğrulayın]` ve İngilizce skill'lerdeki `[verify]` türevleri) çıktıda bu satıra döner. Resmî teyit bağlantıları tablosu eklendi.
2. Madde doğrulama kapısı ve CourtListener kuralı uyarı satırını bağlantısıyla yazar.
3. `knowledge/` altındaki rehber ve profillerde eski Türkçe etiketler uyarı satırına çevrildi.

## [1.10.0] — 2026-09-23 — *Tapu: TKGM Parsel Sorgu'dan Canlı Parsel; Araç Haritası Canlı Uçla Eşitlendi*

> **Özellik sürümü.** ArthurLegal MCP artık tapu-kadastro araçlarını (`tkgm_`, 17 araç) taşır: kullanıcı sohbette
> il, ilçe, mahalle ile ada/parsel, bir koordinat ya da yer adı söyler; parsel TKGM Parsel Sorgu'nun herkese açık
> verisinden canlı gelir, dosya indirme adımı yoktur. Türkiye backend'inin adı `arthur-tr-hukuk-mcp` oldu (eski
> ArthurLegalTR), sürümü 0.5.0. Uç 121 araç, 16 backend.

### Eklendi

1. `knowledge/references/tapu-kadastro-rehberi.md`: canlı parsel akışı, sohbet başına onay kartı, claude.ai'de `tkgm_`
   önekli ve Claude Desktop'ta öneksiz araç adları, hız sınırı (dakikada en çok 30 istek), disiplin ve atıf kalıbı.
2. `SYSTEM_PROMPT.md`: bölüm 6 kaynak tablosuna taşınmaz/parsel satırı, bölüm 8'e `tkgm_` maddesi (16).

### Değişti

1. `mevzuat-mcp-rehberi.md`, `yargi-mcp-rehberi.md`: araç adları ve örnek çağrı parametreleri 23.09.2026'da
   Türkiye 0.5.0'ın canlı şemasıyla karşılaştırıldı.
2. `SYSTEM_PROMPT.md` bölüm 8: uç 121 araç, 16 backend; bölüm 7: Türkiye `arthur-tr-hukuk-mcp` 0.5.0.
3. `firm-profile.md` ve dava, idari yargı, ticari danışmanlık profilleri: taşınmaz dosyaları için ArthurLegal
   Tapu satırı; `legal-research.md`: uç tanımı güncel sayılarla.

### Düzeltildi

1. `yargi-mcp-rehberi.md`: EPDK örneğindeki `category` kuruma özel süzgeçtir, `params={"category": …}` içinde verilir.
2. Önceki sürümdeki ad değişikliği bazı notlarda "(arthur-tr-hukuk-mcp, eski adı arthur-tr-hukuk-mcp)" yazdırmıştı;
   doğrusu "eski adı ArthurLegalTR".

---

## [1.9.1] — 2026-09-22 — *Madde Doğrulama Kapısı; Yanlış Madde Atıfları Düzeltildi*

> **Düzeltme sürümü.** Belge gövdesinde bir buluş hakkı işverene bağlanıp "SMK m. 120" diye atıf yapılabiliyordu. SMK m. 120
> "Çalışanın önalım hakkı"dır: işveren iflas eder ve iflas idaresi, işverenin tam hak talebinde bulunduğu buluşu işletmeden
> ayrı devretmek isterse hak çalışanındır.
> Kök neden: belge gövdesine yazılan madde numaraları atıf disiplininin dışında kalıyordu, bir maddeyi okumak iki çağrı ve
> büyük bir madde ağacı gerektiriyordu ve bilgi dosyalarındaki bazı madde haritaları yanlıştı. Talimat metni değişti.

### Değişti

1. `SYSTEM_PROMPT.md` (bölüm 4 madde 9): **madde doğrulama kapısı.** Not, sözleşme, protokol, dilekçe veya dosya gövdesinde geçen her
   kanun maddesi bu sohbette çekilmiş olmalı; maddeye yüklenen içerik (hakkın sahibi, şart, süre, sonuç) başlık ve metinle
   örtüşmeli; çekilemeyen madde gövdeye numarasıyla yazılmaz. İnceleme notunda "Madde kontrolü:" cümlesi. Doğrulama çağrıları
   "en az çağrı" kuralına tabi değildir; Bedesten hız kuralı bir tempo kuralıdır, doğrulanacak madde sayısına sınır değildir.
2. `knowledge/references/mevzuat-mcp-rehberi.md`: bölüm 9 (madde doğrulama kapısı); tek çağrılı madde okuma
   (`tr_mevzuat_madde_getir(number="6769", madde_no="120")`, araç şemasında görünüyorsa; görünmüyorsa ağaç yolu);
   `tr_mevzuat_icinde_ara` madde numarasıyla madde bulma yolu değildir.

### Düzeltildi

1. Bilgi dosyalarında resmî güncel metinle (Bedesten, 21.09.2026) karşılaştırılıp bağımsız ikinci denetimden geçen **173 yanlış madde atfı** düzeltildi (kritik 52, yüksek 50, orta 54, düşük 17). Örnekler: "CMK m.130 dosya erişimi" → m.153 (müdafiin dosyayı inceleme yetkisi); "TTK m.222 ticari defterler" → HMK m.222; HMK m.119/2 istisna bentleri; HMK m.269 ile 278 bilirkişi madde haritası; TTK m.5/A zorunlu arabuluculuk kapsamı (7445 s.K.).
2. `smk-rehberi.md` (Law Firm, Corporate): m. 5/1 ve m. 6 bentleri, m. 29 ve 30 ile 149 ile 151 (ceza m. 30'dadır), m. 156,
   m. 101 (koruma süresi), m. 18 ve 20 itiraz süreleri resmî metne göre düzeltildi; **Çalışan buluşları (SMK m. 113 ile 122)**
   bölümü eklendi. `ip-advisory.md`: m. 115 ile 118 faydalı model değil çalışan buluşu hükümleridir.

### Bilinen açık

- İdari yargı ve vergi dosya gruplarındaki 130 bulgu ikinci denetimden geçmediği için uygulanmadı; fikri mülkiyet ve ticaret,
  avukatlık ve büro, iş hukuku ve KVKK grupları henüz denetlenmedi. Madde doğrulama kapısı bu dosyalardaki numaraları da
  çekmeden kullanmayı yasaklar.

### Yükleme

`SYSTEM_PROMPT.md` yeniden yapıştırılır. Project knowledge'da şu dosyalar yenilenir: `knowledge/profiles/criminal-defense.md`, `knowledge/profiles/dispute-litigation.md`, `knowledge/profiles/employment-advisory.md`, `knowledge/profiles/ip-advisory.md`, `knowledge/references/bilirkisilik-rehberi.md`, `knowledge/references/cmk-gorevli-rehberi.md`, `knowledge/references/cmk-rehberi.md`, `knowledge/references/dilekce-teknikleri-rehberi.md`, `knowledge/references/hmk-rehberi.md`, `knowledge/references/kep-etebligat-rehberi.md`, `knowledge/references/mevzuat-mcp-rehberi.md`, `knowledge/references/smk-rehberi.md`, `knowledge/references/uyap-rehberi.md`, `knowledge/skills/advocacy-legal__skills.md`, `knowledge/skills/contract-drafting__skills.md`, `knowledge/skills/criminal-defense__skills.md`, `knowledge/skills/legal-research__skills.md`, `knowledge/skills/litigation-legal__skills.md`.

---

## [1.9.0] — 2026-09-20 — *Konu Taraması Sunucunun İçinde; Sessizce Çalışmayan İki Süzgeç Düzeltildi*

> **Araştırma sürümü.** Türkiye backend'i (ArthurLegalTR) 0.4.0 oldu. Başlığında konusu yazmayan düzenlemeyi ve torba kanunu
> bulan yerel bir ön eleme eklendi; Bedesten'in sessizce yok saydığı tek taraflı tarih aralığı içtihat ve mevzuat aramasında
> düzeltildi; yerel arşivin kurum bazında gerçek kapsamı ölçüldü, BDDK ve BTK karar metinleri arşive eklendi. Connector adresi ve
> skill yapısı değişmedi. Bu sürümün anlattığı araç davranışı backend 0.4.0'ı gerektirir: `status` çıktısında
> `backend_status.tr.version` 0.4.0 veya üstü olmalıdır.

### Eklendi

1. **`konu` süzgeci (`enerji`, `rekabet`, `vergi`, `icra`).** `tr_resmi_gazete_tara`, `tr_resmi_gazete_fihrist` ve `tr_mevzuat_ara`
   araçlarında. Sunucunun içinde koşan yerel bir modeldir: ağa çıkmaz, anahtar istemez, sorgu hiçbir üçüncü tarafa gitmez; yalnız
   kamuya açık Resmî Gazete fihristinden eğitildi. Gerekçe: `query` harfi harfine eşleşir ve başlıklar konu adını çoğu zaman
   taşımaz. Etiketli 1.414 kalemde konu adı, icra kalemlerinin yüzde 10'unun, rekabet kalemlerinin yüzde 14'ünün başlığında
   geçiyor; "Konkordato Gider Avansı Tarifesi" icradır ama "icra" yazmaz. `tr_resmi_gazete_tara` artık `query` olmadan `konu` ile
   çağrılabilir.
2. **Torba kanun geçişi.** "Bazı Kanunlarda Değişiklik Yapılmasına Dair Kanun" başlığı neyi değiştirdiğini söylemez.
   `tr_mevzuat_ara(konu=…)` başlığı eşiği geçemeyen torba kanunun metnini açar ve değiştirilen kanun adlarını skorlar: 7531 sayılı
   Kanun İcra ve İflas Kanunu üzerinden, 7579 sayılı Kanun Damga Vergisi Kanunu üzerinden bulunur. Adları okunamayan torba kanun
   elenmez, `konu_kaynak: "belirsiz"` ile döner.
3. **Sorgusuz mevzuat listelemesi.** `tr_mevzuat_ara` `types` ve/veya RG tarih aralığıyla, sorgu kelimesi olmadan listeler;
   `konu` ile birlikte `max_pages` art arda beş sayfaya kadar tarar.
4. **Ölçülmüş sınırlar her yerde yazılı.** Resmî Gazete, kat dışı duyarlılık: enerji yüzde 97, rekabet yüzde 100, vergi yüzde 93,
   icra yüzde 92; elle etiketli 56 kalemlik sınav kümesinde enerji 8'de 5. Mevzuat başlıkları ayrıca ölçüldü (187 başlık):
   eğitimde görülmemiş 60 başlıkta vergi 4'te 4, icra 2'de 2, enerji 3'te 0. Bu sayılar araç şemasında, her yanıtta, `status`
   çıktısında, sistem talimatında ve `mevzuat-mcp-rehberi.md` bölüm 4'te tekrarlanır. `konu` yayım teyidinde ve "düzenleme yok"
   sonucunda kullanılmaz; çıktıda elenen ve belirsiz kalem sayısı yazılır.
5. **BDDK ve BTK karar metinleri yerel arşivde.** BDDK'nin 964, BTK'nin 1.897 kararının tam metni 20.09.2026'da arşive eklendi.
   Bu iki kurumun canlı araması yalnız başlıktadır; karar içeriğine dair soru artık `tr_semantik_ara(kurum="bddk" | "btk")` ile
   sorulabilir. Ölçü: "idari para cezası" 419 BTK kararının metninde geçiyor, yalnız 9'unun başlığında geçiyor; "dolaylı pay
   sahipliği" 60 BDDK kararının metninde geçiyor, hiçbirinin başlığında geçmiyor.

### Düzeltildi

1. **İçtihat tarih süzgeci çalışmıyordu.** Bedesten tek taraflı tarih aralığını sessizce yok sayar: `+"işe iade"` için yalnız
   `date_from="2025-01-01"` verildiğinde 1.048 yerine süzgeçsiz 52.993 karar dönüyordu ve hiçbir uyarı gelmiyordu.
   `tr_ictihat_semantik_ara` yalnız `date_from` aldığı için tarih süzgeci o araçta hiç çalışmamıştı. Sunucu artık eksik ucu
   dolduruyor. Önceki sürümlerle "şu tarihten sonraki kararlar" diye daraltılmış araştırmalar bu gözle yeniden değerlendirilmelidir.
2. **Mevzuat RG tarih süzgeci.** Aynı kusur: yalnız `rg_date_from="2024-09-01"` 6 yerine 917 kanunun hepsini döndürüyordu.
3. **`tr_mevzuat_ara` sayfa boyu.** Rehber ve şema en çok 50 diyordu; Bedesten 20'den büyüğünü HTTP 400 ile reddediyor. Üst sınır 20.
4. **Haftalık regülasyon şablonu.** `reg-feed-haftalik-sablon.md` Resmî Gazete taramasını `tr_mevzuat_ara` tam metin aramasıyla
   yaptırıyordu (RG akışını vermez) ve EPDK, SPK, Rekabet, KVKK, BTK kararları için "connector'da yok, kurum sitesi" diyordu;
   sekiz kurum da `tr_kurum_karari_ara` içindedir. Şablon `tr_resmi_gazete_tara` ve `tr_kurum_karari_ara` ile yeniden yazıldı.
5. **Yerel arşiv olduğundan derin gösteriliyordu.** 19.404 belgelik semantik arşivin 13.313'ü (BDDK, BTK, Rekabet) yalnız karar
   başlığı taşıyordu; `tr_semantik_ara` o kurumlarda kararın metnini değil başlığını arıyordu. `yargi-mcp-rehberi.md` bölüm 4 artık
   kurum kurum neyin arandığını söylüyor. BDDK ve BTK metinleri eklendi; Rekabet bilinçli olarak başlıkta bırakıldı, çünkü metin
   araması canlı taraftadır (`tr_kurum_karari_ara(kurum="rekabet")` karar PDF'inin içinde arar).

### Değişti

1. `SYSTEM_PROMPT.md` bölüm 6 (Resmî Gazete satırı) ve bölüm 7 (madde 1 ile 4): `konu`, sorgusuz listeleme, sayfa boyu, tarih
   kontrolü, arşivin kurum bazında kapsamı.
2. `knowledge/references/mevzuat-mcp-rehberi.md` yeniden yazıldı (yeni bölüm 4, konu taraması);
   `knowledge/references/yargi-mcp-rehberi.md` bölüm 3, 4, 7, 8 ve 9; `knowledge/references/reg-feed-haftalik-sablon.md`;
   `knowledge/references/source-catalog.md`; `knowledge/skills/regulatory-legal__skills.md` (Tier 1'e Türkiye adımı).
3. Yerel arşiv 19.498 belge (20.09.2026 tazelemesi: 94 yeni karar). Tazeleme artık yalnız yeni kararları ekler; mevcut metin
   ve vektörlere dokunmaz.
4. İçtihat için `konu` süzgeci bilinçli olarak yapılmadı: Bedesten karar listesi metin taşımaz, yerel bir modelin eleyeceği
   girdi yoktur. Kurum kararlarında da yoktur: kurum zaten konudur.

### Yükleme

`SYSTEM_PROMPT.md` Custom Instructions alanına yeniden yapıştırılır. Project knowledge'da şu beş dosyayı yenileyin:
`knowledge/references/mevzuat-mcp-rehberi.md`, `knowledge/references/yargi-mcp-rehberi.md`, `knowledge/references/reg-feed-haftalik-sablon.md`, `knowledge/references/source-catalog.md`, `knowledge/skills/regulatory-legal__skills.md`.

---

## [1.8.1] — 2026-09-17 — *Ceza Muhakemesi Süreleri Yürürlükteki Metne Göre Düzeltildi*

> **Düzeltme sürümü.** Bilgi dosyalarındaki CMK kanun yolu süreleri 7499 sayılı Kanun'dan
> (RG 12.03.2024) önceki metne göreydi. Her süre 17.09.2026'da mevzuat.gov.tr'deki yürürlükteki
> metinle karşılaştırıldı. Talimat metni, connector adresleri ve skill yapısı değişmedi.

### Düzeltildi

| Hüküm | Eski bilgi | Yürürlükteki metin |
|---|---|---|
| CMK m. 273/1 istinaf | 7 gün, tefhim veya tebliğden | **İki hafta**, hükmün gerekçesiyle birlikte tebliğinden |
| CMK m. 291/1 temyiz | 15 gün, tefhim veya tebliğden | **İki hafta**, hükmün gerekçesiyle birlikte tebliğinden |
| CMK m. 268/1 itiraz (tutuklama ve adli kontrol dahil) | 7 gün | **İki hafta**, öğrenmeden |
| CMK m. 173/1 KYOK'a itiraz | 15 gün | **İki hafta**, tebliğden |

1. `knowledge/references/cmk-rehberi.md`: işlem tabloları, süre tablosu ve "tipik hatalar". Rehber
   "istinaf süresini 2 hafta sanmak"ı hata sayıyordu; bugün doğru cevap budur. Uyarı tersine
   çevrildi, 7499 değişikliği ayrıca belirtildi.
2. `knowledge/references/cmk-gorevli-rehberi.md` ve `knowledge/skills/criminal-defense__skills.md`:
   tutukluluk itirazı süresi ve tutuklama ile adli kontrol kararlarına itirazın inceleme mercii
   (asliye ceza mahkemesi hâkimi, m. 268/3-b, 7331 s.K.).
3. `knowledge/skills/advocacy-legal__skills.md`: `ceza-dilekce` süre ön-kontrol tablosu ve süre
   haritasındaki CMK satırı.
4. `knowledge/references/dilekce-teknikleri-rehberi.md`: "süre kaçırma" maddesindeki CMK süreleri.

### Yükleme

Project knowledge'da yukarıdaki beş dosyayı yenileyin. `SYSTEM_PROMPT.md` yalnız sürüm etiketinde
değişti; yeniden yapıştırmak zorunlu değil.

---

## [1.8.0] — 2026-09-13 — *ArthurMask: Belgeler Bilgisayardan Çıkmadan Maskelenir*

> **Gizlilik sürümü.** Müvekkil belgeleri Claude'a verilmeden önce avukatın kendi Windows
> bilgisayarında maskelenebilir. Yeni yerel program **ArthurMask 1.0.0**, ArthurLegal GitHub'daki
> [`arthur-mask` sürümüne](https://github.com/beerbottle90/ArthurLegal/releases/tag/arthur-mask) kurulum dosyası olarak eklendi (`ArthurMask-Kurulum.exe`, yaklaşık 1 GB).
> Connector adresleri ve mevcut skill'ler değişmedi.

### Eklendi

1. **ArthurMask (yerel gizlilik kapısı).** Word, UYAP UDF, PDF, taranmış belge (yerel OCR),
   .txt ve .md. Adlar, şirketler, TCKN, VKN, IBAN, adres, telefon, e-posta, doğum tarihi, dosya
   numarası, pasaport ve plaka `{{KİŞİ-01}}`, `{{ŞİRKET-02}}`, `{{TCKN-01}}` gibi etiketlere
   dönüşür; gerçek değerler her dosya için ayrı şifreli kasada kalır. Claude yalnız maskeli metni
   alır; cevap bilgisayarda gerçek adlara geri çevrilip Word veya UDF olarak açılır, revizyonlar
   orijinal belgeye izli değişiklik olarak işlenir. Türkçe, İngilizce, Azerbaycanca; iki sütunlu
   iki dilli sözleşmeler tablo yapısını korur. Tamamen çevrimdışı; model ve OCR kurulum dosyasının
   içinde.
2. **Dört koruma.** İnceleme ekranı (belirsiz tespitler avukat onayına), kırmızı hat (savunma
   stratejisi, uzlaşma sınırı, özel nitelikli veri, içeriden öğrenilen bilgi gerekçe yazılmadan
   gönderilmez), çıkış kapısı (Claude'a giden her yanıt kasaya karşı son kez taranır), "Claude'a
   giden" kaydı ve sızıntı denetimi.
3. **Sistem talimatında bölüm 9, ArthurMask.** `arthur_mask_belgeler`, `arthur_mask_belge_getir`,
   `arthur_mask_belgeyi_revize_et`, `arthur_mask_teslim` araçlarının kullanımı: etiketler harfi
   harfine korunur, gerçek değer tahmin edilmez, etiket hiçbir araştırma sorgusuna konmaz, revizyon
   tek paragraf veya hücreden birebir `eski` ile yapılır. Sohbete tanımlanabilir müvekkil verisi
   yapıştırılırsa sohbet başına en çok bir kez, işi durdurmayan kısa hatırlatma.
4. **`knowledge/references/arthur-mask-rehberi.md`.** Claude'un kurulum, günlük kullanım, sorun
   giderme ve sınırlar hakkındaki soruları cevaplaması ve araçları doğru kullanması için
   (referans 93 → 94, knowledge dosyası 127 → 128).
5. **`ARTHUR-MASK.md` ve `ARTHUR-MASK-EN.md`.** Avukata yönelik adım adım kullanım rehberi ve SSS.
6. **Kurulum.** `KURULUM.md` Adım 5 ve `INSTALLATION.md` Step 5: indirme, SmartScreen, Claude
   Desktop'u yeniden başlatma, doğrulama, kurtarma anahtarı. Sonraki adımlar birer numara kaydı
   (OpenSanctions 6, büro profili 7, cold-start 8). Gereksinimler, SSS ve güncelleme notları yenilendi.

### Değişti

1. Sistem talimatında Araç çağrısı disiplini ve sonraki bölümler 10 ile 14 arası yeniden numaralandı;
   iç atıflar etkilenmedi. Çekilen içerik kuralına ArthurMask eklendi.
2. Knowledge dosyalarındaki müvekkil ve karşı taraf yer tutucularında terim "takma ad" olarak
   birleştirildi (ArthurMask terminolojisiyle uyum; içerik değişmedi).
3. `ATTRIBUTION.md`: ArthurMask kurulum dosyasındaki üçüncü taraf açık kaynak bileşenler.

### Sınırlar (bilerek)

1. **Yalnız Claude Desktop (Windows).** claude.ai web ve mobil uygulamalarda çalışmaz: uzak
   connector'lar Anthropic'in bulutundan çağrılır, bulut kullanıcının bilgisayarındaki programa
   ulaşamaz. ArthurLegal Project'ini Claude Desktop'tan açın; Project'ler web ile masaüstü
   arasında ortaktır.
2. **Takma adlandırma, anonim hâle getirme değil.** Gerçek değerler kasada durur; maskeli metin
   kişisel veri niteliğini sürdürebilir. Tespit olasılığa dayalıdır.
3. **Maskelenmeyenler.** Tarihler ve tutarlar bilinçli olarak; Word içindeki resim ve gömülü
   nesneler, taramalardaki el yazısı, imza, kaşe ve QR kod kapsam dışı.
4. **Kurulum dosyası kod imzalı değil.** SmartScreen uyarısı: Ek bilgi, Yine de çalıştır.
5. **Sorumluluk kullanıcıdadır.** KVKK, Avukatlık Kanunu m. 36 sır saklama yükümlülüğü, ticari sır ve gizlilik
   sözleşmeleri ArthurMask kullanılsa da avukat ve büro bakımından devam eder.

### Yükleme

`SYSTEM_PROMPT.md` yeniden yapıştırılır. `knowledge/references/arthur-mask-rehberi.md` Project
knowledge'a eklenir; yer tutucu terimi değişen profil ve skill dosyalarını da yenilemek isterseniz
`knowledge/` klasörünü yeniden yükleyin. ArthurMask için Adım 5; Project Claude Desktop'tan açılır.

---

## [1.7.0] — 2026-09-06 — *Türkiye Aynı Connector'da: `tr_` Öneki, 8 Düzenleyici Kurum, Semantik Arşiv*

> **Kaynak sürümü.** Türk hukuku artık ArthurLegal MCP'nin içinde: aynı uç
> (`arthurlegal-mcp.fly.dev/mcp`), auth yok, önek `tr_`, 23 araç. 81 yerine
> **104 araç**, 14 yerine **15 backend**. Ayrı Türk hukuku connector'ı gerekmez.

### Değişti

1. **TR birincil yolu.** Mevzuat, içtihat, AYM, Uyuşmazlık, Resmî Gazete ve düzenleyici
   kurum kararları `tr_` araçlarından çekilir. Kaynak: `github.com/beerbottle90/arthurlegal-mcp/tree/master/arthur-tr-hukuk-mcp`
   — standart kütüphane, ücretli arama anahtarı yok, uç bilgisi saidsurucu/yargi-mcp ve
   mevzuat-mcp'den (MIT). TR Legal MCP (yargi-mcp-pro, OAuth) **isteğe bağlı ikinci
   connector** oldu; yalnız AİHM, KİK, Sayıştay, Reklam Kurulu, KDK, TBB ve HSK için kullanılır
   (Adım 4d).
2. **Düzenleyici kurumlar tek arayüzde.** `tr_kurum_karari_ara(kurum=…)`: Rekabet (10.368 karar,
   PDF metninde arama), EPDK (Kurul kararları ağacı: elektrik, doğal gaz, petrol, LPG, denetim;
   3.744 karar, belge metinleriyle), SPK (haftalık bültenler 2005–2026, bülten içi arama), BDDK
   (962 Kurul kararı), KVKK (karar özetleri), BTK (1.904 karar), GİB (özelgeler), Sigorta Tahkim
   (66 dergi, 652 hakem kararı). Her sonuç kayıttan üretilen `citation` taşır.
3. **Semantik arşiv.** `tr_semantik_ara`: 19.404 belge FTS5 + trigram + Voyage `voyage-4-lite`
   vektörleriyle indeksli; `mode="semantic"` kelime paylaşmayan kararı bulur ("bir bankanın
   faaliyet izninin kaldırılması" → BDDK kararları). Noktasız ı genişletmesi: `aydinlatma`
   `aydınlatma`yı bulur.
4. **Mevzuat araçları.** `tr_mevzuat_icindekiler` + `tr_mevzuat_madde_getir` (madde ağacı ve
   tek madde), `tr_mevzuat_gerekce` (kanun gerekçesi, artık çalışıyor), `tr_resmi_gazete_tara`
   (tarih aralığında fihrist araması). 60'tan fazla knowledge dosyasındaki çağrı örnekleri ve
   parametre adları (`phrase` → `query`, `court_types` → `courts`, `birimAdi` → `chamber`,
   `mevzuat_no` → `number`, `keywords` → `query`) yeni araçlara çevrildi; `yargi-mcp-rehberi.md`
   ve `mevzuat-mcp-rehberi.md` baştan yazıldı. Atıf etiketi `[ArthurLegal TR, …]`.
5. **Çıkarılanlar, dürüstçe.** KİK, Sayıştay, TÜRKPATENT ve İSTAÇ ArthurLegal MCP'de yoktur
   çünkü resmî uçları çalışmıyor (EKAP 500, WAF 418, reCAPTCHA, DNS). Sistem promptu bunları
   açıkça söyler; asistan bu kurumlar için "çekilmedi" der, sonuç uydurmaz.
6. **Düzeltmeler.** Önceki paketlerdeki EPDK Kurul kararı adresi (`3-0-0-94/karar-tarihi`)
   yönetmelik sayfasıydı; gerçek ağaç `son-kurul-kararlari/<piyasa>` sayfaları. Kurulum,
   README ve atıf dosyaları yeni yapıya göre yenilendi.

### Yükleme

`SYSTEM_PROMPT.md` yeniden yapıştırılır; `knowledge/` klasörünün tamamı Project knowledge'a
yeniden yüklenir (çağrı örnekleri değişti). Connector: Adım 4 (ArthurLegal MCP); isteğe bağlı
Adım 4d (TR Legal MCP).

---

## [1.6.2] — 2026-09-04 — *Dört Yargı Çevresi Daha: UK · AB · Japonya · GLEIF*

> **Kapsam sürümü.** ArthurLegal MCP'ye dört sunucu eklendi. Connector adresi
> değişmedi — aynı uç, 63 yerine **81 araç**, 10 yerine **14 backend**.

### Talimat revizyonu (2026-09-05, sürüm numarası değişmedi)

`SYSTEM_PROMPT.md` yeniden yazıldı (madde 1 ile 5); aynı gün knowledge seti de elden geçirildi (madde 6). Custom Instructions alanı yeni prompt'la değiştirilir; madde 6'daki dosyalar Project knowledge'a yeniden yüklenir.

1. Yazım ve biçim kuralları eklendi: emoji ve renkli daire yok, uzun ve kısa tire yok, başlık ve kalın en azda, madde işaretli liste yok, tablo yalnız istenirse ve tercihen dosya olarak. Amaç, cevabın olduğu gibi e-posta gövdesine yapıştırılabilmesi. Önem dereceleri kelimeyle yazılır (Bloklayıcı, Yüksek, Orta, Düşük); atıf kalıplarında alanlar virgülle ayrılır. Bu kurallar knowledge dosyalarındaki şablonların üstündedir.
2. Dosya üretimi kuralları eklendi: docx, xlsx, pptx yazarı `ArthurLegal`; izlenen değişiklik ve Word yorumlarında `w:author="ArthurLegal"`, `w:initials="AL"`; yorum metinleri aynı yazım kurallarına tabi; dosya adları alt çizgili.
3. TR Legal MCP bölümü canlı araç listesine göre yeniden yazıldı (`mevzuat_ara`, `mevzuat_getir`, `ictihat_ara`, `semantik_ictihat_ara`, `kurum_karari_ara`, `resmi_gazete_fihrist` vb.); `search_mevzuat`, `search_bedesten_unified` gibi artık var olmayan adlar kaldırıldı.
4. ArthurLegal MCP bölümü düzeltildi: 14 backend ve 81 araç; önek başına araç sayıları `status` çıktısıyla eşitlendi; altı sunucu için ayrı connector kurulumunu anlatan bölüm kaldırıldı (hepsi tek uçta); UK, AB ve Japonya için çift yönlendirme (WebFetch ve MCP) tek satıra indirildi, MCP önce, WebFetch yedek. Üç ayrı kaynak listesi (yönlendirme, atıf kalıbı, rehber) tek tabloda birleştirildi.
5. Araç çağrısı disiplini eklendi: bağımsız aramalar aynı turda, `status` yalnız gerektiğinde, `legal_research_guide` sohbette en fazla bir kez.
6. Knowledge seti elden geçirildi (aynı gün): TR Legal MCP'nin artık var olmayan araç adlarını kullanan her çağrı ve atıf (`search_bedesten_unified`, `search_mevzuat`, `search_gib_ozelge` ve 30 kadar başka ad; 60'tan fazla dosya) canlı connector'ın 17 aracına ve gerçek parametre adlarına çevrildi; daire adları Bedesten kodlarına (`H9`, `D13`, `HGK`, `IDDK`) dönüştürüldü; `yargi-mcp-rehberi.md` ve `mevzuat-mcp-rehberi.md` şemalara göre yeniden yazıldı. ArthurLegal MCP rehberlerindeki öneksiz araç adları öneklendi (`az_`, `scholar_`, `contracts_`, `uk_`), "on yargı çevresi" ve tekil sunucu araç sayıları düzeltildi, altı rehberdeki Ollama kurulum notu üretim ucunun gerçek yapılandırmasıyla (Voyage `voyage-4-lite`) değiştirildi, `de_coverage` eklendi. Kırık atıflar düzeltildi (Law Firm paketinde `company-profile.md` yerine `firm-profile.md`; Corporate paketinde yer tutucu KAP rehberi adı; var olmayan profil dosyası). `redline-konvansiyonlari-rehberi.md` yazar, yorum ve başlık kurallarına göre yeniden yazıldı; INSTALLATION ve README sayımları güncellendi. Bu dosyaların Project knowledge'a yeniden yüklenmesi gerekir.

### Eklendi

| Önek | Kaynak | Araç |
|---|---|---|
| `uk_` | legislation.gov.uk (The National Archives, OGL v3.0) | 5 |
| `eu_` | CELLAR — AB mevzuatı + CJEU içtihadı | 4 |
| `jp_` | e-Gov 法令API v2 (Dijital Ajans) | 5 |
| `gleif_` | GLEIF — küresel LEI kütüğü | 4 |

Dördü de **passthrough**: yukarı akış canlı sorgulanıp sonuçlar bellekte
yeniden sıralanıyor. Yerel indeks yok, dolayısıyla taranacak, bakımı yapılacak
veya bayatlayacak külliyat da yok.

### Neden bu dördü — her biri belirli bir yanıltmayı kapatıyor

Aşağıdakiler dokümandan değil, **gerçek sorgu atılarak** bulundu.

- **🇬🇧 Sessizce yok sayılan filtre.** legislation.gov.uk `year=` sorgu
  parametresini kabul edip yok sayıyor: aynı toplam, aynı ilk sonuç. Filtrelenmiş
  görünen filtresiz liste. Yıl **yola** konuyor. Ayrıca birkaç `data.xml` yolu
  veri yerine web sayfası döndürüyor; bu artık hata olarak bildiriliyor, boş
  sonuç diye geçiştirilmiyor.

- **🇬🇧 Tadil tuzağı — sürümün asıl kazancı.** Revize metin yalnızca belirli bir
  tarihe güncel. **Equality Act 2010'da 24 tadil yürürlükte ama metne
  işlenmemiş.** `uk_get_effects` + `unapplied_only` bunları bulmak için tüm
  beslemeyi tarıyor; tek sayfa filtrelemek, o sayfada olmadığı için "yok" derdi.
  Tarama bitmezse `complete_scan: false` diyor — sayı bir taban, toplam değil.

- **🇯🇵 Adının tersini söyleyen alan.** `remain_in_force` aslında 残存効力:
  *ilga edilmiş* bir kanunun artakalan etkisi. Yürürlükteki kanunlar `False`
  taşıyor — ilk denemede Yerel Özerklik Kanunu "yürürlükte değil" çıktı. Yürürlük
  artık `current_revision_status` + `repeal_status`'tan hesaplanıyor, dört kontrol
  kanunuyla doğrulandı. `as_of` yalnızca 2017-04-01'den itibaren çalışıyor;
  daha erken tarih sessizce güncel metne düşmüyor, açıkça reddediliyor.

- **🇪🇺 JS kabuğu.** `eur-lex.europa.eu` belge yolları her istek için Resmî
  Gazete tarih dizinini döndürüyor — sorunsuz parse olan, istenmeyen içerik.
  CELLAR sunucudan çalışan tek yol: CELEX → 303 → SPARQL manifestation →
  `DOC_1`. Konsolide metinler işaretleniyor: **hukuki bağlayıcılıkları yok.**

- **🌍 İki ayrı statü.** GLEIF'te ACTIVE bir şirket LAPSED bir LEI taşıyabilir —
  "veri bayat" demek, "şirket tasfiye" değil. Ve "ana şirket yok" üç ayrı bulguyu
  (yok · LEI'si yok · açıklama hukuken engelli) tek 404'e indiriyor; belirsizlik
  olduğu gibi döndürülüyor.

### Sınırlar

- **🇬🇧 ve 🇯🇵 içtihat içermez.** İngiliz hukuku common law'dur: bir maddenin
  anlamı çoğu kez bu sunucuların göremediği kararlarla yerleşir. Cevap mahkeme
  uygulamasına dayanıyorsa "içtihat kontrol edilmedi" denir.
- **GLEIF ticaret sicili değildir** — beyan, sermaye, yönetici, finansal veri yok.
- UK'nin resmî MCP sunucusu (`legislation-mcp-ts`) ürün politikası gereği yalnız
  loopback'e bağlıdır; barındırmak politikayı çiğnerdi. Aynı kamuya açık veriye
  sitenin açık XML/Atom uçlarından gidildi, hiçbir şey yeniden dağıtılmıyor.

---

## [1.6.1] — 2026-09-04 — *On MCP Connector Tek Uçta*

> **Dağıtım sürümü.** Paketin içeriği değişmedi; ona erişim yolu değişti. Daha
> önce ayrı ayrı bağlanan on MCP sunucusu tek bir kalıcı adresin arkasında
> toplandı — kullanıcı bir connector girer ve arkasına yaslanır.

### Değişti

- **Tek connector.** `https://arthurlegal-mcp.fly.dev/mcp` — auth yok, 63 araç.
  Yerini aldığı on connector: e-qanun · LexScholar · ResourceContracts · de-eli ·
  nl-rechtspraak · pl-sejm · at-ris · ie-statutebook · fi-finlex · es-boe.
  Adres kalıcıdır; geçici tünel adresleri (`*.trycloudflare.com`) her yeniden
  başlatmada değişiyor ve connector'ı **sessizce** kırıyordu — tanım doğru
  görünüyor, çağrılar düşüyordu.

- **Araç adları artık yargı çevresi önekli** — `az_` `at_` `de_` `nl_` `pl_`
  `es_` `fi_` `ie_` `scholar_` `contracts_`. Bu şart: alttaki sunucularda
  `get_act` **beş ayrı şey**, `search_legislation` üç ayrı şey demek. Öneksiz
  birleştirilseydi İspanyol hukuku sorusu Fin mevzuatıyla cevaplanabilirdi.
  Tüm referanslar, system prompt ve kurulum rehberleri önekli adlara geçirildi.

- **Dokuz ayrı `server_status` yerine tek `status`.** Her yargı çevresinin
  indeks büyüklüğünü, `index_coverage` aralığını ve semantiğin açık olup
  olmadığını bir seferde verir. Yüklenemeyen bir yargı çevresi **duyurulur**;
  sessizce boş sonuç dönmez — "sonuç yok" ile "aranmadı" farklı cevaplardır.

- **Araç sayıları düzeltildi.** System prompt bağımsız sunucuların sayılarını
  yazıyordu; toplayıcıda her sunucunun `server_status`'ı tek `status`a indiği
  için hepsi bir eksik: NL 6→5 · PL 6→5 · AT 4→3 · IE 5→4 · FI 5→4 · ES 6→5 ·
  DE 14→15.

### Bilinmesi gereken sınırlar

- **Kapsam dışında sessiz kalmaz, en yakınını döndürür.** Aradığın kanun
  indekste yoksa arama "kapsam dışı" demez — en yakın komşuyu döndürür.
  Ölçüldü: Finlandiya'ya *"iş sözleşmesi feshi"* sorulduğunda seyahat belgesi
  ve balıkçılık yönetmeliği döndü, çünkü İş Sözleşmeleri Kanunu indeksin
  2024-2025 diliminde yok. `status` aracının `index_coverage` alanını oku.

- **İndeks derinliği yargı çevresine göre değişir.** İspanya konsolide
  külliyatın tamamını taşır (12.376 akt) ve diller arası semantik arama orada
  ölçülerek doğrulandı: Türkçe *"kişisel verilerin korunması"* → LO 15/1999,
  LO 7/2021 ve AEPD Talimatı. Hollanda içtihat indeksi iki haftalık bir dilimdir
  ve karar metni içermez, yalnızca künye — Rechtspraak karar başına ayrı istek
  ister. Hollanda **mevzuatı** bundan etkilenmez (`nl_search_legislation` tüm
  KOOP deposunda tam metin arar) ve `nl_get_decision` kararın tam metnini
  anında getirir.

- **Kimlik doğrulama yok.** Adresi bilen herkes tüm araçları çağırabilir.
  Araçlar kamuya açık kaynaklarda arama yapar; müvekkil adı, dosya numarası
  veya gizli taslak sorguya konmaz.

### Düzeltildi

- `es-boe/crawl.py` belgesi `materias` konu etiketlerini indekslediğini
  yazıyordu; kod onları indekslemiyor (BOE onları yalnızca akt-detay ucunda
  veriyor). Konu sinyali başlıktan gelir.

---

## [1.6.0] — 2026-08-30 — *Kaynak Denetimi: 7 Kırık Düzeltme + 6 Yeni Yargı Çevresi*

> **Doğrulama sürümü.** Paketteki her MCP ve her WebFetch/REST kaynağına **gerçek
> sorgu** atıldı; status kodu değil, dönen veri incelendi. Yedi kırık kaynak
> düzeltildi, altı yeni yargı çevresi eklendi — hepsi canlı endpoint testiyle.
>
> Paket: 16 plugin · **28 yargı çevresi** · 8 MCP · 118 knowledge dosyası
> (16 birleşik skill + 84 referans + 10 profil + 7 agent + firm-profile)

### Düzeltildi — canlı testle tespit edilen kırık kaynaklar

- **🔴 EUR-Lex tam metin zinciri (en yüksek etkili).** `eur-lex.europa.eu/legal-content/...`,
  `search.html` ve `eli/...` yollarının **hiçbiri WebFetch ile belge döndürmüyor** —
  JS kabuğu geliyor, içerik Resmî Gazete tarih indeksi oluyor. GDPR, Direktif 2019/944
  ve serbest metin araması ayrı ayrı doğrulandı. Çalışan **CELLAR üç adımı** belgelendi
  (`resource/celex/{CELEX}` → 303'ten UUID → SPARQL ile dil manifestation'ı →
  `{manif}/DOC_1`) ve GDPR (EN) + Dir. 2019/944 (RO) üzerinde kanıtlandı.
  `eu-legislation-rehberi.md` + `eurlex-cellar-rehberi.md`.
- **🔴 Alman NeuRIS host'u.** `api.rechtsinformationen.bund.de` **hiç var olmadı**
  (NXDOMAIN). Doğru host `testphase.rechtsinformationen.bund.de` ile değiştirildi ve
  mevzuat + içtihat uçları canlı doğrulandı. `gesetze-im-internet.de` /
  `rechtsprechung-im-internet.de` erişilemezliği yeniden doğrulandı; **de-eli MCP'nin
  `de_rii_*` araçlarının bu engelden etkilenmediği** not edildi.
- **🔴 Romanya erişimi.** `legislatie.just.ro` bağlantıyı düşürüyor (TLS kuruluyor,
  sunucu `close_notify` göndermeden kapatıyor); `cdep.ro`, `scj.ro`, `idrept.ro` de
  erişilemez, `ccr.ro` 503. Birincil kaynak **EUR-Lex CELLAR Romence tam metne**
  taşındı; `portal.just.ro`, `just.ro/legislatie`, `anre.ro` çalışan yollar olarak
  eklendi; `lege5.ro` ücretsiz katmanı **"konsolide değil"** uyarısıyla belgelendi.
- **🔴 OpenCaseLaw.ch REST yedeği.** `mcp.opencaselaw.ch/api/*` yollarının **hepsi 404** —
  böyle bir REST endpoint'i yok. Yanıltıcı "yedek" kaldırıldı; connector yokken
  izlenecek adımlar ve **atıf uydurma yasağı** yazıldı.
- **🔴 AB yaptırım endpoint'i.** `sanctionsmap.eu/api/v1/sanction` **404**; ayrıca
  sanctionsmap bir isim-arama API'si değil. İsim taraması OpenSanctions'a, resmî kayıt
  doğrulaması **AB FSF konsolide listesine** (CSV/XML, canlı doğrulandı) yönlendirildi.
  BM listesi için de çalışan tek yol (`consolidated.xml`) düzeltildi.
- **🟠 ILO NATLEX (AZ).** Eski ve yeni host'ların ikisi de **403**. e-qanun MCP'ye
  yönlendirildi (zaten daha güncel ve **statü doğrulamalı**).
- **🟠 CourtListener `citation-lookup/`.** Token başlığı istiyor (**401**), WebFetch
  başlık gönderemez. Atıf doğrulaması `analyze_citations` / `extract_citations` MCP
  araçlarına taşındı; camelCase↔snake_case alan adı tuzağı belgelendi.

### Eklendi — 6 yeni yargı çevresi (hepsi canlı API testiyle)

- **🇳🇱 Hollanda** — KOOP SRU **tam metin** mevzuat araması (1961/20991 ayrışması
  doğrulandı) + Rechtspraak Open Data **3.751.381 ECLI**. ⚠️ İçtihatta **serbest metin
  araması yok** ve tanınmayan parametreler **sessizce yok sayılıyor** — bu tuzak
  baseline karşılaştırmasıyla belgelendi.
- **🇵🇱 Polonya** — Sejm **ELI API'si**: başlıkla arama, `text.html`/`text.pdf` tam
  metin ve **`status` alanı** (`obowiązujący`). Statü, AZ kalıbındaki gibi atıfın parçası.
- **🇦🇹 Avusturya** — RIS OGD **v2.6** (⚠️ v2.5 artık 404): mevzuat **ve** OGH/VwGH/VfGH
  içtihadı tek API'de, tam metin aramasıyla.
- **🇮🇪 İrlanda** — Irish Statute Book ELI, **madde düzeyinde** erişim.
- **🇫🇮 Finlandiya** — Finlex açık veri **Akoma Ntoso REST API'si**; `{lang@sürüm}`
  tuzağı belgelendi.
- **🇪🇸 İspanya** — `xml.php` belge XML'i + günlük `sumario`. ⚠️ Konsolide mevzuat
  API'si `Accept` başlığı istediği için WebFetch'e kapalı — MCP adayı olarak işaretlendi.

- **`references/MCP-ROADMAP.md`** — hangi yargı çevresi için MCP yazılmalı, hangisi
  için gerekmiyor: canlı test kanıtına dayalı sıralama, semantik arama tasarımı ve
  mevcut 8 MCP'nin sağlık tablosu.

### Bilinen sorun

- **🇱🇺 Lüksemburg pakete alınmadı.** İlk taramada Legilux ELI URL'leri
  HTTP 200 döndürdüğü için çalışıyor sanıldı; içerik doğrulandığında her
  URL'in aynı **2.116 baytlık boş Angular kabuğunu** döndürdüğü görüldü.
  `api/v1` 401, `/sparql` SPA, `sitemap.xml` ve `/oai` 404, içerik
  müzakeresi yine kabuk — **agent'a açık hiçbir yol yok.** Rehber ve
  yargı çevresi kaydı kaldırıldı; gerekçe `MCP-ROADMAP.md`'de duruyor.
  *Ders: HTTP 200 "çalışıyor" demek değildir.*

- **OpenSanctions API anahtarı public repo'da gömülü** (`opensanctions-rehberi.md`).
  Anahtarın **hâlâ geçerli olduğu** doğrulandı. Rotasyon + connector header'ına taşıma
  önerilir; bu sürümde **bilinçli olarak değiştirilmedi** (paket sahibinin kararı).
- **sbirka-mcp (CZ)** endpoint'i canlı ama **401** — connector yetkilendirilmeden
  `cek-hukuku-rehberi.md` çalışmaz.
- **İsrail ve BAE** rehberleri, resmî portalların agent'a kapalı olduğunu (403)
  dürüstçe belgeliyor; bu iki yargı çevresinde otomatik araştırma kapasitesi yoktur.

---

## [1.5.0] — 2026-08-29 — *OSS Kaynak Dalgası + Alman Hukuku MCP + 8 Yeni Yargı Çevresi*

> **Kaynak katmanı sürümü.** Bir yeni MCP sunucusu (de-eli — Alman mevzuatı,
> içtihadı ve yasama belgeleri, 14 araç), 13.08.2026 OSS kaynak dalgasının
> tamamı, sekiz yeni yargı çevresi rehberi ve sekiz yeni `legal-research`
> skill'i. Mevcut plugin'lerin skill içeriği değişmedi.
>
> Paket: 16 plugin · 22 yargı çevresi · 8 MCP · 110 knowledge dosyası (16 birleşik skill + 76 referans + 10 profil + 7 agent + firm-profile)

### Eklendi

- **de-eli MCP — Alman hukuku (BİRİNCİL, 14 araç).** Dört üst kaynak tek uçta:
  NeuRIS federal mevzuat (BMJV), rechtsprechung-im-internet.de (BVerfG, BGH,
  BAG, BFH, BVerwG, BSG, BPatG için **tam** külliyat), Open Legal Data (16 eyalet
  dahil, tek tam metin araması) ve Bundestag DIP (Drucksachen, gerekçeler,
  tutanaklar). Rehber: `references/de-eli-mcp-rehberi.md`. Skill:
  `/legal-research:alman-hukuku`. Atıf sözleşmesi: her yanıt `eli_uri` / `ECLI`,
  `human_readable_citation` ve `source_url` taşır — **atıf dizesi asla kurulmaz**.
- **OSS kaynak dalgası (13.08.2026) — 10 referans.** `abd-atif-dogrulama` ·
  `pii-redaksiyon` · `gleif` · `edgar` · `uk-legislation-mcp` · `eurlex-cellar` ·
  `japan-egov-api` · `france-dila` · `echr-hudoc` + makine-okur `oss-source-catalog.json`.
  89 aday → 48 bağımsız vet kararı; beş değişmez (resmî provenans, açık lisans,
  kimlik bilgisisiz erişim, aktif bakım, kaynak + çekim tarihi atıf disiplini).
- **Sekiz yeni yargı çevresi (14 → 22).** BAE · Çekya · Gürcistan · İsrail ·
  Orta Asya (KZ + UZ) · Romanya · Ukrayna · Yunanistan.
- **Sekiz yeni `legal-research` skill'i (4 → 12).** `alman-hukuku` ·
  `abd-atif-dogrulama` · `karsi-taraf-kimlik` · `uk-mevzuat` · `ab-mevzuat` ·
  `jp-mevzuat` · `fr-mevzuat` · `echr-ictihat`.
- **İsviçre emtia ticareti uyum çerçevesi** (`isvicre-emtia-ticareti-rehberi.md`):
  AML/GwG · SECO yaptırım · OR 964 kurumsal due diligence · FinSA/FinIA. İsviçre
  merkezli bir emtia ticaret kolu olan gruplar için; OpenCaseLaw.ch MCP + SECO +
  OpenSanctions üzerinden çalışır.
- **Dört REST kaynağına "MCP connector olarak eklemek" bölümü** (`gleif` ·
  `edgar` · `eurlex-cellar` · `japan-egov-api`): sarmalanacak sözleşme (base URL,
  araç yüzeyi, auth, hız sınırı, lisans), bu ekosistemde kanıtlanmış sarma kalıbı,
  port konvansiyonu ve claude.ai bağlama adımları. **Hazır endpoint verilmedi** —
  bu dördünün MCP sunucusu yok; olmayan bir adres yazmak yerine sarmalamayı
  mümkün kılan sözleşme verildi. WebFetch rotası bağlayıcısız çalışmaya devam eder.

### Değişti

- `germany-legislation-rehberi.md` artık MCP'yi birincil yol olarak gösteriyor.
  Rehberde kayıtlı **ECONNREFUSED** ölçümü MCP rotasında görülmez; çağrıyı
  sunucu kendi tarafında yapar, istemcinin çıkış ağı devreye girmez.
- Kaynak yönlendirme matrisine on satır eklendi; Almanya WebFetch satırından
  çıkarılıp MCP satırına taşındı.
- `cin-hukuku` · `switzerland-caselaw` · `seveso-buyuk-kaza` · `courtlistener`
  (+ Corporate'ta `mevzuat-mcp`) rehberleri güncel içerikle tazelendi.

### Düzeltildi

- **Kırık çapraz atıflar.** `opensanctions-rehberi.md` var olmayan bir dosyaya
  işaret ediyordu; Law Firm'de `turkpatent-rehberi.md` ve üç rehber yanlış profil
  dosyasını çağırıyordu. Paket genelinde kırık iç atıf kalmadı.
- **Artık müşteri tanımlayıcıları.** Law Firm'de iki referans dosyası
  (`kap-esirket-webfetch`, `reg-feed-haftalik-sablon`) URL'lerde bir BIST kodu
  taşımaya devam ediyordu; `[BIST KOD]` yer tutucusuna çevrildi. GLEIF rehberinin
  çalışılmış örneği de müşteriyi ele veriyordu — yerine canlı GLEIF üzerinde
  28.08.2026'da doğrulanmış nötr bir örnek kondu (Siemens AG Österreich → Siemens
  AG); örnek, rehberin "aynı marka, farklı tüzel kişi" dersini birebir gösteriyor.

---

## [1.4.0] — 2026-07-26 — *Copilot Studio MCP Senkronu: e-qanun · LexScholar (DergiPark) · ResourceContracts*

> **Kaynak katmanı sürümü.** Üç yeni MCP sunucusu, bir yeni plugin, bir yeni
> pratik profil ve bağlayıcı bir araç-kullanım disiplini eklendi. Mevcut
> 15 plugin'in skill içeriği değişmedi; her birine yalnızca kaynak yönlendirme
> bloğu eklendi.

### Eklendi

**1 yeni pratik alan (plugin) — `legal-research` (kaynak katmanı):**

- `/legal-research:kaynak-secimi` — kaynak yönlendirme matrisi, kaynak
  hiyerarşisi, 100 saniye kuralı, **meslek sırrı sınırı (Av. K. m. 36)**,
  "araç ne tutmuyor" kontrolü.
- `/legal-research:az-mevzuat` — e-qanun MCP; akt arama + **yürürlük statüsü
  doğrulaması** + madde metni.
- `/legal-research:karsilastirmali-doktrin` — LexScholar MCP; Türk + yabancı +
  karşılaştırmalı akademik doktrin.
- `/legal-research:sozlesme-emsali` — ResourceContracts MCP; imzalı PSA/JOA
  emsali ve kloz benchmark.

> `legal-research` bağımsız bir pratik alan değil, **kaynak katmanıdır** —
> dilekçenin, mütalaanın ve görüşün altındaki kaynağı besler.

**1 yeni pratik profil:**

- `profiles/legal-research.md` — kaynak hiyerarşisi tablosu, DergiPark dergi
  eşlemesi, meslek sırrı sınırı, 100 saniyenin dosya planlamasına etkisi,
  **araştırma notu asgari içeriği** (7 madde) ve "bu büroda kabul edilmeyen
  yaygın hatalar" listesi.

**3 yeni MCP sunucusu (self-hosted, auth'suz):**

| MCP | Rol | Kapsam |
|---|---|---|
| **e-qanun** | **BİRİNCİL** — AZ mevzuatı | Adalet Bakanlığı'nın resmî `api.e-qanun.az` veritabanı; 6 araç; **yürürlük statüsü** (`Qüvvədədir` / `Ləğv olunmuş`) doğrulamalı |
| **LexScholar** | **İKİNCİL** — hukuk doktrini | 10 açık erişim indeksi federe: DOAJ · SciELO · HAL · Dialnet · OpenAIRE · Law Review Commons · OpenAlex · Crossref · Unpaywall · **DergiPark**; 6 araç |
| **ResourceContracts** | **EMSAL** — imzalı sözleşme | 5.125 sözleşme, 107 ülke, 141 emtia + uzman kloz anotasyonları (NRGI/CCSI/Dünya Bankası); 9 araç |

**3 yeni referans dosyası:**

- `eqanun-mcp-rehberi.md` · `lex-scholar-rehberi.md` · `resourcecontracts-rehberi.md`

**Türk doktrini artık araçla aranabiliyor.** DergiPark'ın **resmî OAI-PMH** ucu
LexScholar'ın onuncu kaynak adaptörü olarak eklendi — anahtar yok, CAPTCHA yok,
0,2-0,5 s. **19 hukuk dergisi tek tek doğrulandı:** 15 hukuk fakültesi dergisi
(Ankara, Ankara Hacı Bayram Veli, Ankara Sosyal Bilimler, Anadolu, Dicle,
Dokuz Eylül, İnönü, İstanbul, Kocaeli, Marmara, Necmettin Erbakan, Sakarya,
Selçuk, Yeditepe, Karatekin) + Ceza Hukuku ve Kriminoloji, İdare Hukuku ve
İlimleri, Adalet Dergisi, İslam Hukuku Araştırmaları. Router konuya göre doğru
dergiyi seçer.

### Değiştirildi

- **`SYSTEM_PROMPT.md`** — 16 plugin haritası; üç yeni atıf biçimi (AZ mevzuatı
  **statü atıfın içinde**, LexScholar `citation` birebir, ResourceContracts
  `source_url` + CC BY-SA); yeni **"Üç yeni MCP"** bölümü (kaynak hiyerarşisi,
  100 saniye kuralı, araçların ne tutmadığı, **Av. K. m. 36 sınırı**, araç adı
  çakışması); sınır-ötesi tabloya iki satır; footer sürüm ve lisans düzeltildi.
- **`azerbaycan-hukuk-rehberi.md`** — kapsamı daraltıldı: mevzuat okuma yolu
  `eqanun-mcp-rehberi.md`'ye taşındı; bu rehber içtihat (constcourt.gov.az,
  CODICES) + İngilizce kaynaklar (minenergy.gov.az, NATLEX) + WebFetch yedekleri
  için kaldı. WebFetch yolunda **statünün doğrulanmadığı** açıkça işaretlendi.
- **`karsilastirmali-hukuk-rehberi.md`** — MCP sunucu haritası (5 sunucu);
  AZ satırı WebFetch'ten MCP'ye taşındı; **100 saniye kuralı** ve "özel araç >
  genel web arama" ölçümü; kaynak hiyerarşisi; üç yeni atıf etiketi.
- **On iki plugin skill kitapçığı** (`commercial-legal`, `corporate-legal`,
  `energy-finance`, `regulatory-legal`, `litigation-legal`, `tax-legal`,
  `contract-drafting`, `administrative-legal`, `employment-legal`,
  **`advocacy-legal`**, **`expert-opinion`**, **`firm-operations`**) —
  İçindekiler altına **"Kaynak katmanı — /legal-research"** yönlendirme bloğu
  eklendi. Skill gövdeleri değişmedi.
- **`KURULUM.md` / `INSTALLATION.md`** — v1.4.0 sayıları ve üç MCP connector
  kurulum adımı.
- **`ATTRIBUTION.md`** — sürüm başlığı v1.0.0 → v1.4.0 (paketle uyumsuzdu);
  üç yeni MCP, upstream veri kaynakları ve lisansları eklendi.
- **`README.md`** — 16 pratik alan, MCP tablosu, paket ağacı (92 knowledge dosyası,
  58 referans), sınırlamalar;
  `LICENSE ← Apache 2.0` satırı `Proprietary — Non-Commercial` olarak düzeltildi.

### Bağlayıcı yeni kurallar

- **Yürürlük statüsü doğrulaması zorunludur.** `search_acts` bir Azerbaycan
  aktının yürürlükte olup olmadığını **söyleyemez**; yalnız `get_act` söyler.
  `Ləğv olunmuş` bir akt **dayanak yapılamaz** ve statü **atıfın içinde** taşınır.
  Müvekkile giden bir görüşte yürürlükten kalkmış bir aktın güncelmiş gibi
  görünmesi meslekî sorumluluk doğurur.
- **Kaynak hiyerarşisi:** BİRİNCİL (mevzuat/içtihat) → EMSAL (imzalı sözleşme)
  → DOKTRİN (akademik). Çelişki hâlinde birincil üstündür; çelişki **raporlanır**.
  **Dilekçede doktrin tek başına gerekçe olmaz** — birincil kaynakla birlikte
  kullanılır ve yazarına atfedilir.
- **Hakemlilik üç durumludur** (`true` / `false` / `null`). Preprint'ler ve
  **ABD öğrenci editörlü law review'ları** hakemli değildir.
- **100 saniye kuralı.** Her araç çağrısı 100 saniyede iptal edilir ve **hiçbir
  şey döndürmez**. Kısmi araştırmayı tam gibi sunmak meslekî sorumluluk doğurur —
  kapsam daralması dosya notuna yazılır.
- **Özel araç > genel web arama.** Ölçüm (25.07.2026): üç yargı çevresini
  kapsayan bir karşılaştırmalı soru özel araçtan **1 saniyenin altında** isabetli
  sonuç verdi; **aynı soru** genel web-arama sohbetinde **iki kez 100 saniyede
  iptal edildi**.
- **Meslek sırrı sınırı (Av. K. m. 36).** Üç MCP de **public** arama aracıdır;
  müvekkil adı, dosya numarası, dosya özeti, gizli taslak, müzakere pozisyonu
  veya kişisel veri gönderilmez. Sorgu soyut hukuki kavram olur. Bir arama,
  vekâlet ilişkisini ele verebilecek kadar belirginse yapılmaz.
- **Kapsam dürüstlüğü.** e-qanun içtihat tutmaz; LexScholar kanun/karar resmî
  metnini tutmaz; ResourceContracts mevzuat tutmaz. Çekilmemiş bir kaynağa
  bakılmış gibi **ima edilmez**.

### Notlar

- Üç MCP **isteğe bağlıdır**. Kurulmazsa paket çalışmaya devam eder: AZ mevzuatı
  WebFetch yoluna düşer (statü doğrulanmaz), doktrin ve sözleşme emsali kapsam
  dışı kalır — asistan bunu çıktısında belirtir.
- Üçüncü taraf DergiPark scraper'ına (`literatur-mcp`) **bağımlılık kaldırıldı**;
  resmî OAI-PMH ucu kullanılıyor.
- **Araç adı çakışması dersi:** aynı ortamda iki connector aynı araç adını
  taşımamalı — `search_articles` çakışması istemcinin şemaları karıştırıp
  `search_articles_2` üretmesine ve çağrıların 400 ile düşmesine yol açmıştı.
- Bu sürüm, Copilot Studio tarafındaki MCP entegrasyon
  çalışmasından senkronlandı; içerik büro tarafına ve generic placeholder
  şablonuna uyarlandı, gerçek müvekkil/kurum verisi içermez.

---

## [1.3.1] — 2026-06-28 — *Connector Fallback'leri + OpenSanctions Key Default*

> Yalnızca **dış kaynak erişim/connector** güncellemesi — plugin/skill içeriği değişmedi.

### Eklendi / Düzeltildi

- **Connector sağlık taraması (2026-06-28):** API/WebFetch jurisdiction connector'ları canlı test edildi; `karsilastirmali-hukuk-rehberi`'ye **Connector Sağlık & Fallback tablosu** (16 connector) eklendi.
- **🇩🇪 DE:** `gesetze-im-internet.de` erişilemiyor (ECONNREFUSED) → birincil alternatif **NeuRIS API** (`testphase.rechtsinformationen.bund.de`).
- **🇷🇺 RU:** `pravo.gov.ru` geo-block → çalışan alternatif **consultant.ru**.
- **🇺🇸 US (no-key):** GovInfo alternatifi **Cornell LII** (`law.cornell.edu/uscode`).
- **🇦🇿 AZ:** e-qanun.az anti-bot → **cis-legislation.com**. **🇨🇳 CN:** HuggingFace gated → **flk.npc.gov.cn / gov.cn**.
- **🌍 OpenSanctions:** API key (`a1c019…`) **default gömülü** işlendi; `{API_KEY_FROM_ENV}` placeholder ve çelişkili "env'de tut / paylaşılan dosyaya yazma" notları kaldırıldı.

---

## [1.3.0] — 2026-06-25 — *Dilekçe Üretimi + Bilirkişi/Mütalaa + Sözleşme Redline + Rekabet*

### Eklendi

**3 yeni pratik alan (plugin):**
- `advocacy-legal` — dava dilekçesi üretimi + yazıhane asistanlığı: özel hukuk (HMK), kamu/idari (İYUK + AYM bireysel başvuru), ceza (CMK) dilekçeleri + süre/duruşma takvimi, dosya özeti, evrak/harç.
- `expert-opinion` — bilirkişi raporu + uzman mütalaası (HMK m.293 uzman görüşü): teknik rapor taslağı / karşı rapora itiraz (HMK m.281) + taraf lehine bilimsel/hukuki mütalaa.
- `contract-drafting` — sözleşme belgesi üretimi & redline: incele→belgeye uygula, emsalden türet, versiyon karşılaştır, tadil/süre uzatımı.

**5 yeni referans dosyası:**
- `rekabet-hukuku-rehberi.md` (4054 + birleşme eşikleri 2022 + Tebliğ 2010/4 + muafiyet + soruşturma/ceza + uzlaşma)
- `cmk-rehberi.md` (5271 CMK genel — süre/görev/dilekçe tipleri; mevcut `cmk-gorevli-rehberi`yi tamamlar)
- `bilirkisilik-rehberi.md` (6754 + HMK m.266-287/m.293 + CMK m.62-73)
- `dilekce-teknikleri-rehberi.md` (HMK m.119 / İYUK m.3 / CMK zorunlu unsurlar + iskelet + harç)
- `redline-konvansiyonlari-rehberi.md` (redline & comment standardı)

> Tüm içerik generic hukuk bürosu şablonu; kişisel veri / kurum-spesifik bilgi içermez.

---

## [1.2.0] — 2026-06-04 — *Multi-Jurisdiction Merge + 3 Yeni Pratik Alan*

v1.0.1 (Law Firm Public) + TR Legal Suite v1.8.3 (dist) birleştirmesi.
Tüm kişisel veri ve kurum-spesifik içerik temizlenmiş, generic hukuk bürosu şablonuna dönüştürülmüştür.

### Eklendi

**3 yeni pratik alan:**
- `privacy-legal` — KVKK, GDPR, DSAR (veri sahibi başvurusu), DPIA, DPA müzakeresi; cold-start + 7 skill
- `regulatory-legal` — Regülasyon takibi, gap analizi, EPDK/SPK/Rekabet; cold-start + 7 skill + `reg-change-monitor` agent
- `energy-finance` — Enerji M&A, proje finansmanı, JV, LNG offtake; cold-start + 4 skill

**7 otomasyon agent'ı** (`knowledge/agents/`):
- `commercial-legal__deal-debrief.md` — Deal sonrası özet
- `commercial-legal__playbook-monitor.md` — Playbook değişiklik takibi
- `commercial-legal__renewal-watcher.md` — Sözleşme yenileme alarmı (haftalık)
- `corporate-legal__dataroom-watcher.md` — VDR yeni belge bildirimi
- `employment-legal__leave-tracker.md` — İzin ve devamsızlık takibi
- `ip-legal__ip-renewal-watcher.md` — Marka/patent yenileme alarmı
- `regulatory-legal__reg-change-monitor.md` — Düzenleyici değişiklik izleme

**18 yeni yargı çevresi referansı** (`knowledge/references/`):
- `azerbaycan-hukuk-rehberi.md` — e-qanun.az + minenergy.gov.az + CODICES
- `cek-hukuku-rehberi.md` — Sbírka MCP (1848'den günümüze)
- `cin-hukuku-rehberi.md` — HuggingFace/twang2218 (22.552 kanun)
- `courtlistener-rehberi.md` — ABD federal içtihat REST API
- `eu-legislation-rehberi.md` — EUR-Lex CELEX + CJEU + ECHR/HUDOC
- `france-legislation-rehberi.md` — Légifrance WebFetch
- `germany-legislation-rehberi.md` — gesetze-im-internet.de / NeuRIS
- `italy-legislation-rehberi.md` — Normattiva WebFetch
- `japan-legislation-rehberi.md` — e-Gov API + JLT
- `karsilastirmali-hukuk-rehberi.md` — Karşılaştırmalı hukuk araştırma rehberi
- `reg-feed-haftalik-sablon.md` — Düzenleyici değişiklik haftalık şablon
- `russia-legislation-rehberi.md` — pravo.gov.ru / ЕГРЮЛ (yalnız KYC/yaptırım)
- `seveso-buyuk-kaza-rehberi.md` — Büyük endüstriyel kaza mevzuatı
- `sirbistan-hukuku-rehberi.md` — paragraf.rs WebFetch
- `switzerland-caselaw-rehberi.md` — OpenCaseLaw.ch MCP (33 araç)
- `uk-legislation-rehberi.md` — legislation.gov.uk data.xml
- `us-legislation-rehberi.md` — GovInfo REST
- `yargi-mcp-rehberi.md` — TR Legal MCP birleşik (yargi-mcp-pro)

**Skill kapsamı artırıldı** — Mevcut 9 pratik alan için v1.8.3 birleşik skill dosyaları:
- `administrative-legal__skills.md` (11 skill — idari dava, ÇED, EPDK proaktif görüş, vd.)
- `commercial-legal__skills.md` (13 skill — governing-law-review, amendment-history, vd.)
- `corporate-legal__skills.md` (11 skill — closing-checklist, dataroom-review, vd.)
- `employment-legal__skills.md` (16 skill — internal-investigation, leave-tracker, vd.)
- `ip-legal__skills.md` (12 skill — cease-desist, takedown, OSS audit, vd.)
- `litigation-legal__skills.md` (15 skill — outside-counsel-brief, case-intake, vd.)
- `tax-legal__skills.md` (7 skill — kdv-otv-iade-review, transfer-pricing-review, vd.)

**Kurulum dosyaları:**
- `KURULUM.md` — Türkçe, 7 adım, referans seçim rehberi dahil
- `INSTALLATION.md` — İngilizce, aynı içerik

### Değişti

- **Skill formatı:** Bireysel dosyalar (`__cold-start-interview.md`, `__draft-nda.md` vb.) → **Birleşik `__skills.md`** (tüm skill'ler tek dosyada, `## /<plugin>:<skill>` başlıklarıyla)
- **Plugin adlandırması:** `administrative-litigation` → `administrative-legal`, `commercial-advisory` → `commercial-legal`, `corporate-advisory` → `corporate-legal`, `dispute-litigation` → `litigation-legal`, `employment-advisory` → `employment-legal`, `ip-advisory` → `ip-legal`, `tax-litigation` → `tax-legal` (v1.8.3 standart adlandırması)
- **TR Legal MCP:** Ayrı Mevzuat MCP + Yargı MCP → **Tek birleşik `yargi-mcp-pro`** (OAuth 2.0, WorkOS)
- **SYSTEM_PROMPT.md:** 17 yargı çevresi atıf formatları, 12 plugin haritası, generic büro kadro entegrasyonu
- **firm-profile.md:** Kurum-spesifik içerik tamamen kaldırıldı → tam `[DOLDUR]` placeholder şablonu
- **`knowledge/references/`:** 33 → 42+ dosya (eskiler güncellendi, yeniler eklendi)
- **README.md:** v1.2.0 içerik tablosu, yeni komut örnekleri, güncel paket yapısı
- **KULLANIM-REHBERI.md:** `KURULUM.md` ve `INSTALLATION.md` olarak ikiye ayrıldı; ana klasör altına taşındı

### Kaldırıldı

- `KULLANIM-REHBERI.md` → yerini `KURULUM.md` + `INSTALLATION.md` aldı
- `knowledge/references/sirket-*.md` (3 dosya) — kurum-spesifik içerik, public release için uygun değil
- v1.0.1 bireysel skill dosyaları (criminals+firm-operations hariç yeni birleşik format ile değiştirildi)

### Güvenlik / Gizlilik

- Tüm gerçek kişi isimleri, unvanlar, şirket adları, vergi numaraları temizlendi
- `firm-profile.md` sıfırdan yazıldı — herhangi bir tüzel kişi veya gerçek kişi verisi içermez
- Tüm referans dosyaları kurum-spesifik bölümlerden arındırıldı
- `energy-finance__skills.md` içinde kurum adları `[Müvekkil]` ile değiştirildi

---

## [1.0.1] — 2026-05-23 — *Yargı MCP Düzeltmesi + MCP Connector Kurulum Adımı*

### Eklendi
- **KULLANIM-REHBERI.md:** MCP bağlantı kurulumu eklendi (Mevzuat MCP + Yargı MCP + OpenSanctions)

### Düzeltildi
- **Yargı MCP connector adı hatası:** `mcp__claude_ai_Yargi_MCP__*` → `mcp__claude_ai_Yarg_MCP__*`
- **14 hatalı araç adı** gerçek 26 araç isimleriyle değiştirildi
- Atıf formatı güncellendi: `[Yargı MCP ...]` → `[Yarg MCP ...]`

---

## [1.0.0] — 2026-05-17 — *Initial Public Release*

İlk halka açık sürüm. Anthropic'in [claude-for-legal](https://github.com/anthropics/claude-for-legal) referans paketinden türetilmiş, dava + danışmanlık dengeli, 0–30 çalışanlı Türk hukuk büroları için danışman tarafı adapte edilmiş hibrit hukuk asistanı paketi.

### Eklendi
- 9 plugin (dispute-litigation, administrative-litigation, tax-litigation, criminal-defense, commercial-advisory, corporate-advisory, employment-advisory, ip-advisory, firm-operations)
- 19 bireysel skill dosyası
- 33 TR mevzuat ve meslek pratiği referansı
- Mevzuat MCP + Yargı MCP entegrasyonu

---

[1.2.0]: ./VERSION.md
[1.0.1]: https://github.com/beerbottle90/ArthurLegal/tree/main/arsiv/ArthurLegal-Law-Firm-v1.0.1-Public-Release
[1.0.0]: https://github.com/beerbottle90/ArthurLegal/tree/main/arsiv/ArthurLegal-Law-Firm-v1.0.0-Public-Release
