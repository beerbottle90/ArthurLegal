# Sırbistan Hukuku — Kullanım Rehberi (web erişimi yöntemi)

> **Custom MCP server YOK** — Sırbistan hukuku için 3 açık erişim kaynağı web erişimi
> ile kullanılır. Bu rehber, modelin `web erişimi` aracını Sırbistan mevzuatı ve
> mahkeme kararlarıyla birlikte kullanma prosedürünü tanımlar.
>
> **Durum:** ✅ Açık erişim — API anahtarı gerekmez.
> **Dil:** Sırpça (Latin yazısı) birincil; Anayasa Mahkemesi kararlarında İngilizce mevcut.
>
> **Bu rehber neden gerekli?** Balkan enerji ticaret koridoru (doğalgaz, petrol ürünleri),
> Srbijagas/EPS gibi Sırp enerji şirketleriyle potansiyel tedarik sözleşmeleri, Sırbistan
> hukukunu uygulanacak hukuk seçen çapraz sınır işlemler ve Sırbistan'ın AB üyelik süreci
> kapsamındaki mevzuat uyumu takibi.

---

## Kaynak haritası: 4 kaynak (07.12.2026 durumu)

| Kaynak | Tür | İçerik | Dil | Öncelik |
|--------|-----|--------|-----|---------|
| paragraf.rs | web erişimi | Tüm Sırbistan mevzuatı, tam metin | SR (Latin) | **P0 — mevzuat** |
| vrh.sud.rs (Vrhovni sud) | web erişimi | Yüksek Mahkeme (eski Yargıtay, vk.sud.rs) karar araması | SR | **P1 · kararlar** |
| ustavni.sud.rs | Yalnız bağlantı | Anayasa Mahkemesi; İngilizce sayfa karar vermiyor (07.12.2026) | SR + EN | P2 |
| CODICES (Venice Commission) | Yalnız bağlantı | Anayasa Mah. özetleri; 07.12.2026'da 403 güvenlik sınaması | EN + FR | P2 |

---

## 1. paragraf.rs — Birincil Mevzuat Kaynağı

**Kaynak:** Paragraf Lex d.o.o. (Belgrade)
**URL:** `https://www.paragraf.rs/propisi/`
**Lisans:** Ücretsiz kamu erişimi (kayıt gerektirmez). Ticari yayıncının ücretsiz sürümüdür, resmî yayın değildir; resmî metin Službeni glasnik RS'tedir. 07.12.2026 denemesinde ZOO m. 154 doğru ve güncel geldi (değişiklikler Sl. glasnik RS 18/2020'ye kadar).
**İçerik:** Tüm Sırbistan kanun ve yönetmelikleri, yürürlükteki metinler, PDF indirme
**Dil:** Sırpça — Latin yazısı (srpski latinica)
**Güncelleme:** Resmi Gazete (Službeni glasnik RS) değişikliklerine göre sürekli

### URI şeması

```
https://www.paragraf.rs/propisi/{zakon-adi}.html
```

Belge adı Sırpça kanun adından türetilir: boşluklar alt çizgi `_`, özel karakterler (`š`, `ć`, `č`, `ž`, `đ`) ASCII karşılıklarına dönüştürülür.

### web erişimi kullanımı

```
web erişimi:
  URL: https://www.paragraf.rs/propisi/{zakon-adi}.html
  prompt: "[Kanun adı] tam metnini getir: yürürlük tarihi, Resmi Gazete referansı ve
           ilgili maddeler"
```

**Arama yapılamıyor** — doğrudan URL gerekir. Kanun adını bilmiyorsan önce Google ile
`site:paragraf.rs "{konu}"` araması yap, URL'yi al, sonra web erişimi ile çek.

---

## 2. Müvekkil için hangi kanunlar?

