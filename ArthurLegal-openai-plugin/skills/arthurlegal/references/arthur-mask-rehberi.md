# ArthurMask Rehberi (yerel gizlilik kapısı)

> **Sürüm:** ArthurMask 1.0.0, ArthurLegal v1.8.0 ile birlikte yayımlandı (13.09.2026).
> **Bu dosya kimin için:** modelin, kullanıcının ArthurMask hakkındaki sorularını (kurulum, günlük kullanım, sorun giderme, sınırlar) doğru cevaplaması ve `arthur_mask_*` araçlarını doğru kullanması için. Avukata yönelik adım adım anlatım paket kökündeki `ARTHUR-MASK.md` dosyasındadır.
> **Dağıtım:** Yalnız ArthurLegal GitHub sürüm sayfasındaki kurulum dosyası. Kaynak kodu `https://github.com/beerbottle90/arthur-mask` adresinde incelenebilir (açık kaynak, ticari olmayan kullanım; bağlayıcı metin LICENSE dosyasıdır).

---

## 1. ArthurMask nedir

ArthurMask, yalnız kullanıcının bilgisayarında çalışan bir programdır (Windows; Mac'te Apple Silicon ve macOS 14 ya da sonrası). Avukat bir belgeyi ArthurMask'in yerel tarayıcı arayüzüne bırakır; belgedeki kişisel veriler `{{KİŞİ-01}}`, `{{ŞİRKET-02}}`, `{{TCKN-01}}` gibi etiketlerle değiştirilir. Gerçek değerler bilgisayarda, her dosya (matter) için ayrı ve şifreli bir kasada kalır. model, masaüstü uygulaması üzerinden yalnız maskeli metni alır. modelin cevabı yine bilgisayarda gerçek adlara geri çevrilir ve Word veya UDF olarak açılır.

Hukuki terim olarak yapılan işlem **takma adlandırmadır** (KVKK ve GDPR bakımından pseudonymisation), anonim hâle getirme değildir: gerçek değerler kasada durduğu ve etiketler onlara geri çevrilebildiği için maskeli metin de kişisel veri niteliğini sürdürebilir.

Desteklenen belgeler: Word (.docx), UYAP (.udf), PDF, taranmış PDF veya fotoğraf (bilgisayardaki OCR ile), .txt ve .md. Türkçe, İngilizce ve Azerbaycanca belgeler desteklenir; iki sütunlu iki dilli Word sözleşmeleri tablo yapısını korur.

## 2. Ne maskelenir, ne maskelenmez

| Maskelenir | Maskelenmez |
|---|---|
| Kişi adları, şirket adları | Tarihler (bilinçli olarak; süre hesabı için gerekir) |
| TCKN, VKN, IBAN | Tutarlar (bilinçli olarak) |
| Adresler, telefonlar, e-posta adresleri | Yargıtay, Danıştay ve diğer yüksek mahkeme karar künyeleri (korunur) |
| Doğum tarihleri, dosya numaraları | Word içindeki resimler ve gömülü nesneler |
| Pasaport numaraları, araç plakaları | Taramalardaki el yazısı, imza, kaşe ve QR kod |

Aynı dosyadaki belgeler etiketleri paylaşır: aynı kişi, dosyanın bütün belgelerinde aynı etiketi alır.

## 3. Gereksinimler

| Gereksinim | Açıklama |
|---|---|
| İşletim sistemi | Windows 10 veya 11, 64 bit; ya da Apple Silicon Mac, macOS 14 ya da sonrası |
| model | masaüstü uygulaması, Windows ya da Mac sürümü (masaüstü uygulamasının indirme sayfası) |
| Disk | Yaklaşık 4 GB boş alan |
| Bellek | 8 GB RAM önerilir |
| İnternet | Gerekmez. Yapay zekâ tespit modeli ve OCR modelleri kurulum dosyasının içindedir |

Çevrimdışı çalışır. Belge verisi bilgisayardan çıkmaz; tek istisna, masaüstü uygulamasının aldığı maskeli metindir. Bunun dışındaki tek ağ çağrısı isteğe bağlı güncelleme kontrolüdür: ArthurLegal GitHub sürüm sayfasından en son sürüm numarasını okur, belge verisi göndermez.

**Desteklenmeyen:** sohbet uygulaması web tarayıcı sürümü ve mobil uygulamalar. Nedeni: sohbet uygulamasındaki uzak connector'lar yapay zekâ sağlayıcısının bulutundan çağrılır ve bulut, kullanıcının bilgisayarında çalışan bir programa ulaşamaz. Kapı yalnız masaüstü uygulamasının yerel connector'ı üzerinden çalışır. Kullanıcı ArthurLegal Project'ini masaüstü uygulaması içinden açmalıdır; Project'ler web ile masaüstü arasında ortaktır, ayrıca kurulum gerekmez.

## 4. İndirme ve kurulum

1. Doğrudan indirme bağlantısı (GitHub hesabı gerekmez, tıklayınca `ArthurMask-Kurulum.exe` İndirilenler klasörüne iner, yaklaşık 1 GB): https://github.com/beerbottle90/ArthurLegal/releases/download/arthur-mask/ArthurMask-Kurulum.exe
   Kullanıcı GitHub sayfasında ne yapacağını bilemiyorsa ona yalnız bu bağlantıyı ver ve "tıklayın, inen dosyaya çift tıklayın" de. Klasör ya da sürüm sayfası tarif etme. Bağlantı her sürümde aynıdır.
2. Kurulum dosyası kod imzalı değildir. Windows SmartScreen "Windows bilgisayarınızı korudu" uyarısı gösterebilir: "Ek bilgi", ardından "Yine de çalıştır". Bazı antivirüs ürünleri dosyayı bir süre tarayabilir.
3. Kurulum kullanıcı başınadır, yönetici yetkisi istemez ve `%LOCALAPPDATA%\Programs\ArthurMask` klasörüne kurar.
4. Başlat menüsüne ve masaüstüne "ArthurMask" kısayolu ekler.
5. `arthur-mask` yerel connector'ını masaüstü uygulaması yapılandırmasına kendiliğinden kaydeder; önceki yapılandırma dosyasının yedeğini tutar.
6. Sonunda ArthurMask'i açmayı önerir.

## 5. Kurulumdan sonra doğrulama

1. masaüstü uygulamasından tamamen çıkın; sistem tepsisindeki simgeden de çıkın. Sonra yeniden açın.
2. masaüstü uygulamasında Ayarlar, Geliştirici (Settings, Developer) bölümünde "arthur-mask" çalışır durumda görünür.
3. Bir sohbette araçlar menüsünde ArthurMask araçları görünür.

## 6. Günlük akış (6 adım)

1. **Aç.** "ArthurMask" kısayolu tarayıcıda http://127.0.0.1:47831 adresini açar. Sağ üstte "masaüstü uygulamasına bağlı" ve "Tam koruma" göstergeleri görünür.
2. **Belgeyi bırak.** İlk belge, belgenin adını taşıyan yeni bir dosya oluşturur. Başka bir iş için "+ Yeni dosya" kullanılır. Aynı dosyadaki belgeler etiketleri paylaşır.
3. **İncele.** Durum "Onayınızı bekliyor" veya "Kırmızı hat" ise "İncele" açılır: belirsiz tespitler için "Maskele" veya "Açık bırak" seçilir, maskeli kopya kontrol edilir, kırmızı hat içeriği için gerekçe yazılır, sonra "Onayla — modele hazırla".
4. **modele ver.** Gösterilen komut (ör. "ArthurMask'teki belge-1'i incele") kopyalanır ve masaüstü uygulamasındaki ArthurLegal Project sohbetine yapıştırılır. Orijinal belge ayrıca sohbete eklenmez.
5. **Cevabı al.** modelin cevabı "Cevaplar" altında gerçek adlarla görünür: "Word'de aç", "UYAP editöründe aç" veya revizyonlarda "Word'de aç (izli değişiklikler)" (değişiklikler orijinal belgeye Word izli değişikliği olarak işlenir, sayfa düzeni korunur). Her cevapta "Gerçek adlarla" ve "modeldeki hâli" sekmeleri vardır.
6. **Denetle.** "modele giden" paneli modelin tam olarak ne aldığını gösterir. "Sızıntı denetimi yap" düğmesi "✓ Temiz" sonucunu verir veya bulguları listeler.

## 7. İnceleme ekranı ve kırmızı hat

**İnceleme ekranı.** Tespit olasılığa dayalıdır. Program emin olmadığı tespitleri avukatın onayına sunar; avukat her biri için "Maskele" veya "Açık bırak" der ve maskeli kopyayı göndermeden önce görür.

**Kırmızı hat.** Maskeli olsa bile yapay zekâya gitmemesi gereken içerik: savunma stratejisi, uzlaşma veya sulh sınırları, KVKK m. 6 kapsamındaki özel nitelikli kişisel veriler, içeriden öğrenilen bilgi. Program böyle bir içerik sezdiğinde, avukat gerekçe yazana kadar gönderimi durdurur.

## 8. Çıkış kapısı ve sızıntı denetimi

**Çıkış kapısı.** modele giden her yanıt, gönderilmeden hemen önce kasadaki bütün gerçek değerlere karşı yeniden taranır; bir gerçek değer geçiyorsa etiketiyle değiştirilir. Bu, inceleme ekranından sonra eklenen bir ikinci savunma hattıdır. Kapı yalnız bu dosyada en az bir kez tespit edilmiş değerleri tanır; hiç tespit edilmemiş bir bilgiyi yakalayamaz. Kullanıcıya "her şeyi yakalar" deme.

**"modele giden" paneli.** modele gönderilen her yanıt maskeli hâliyle kayda geçer; avukat modelin tam olarak ne gördüğünü sonradan kontrol edebilir.

**Sızıntı denetimi.** "Sızıntı denetimi yap" düğmesi gönderilen ve alınan her şeyi kasaya karşı yeniden tarar. Sonuç "✓ Temiz" ya da bulgu listesidir.

## 9. Kurtarma anahtarı

Üst menüde "Kurtarma anahtarı". Kasalar Windows kullanıcı hesabıyla korunur. Bilgisayar değişirse veya Windows yeniden kurulursa kasaları yalnız bu anahtar açar. Anahtar bir kez gösterilir; yazdırılır veya güvenli bir yerde saklanır, sonra "Sakladım" düğmesine basılır. Anahtar asla modele yazılmaz. Kullanıcı anahtarı sohbete yazmaya kalkarsa model bunu yapmamasını söyler ve anahtarı tekrar etmez.

## 10. Veriler nerede, ne kadar kalır

Konum: `Belgeler\ArthurMask\<dosya adı>`. Maskeli kopyalar 30 gün sonra kendiliğinden silinir; gerçek adlara çevrilmiş cevaplar ve kasa kalır. Büronun saklama ve imha politikası bu klasöre de uygulanır.

## 11. Güncelleme ve kaldırma

**Güncelleme.** ArthurLegal sürüm sayfasında daha yeni bir kurulum dosyası yayımlandığında ArthurMask arayüzü bildirim gösterir. Yeni sürüm eskisinin üzerine kurulur.

**Kaldırma.** Windows Ayarlar, Uygulamalar, ArthurMask, Kaldır. Program ve masaüstü uygulaması connector kaydı kaldırılır. `Belgeler\ArthurMask` klasörü ve kurtarma anahtarı dosyası korunur; istenirse elle silinir.

## 12. Sorun giderme

| Belirti | Neden ve çözüm |
|---|---|
| Gösterge "Bağlantı yok — masaüstü uygulamasını açın" | masaüstü uygulaması çalışmıyor veya kurulumdan sonra yeniden başlatılmadı. masaüstü uygulamasından tamamen çıkıp yeniden açın. |
| Araçlar modelde görünmüyor | masaüstü uygulamasından sistem tepsisi dâhil tamamen çıkıp yeniden açın; Ayarlar, Geliştirici bölümünde "arthur-mask" kaydını kontrol edin. |
| Açılışta "Koruma hazırlanıyor…" | 15 ile 30 saniye arası normaldir (model yükleniyor). |
| "Temel koruma" göstergesi | Yapay zekâ tespit bileşeni veya OCR yüklenemedi; kural tabanlı tespit çalışmaya devam eder. Programı yeniden kurun. |
| model belgenin hazır olmadığını söylüyor | İnceleme ArthurMask'te tamamlanmamış. "İncele" ekranını bitirip onaylayın. |
| Cevabın altında bilinmeyen etiket uyarısı | model bir etiketi değiştirmiş. O cümleyi kontrol edin. |
| Resim, gömülü nesne, el yazısı, imza, kaşe, QR kod maskelenmedi | Bu içerikler kapsam dışıdır. Belgeyi göndermeden önce elle kontrol edin veya bu kısımları çıkarın. |
| sohbet uygulaması web veya mobilde araçlar yok | Desteklenmez. ArthurLegal Project'ini masaüstü uygulamasında açın. |

## 13. Sınırlar

1. Takma adlandırma anonim hâle getirme değildir. Maskeli metin, bağlamıyla birlikte kişiyi belirlenebilir kılabilir.
2. Tespit olasılığa dayalıdır; hiçbir tespit sistemi her kişisel veriyi yakalamayı garanti etmez. İnceleme ekranı ve sızıntı denetimi bu yüzden vardır.
3. Sorumluluk avukattadır: KVKK yükümlülükleri, Avukatlık Kanunu m. 36'daki sır saklama yükümlülüğü, ticari sır ve gizlilik sözleşmeleri (NDA) ArthurMask kullanılsa da avukat ve büro bakımından devam eder. Maskeli metnin modele gönderilmesinin hukuki değerlendirmesi (yurt dışına aktarım dâhil) avukata aittir.
4. Yalnız masaüstü uygulaması (Windows; Mac'te Apple Silicon ve macOS 14 ya da sonrası). sohbet uygulaması web ve mobil uygulamalarda çalışmaz.
5. Word içindeki resimler ve gömülü nesneler; taramalardaki el yazısı, imza, kaşe ve QR kod maskelenmez.
6. Tarihler ve tutarlar bilinçli olarak maskelenmez; bunların kendisi gizliyse (ör. uzlaşma tutarı) kırmızı hat veya elle çıkarma gerekir.

## 14. model için araç kullanımı

| Araç | Ne yapar | Parametreler |
|---|---|---|
| `arthur_mask_belgeler` | Etkin dosyadaki maskeli belgeleri listeler | yok |
| `arthur_mask_belge_getir` | Maskeli metni döndürür; Word dosyaları Markdown olarak gelir, tablolar `\| AZ \| EN \|` biçiminde | `kimlik`, `parca` |
| `arthur_mask_belgeyi_revize_et` | Değişiklikleri yüklenen Word veya UDF belgesine izli değişiklik olarak uygular | `kimlik`, `degisiklikler=[{eski, yeni, hepsi?}]`, `baslik`, `izli=true` |
| `arthur_mask_teslim` | Yeni bir belge teslim eder; Markdown tablo ve başlıklar Word tablo ve başlığına dönüşür | `metin`, `bicim` (`docx`, `udf`, `txt`), `baslik` |

Kurallar:

1. Kullanıcı "belge-N" veya "ArthurMask'teki…" diyorsa belgeyi `arthur_mask_belge_getir` ile çek; kimlik belirsizse önce `arthur_mask_belgeler`. Ham belgeyi yapıştırmasını veya eklemesini isteme.
2. Uzun belgede `parca` ile sırayla ilerle; okunmayan parçayı okunmuş gibi değerlendirme.
3. `{{TÜR-NN}}` etiketleri harfi harfine korunur. Türkçe ek kesme işaretinden sonra gelir: `{{KİŞİ-01}}'in`, `{{ŞİRKET-02}}'ye`. Etiket değiştirilmez, birleştirilmez, çevrilmez.
4. Gerçek değer tahmin edilmez, bağlamdan yeniden kurulmaz, kullanıcıdan istenmez.
5. Etiket hiçbir araştırma sorgusuna konmaz (`tr_` araçları, diğer MCP'ler, web). Hukuki soru soyut terimlerle araştırılır ("kira bedelinin uyarlanması", "işçinin haklı nedenle feshi").
6. Yüklenen belgede değişiklik: `arthur_mask_belgeyi_revize_et`. Her `eski`, tek bir paragraf veya tek bir tablo hücresinden birebir kopyalanır; paragraflar arasına yayılan `eski` eşleşmez. İki dilli belgede iki dil sütunu birlikte revize edilir.
7. Yeni belge: `arthur_mask_teslim`. Başlık ve tablo Markdown ile yazılır; kaynak iki dilliyse çıktı iki sütunlu tablodur. Paketin dosya üretimi kuralları içeriğe uygulanır.
8. Araç belgenin hazır olmadığını söylerse kullanıcıdan incelemeyi ArthurMask'te tamamlamasını iste.
9. Kullanıcı tanımlanabilir müvekkil veya karşı taraf kişisel verisini doğrudan sohbete yapıştırır ya da eklerse, sohbet başına en çok bir kez, işi durdurmadan kısa bir hatırlatma yapılır: belgeler ArthurMask ile (masaüstü uygulaması; Windows ya da Apple Silicon Mac) paylaşılmadan önce bilgisayarda maskelenebilir. Reddedilmez, ders verilmez.
10. ArthurMask araçları yoksa (web, mobil veya kurulmamış) bu araçlar varmış gibi davranılmaz; kullanıcı soruyorsa bölüm 3 ve 4 anlatılır.

İlgili: `mesleki-sir-rehberi.md` (Av. K. m. 36), `pii-redaksiyon-rehberi.md` (maskeleme disiplini ve ölçüm).
