# Vibecoder: yazılım, lisans, kullanım koşulları, veri

> Okur: yapay zekâ araçlarıyla yazılım, uygulama ya da site geliştiren kişi (çoğu zaman tek başına ya da küçük
> ekipte). Maddeler 2026-12-04'te mevzuat.gov.tr'den okundu (5846 sayılı FSEK; 6769 sayılı SMK; 6698 sayılı
> KVKK; 5651 sayılı Kanun). Cevapta kullanmadan önce yeniden çek.

## 1. Kod kimin?

| Konu | Madde | Özü |
|---|---|---|
| Bilgisayar programı | FSEK m. 1/B (g) | Bilgisayar programı: bir bilgisayar sisteminin özel bir işlem ya da görev yapmasını sağlayacak biçimde düzenlenmiş emir dizgesi ve hazırlık çalışmaları. Eserin sahibinin hususiyetini taşıması gerekir (m. 1/B (a)). |
| İşçi ve memurun eseri | FSEK m. 18 | Özel sözleşmeden ya da işin mahiyetinden aksi anlaşılmadıkça işçilerin işlerini görürken meydana getirdikleri eserler üzerindeki hakları onları çalıştıran kullanır. Serbest çalışan (freelancer) işçi değildir: hakların devri sözleşmeyle yapılır. |
| Hakların devri ve lisans | FSEK m. 48 | Mali haklar süre, yer ve içerik bakımından sınırlı ya da sınırsız, bedelli ya da bedelsiz devredilebilir; yalnız kullanma yetkisi de verilebilir (ruhsat, lisans). Henüz yaratılmamış esere ilişkin tasarruf geçersizdir. |
| Şekil | FSEK m. 52 | Mali haklara ilişkin sözleşme ve tasarruflar **yazılı** olmalı ve konusu olan haklar **ayrı ayrı** gösterilmelidir. |
| Patent | SMK m. 82 | Bilgisayar programları **kendi başına** buluş sayılmaz; teknik bir buluşun parçasıysa durum farklı olabilir: avukat ya da patent vekili satırı. |

**Yapay zekâ ile üretilen kod:** Türk hukukunda yapay zekânın ürettiği çıktının eser sayılıp sayılmayacağı ve
kimin olacağı yasada ayrıca düzenlenmemiştir. Kesin cevap verme; kullanılan aracın kullanım koşullarını oku
ve "belirsiz alan" olarak işaretle.

## 2. Açık kaynak lisansları

* Lisans metni sözleşmedir: kullanılan her paketin lisansını (MIT, Apache 2.0, GPL, AGPL gibi) ve şartını
  (atıf bildirimi, kaynak açma, değişikliklerin bildirilmesi) bir tabloya dök. Lisans metnini paketten oku; ezberden yazma.
* "Copyleft" lisanslar (GPL ailesi) kendi kodunu da açmayı gerektirebilir; ticari üründe avukat satırı.
* Kontrol listesi: [ ] lisans listesi [ ] NOTICE ve atıf dosyası [ ] copyleft bileşen var mı [ ] lisans uyumsuzluğu.

## 3. Kullanım koşulları ve gizlilik metni

* Kullanım koşulları uygulamayla kullanıcı arasındaki sözleşmedir; tüketiciye satış varsa 6502 sayılı Kanun ve
  mesafeli sözleşmeler düzenlemesi de uygulanır.
* Gizlilik ya da aydınlatma metni KVKK m. 10'daki unsurları içerir: veri sorumlusu, amaç, aktarım, toplama
  yöntemi ve hukuki sebep, ilgili kişinin hakları.
* Yurt dışındaki bulut ya da yapay zekâ servisine kişisel veri gidiyorsa KVKK m. 9: avukat satırı.

## 4. Veri güvenliği (KVKK m. 12)

Teknik ve idari tedbir kontrol listesi iskeleti (Kurulun rehberini `tr_kurum_karari_ara` ya da kvkk.gov.tr'den canlı çek):
* [ ] Erişim yetkileri ve en az yetki ilkesi
* [ ] Şifreleme (aktarımda ve depoda)
* [ ] Kayıt (log) ve izleme
* [ ] Yedekleme ve silme politikası
* [ ] Veriyi işleyen servis sağlayıcılarla sözleşme (m. 12/2: birlikte sorumluluk)
* [ ] Veri ihlali hâlinde bildirim yolu (m. 12'nin devamını oku; süreyi Kurul kararından çek)

## 5. İçerik ve platform

* İçerik sağlayıcı internette kullanıma sunduğu her türlü içerikten sorumludur; bağlantı verdiği başkasının içeriğinden, onu benimsediği açıkça belli değilse sorumlu değildir (5651 m. 4).
* Kullanıcıların içerik yüklediği bir platform kuruyorsan yer sağlayıcı yükümlülükleri ayrıdır (5651 m. 5'i oku).

## Dikkat

* Başkası için (müşteri projesi) sözleşme ya da gizlilik metni hukuki metin olarak hazırlanmaz; kendi ürünün için taslak, müşterinin metni müşterinin avukatına.
* Marka seçmeden önce benzerlik araştırması: `smk-rehberi.md`.
