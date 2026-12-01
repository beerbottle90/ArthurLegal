# İSG Davaları Rehberi – [TESİS LOKASYONU] Rafineri & Petrokimya Bağlamı

> [Müvekkil] için yakıcı dava kategorisi. [TESİS LOKASYONU] tesislerindeki ölümlü/ciddi yaralanma kazalarında üçlü-paralel risk: cezai, tazminat, idari.

## Üçlü-paralel risk yapısı

Bir İSG kazası genelde **3 paralel dava süreci** doğurur — her biri ayrı mahkeme, ayrı vekil, ayrı strateji:

```
              İSG KAZASI
                  ↓
   ┌──────────────┼──────────────┬──────────────────┐
   ↓              ↓              ↓                  ↓
1. CEZAİ      2. TAZMİNAT     3. ÇEVRE          4. İDARİ
   (savcılık →    (mağdur/aile →   BAKANLIK CEZA      (EPDK lisans
   Asliye Ceza)   İş Mahkemesi     (Çevre K. 2872)    yaptırım)
                  veya Asliye HM)
```

## 1. Cezai dava

### Hukuki temel
- **TCK m. 85** — Taksirle öldürme (85/1: 2–6 yıl; 85/2 — birden fazla ölüm ya da ölüm ve yaralanma: 2–15 yıl hapis)
- **TCK m. 89** — Taksirle yaralama (89/1: 4 ay – 2 yıl hapis veya adli para cezası; 89/2-3 ağırlaştırılmış neticelerde artırım; 89/4 — birden fazla kişinin yaralanması: 9 ay – 5 yıl; 7571 s.K. ile 24.12.2025'te değişik)
- **TCK m. 257** — Görevi kötüye kullanma (memur sıfatlı için)
- **6331 sayılı İSG Kanunu m. 26** — İşveren idari para cezası sorumluluğu
- **TCK m. 22/3** — Bilinçli taksir: taksirli suça ilişkin ceza üçte birden yarısına kadar artırılır (m. 22/4: ceza failin kusuruna göre belirlenir)

### Olası sanık
- Tesis müdürü
- İş güvenliği uzmanı (A sınıfı uzman zorunlu — büyük tesis)
- Vardiya amiri
- Yönetici sıfatıyla CEO/COO (büyük olaylar)
- Şirket tüzel kişiliği sanık olmaz: tüzel kişiye ceza yaptırımı uygulanamaz (TCK m. 20/2). TCK m. 60 güvenlik tedbirleri kasıtlı suçlarda ve kanunun ayrıca belirttiği hâllerde uygulanır (m. 60/1, 60/4); taksirli iş kazası suçları (m. 85, 89) bu kapsamda değildir. Şirketin sorumluluğu hukuki (tazminat) ve idaridir (6331 m. 26)

### Süreç
1. **Savcılık soruşturma açar** — 6 ay (uzatılabilir 2 ay daha)
2. **İddianame hazırlanır** — kabul/red mahkemece
3. **Asliye Ceza Mahkemesi'nde dava** — [TESİS LOKASYONU] (yer)
4. **Karar** — beraat / mahkumiyet / hükmün açıklanmasının geri bırakılması (HAGB)
5. **İstinaf** (BAM) — 2 hafta
6. **Temyiz** (Yargıtay Ceza) — 2 hafta

### Tipik karar tutarları (Yargıtay emsal)
- Bilinçsiz taksir: 1-3 yıl hapis (ertelenebilir)
- Bilinçli taksir: 3-6 yıl hapis (ertelemesiz)
- Birden fazla ölü: ağırlatma

ArthurLegal MCP (`tr_`) ile teyit:
```
tr_ictihat_ara(
  courts=["YARGITAYKARARI"],
  query="+taksirle +öldürme +iş +kazası +rafineri +yönetici +sorumluluk",
  chamber="C12",  # iş kazası temyizi
  date_from="2023-01-01"
)
```

## 2. Tazminat davası

### Hukuki temel
- **TBK m. 49** — Haksız fiil tazminatı (genel)
- **TBK m. 50-52** — Tazminat hesaplanması
- **TBK m. 53** — Destek tazminatı (ölüm halinde aile)
- **TBK m. 54-55** — Bedensel zarar
- **TBK m. 56, 58** — Manevi tazminat
- **6331 İSG K. m. 4** — İşverenin iş güvenliği yükümlülüğü
- **5510 SGK Kanunu m. 13** — İş kazası tanımı

### Mağdur taraf
- **Yaralı kendisi:** Bedensel ve manevi tazminat
- **Ölüm halinde:**
  - Eş: destek tazminatı + manevi tazminat
  - Çocuklar: destek tazminatı + manevi tazminat
  - Anne/baba: destek tazminatı (öğrenim devam ediyorsa) + manevi tazminat

### Hesap kalemleri (KRİTİK)
| Kalem | Hesap metodu |
|---|---|
| Maddi zarar (tedavi) | Faturalar, geçici işgöremezlik geliri farkı |
| Maluliyet (varsa) | Pasif sermaye yöntemi (Yargıtay HGK) |
| **Destek tazminatı (ölüm)** | (Beklenen yaşam süresi - mevcut yaş) × destek oranı × pasif sermaye katsayısı; güncel Yargıtay hesap yöntemi `tr_ictihat_ara` ile çekilip doğrulanmadan künye yazılmaz |
| **Manevi tazminat** | Yargıtay HGK eğilim: ölümlü kazada 50K-500K TL aralık, ağırlık takdiri |
| **Faiz** | Oran ve döküm `hesap_faiz` ile; aracın tazelik satırı aynen yazılır |
| Vekalet ücreti | `hesap_vekalet_ucreti` (AAÜT, kademeli nispi tarife); tutar elle hesaplanmaz |
| Yargılama gideri | Bilirkişi, tanık, harç |

### Mahkeme
- **İş Mahkemesi** — işçi-işveren iş kazası (4857 + İş Mahkemeleri K.)
- **Asliye Hukuk** — işçi olmayan mağdur (örn. ziyaretçi, vendor çalışanı)
- **Asliye Ticaret** — vendor sözleşme sorumluluğu paralel

### Süreç
- Cevap süresi: 2 hafta (HMK m. 127)
- Bilirkişi: 3 kişilik heyet (rafineri için petrol mühendisi, güvenlik uzmanı, hukukçu)
- Karar: 1-3 yıl (yerel)
- İstinaf + Temyiz: 1-2 yıl daha

## 3. Çevre Bakanlığı idari ceza

### Hukuki temel
- **2872 sayılı Çevre Kanunu m. 20** — Hava, su, toprak kirlilik cezaları
- **ÇED Yönetmeliği** — kaza sonrası ÇED inceleme zorunlu
- Tutarlar yıllık güncellenir (2026: kademe kademe milyonlarca TL'ye kadar)

### Süreç
1. Bakanlık denetçileri keşif yapar
2. **İdari para cezası kararı** tebliğ edilir
3. Tebliğden itibaren **30 gün içinde** idare mahkemesinde iptal davası (2872 m. 25/2); dava açmak cezanın tahsilini durdurmaz. İstinaf bölge idare mahkemesi, temyiz Danıştay
4. Karar: 1-2 yıl

## 4. EPDK lisans yaptırımı

### Hukuki temel
- **5015 Petrol Piyasası Kanunu** — petrol rafineri lisansı
- **EPDK Kurulu kararı** — uyarı, idari para cezası, geçici askıya alma, iptal

### Süreç
1. EPDK denetim raporu → kurul kararı
2. [Müvekkil]'a tebliğ → yetkili idare mahkemesinde dava (4628 m. 12); özel kanunda ayrı süre yoksa 60 gün (İYUK m. 7/1). Danıştay ilk derece değil, temyiz merciidir
3. **Lisans askıya alma = üretim durur** → büyük gelir kaybı

## [TESİS LOKASYONU]-özel notlar

### Tesis bilgisi (kamuya açık veri)
- **[RAFİNERİ]:** 10 milyon ton/yıl ham petrol işleme. Yüksek riskli (Seveso II direktif kapsamı eşdeğer Türk mevzuatı).
- **[HALKA AÇIK İŞTİRAK]:** Petrokimya, etilen + propilen üretim. Yangın/patlama riski yüksek.
- **[müvekkil depolama tesisi] / [KONTEYNER TERMİNAL] Terminal:** Yakıt depolama; yangın + çevre kirlilik riski.
- **[ÖZEL ENDÜSTRİ BÖLGESİ]:** çoklu tesis, kazada birden fazla şirket etki.

### Yerel mahkemeler
- **[TESİS LOKASYONU] Asliye Hukuk Mahkemesi**
- **[TESİS LOKASYONU] İş Mahkemesi**
- **[TESİS LOKASYONU] Asliye Ceza Mahkemesi**

### Yerel dış vekil
- Tesisin bulunduğu ildeki pratisyenler — uzun süreli mahkeme ilişkisi avantaj
- İstanbul'dan büyük büro koordineli; günlük takip için yerel

### Sendika
- **[SEKTÖR SENDİKASI]** — [HALKA AÇIK İŞTİRAK] ana sendikası, agresif tutum
- **[İKİNCİ SEKTÖR SENDİKASI]** — [RAFİNERİ] ana sendikası
- TİS müzakerelerinde geçmiş İSG davaları argüman

## In-house akış (İSG kazası sonrası, ilk 72 saat)

``litigation-legal-isg-incident-response` iş akışı (`arthurlegal-dava-ve-dilekce` becerisi, `../arthurlegal-dava-ve-dilekce/references/litigation-legal-isg-incident-response.md`)` skill'i detaylı runbook verir. Özet:

1. **0-1 saat:** Delil koruma, yasal bildirimler, üst yönetim, dış vekil mobilize
2. **1-24 saat:** Savcılık beklenti planlaması, çalışan vekalet, belge kontrol, iletişim
3. **24-72 saat:** Olay raporu inceleme, stratejik karar, KAP açıklama ([HALKA AÇIK İŞTİRAK])

## ArthurLegal MCP (`tr_`) — temel maddeler

```
tr_mevzuat_ara(number="6331", types=["KANUN"])  # İSG K.
tr_mevzuat_ara(number="6098", types=["KANUN"])  # TBK
tr_mevzuat_ara(number="5237", types=["KANUN"])  # TCK
tr_mevzuat_ara(number="2872", types=["KANUN"])  # Çevre K.
tr_mevzuat_ara(number="4857", types=["KANUN"])  # İş K.
tr_mevzuat_ara(number="5510", types=["KANUN"])  # SGK K.
```

## Bağlantılı

- [HMK rehberi](hmk-rehberi.md)
- [ArthurLegal MCP TR rehberi](yargi-mcp-rehberi.md)
- [Büro profili → dispute-litigation](profiles/dispute-litigation.md)
