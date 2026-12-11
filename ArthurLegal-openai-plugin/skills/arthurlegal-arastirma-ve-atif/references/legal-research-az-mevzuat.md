# legal-research-az-mevzuat

Azerbaycan mevzuati arastirmasi - e-qanun.az web erişimi (Adalet Bakanligi resmi portali). Arthur'da Azerbaycan araci yok (10.12.2026). Akt arar, madde metnini okur; yururluk statusu bu yolda dogrulanmaz. Yalniz mevzuat; AZ ictihadi e-qanun.az'da yok.

# Azerbaycan Mevzuatı Araştırması (e-qanun.az web erişimi)

## Ne zaman kullanılır

- Herhangi bir Azerbaycan hukuku sorusu: medeni, vergi, iş, enerji, yer altı
  serveti, gümrük, rekabet.
- **Tipik tetikleyiciler (müvekkil işleri):** Azerbaycanlı karşı tarafla
  intra-group veya ticari işlemler (ham petrol tedarik, royalty, transfer
  fiyatlandırması, JV), Azerbaycan'da istihdam edilen personel için iş hukuku,
  ortak girişim yapısı, Türk müvekkil ile Azerbaycanlı taraf arasındaki
  sözleşmelerde uygulanacak hukuk seçimi.
- Kullanıcının (veya bir belgenin) dayandığı aktın metnini bulmak. Yürürlük durumu bu yolda
  **doğrulanmaz**; statü kullanıcıdan teyit istenir.
- Taslak veya görüş öncesi bir maddenin **gerçek lafzını okumak.**

## Ne zaman kullanılmaz

- **AZ içtihadı** → Anayasa Mahkemesi kararları e-qanun.az'da **YOK**.
  `azerbaycan-hukuk-rehberi.md` (constcourt.gov.az, CODICES).
- TR mevzuat / içtihat → Arthur MCP (`tr_`).
- AZ hukuku üzerine akademik şerh → ``legal-research-karsilastirmali-doktrin` iş akışı (`arthurlegal-arastirma-ve-atif` becerisi, `../arthurlegal-arastirma-ve-atif/references/legal-research-karsilastirmali-doktrin.md`)`
  (İKİNCİL — aktın kendisinin yerine **asla** geçmez).
- İmzalı sözleşme emsali (PSA/JOA şartları) → ``legal-research-sozlesme-emsali` iş akışı (`arthurlegal-arastirma-ve-atif` becerisi, `../arthurlegal-arastirma-ve-atif/references/legal-research-sozlesme-emsali.md`)`.
- Yaptırım / taraf taraması → resmî yaptırım listeleri (`yaptirim-tarama-rehberi.md`).

## Yol: e-qanun.az web erişimi (Arthur'da Azerbaycan aracı yok)

Arthur MCP'deki Azerbaycan araçları 10.12.2026'da kaldırıldı (T105, A150; dönüş şartı A137). Yol
`../arthurlegal/references/azerbaycan-hukuk-rehberi.md` bölüm 1'dedir:

1. Belge kimliği biliniyorsa `https://e-qanun.az/framework/{id}` web erişimi ile okunur.
2. Kimlik bilinmiyorsa arama sayfası web erişimi ile çekilir (`https://e-qanun.az/framework?tip=0&number={kanun_numarasi}`)
   ve dönen listeden kimlik alınır; kimlik tahminle kurulmaz.
3. **Fiilen okuduğun maddeyi alıntıla.** Başlıktan parafraz yapma.
4. Metin gelmezse şu satırı aynen yaz: `UYARI: veri çekilemedi, teyidiniz gerekli: https://e-qanun.az/`

> **Statü doğrulanmaz.** Bu yol yürürlük durumunu (`Qüvvədədir` / `Ləğv olunmuş`) yapılandırılmış olarak
> vermez. Atıfta `statü doğrulanmadı` yazılır ve sonuç yürürlükteymiş gibi sunulmaz; yürürlükten kalkmış
> bir aktı yürürlükteymiş gibi göstermek bu skill'in önlemek istediği hatadır.

## Dil

Külliyat Azerbaycancadır. **Azerbaycanca terimle ara:** `neft` (petrol), `qaz`
(gaz), `əmək` (iş), `vergi`, `mülki` (medeni), `torpaq` (arazi), `yerin təki`
(yer altı serveti), `antiinhisar` (rekabet), `mühasibat` (muhasebe), `gömrük`
(gümrük). Türkçe veya İngilizce sorgu eksik rapor eder. Diakritiksiz Türkçe
klavye girişi genellikle eşleşir (`emek` → `Əmək`) ama gerçek terimi tercih et.

## Grounding ve sınırlar

- Bu sohbette çekilmeyen bir AZ kuralını **söyleme** → `UYARI: veri çekilemedi, teyidiniz gerekli: https://e-qanun.az/`.
- Statü doğrulanmadıysa aktı **güncel hukuk gibi sunma**; `statü doğrulanmadı` kaydını **asla
  atlama**.
- Azerbaycanca metni Türkçe çevirisiyle birlikte ver; çevirinin **sana ait,
  resmî olmadığını** işaretle. Kritik metinde `[review]`.
- **Kapsam dürüstlüğü:** cevap gerçekte mahkemelerin uygulamasına dayanıyorsa
  "içtihat kontrol edilmedi" de ve Anayasa Mahkemesi yollarına işaret et.
- Arama adresine müvekkil bilgisi, dosya özeti veya gizli taslak **yazma**
  (Av. K. m. 36).
- Çıktı avukat incelemesi öncesi **taslaktır**.

## Atıf

```
[AZ Mevzuat, e-qanun.az web erişimi, statü doğrulanmadı, {belge adı}, GG.AA.YYYY]
```

`statü doğrulanmadı` **atıfın içindedir**: okuyucu yeniden kontrol etmeden görebilmeli.

## Çıktı

- **Konu**
- **Kısa Cevap**
- **Dayanak** — akt adı, id, `statü doğrulanmadı`, ilgili madde
- **Analiz**
- **Riskler** (🔴🟠🟡🟢)
- **Kapsam Notu** — mevzuat kontrol edildi; içtihat kontrol edilmediyse belirt
- **Kaynaklar**
- **⚠️ İnceleyen notu** — nitelikli avukat incelemesi için taslak
- **Sıradaki adımlar** (3-5 seçenek)

## Entegrasyon

- Rehber: `../arthurlegal/references/azerbaycan-hukuk-rehberi.md` (mevzuat web erişimi yolu, içtihat, EN kaynaklar).
- Besleyen skill'ler: `commercial-legal:governing-law-review`,
  `corporate-legal` (JV yapısı), `energy-finance:jv-agreement-review`,
  `tax-legal:transfer-pricing-review`, `employment-legal` (AZ personel),
  `advocacy-legal` (dilekçe dayanağı), `firm-operations:new-client-intake`.
- Karşılaştırmalı şerh: ``legal-research-karsilastirmali-doktrin` iş akışı (`arthurlegal-arastirma-ve-atif` becerisi, `../arthurlegal-arastirma-ve-atif/references/legal-research-karsilastirmali-doktrin.md`)` (İKİNCİL).
