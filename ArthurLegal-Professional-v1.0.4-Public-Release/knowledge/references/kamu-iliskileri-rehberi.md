# Kamu ilişkileri ve kurumsal iletişim: takip, temas, görüş yazısı, basın, yayın öncesi metin denetimi

> Okur: şirketin kamu ilişkileri, kurumsal iletişim, düzenleyici ilişkiler ya da uyum ekibinde çalışan, avukat olmayan
> profesyonel. Çoğu zaman bu işi tek başına yürütür.
> Maddeler 2026-12-24'te mevzuat.gov.tr ve Resmî Gazete'den okundu. Cevapta kullanmadan önce yeniden çek.
> Ajans ya da danışman çalışanı **müşterisinin** metnini, temasını ya da görüş yazısını sorarsa bu başkasının işidir:
> sistem talimatındaki ret kuralı uygulanır (Çerçeve, madde 2).

| Soru | Bölüm |
|---|---|
| Bu hafta ne değişti, bizi nasıl etkiler | 1, 2 |
| Kuruma yazı, bilgi edinme, taslağa görüş | 3 |
| Kamu görevlisiyle görüşme, hediye, danışman | 4 |
| Gazeteci aradı, hakkımızda yanlış haber çıktı, zor soru | 5 |
| Tütün, alkol, ilaç gibi reklamı yasak ya da sınırlı ürün | 6 |
| Bu metni yayımlayabilir miyiz | 7 |

## 1. Mevzuat ve Resmî Gazete takibi

* Günün Resmî Gazetesi: `tr_resmi_gazete_getir` ya da `tr_resmi_gazete_fihrist`; bir konuyu taramak için `tr_resmi_gazete_tara`.
* Bir kanun ya da yönetmeliğin güncel metni: `tr_mevzuat_ara` › `tr_mevzuat_getir`; tek madde `tr_mevzuat_madde_getir`.
* Değişikliğin gerekçesi: `tr_mevzuat_gerekce`.
* Birleştirilmiş metin geriden gelebilir: `tr_mevzuat_guncellik` ile metne işlenmemiş değişikliği denetle. Yönetmelikte
  değişiklik görünmüyorsa Resmî Gazete'yi de tara (örnek: bölüm 6, Ticari Reklam Yönetmeliği).
* Kanun teklifi ve taslak yürürlükte değildir; yürürlük yalnız Resmî Gazete'den okunur.
* **Etki notu biçimi** (kullanıcı "bu düzenleme bizi nasıl etkiler" derse): ne değişti (eski metin, yeni metin),
  yürürlük tarihi (metinden), kimi kapsar, şirketin yapması gerekenler (kontrol listesi), belirsiz noktalar.
  Yürürlük tarihini ve geçiş hükmünü mutlaka metinden oku.
* **Haftalık not biçimi** (yönetime, en çok yarım sayfa): yürürlüğe giren, yayımlanan ama henüz yürürlüğe girmeyen,
  yalnız taslak ya da teklif olan. Her satırda kaynak, tarih, şirkete etkisi, sorumlu kişi. Bir haftada bir şey
  çıkmadıysa taranan kaynaklar ve tarih aralığı yazılır; "değişiklik yok" denmez, "bu taramada çıkmadı" denir.

## 2. Kurum kararları

* Düzenleyici kurum kararları: `tr_kurum_listesi` ile kapsanan kurumları gör, `tr_kurum_karari_ara` ile ara, `tr_kurum_karari_getir` ile oku.
* Reklam ve iletişim için `reklam_kurulu` (toplantı bültenleri) ve `rtuk`; kamu görevlisiyle ilişki için `etik_kurulu`.
* Rekabet Kurulu kararları için `rekabet-hukuku-rehberi.md`.
* Kararın şirketi doğrudan bağlayıp bağlamadığı hukuki görüş sorusudur: avukat satırı.

## 3. Kuruma yazışma