| Konu | Sırpça Kanun Adı | paragraf.rs URL | Olası Bağlantı |
|------|-----------------|-----------------|-----------------|
| **Sözleşme hukuku** | Zakon o obligacionim odnosima | `zakon_o_obligacionim_odnosima.html` | Governing law SR seçilmişse |
| **Şirket hukuku** | Zakon o privrednim društvima | `zakon_o_privrednim_drustvima.html` | SR bağlı ortaklık / JV |
| **İş hukuku** | Zakon o radu | `zakon_o_radu.html` | SR çalışanlar |
| **Enerji** | Zakon o energetici | `zakon_o_energetici.html` | Srbijagas/EPS tedarik sözleşmeleri |
| **Kişisel Veri (GDPR-uyumlu)** | Zakon o zaštiti podataka o ličnosti | `zakon_o_zastiti_podataka_o_licnosti.html` | SR KVKK eşdeğeri |
| **Tahkim** | Zakon o arbitraži | `zakon_o_arbitrazi.html` | SR seated tahkim, NY Konvansiyonu |
| **Rekabet** | Zakon o zaštiti konkurencije | `zakon_o_zastiti_konkurencije.html` | Piyasa davranışı |
| **Vergi (KV)** | Zakon o porezu na dobit pravnih lica | `zakon_o_porezu_na_dobit_pravnih_lica.html` | SR kurumlar vergisi + TP |
| **KDV** | Zakon o porezu na dodatu vrednost | `zakon_o_porezu_na_dodatu_vrednost.html` | SR KDV |
| **Yabancı Yatırım** | Zakon o stranim ulaganjima | `zakon_o_stranim_ulaganjima.html` | [Müvekkil] → SR yatırım |
| **Yaptırım / Embargo** | Zakon o ograničavanju raspolaganja imovinom | ilgili URL | OFAC/AB ile ilişki |
| **Çevre** | Zakon o zaštiti životne sredine | `zakon_o_zastiti_zivotne_sredine.html` | Çevre mevzuatı |

### Önemli Sırp hukuk terimleri

| Sırpça | Türkçe |
|--------|--------|
| Zakon | Kanun |
| Uredba | Yönetmelik (Hükümet) |
| Pravilnik | Yönetmelik (Bakanlık) |
| Sl. glasnik RS | Resmi Gazete Sırbistan |
| Privredna društva | Ticaret şirketleri |
| Obligacioni odnosi | Borç ilişkileri |
| Arbitraža | Tahkim |
| Ugovor | Sözleşme |
| Sporazum | Anlaşma |
| Tužba | Dava |

---

## 3. Tipik kullanım pattern'ları

### 3.1 Sözleşme governing-law incelemesi (Sırbistan hukuku seçilmişse)

```
ADIM 1: Borçlar Kanunu'ndan ilgili hükümleri getir
  web erişimi: https://www.paragraf.rs/propisi/zakon_o_obligacionim_odnosima.html
  → Sözleşme serbestisi, sözleşme ihlali, tazminat maddelerini oku

ADIM 2: Sektöre özel kanunu getir (enerji ise zakon_o_energetici.html)

ADIM 3: Atıf ekle → [SR Mevzuat — paragraf.rs — {Kanun adı} — GG.AA.YYYY]
```

### 3.2 Srbijagas/EPS enerji tedarik sözleşmesi

```
ADIM 1: Enerji Kanunu'nu getir
  web erişimi: https://www.paragraf.rs/propisi/zakon_o_energetici.html
  → Lisans, tedarik, piyasa katılımcıları, gizlilik maddeleri

ADIM 2: Şirket Kanunu'ndan karşı taraf temsil yetkisi kontrol
  web erişimi: https://www.paragraf.rs/propisi/zakon_o_privrednim_drustvima.html

ADIM 3: Resmî yaptırım listeleri (yaptirim-tarama-rehberi.md) → Sırp karşı taraf yaptırım durumu
```

### 3.3 GDPR uyumu (Sırbistan KVKK eşdeğeri)

