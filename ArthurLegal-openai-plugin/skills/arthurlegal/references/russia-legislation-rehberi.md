# Rusya Mevzuatı — Kullanım Rehberi (v1.7.0)

> **⚠️ KULLANIM KAPSAMI:** Bu rehber YALNIZCA yaptırım uyumu ve karşı taraf durum tespiti içindir.
> Rusya hukuku yönetimli işlem desteği bu asistanın kapsamı dışındadır.
> **Auth:** Yok
> **Durum (canlı deneme 07.12.2026):** `pravo.gov.ru` zaman aşımı; resmî yayın portalı `publication.pravo.gov.ru` açılıyor (200) ama akti yalnız yayımlandığı hâliyle listeler, konsolide metin vermez. Madde metni için `consultant.ru` doğru ve güncel geldi (ГК РФ m. 15), ancak **consultant.ru resmî kaynak değildir**: ticari yayıncının (КонсультантПлюс) ücretsiz sürümüdür. **Karar yolu yok:** `kad.arbitr.ru` JS kabuğu döner. KYC/yaptırım amacıyla **resmî yaptırım listeleri birincil** kalır (`yaptirim-tarama-rehberi.md`).
> **[Müvekkil] bağlamı:** Rus karşı taraf taraması, OFAC/AB yaptırım listesi kontrolü, önceki sözleşme yükümlülükleri

---

## ⚠️ ZORUNLU UYARI

Yabancı ana ortaklı [Müvekkil] için Rusya hukuku temas eden her analizde:
1. **Resmî yaptırım listeleriyle** karşı taraf taraması zorunlu (önce; `yaptirim-tarama-rehberi.md`)
2. **OFAC SDN + AB 269/2014 + AB 833/2014** kontrolleri
3. **CAATSA m.232** — Rus enerji sektörüyle belirli işlemler yaptırım riski
4. Hukuki görüş Counsel + Compliance ([Uyum Direktörü]) onayı şart

---

## 1. pravo.gov.ru — Resmi Rus Mevzuatı

**Resmi Rus federal normatif akt yayın platformu. Ücretsiz.**

```
GET http://publication.pravo.gov.ru/Document/View/{BELGE_NUMARASI}
```
Resmî yayın metni (yayımlandığı hâli; sonraki değişiklikler işlenmemiş). 07.12.2026'da açıldı.

`pravo.gov.ru/proxy/ips` araması 07.12.2026'da zaman aşımına düştü; web erişimi yolu olarak kullanılmaz.

**[Müvekkil] için kritik Rus mevzuatı (yaptırım/karşı taraf araştırması):**

| Mevzuat | İçerik | Kullanım |
|---|---|---|
| ГК РФ (Sivil Kanun) | Sözleşme hukuku | Önceki sözleşme yorumu |
| ФЗ-57 (Stratejik yatırım) | Yabancı yatırım kısıtlamaları | Devralma kontrolü |
| ФЗ-44 (Kamu ihalesi) | Devlet alımları | Devlet şirketi ilişkisi tespiti |
| ФЗ-115 (AML/KYC) | Kara para aklama | Karşı taraf uyum durumu |

**Konsolide metin (resmî olmayan kaynak):** consultant.ru ticari yayıncının ücretsiz sürümüdür,
resmî yayın değildir. robots.txt izinli. Madde adresi içindekiler sayfasından bulunur:
```
web erişimi("https://www.consultant.ru/document/cons_doc_LAW_5142/",
         "İçindekilerden [madde no] maddesinin bağlantısını bul")
```
Atıfta kaynak açıkça "consultant.ru (resmî değil)" diye yazılır; resmî teyit için
publication.pravo.gov.ru'daki yayımlanmış metin ya da kullanıcının yapıştırdığı resmî metin.

---

## 2. Rusya Şirket Kaydı (ЕГРЮЛ/FNS)

Rusya Federal Vergi Servisi şirket kaydı — **karşı taraf kimlik tespiti için kritik:**

```
web erişimi("https://egrul.nalog.ru/index.html?query={OGRN_veya_sirket_adi}",
         "Şirket kayıt bilgileri, kurucu yapısı, yönetim")
```

OGRN/INN ile doğrudan:
```
web erişimi("https://egrul.nalog.ru/",
         "{Rus şirket adı} için OGRN/INN ve kayıt durumunu çıkar")
```