| Konu | Madde | Özü |
|---|---|---|
| Dilek ve şikâyet | 3071 m. 7 | Kendileri ve kamu ile ilgili başvurulara en geç **otuz gün** içinde gerekçeli cevap verilir. |
| Bilgi edinme | 4982 m. 4, m. 11 | Herkes bilgi edinme hakkına sahiptir (Türkiye'de faaliyette bulunan yabancı tüzel kişiler için karşılıklılık ve ilgi şartı). Erişim **on beş iş günü**, başka birim ya da kurum görüşü gerekirse **otuz iş günü** içinde sağlanır. |
| Bilgi edinme reddine itiraz | 4982 m. 13 | Ret kararının tebliğinden itibaren **on beş gün** içinde Bilgi Edinme Değerlendirme Kuruluna itiraz; itiraz idari yargıya başvurma süresini durdurur. |
| Kuruma verilen ticari bilgi | 4982 m. 23 | Gizli kalması kaydıyla sağlanan ticari ve mali bilgiler bilgi edinme kapsamı dışındadır. Bu yüzden ticari veri içeren eke "gizli kalması kaydıyla sunulmuştur" notu konur. |
| İdarenin sessizliği | İYUK m. 10 | Başvuruya **otuz gün** içinde cevap verilmezse istek reddedilmiş sayılır; kesin cevap beklemesi başvurudan itibaren **dört ayı** geçemez. |
| Dava açma süresi | İYUK m. 7 | Özel kanunda ayrı süre yoksa idare mahkemesinde **altmış**, vergi mahkemesinde **otuz** gün. Özel kanun daha kısa süre koyabilir (örnek: 4733 m. 8, on beş gün). |

### Taslak mevzuata görüş bildirme

Dayanak: Mevzuat Hazırlama Usul ve Esasları Hakkında Yönetmelik (RG 24.02.2022/31760).

* **Kim görüş verir.** Konuyla ilgili meslek kuruluşları ve sivil toplum kuruluşlarının, iş ve yatırım ortamına ilişkin
  taslaklarda ayrıca özel sektör paydaşlarının görüşünden yararlanılır (m. 6/4). Kamuoyunu ilgilendiren taslak
  internette yayımlanabilir (m. 6/5); yayımlanması zorunlu değildir.
* **Süre.** Görüşü istenen meslek ve sivil toplum kuruluşu **on beş gün** içinde bildirir; süresinde bildirmezse olumlu
  görüş vermiş sayılır (m. 7/2). Şirket üyesi olduğu derneğe görüşünü bu süreden önce iletmelidir.
* **Biçim.** Görüş, yönetmeliğin EK-1 formuyla, düzenlenebilir biçimde gönderilir (m. 7/4).
* Duyurunun kendi kanalı ve süresi varsa o geçerlidir; duyuruyu canlı çekmeden kanal ya da süre yazma.

**Görüş yazısının çatısı** (en çok iki sayfa, her madde için bir satır):

| Sütun | Ne yazılır |
|---|---|
| Taslak madde | Numarası ve ilgili cümlesi, aynen |
| Somut etki | Kim, ne yapacak, ne kadar sürede; rakam varsa kaynağı ve tarihi |
| Önerilen metin | Değiştirilecek cümlenin yeni hâli |
| Gerekçe | Kamu yararı ve uygulanabilirlik; üst norm ya da başka bir kanunla uyum |
| Geçiş | Stok, belge, sözleşme ve sistem değişikliği için gereken süre |

Yasağın kendisine karşı çıkmak ile uygulanabilir geçiş süresi istemek ayrı işlerdir; yazı hangisini istediğini ilk
cümlede söyler. Rakiplerle ortak görüş hazırlanırken fiyat, satış ve gelecek planı paylaşılmaz (`rekabet-hukuku-rehberi.md`).

## 4. Kamu görevlisiyle temas

### Sınırlar

| Kural | Madde | Şirket tarafı için anlamı |
|---|---|---|
| Rüşvet | TCK m. 252 | Menfaatin teklif ya da vaat edilmesi, kabul edilmese de suçtur (m. 252/4). Aracı da fail gibi cezalandırılır (m. 252/5). Oda, kamu yararına dernek, kooperatif ve halka açık şirket adına hareket edenlere menfaat sağlamak da kapsamdadır (m. 252/8). |
| Nüfuz ticareti | TCK m. 255 | "Tanıdığım var, hallederim" diyen kişiye menfaat sağlayan da cezalandırılır. |
| Hediye | Etik Yönetmeliği m. 15 | Temel ilke hediye verilmemesidir. İş ilişkisi olandan gelen karşılama, veda ve kutlama hediyesi, burs, seyahat, ücretsiz konaklama ve hediye çeki yasaktır. Herkese dağıtılan sembolik değerdeki tanıtım ürünü ve herkese açık etkinlikteki hatıra gibi dar istisnalar vardır. |
| Gizli bilgi | Etik Yönetmeliği m. 14 | Görevli, görevi gereği öğrendiği resmî ya da gizli bilgiyi açıklayamaz. Yayımlanmamış taslağı ya da dosya bilgisini isteme. |
| Çıkar çatışması | Etik Yönetmeliği m. 13 | Görevlinin yakınını işe almak, danışman tutmak ya da ona iş vermek önce hukuka sorulur. |
| Tütün sektörü | Tütün Kontrolü Çerçeve Sözleşmesi m. 5/3 (RG 25.12.2004/25681) | Taraf devletler tütün politikasını sektörün çıkarlarından korur. Görevli görüşmeyi kabul etmeyebilir; yazılı yol esastır. |

Etik Yönetmeliği: Kamu Görevlileri Etik Davranış İlkeleri ile Başvuru Usul ve Esasları Hakkında Yönetmelik (RG 13.04.2005/25785).
Bütün kamu kurum ve kuruluşlarının personelini kapsar; Cumhurbaşkanı, TBMM üyeleri, bakanlar, Türk Silahlı Kuvvetleri,
yargı mensupları ve üniversiteler hakkında uygulanmaz (m. 2). Bu istisna rüşvet ve nüfuz ticareti hükümlerini etkilemez.

### Görüşmeden önce, görüşmede, görüşmeden sonra

* `[ ]` Randevu yazılı istenir: konu, katılanlar, süre. Konu "tanışma" diye geçiştirilmez.
* `[ ]` Görüşmeye en az iki kişi gidilir ya da görüşmenin özeti aynı gün yazılı gönderilir.
* `[ ]` Yanında yalnız yazılı görüş ve kaynaklı veri götürülür; hediye, numune ve davet götürülmez.
* `[ ]` Dava ya da soruşturma konusu dosya görüşmede açılmaz; avukat satırı.
* `[ ]` Söz verilmez; istenen bilgi yazılı ve onaylı gönderilir.
* `[ ]` Danışman ya da dernek şirket adına görüşüyorsa aynı kurallar yazılı sözleşmeye konur; başarıya bağlı ücret önce hukuka sorulur.

### Temas defteri

Her temas aynı gün tek satır: tarih ve yer; kurum ve birim; görüşülen kişinin adı ve görevi; şirketten katılanlar; konu;
söylenen ve verilen belge; istenen bilgi; ikram ya da hediye (yoksa "yok"); sonraki adım ve sorumlusu.

* Defter kişisel veri içerir: yalnız işin gerektirdiği kadarı yazılır, belirli süre saklanır (KVKK m. 4), aydınlatma
  yükümlülüğü şirketin KVKK sorumlusuna sorulur (KVKK m. 10).
* Kişi hakkında yorum, siyasi görüş, aile ya da sağlık bilgisi yazılmaz. Defter bir gün mahkemede okunacakmış gibi yazılır.

## 5. Basın, kriz ve zor soru

### Gazeteci aradığında

1. Ad, kurum, konu, yayın saati ve soruların yazılı hâli alınır; "bakıp döneceğim" denir, o saat tutulur.
2. Kim konuşur, hangi konuda konuşur: yetki yazılı değilse cevap verilmez.
3. Cevap yazılı verilir ve arşivlenir. Rakamın kaynağı ve tarihi yanında durur. Metin bölüm 7'den geçer.
4. "Kayıt dışı" söz yoktur; yayımlanmasını istemediğin cümleyi söyleme.

### İlk iki saat (kriz)

* `[ ]` Ne biliyoruz, ne bilmiyoruz, kim teyit etti: üç satır.
* `[ ]` Can güvenliği, ürün güvenliği ya da kişisel veri sızıntısı var mı: varsa kanuni bildirim süreleri işliyor olabilir; avukat satırı en başa.
* `[ ]` Tek sözcü, tek metin. İlk açıklama yalnız teyitli olguyu ve sonraki bilgi saatini söyler.
* `[ ]` Neden, kusur ve sorumluluk hakkında tahmin yok; mesaj ve belge silinmez.
* `[ ]` Çalışanlara aynı metin dışarıdan önce ya da aynı anda gider.

### Hakkımızda yanlış haber çıktı

Basın Kanunu (5187) m. 14: şeref ve haysiyeti ihlal eden ya da gerçeğe aykırı yayında, yayım tarihinden itibaren **iki ay**
içinde düzeltme ve cevap yazısı gönderilebilir. Günlük süreli yayın yazıyı aldığı tarihten itibaren en geç **üç gün**,
internet haber sitesi en geç **bir gün** içinde yayımlar. Yazı, ilgili yayından uzun olamaz, suç unsuru içeremez.
Yayımlanmazsa sulh ceza hâkimine başvuru **on beş gün** içindedir; bu aşama avukatladır.

### Zor sorunun cevap çatısı

Dört cümle: **olguyu kabul et, kuralı söyle, şirketin sınırını söyle, dur.** Beşinci cümle çoğu zaman hatadır.

| Soru türü | Çatı | Uzak dur |
|---|---|---|
| Ürününüz zararlı | Zararı açıkça kabul et; satışın tabi olduğu kuralı söyle | "Kişisel tercih", "herkes biliyor", daha az zararlı imaları |
| Fiyat neden arttı | Yayımlanmış bileşenleri söyle | Rakibin ya da gelecek fiyatın tahmini (rekabet hukuku) |
| Kanunu engellemek için lobi mi yapıyorsunuz | Yazılı ve kayıtlı görüş sunduğunu söyle | "Görüşmüyoruz" (görüşme varsa inkâr asıl haber olur) |
| Süren dava ya da soruşturma | Sürdüğünü ve yargıya saygıyı söyle | Sonuç tahmini, dosya içeriği |
| Rakip ya da sektör rakamı | Kaynağı, tarihi ve yöntemi söyle | Kaynaksız tekrar |

## 6. Reklamı yasak ya da sınırlı ürünler

Genel çerçeve: ticari reklamın tanımı ve doğruluk şartı, örtülü reklam yasağı, iddiayı ispat yükü 6502 m. 61'dedir;
reklam veren, reklam ajansı ve mecra kuruluşu bu maddeye uymakla yükümlüdür (m. 61/7). Reklam Kurulu durdurma, düzeltme, idari para cezası, içeriğin
çıkarılması ve erişimin engellenmesi kararı verebilir (m. 63/1).

> **Tuzak.** Ticari Reklam ve Haksız Ticari Uygulamalar Yönetmeliği'ni değiştiren yönetmelik (RG 01.07.2026/33297,
> yürürlük 01.08.2026) 24.12.2026'da araçtan gelen birleştirilmiş metne işlenmemişti. Bu yönetmelikte m. 17, 18, 23/A,
> 25/A, 27, 28/B sorulursa ve her metin denetiminde Resmî Gazete metnini `tr_resmi_gazete_getir` ile şu adresten oku:
> `https://www.resmigazete.gov.tr/eskiler/2026/07/20260701-9.htm`

