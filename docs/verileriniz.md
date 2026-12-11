# Verileriniz nereye gider

[English](your-data.md) · [Azərbaycan dili](melumatlariniz.md)

Arthur ücretsiz ve açık kaynaktır; sizinle bir hizmet sözleşmesi yapmaz. Bu yüzden aşağıdakiler bir sözleşme
taahhüdü değil, **tasarımın kendisidir**: her satırın dayanağı açık koddadır ve denetlenebilir.

Arthur, kurulumda seçtiğiniz yapay zekâ uygulamasının içinde çalışır: Claude Desktop, ChatGPT masaüstü
uygulaması ya da ikisi. Tablo ikisini de kapsar; ChatGPT'ye özgü olanlar ayrıca yazılıdır.

## Tek tabloda

| Ne | Nerede durur | Kime gider |
|---|---|---|
| Sorunuz ve Claude'un cevabı | Claude'da (Anthropic). Masanın geçmişi ayrıca kendi cihazınızda: bilgisayarınızda Arthur kuruluysa ev klasörünüzdeki `.arthurlegal\masa-gecmisi` klasöründe (Arthur'u kaldırmak silmez, kaldırırken sorulur), değilse masanın tarayıcı deposunda; 90 gün sonra silinir. | Anthropic'e, Claude kullanımınızın kendi koşullarıyla (aşağıda "Claude ayarınız"). |
| Sorunuz ve ChatGPT'nin cevabı (ChatGPT'yi seçtiyseniz) | ChatGPT'de (OpenAI). Masanın geçmişi ayrıca bilgisayarınızda, ev klasörünüzdeki `.arthurlegal\masa-gecmisi` klasöründe; 90 gün sonra silinir. | OpenAI'a, ChatGPT kullanımınızın kendi koşullarıyla (aşağıda "ChatGPT ayarınız"). Sorunuzla birlikte ChatGPT'nin araçlardan aldığı sonuçlar da (mevzuat, içtihat, kararlar gibi resmî kaynaklardan gelen metinler) ChatGPT'ye gider. |
| Araştırma isteği (arama sözcükleri, kanun ve madde numarası, karar künyesi) | Arthur sunucusu arama metnini saklamaz ve istek kaydı tutmaz. İstisna (Alman araçlarının kısa önbelleği) [sunucunun gizlilik belgesinde](https://github.com/beerbottle90/arthurlegal-mcp/blob/master/PRIVACY.md). Sunucu yalnız günlük toplam sayılar tutar (aşağıda "Kullanım sayısı"). | Arthur MCP sunucusuna (Fly.io, Amsterdam), oradan yalnız gerekli parametrelerle resmî kaynağa: mevzuat.gov.tr, Resmî Gazete, Yargıtay, Danıştay, AYM ve kurumlar. Anlamsal aramada arama metni anlam hesabı için Voyage AI'a gider. Yabancı kanun maddelerinde Claude ya da ChatGPT resmî siteye kendisi gider (ör. gesetze-im-internet.de, e-qanun.az); Alman kanun maddesinde resmî site bağlanmazsa özel bir site olan dejure.org'a gider. Bu sitelere yalnız kanunun adı ya da kısaltması ve madde numarası gider; sorunuz ve müvekkil bilgisi gitmez. |
| Müvekkil belgesi (ArthurMask ile) | Asıl belge ve gerçek adlar, numaralar (ArthurMask'in gerçek adlar tablosu) yalnız bilgisayarınızda. Gerçek adlar tablosu siz silene kadar durur; maskeli ara kopyalar 30 gün sonra kendiliğinden silinir. | Claude'a ya da ChatGPT'ye yalnız etiketli metin gider (ör. `{{KİŞİ-01}}`). Etiketin gerçek karşılığı yapay zekâya gönderilmez. |
| UYAP | Arthur UYAP'a hiçbir şey yazmaz; UYAP'ta açtığınız listeleri bilgisayarınızda okur. | Claude'a ya da ChatGPT'ye dosya numaraları etiketli gider; gerçek değerler yalnız sizin ekranınızda görünür. |
| Arthur Hafıza (Beyin) | Bilgisayarınızda; siz silene kadar durur (Arthur'u kaldırmak da silmez). | Claude'a ya da ChatGPT'ye, sohbet açılırken yalnız tercihleriniz, düzeltmeleriniz ve son oturum özeti. |
| Claude'un hazırladığı dosyalar (Word, Excel ve benzeri) | Bilgisayarınızda, Belgeler içindeki ArthurLegal klasöründe; siz silene kadar durur. | Hiçbir yere. |
| Tapu (TKGM) parsel sorgusu | Parsel kimliği ve verisi sunucunun belleğinde en çok 24 saat; diske ya da kayda yazılmaz. | TKGM Parsel Sorgu'ya, sunucudan. |
| Kullanım sayısı | Kimliksiz günlük toplamlar. Arthur sunucusu gün başına kaç oturum açıldığını (hangi adres; Claude, ChatGPT, Arthur kurulumu ya da diğer) ve hangi aracın kaç kez çağrıldığını sayar. Bilgisayarınızdaki Arthur günde en çok iki kez yalnız işletim sistemini (Windows ya da macOS) ve Arthur sürümünü bildirir: bilgisayar açıldığında ve yapay zekâ uygulaması açıldığında. Arama metni, araç girdisi, IP adresi, kurulum numarası ya da kimlik yazılmaz. Toplamlar ArthurLegal'in Cloudflare veritabanında durur. Bilgisayarınızda yalnız son bildirim günü (tarih) kalır. Kapatmak için kurulum klasöründeki `ayar.json` dosyasına `"kullanim_sayimi": false` ekleyin. | Sunucudan ve bilgisayarınızdan arthurlegal.ai'ye (Cloudflare, ABD merkezli). Her internet bağlantısında olduğu gibi Cloudflare ve Fly.io bağlantının IP adresini görür; Arthur onu kaydetmez. Güncelleme denetimi bugünkü gibi GitHub'a gider. |
| Masanın dili ve teması | Cihazınızda. | Hiçbir yere. |

## Bu bilgisayarda kalan kayıtlar ve nasıl silinir

TBB'nin yapay zekâ rehberi, prompt, çıktı ve yüklenen belgelerin saklama süresi sonunda silinmesini önerir (s. 22).
Arthur'un bilgisayarınızda bıraktığı her kayıt, ne kadar kaldığı ve elle nasıl silineceği:

| Kayıt | Nerede | Ne kadar kalır | Elle silme |
|---|---|---|---|
| Masanın geçmişi (sorular, cevaplar, araştırmalar) | Ev klasörünüzdeki `.arthurlegal\masa-gecmisi` (Windows: `%USERPROFILE%\.arthurlegal\masa-gecmisi`, macOS: `~/.arthurlegal/masa-gecmisi`, Finder'da gizli klasör, Cmd+Shift+. gösterir); kurulum klasörünün dışındadır. 3.6.0 ve öncesi geçmişi kurulumun `veri\masa-gecmisi` klasöründe tutuyordu; 3.6.1 ilk açılışta ya da kurulumda eski kayıtları buraya taşır. Kurulum yoksa masanın tarayıcı deposu | 90 gün ya da en çok 2.000 kayıt; eskisi kendiliğinden silinir. Arthur'u kaldırmak silmez: kaldırırken "Masa geçmişi de silinsin mi?" diye sorulur, varsayılan cevap Hayır (kalsın); sessiz kaldırma sormaz, geçmiş kalır. Eski yerdeki bir kayıt taşınamazsa kaldırma durur, hiçbir şey silinmez ve nedeni gösterilir | Masanın Geçmiş ekranında kaydın yanındaki Sil düğmesi ya da Geçmişi temizle; ya da kaldırırken soruya Evet deyin (yalnız bu klasör silinir) |
| İş akışlarım (kaydettiğiniz iş akışları) | Aynı klasör | Süresiz (en çok 200); Geçmişi temizle bunları silmez | Masanın İş akışları ekranında tek tek Sil |
| Claude'un hazırladığı dosyalar | Belgeler içindeki ArthurLegal klasörü | Siz silene kadar | Klasördeki dosyayı silin |
| Arthur Hafıza | Ev klasörünüzdeki `ArthurLegal-Hafiza` (ya da kurulumda seçtiğiniz klasör) | Siz silene kadar; Arthur'u kaldırmak silmez | Klasördeki Markdown dosyalarını silin |
| ArthurMask: maskeli ara kopyalar | Belgeler içindeki ArthurMask klasöründe her dosyanın `maskeli` klasörü (macOS: `~/ArthurMask`) | 30 gün; ArthurMask köprüsü her başladığında süresi dolanlar kendiliğinden silinir | Klasördeki dosyayı silin |
| ArthurMask: gerçek adlar tablosu (kasa), çözülmüş cevaplar, `claude-giden.jsonl` (Claude'a gönderilen maskeli araç yanıtları) ve `kirmizi-hat.jsonl` (kırmızı hat onayları) | Aynı dosyanın klasörü | Siz silene kadar | Dosyanın (davanın) klasörünü silin; ArthurMask'te ayrıca silme düğmesi yok |
| Masanın "Genel web" ayarı (sohbet başına açık ya da kapalı) | Sohbetin kayıtları ve masanın tarayıcı deposu; müvekkil verisi içermez | Sohbetin kayıtları kadar | Sohbetin bütün kayıtlarını silin ya da Geçmişi temizle'yi kullanın; ayar onlarla silinir |
| UYAP köprüsünün şifreli arşivi (dosya listeleri, safahat, evrak ve sizin girdiğiniz son gün kayıtları; son gün kayıtları dosyayla birlikte silinir) | Ev klasörünüzdeki `.arthurlegal\uyap\arsiv` (`arsiv.sqlite` ve şifreli `bloblar`) | Dosya UYAP listelerinde son görüldükten sonra hukuk, icra ve idari dosyada 1.095 gün, ceza dosyasında 730 gün; köprü her başladığında süresi dolanlar silinir | Claude Desktop'u ve ChatGPT masaüstü uygulamasını kapatıp `arsiv` klasörünü silin; köprü bir sonraki açılışta boş arşivle başlar |
| UYAP takvim dosyası (`.ics`) | Ev klasörünüzdeki `.arthurlegal\uyap\takvim`; yalnız "Takvime ekle"ye bastığınızda yazılır | Bir günden eski dosyalar bir sonraki yazımda silinir; takvim programına kaydettiğiniz etkinlik o programda kalır | Klasördeki `.ics` dosyalarını silin; etkinliği takvim programından silin |
| UYAP köprüsünün TBB uyarısı günü (`tbb-uyari.json`) | Ev klasörünüzdeki `.arthurlegal\uyap`; yalnız uyarının son gösterildiği tarih, dosya ya da kişi bilgisi yok | Her gün üzerine yazılır | Dosyayı silin; uyarı bir sonraki evrak okumasında yeniden gösterilir |
| Son kullanım bildirimi günü (`durum.json` içinde `sayim_gunu` ve `sayim_gunu_asistan`) | Kurulum klasöründeki `veri\durum.json` | Her gün üzerine yazılır; yalnız tarih | Arthur'u kaldırınca silinir; elle silerseniz o gün yeniden bildirilir |
| UYAP Dashboard tanı kaydı (`uyap-tani-kaydi-<tarih>.json`; yalnız Tanı kaydı'nı açıp Tanı kaydını bitir'e bastığınızda). Sıkı maskelidir: yalnız UYAP ekranlarının adres şablonu, alan adları ve değer türleri (metin, sayı, tarih); dosya numarası, ad, tarih ya da tutar gibi gerçek değer yoktur | Kaydet'e bastığınızda seçtiğiniz klasör (öneri: Belgeler); kaydetmeden önce içeriğin tamamı ekranınızda görünür, kaydetmezseniz hiçbir şey yazılmaz | Siz silene kadar; hiçbir yere kendiliğinden gönderilmez | Dosyayı silin |

Arthur bu kayıtları sizin yerinize başka bir sürede silmez; büronuzun saklama ve imha düzeni uzun ya da kısa bir
süre öngörüyorsa silmeyi o düzene göre siz yaparsınız.

## Claude ayarınız

Arthur sizin Claude hesabınızla çalışır ve bu hesabın ayarlarını göremez, değiştiremez. Claude'u **Free, Pro
ya da Max** planıyla kullanıyorsanız, **Ayarlar › Gizlilik** bölümündeki model geliştirme ayarı açık olduğu sürece yeni
sohbetleriniz Anthropic'in modellerini geliştirmede kullanılabilir. Müvekkil bilgisi girmeden önce bu ayarı kontrol
edin ve müvekkil belgesini ArthurMask'ten geçirin. Team, Enterprise ve API kullanımı Anthropic'in ticari koşullarına
tabidir. Kaynak: [Anthropic, model geliştirme gizlilik ayarı](https://privacy.claude.com/en/articles/12109829-how-do-i-change-my-model-improvement-privacy-settings).

## ChatGPT ayarınız

Kurulumda ChatGPT'yi seçtiyseniz Arthur sizin ChatGPT hesabınızla, ChatGPT masaüstü uygulamasında çalışır.
ChatGPT'ye sorunuz, ChatGPT'nin araçlardan aldığı sonuçlar (mevzuat, içtihat, kararlar gibi resmî kaynaklardan gelen
metinler) ve ArthurMask'le **maskelenmiş** belge metni gider. ArthurMask'in gerçek adlar tablosu, Hafıza klasörü,
masa geçmişi, UYAP verisi ve Tapu kayıt metni Claude'daki gibi bilgisayarınızda kalır. Arthur'un uzak araştırma
sunucusu soru içeriğini kaydetmez. ChatGPT'nin veri ve gizlilik ayarları, OpenAI'ın hesabınıza uyguladığı koşullara
tabidir; Arthur bunları değiştirmez. Kurulum ChatGPT'ye yalnız Arthur'un sunucularını ve becerilerini
ekler. Müvekkil bilgisi girmeden önce ChatGPT'nin veri ve gizlilik ayarlarını kontrol edin.

Kişisel verilerin yurt dışına aktarılması (6698 sayılı Kişisel Verilerin Korunması Kanunu m. 9) yönünden
değerlendirme, Claude'da olduğu gibi ChatGPT'de de kullanıcıya aittir; müvekkil belgesini ArthurMask'ten geçirin.

KVKK'nın avukat rehberine göre sağlayıcı Türkiye'de olsa da kişisel veri içeren belgeyi bir yapay zekâ aracına
vermek yurt içi aktarım (m. 8) sayılabilir. Arama kutusuna ve araştırma isteğine de müvekkil adı ya da dosya
ayrıntısı yazmayın: Arthur'un araştırma sunucusu Amsterdam'dadır ve anlamsal arama metni Voyage AI'a gider.

## Çıktı hakkında

- Arthur'un, Claude'un ve ChatGPT'nin çıktısı **hukuki görüş değildir**.
- Çıktı **hatalı ya da eksik olabilir**.
- **Avukat kullanmadan önce resmî kaynaktan doğrular**; mesleki sorumluluk avukattadır.

Masadaki atıf teyidi, madde numarasının ve başlığının resmî metinde bulunduğunu gösterir. Maddenin, cümlede ona
yüklenen içeriği (hakkın sahibi, şart, süre, sonuç) gerçekten söyleyip söylemediğini avukat okur; masanın "Metni
göster" düğmesi cümleyi ve resmî metni yan yana açar. Bir kaynak veri vermezse Arthur boşluğu doldurmaz,
şu satırı yazar: `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>`.

## Denetlemek isterseniz

- Uzak sunucunun ayrıntılı gizlilik belgesi: [arthurlegal-mcp/PRIVACY.md](https://github.com/beerbottle90/arthurlegal-mcp/blob/master/PRIVACY.md)
- ArthurMask'in nasıl çalıştığı: [arthur-mask](https://github.com/beerbottle90/arthur-mask)
- Kurulumun ChatGPT'ye ne yazdığı: [codex_ayari.py](../ArthurLegal-setup/istemci/codex_ayari.py) (ayar dosyasına yalnız Arthur'un satırları yazılır, dosya değiştirilmeden önce yedeklenir; beceriler adı `arthurlegal` ile başlayan klasörlerdir)
- Bu depo: kurulumun ve masanın bütün kodu.

Bu sayfa her sürümle birlikte gözden geçirilir; değişiklik geçmişi depodadır.

<sub>ChatGPT ve OpenAI, OpenAI'ın markalarıdır.</sub>