---

## 3. Tahkim / Mahkeme Kararları

**Karar yolu yok (07.12.2026).** `kad.arbitr.ru` (Tahkim Mahkemeleri dava kayıtları) web erişimi'e
"eski tarayıcı" JS kabuğu döndürür; Yüksek Mahkeme (`vsrf.ru`) karar araması denenmedi. Dava ya da
karar bilgisi gerekiyorsa bağlantı verilir, şu satır yazılır ve kullanıcıdan kayıt metni istenir:

`UYARI: veri çekilemedi, teyidiniz gerekli: https://kad.arbitr.ru/`

**Dikkat:** Bu dava kayıtları Rusça olup şirketin aktif dava listesini gösterir — KYC/durum tespiti için kullanılır.

---

## 4. Yaptırım Araştırması (Asıl Amaç)

Bu rehberin [Müvekkil] açısından **asıl kullanım amacı** Rusya değil, Rusya bağlantılı varlıkların yaptırım kontrolüdür. Birincil araç: `yaptirim-tarama-rehberi.md`

Ek kontrol kaynakları:
```
# AB yaptırım arama
# ⚠️ .../api/v1/sanction?name=... ENDPOINT'İ YOK (404, 30.08.2026 doğrulandı).
# İsim taraması ve resmî AB kaydı için FSF listesi:
web erişimi("https://webgate.ec.europa.eu/fsd/fsf/public/files/csvFullSanctionsList_1_1/content?token=dG9rZW4tMjAxNw",
         "{ad} bu AB konsolide yaptırım listesinde geçiyor mu? Geçiyorsa EU referans no ve tüzük bilgisini ver")

# OFAC SDN listesi
# → https://sanctionssearch.ofac.treas.gov/ (yaptirim-tarama-rehberi.md, OFAC bölümü)

# BM yaptırım listesi
# ⚠️ scsanctions.un.org/search 404, un.org/securitycouncil/... 403 veriyor.
# Çalışan tek yol konsolide XML (30.08.2026 test ✅):
web erişimi("https://scsanctions.un.org/resources/xml/en/consolidated.xml",
         "{ad} bu BM konsolide listesinde geçiyor mu? Geçiyorsa liste tipi ve referansını ver")
```

---

## 5. Rusya Enerji Sektörü — Özel Not

Rosneft, Gazprom, Lukoil vd. Rus enerji şirketleri:
- **AB 833/2014** ve ek tüzükler: enerji sektörü işlemleri kısıtlama kapsamında
- **CAATSA Bölüm 232**: Rus boru hattı projelerine "önemli işlem" — ABD yaptırım riski
- **OFAC Sectoral Sanctions** (SSI): enerji, finans, savunma sektörleri
- Her Rus şirketini OFAC (SDN + SSI), AB ve UK listelerinde ayrı ayrı tara (`yaptirim-tarama-rehberi.md` Adım 2)

---

## Atıf formatı

```
[RU Mevzuat — {Kanun adı/ФЗ no} md.{no} — publication.pravo.gov.ru — GG.AA.YYYY]
[RU Mevzuat (resmî değil) — {Kanun adı} md.{no} — consultant.ru — GG.AA.YYYY]
[ЕГРЮЛ — {şirket adı} OGRN:{no} — nalog.ru — GG.AA.YYYY]
[Yaptırım listesi — {liste} — {şirket} — {eşleşme yok / kayıt no} — GG.AA.YYYY]
```

---

## Kullanım dışı bırakılan senaryolar

❌ Bu rehberi şu amaçlarla KULLANMA:
- Rusya hukukunun yönetim hukuku olduğu sözleşme taslağı
- Rusya'da ticaret yapmayı kolaylaştıran hukuki görüş
- Rusya mahkemelerinde strateji geliştirme

✅ Bu rehberi şu amaçlar için kullan:
- Rus karşı taraf kimliği + sahiplik yapısı tespiti
- Yaptırım listesi kontrolü (ön adım olarak)
- Mevcut sözleşme yükümlülükleri yorumu (zorunlu halde)
- Önceki işlemlerden doğan tazminat/fesih analizi

*Son güncelleme: 29.05.2026, v1.7.0. Canlı deneme 07.12.2026 ile düzeltildi (T091).*