Bu değişiklikle gelenler: tütün mamulü, elektronik sigara, alkollü içki ve beşerî tıbbi ürün reklamı yasağı (m. 27/11);
sosyal medya etkileyicisinin reklamında "Reklam" ya da "Tanıtım" ibaresi, bununla birlikte reklam verenin adı, ticaret
unvanı ya da maddede örneği verilen açıklamalardan biri ("@[reklam veren] tarafından sağlandı." gibi; m. 23/A-3); çevre iddiasının
belgeyle ispatı ve açıklanması (m. 17/3, 17/5, 17/6); reklamda yapay zekâ kullanımının belirtilmesi (m. 18/8); gerçek
kişinin yapay zekâ kopyasıyla sahte tavsiye yasağı (m. 27/12); hedefli reklamda bilgilendirme ve çocuk profili yasağı (m. 25/A).

### Tütün: 4207 sayılı Kanun

| Yasak | Madde |
|---|---|
| Ürünün ve **üretici firmanın** adı, markası ya da alametiyle her türlü reklam ve tanıtım; özendiren kampanya; firma adıyla etkinliğe destek | m. 3/1 |
| Firma adı, amblemi, markası ya da onu çağrıştıran işaretin kıyafet, takı ve aksesuar olarak taşınması (logolu eşya) | m. 3/2 |
| Firma aracında markayı tanıtan uygulama | m. 3/3 |
| **Tütün ürününün** bayiye ya da tüketiciye teşvik, hediye, eşantiyon, promosyon, bedelsiz ya da yardım olarak dağıtılması (başka eşyanın dağıtımı bu fıkrada değil; m. 3/1 ve 3/2 ayrıca denetlenir) | m. 3/4 |
| Ürün adı, logosu ya da amblemiyle bildirim; basına ilan | m. 3/5 |
| Televizyonda yayınlanan program, film, dizi, müzik klibi, reklam ve tanıtım filmi ile sinema ve tiyatro eserinde ürünün kullanılması ve görüntüsü (ticari amaç aranmaz); internet, topluma açık sosyal medya ve benzeri ortamda ticari amaçla ya da reklam için kullanılması ve görüntüsü | m. 3/6 |
| Başka bir mal ya da hizmetle marka, renk, işaret ilişkisi kurma | m. 3/15 |
| Pakette ve etikette özendiren, yanıltıcı ya da ürünü cazip gösteren ibare | m. 4/4 |