```
ADIM 1: Kişisel Veri Kanunu'nu getir
  web erişimi: https://www.paragraf.rs/propisi/zakon_o_zastiti_podataka_o_licnosti.html
  → Veri aktarımı koşulları (Madde 64+), yurt dışı transfer

ADIM 2: TR KVKK + SR Kişisel Veri Kanunu paralel yükümlülükleri değerlendir
  (Sırbistan'ın AB yeterlilik kararı YOKTUR: Komisyon'un yeterlilik kararları listesinde
  yer almaz. AB/AEA'dan SR'ye aktarım yeterlilik kararına dayanamaz; uygun güvence
  (standart sözleşme maddeleri vb.) gerekir)
```

### 3.4 Anayasal haklar / mülkiyet ihtilafı

```
ADIM 1: Yüksek Mahkeme kararı için vrh.sud.rs araması
  web erişimi: https://www.vrh.sud.rs/sr-lat/sudska-praksa
  → Mülkiyet hakkı, sözleşme, yabancı yatırımcı uyuşmazlıklarına dair kararlar

ADIM 2: Anayasa Mahkemesi kararı gerekiyorsa yalnız bağlantı ver
  https://ustavni.sud.rs/eng/case-law ve CODICES (07.12.2026'da karar getirmedi)
  → UYARI: veri çekilemedi, teyidiniz gerekli: https://ustavni.sud.rs/eng/case-law
  → kullanıcıdan karar metnini yapıştırmasını iste
```

---

## 4. ustavni.sud.rs — Anayasa Mahkemesi Kararları

**URL:** `https://ustavni.sud.rs/eng`
**Lisans:** Hükümet portalı, kamu erişimi açık
**İçerik:** Anayasa Mahkemesi kararları — norm denetimi + bireysel başvurular
**Dil:** Sırpça birincil; İngilizce versiyon (`/eng/`) mevcut
**Yeniden tasarım:** Şubat 2024 (Council of Europe + AB desteğiyle)

### Durum (07.12.2026): yalnız bağlantı

İngilizce `case-law` sayfası 200 dönüyor ama yalnız menü veriyor, karar metni gelmiyor.
Anayasa Mahkemesi kararı gerekiyorsa model bağlantıyı verir, şu satırı yazar ve
kullanıcıdan karar metnini yapıştırmasını ister:

`UYARI: veri çekilemedi, teyidiniz gerekli: https://ustavni.sud.rs/eng/case-law`

### Yüksek Mahkeme (vrh.sud.rs)

Eski `vk.sud.rs` adresi bugün `vrh.sud.rs`'ye yönleniyor ve karar araması sunucu
taraflı çalışıyor: 07.12.2026 denemesinde Rev 4305/2025 (04.11.2026) özetiyle geldi.
robots.txt okunmadı, doğrulanmadı; tek istek, istekler arası en az 2 sn.

```
web erişimi:
  URL: https://www.vrh.sud.rs/sr-lat/sudska-praksa
  prompt: "Bu sayfadaki karar arama sonuçlarını karar no, tarih ve özetle listele"
```

Hukuk dairesi kararları: `https://www.vrh.sud.rs/sr-lat/gra%C4%91anska-materija-5`

---

## 5. CODICES — Venice Commission (Venedik Komisyonu)

**URL:** `https://www.venice.coe.int/webforms/pages/?p=02_CODICES&lang=EN`
**Lisans:** Avrupa Konseyi, açık erişim
**İçerik:** Sırbistan Anayasa Mahkemesi kararları, EN ve FR özetler

**Durum (07.12.2026): yalnız bağlantı.** Adres `coe.int`'e yönleniyor ve 403 güvenlik
sınaması veriyor; web erişimi yolu yok. Bağlantıyı ver, UYARI satırını yaz, kullanıcıdan
özeti yapıştırmasını iste.

---

## 6. Atıf disiplini

Bu rehberdeki kaynaklardan alınan atıflar **mutlaka** etiketli olmalı:

- `[SR Mevzuat — paragraf.rs — {Kanun adı SR} — GG.AA.YYYY]` — Sırbistan mevzuatı
- `[SR Anayasa Mah. — ustavni.sud.rs — {karar no} — GG.AA.YYYY]` — Anayasa Mahkemesi
- `[SR Anayasa Mah. — CODICES — {karar adı} — GG.AA.YYYY]` — CODICES üzerinden (kullanıcının yapıştırdığı metin)
- `[SR Yüksek Mah. — vrh.sud.rs — {karar no} — GG.AA.YYYY]` — Yüksek Mahkeme