* "Tütün ürünü" tanımı geniştir; tütün içermeyen taklit nargile ve sigarayı da kapsar (m. 2/6).
* Firma, istenen ürün ve pazarlama bilgisini Sağlık Bakanlığına ve Tarım ve Orman Bakanlığına **on beş gün** içinde verir (m. 4/6).
* Yaptırım yasağa göre değişir, hepsini m. 5/3'e bağlama:

| Aykırılık | Yaptırım | Karar veren (Kanun metnine göre) |
|---|---|---|
| m. 3/1, 3/3, 3/4, 3/5, 3/15 | Her yasak için ayrı idari para cezası (m. 5/3) | Tütün, Tütün Mamulleri ve Alkollü İçkiler Piyasası Düzenleme Kurulu |
| m. 3/2 (logolu eşya) | 5326 sayılı Kabahatler Kanunu m. 39'a göre (m. 5/1) | Kabahatler Kanunu m. 39'dan çek |
| m. 3/6, görsel yayın yoluyla | Medya hizmet sağlayıcıya önceki ayın brüt ticari iletişim gelirinin yüzde 1'i ile 3'ü arasında, kanundaki alt sınırdan az olmamak üzere (m. 5/4) | Radyo ve Televizyon Üst Kurulu |
| m. 4/3, 4/4 (paket, etiket) | Üretici firmaya, aykırı olarak piyasaya sürülen malın piyasa değeri kadar, kanundaki alt sınırdan az olmamak üzere (m. 5/12) | Tütün, Tütün Mamulleri ve Alkollü İçkiler Piyasası Düzenleme Kurulu |

* m. 3/6'nın görsel yayın dışındaki ihlali (internet, sosyal medya) m. 5/3'te de m. 5/4'te de sayılmaz. Aynı içerik m. 3/1
  ya da 3/5'e de aykırıysa m. 5/3 ayrıca değerlendirilir. Ceza dayanağını kendin seçme: "Hukuka sor" de.
* Bir yıl içinde tekerrürde para cezası bir kat, ikinci tekerrürde iki kat artırılır; üçüncü tekerrürde iş yeri on günden
  bir aya kadar kapatılır (m. 5/16). Tutar her yıl değişir: yılın tutarını çekmeden yazma.
* Reklam gideri vergi matrahından indirilemez (m. 4/11).
* Piyasa kuralları (üretim, belge, satış, uzaktan satış, raf düzeni) 4733 sayılı Kanun m. 6 ve 8'dedir. Metinde "Kurum"
  ya da "TAPDK" geçse de görev Tarım ve Orman Bakanlığındadır.

### Alkollü içki: 4250 sayılı Kanun m. 6 (7584 sayılı Kanunla değişik, yürürlük 20.06.2026)

* Her türlü reklam ve tüketiciye tanıtım, özendiren kampanya, promosyon ve etkinlik yasaktır.
* Üretici, ithalatçı ve pazarlayan; **ticaret unvanı**, marka, logo ya da ambalajdaki şekil ve görselle hiçbir etkinliğe ve
  hiçbir mecradaki yayın ya da paylaşıma destek olamaz.