**Asla:** Çekmediğin Sırbistan hukuku kaynağına atıf koyma.
→ `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` kullan.

**Dil notu:** paragraf.rs metinleri Sırpça (Latin yazısı). Alıntıda Sırpça orijinal +
Türkçe/İngilizce çevirisi birlikte ver. Kritik hukuki metinlerde `[review]` ekle.

---

## 7. Sınırlamalar

- **Yalnızca Sırpça (Latin):** paragraf.rs tam metin çevirisi modele kalır;
  kritik hukuki metinlerde `[review]` + uzman hukuk çevirisi önerisi ekle.
- **Arama yok:** paragraf.rs'de arama API'si mevcut değil; kanun adı bilinmiyorsa
  Google `site:paragraf.rs` ile URL bul.
- **Ticari içtihat:** Yüksek Mahkeme kararları `vrh.sud.rs` aramasından gelir (07.12.2026'da
  çalıştı); daha geniş içtihat için PKLex (ücretli).
- **AB üyelik süreci:** Sırbistan AB aday ülkesi; mevzuat hızlı değişiyor,
  güncellik için paragraf.rs yayın tarihini kontrol et.
- **Cyrillics:** Resmi Gazete (Sl. glasnik) bazen Kiril yazısı kullanır;
  paragraf.rs Latin transliterasyonunu tercih eder.
- **paragraf.rs URL tahminleme:** URL pattern tahmin edilebilir ama her zaman
  doğru çalışmaz; 404 gelirse kanunun alternatif adını dene.

---

## 8. [Müvekkil] Sırbistan hukuku kullanım disiplini

1. **Sırbistan governing-law sözleşmesi** → paragraf.rs'den ZOO (Borçlar Kanunu) +
   sektöre özel kanunu getir. Türk hukuku seçilmişse → SR analizi karşılaştırmalı arka plan.

2. **Sırp enerji karşı tarafı** (Srbijagas, EPS, NIS) → resmî yaptırım listeleri + Zakon o
   energetici + Zakon o privrednim društvima (şirket yapısı) birlikte.

3. **Kişisel veri aktarımı (SR → TR)** → Zakon o zaštiti podataka o ličnosti; Sırbistan'ın
   AB yeterlilik kararı yoktur, aktarım koşulları SR kanunundan çekilir. KVKK + SR kanunu paralel.

4. **Tahkim klozu — Sırbistan seated** → Zakon o arbitraži + NY Konvansiyonu + [Müvekkil]
   Türkiye icra analizi (MÖHUK 5718 m. 60 vd. — yabancı hakem kararlarının tenfizi).

5. **Dil notu:** [Müvekkil]'ın Sırp karşı taraflarıyla yazışması İngilizce ya da Türkçe.
   Sırpça mevzuat alıntısı → SR orijinal + EN/TR çeviri birlikte.

---

## Versiyon disiplini

- Bu rehber **v1.2.0** (*Sırbistan + Çek Cumhuriyeti Entegrasyonu*) ile eklendi.
- Kaynaklar 31.05.2026 tarihli araştırmaya dayanır.
- paragraf.rs web erişimi'i test edildi ✅ — Borçlar Kanunu, Şirketler Kanunu, İş Kanunu,
  Enerji Kanunu, Kişisel Veri Kanunu, Tahkim Kanunu başarıyla çekildi.
- 07.12.2026 canlı denemesi: paragraf.rs ZOO doğru ve güncel; `vk.sud.rs` artık `vrh.sud.rs`'ye
  yönleniyor ve karar araması çalışıyor; Anayasa Mahkemesi İngilizce sayfası ve CODICES karar getirmiyor.

---

*Son güncelleme: 31.05.2026 — v1.2.0. Sırbistan hukuku web erişimi entegrasyon prosedürü; 3 kaynak, açık erişim.*