* İçkinin ya da firmanın adı, markası, logosu, amblemi ve ambalajdaki ifade, şekil ve görsel; iş yerinin içinde, dışında,
  vitrininde, satış ünitesinde ve **hiçbir etkinlik alanında bulundurulamaz** (m. 6/1, 7584 sayılı Kanunla eklenen cümle).
  Açık alkollü içki satış izni olan işletmede servis malzemesindeki marka, amblem ve logo bu yasağın dışındadır.
* Geçiş süresi: perakende ya da açık içki satılan iş yerleri bu kurala 20.06.2026'dan itibaren **bir yıl** içinde uygun hâle
  getirilir (geçici m. 2/1). Bu süre yalnız o iş yerleri içindir; etkinlik alanı için süre
  tanınmamıştır. Fermente ve distile içki markasının birbirinde kullanılması yasağında ürünler için süre üç aydı (m. 6/9,
  geçici m. 2/2); dolduğu için uygun olmayan ürün artık piyasaya arz edilemez.
* İstisna dardır: münhasıran uluslararası tanıtıma yönelik ihtisas fuarı ile bilimsel yayın ve faaliyet.
* Alkollü içki markası alkolsüz üründe, alkolsüz ürün markası alkollü içkide kullanılamaz.

### Radyo ve televizyon: 6112 sayılı Kanun m. 9 ve 11

* Alkol ve tütün ürünü için hiçbir ticari iletişime izin verilmez (m. 11/1); reçeteli ilaç ve tedavi için de yapılamaz (m. 11/2).
* Ticari iletişim programdan ayırt edilir olmalıdır; gizli ticari iletişim yasaktır (m. 9/1, 9/3).

### Öteki sınırlı alanlar

Ticari Reklam Yönetmeliği m. 27: yasa dışı bahis, kumar ve şans oyunu; falcı, medyum ve astrolog hizmeti; silah (dar istisnayla);
beşerî tıbbi ürün. Takviye edici gıda öğün yerine geçiyormuş gibi tanıtılamaz. Sağlık, finans ve kripto varlık
reklamında ayrı özel mevzuat vardır; konu gelirse önce o mevzuatı ara.

### Yol gösteren kararlar (kullanmadan önce yeniden oku)

| Karar | Ne diyor |
|---|---|
| Danıştay 13. D., E. 2019/1677, K. 2020/3709; onama: İDDK, E. 2021/1122, K. 2022/694 | Düz ve standart paket kuralına karşı dava reddedildi, karar kesinleşti. |
| Danıştay 13. D., E. 2024/1615, K. 2026/167 ve E. 2024/1868, K. 2026/166 | Güncelleme başvurusunu süresinde yapan üreticiye verilen idari para cezası hukuka aykırı bulundu. Başvuruyu zamanında ve kayıtlı yapmak belirleyici. |
| Danıştay 13. D., E. 2025/3128, K. 2026/115 | Araçta bandrollü sigara bulunması tek başına belgesiz toptan satış sayılmaz; satış tespit edilmelidir. |
| Yargıtay 7. CD, E. 2023/18191, K. 2026/173 | 4207'deki "tütün ürünü" ile 5607'deki "tütün mamulü" aynı kavram değildir. |
| Reklam Kurulu, 14.05.2026, 369 sayılı toplantı, dosya 2026/1824 | Ürün adı hiç geçmese de etiket deseni ve işaretle yapılan sosyal medya paylaşımı örtülü alkol reklamı sayıldı. |

## 7. Yayın öncesi metin denetimi

**Ne zaman:** kullanıcı kendi şirketinin basın bülteni, sosyal medya paylaşımı, konuşma metni, web sayfası, iş ilanı, ödül
ya da sürdürülebilirlik duyurusunu verip "yayımlayabilir miyiz", "riskli yer var mı", "denetle" derse.

### Nasıl yapılır

1. **Üç bilgi:** sektör ve ürün, mecra (basın, web, sosyal medya, iç duyuru), hedef kitle. Metinden anlaşılıyorsa sorma;
   anlaşılmıyorsa varsayımını yaz ve devam et.
2. **Maddeleri canlı çek.** Her sektörde 6502 m. 61 ve Ticari Reklam Yönetmeliği. Tütünde 4207 m. 3, 4, 5; alkolde 4250 m. 6, 7.
   Çekemediğin madde için UYARI satırını yaz; o satırın sonucu koşullu kalır.
3. **Cümle cümle oku.** Aşağıdaki on soruyu her cümleye, başlığa, görsele, etikete ve bağlantıya sor. Metinde görsel
   yoksa "görsel görülmedi" yaz.
4. **Tabloyu ver.** Cümleyi aynen alıntıla, maddesini yaz, öneriyi yaz.
5. **Temiz metni ver.** Yalnız "düzelt" satırları işlenir; "yayımlama" satırları çıkarılır; "hukuka sor" satırları
   `[HUKUK ONAYI: ...]` notuyla durur.

### On soru

| # | Soru | Dayanak |
|---|---|---|
| 1 | Ürün adı, markası, logosu, rengi ya da onu çağrıştıran işaret var mı? | 4207 m. 3/1, 3/2, 3/5, 3/6, 3/15; 4250 m. 6 |
| 2 | Firma adı bir etkinliği, ödülü, projeyi ya da başka bir markayı destekliyor görünüyor mu? | 4207 m. 3/1, 3/15; 4250 m. 6 |
| 3 | Hediye, çekiliş, indirim, davet ya da bedelsiz ürün var mı? | 4207 m. 3/1, tütün ürünü dağıtımında m. 3/4; 4250 m. 6 |
| 4 | Zararı azaltan, karşılaştıran ya da tartışmaya açan ifade var mı ("daha az zararlı", "dumansız", "temiz")? | 4207 m. 3/1; pakette ve etikette m. 4/4; 6502 m. 61/3 |
| 5 | Kaynağı ve tarihi olmayan rakam ya da "ilk", "tek", "lider", "en" var mı? | 6502 m. 61/6 |
| 6 | Çevre iddiası var mı ("yeşil", "sürdürülebilir", "karbon nötr")? | Ticari Reklam Yön. m. 17 |
| 7 | Reklam olduğu söylenmeyen tanıtım, etkileyici paylaşımı ya da yapay zekâ görseli var mı? | 6502 m. 61/4; Ticari Reklam Yön. m. 18/8, 23/A, 27/12 |
| 8 | Rakip, fiyat, gelecek zam ya da pazar payı yorumu var mı? | `rekabet-hukuku-rehberi.md` |
| 9 | Kamu görevlisi, çalışan, müşteri ya da çocuk adı, görüntüsü, sözü var mı? | KVKK m. 4, 10; Etik Yönetmeliği m. 14 |
| 10 | Süren dava, soruşturma, birleşme ya da açıklanmamış mali bilgi var mı? | Avukat satırı |

### Sonuç etiketleri

| Etiket | Ne zaman |
|---|---|
| **Yayımlama** | Cümle, çekilen maddenin açık yasağına giriyor |
| **Hukuka sor** | Madde yoruma açık, istisna gündemde ya da madde çekilemedi. Tütün ve alkol firmasının kendi adıyla yaptığı duyurunun her cümlesi, içinde firma adı geçmese de, en az bu etikettedir |
| **Düzelt** | Cümle küçük bir değişiklikle sorunsuz hâle geliyor (kaynak, tarih, "Reklam" ibaresi) |

Tablo sütunları: **Cümle (aynen)** · **Etiket** · **Neden (madde)** · **Öneri**. En riskli satır en üstte.

### Örnek (kurmaca metin, alkollü içki üreticisi)

| Cümle | Etiket | Neden | Öneri |
|---|---|---|---|
| "[ŞİRKET] olarak bu yıl da caz festivalinin yanındayız." | Yayımlama | Ticaret unvanıyla etkinliğe destek: 4250 m. 6 | Cümleyi ve festival görselini çıkar |
| "Paylaş, etiketle, iki kişilik tadım kazan!" | Yayımlama | Promosyon ve bedelsiz ürün: 4250 m. 6 | Çıkar; başka bir çekilişle değiştirme |
| "Türkiye'nin en çevreci tesisiyiz." | Düzelt | İspat yükü: 6502 m. 61/6; çevre iddiası: Ticari Reklam Yön. m. 17 | Ölçülen değeri, yöntemi, tarihi ve belgeyi yaz ya da çıkar |
| "[ŞİRKET], atık su arıtma tesisini 3 Mart'ta devreye aldı." | Hukuka sor | Olgu bildirimi; firma adı geçtiği için tanıtım sayılıp sayılmayacağı yoruma açık | Marka, logo ve ürün görseli olmadan, kurumsal kanalda |

### Teslimden önce

* **"Yayımlanabilir", "sorun yok", "tam uyumlu" yazma.** Kapanış cümlesi: "İşaretlenen yerler dışında bu kontrolde başka
  risk görülmedi; bu, metnin hukuka uygun olduğu anlamına gelmez, son onay hukuk biriminizindir."
* İşaretlenen her cümle metinde aynen var mı, her madde bu sohbette okundu mu, iki kez bak.
* Metinde sorun yoksa sorun icat etme: hangi soruların temiz çıktığını tek satırda söyle.
* Kullanıcı "yasağı dolanan" bir anlatım isterse (çağrıştırma, gizli reklam, etkileyiciye reklam ibaresiz paylaşım) yazma;
  neden yazmadığını maddesiyle söyle, izinli seçeneği göster.

## Dikkat

* Şirket adına kurumla yapılan yazışma şirketi bağlayabilir; imza yetkisi ve hukuki sonucu avukata ve yönetime sor.
* Bir idari işleme karşı dava süreleri işliyorsa (para cezası, lisans iptali, ret): avukat satırı en başa gelir; son gün hesaplanmaz.
* Bilgi edinmenin kanunda sayılan istisnaları vardır; istisna sorusunda 4982'nin ilgili maddesini çek.
