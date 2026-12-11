# administrative-legal - Skill Referans Kitapcigi

> Alan: Idari hukuk - 3 dereceli idari yargi, CED, EPDK
> Toplam skill: 9
> Kullanim: /{plugin}:{skill-adi} komutunu yaz, asagidaki ilgili bolumu uygula.

## Icindekiler

- /administrative-legal:ced-itiraz (139 satir)
- /administrative-legal:cold-start-interview (96 satir)
- /administrative-legal:epdk-proaktif-gorus (158 satir)
- /administrative-legal:idari-dava-prep (257 satir)
- /administrative-legal:idari-para-cezasi-itiraz (123 satir)
- /administrative-legal:istinaf-temyiz-prep (222 satir)
- /administrative-legal:kik-ihale-itiraz (133 satir)
- /administrative-legal:kurum-karari-arastirma (91 satir)
- /administrative-legal:rekabet-kurulu-itiraz (110 satir)

---

## Kaynak katmanı — /legal-research

> Bu plugin'in skill'leri **birincil kaynagi kendileri uretmez**. Mevzuat,
> ictihat, emsal sozlesme veya akademik doktrin gerektiginde asagidaki kaynak
> skill'lerine gec; sonucu bu plugin'in cikti formatina geri tasi.
>
> **Kaynak hiyerarsisi:** BIRINCIL (mevzuat/ictihat) → EMSAL (imzali
> sozlesme) → DOKTRIN (akademik). Cakisma halinde birincil ustundur —
> cakismayi raporla, ikincil kaynak lehine sessizce cozme.
>
> **100 saniye:** her arac cagrisi 100 saniyede iptal edilir ve *hicbir sey*
> dondurmez. Dar sorgu; iptal olursa ayni sorguyu tekrarlama, bol ve hangi kismin
> kapsanmadigini soyle.
>
> **Gizlilik:** doktrin ve emsal sozlesme aramalari (Arthur'da araci yok; WebFetch: DOAJ, Crossref, OpenAlex, api.resourcecontracts.org) kamuya acik kaynaklara gider; gizli taslak, muzakere
> pozisyonu veya kisisel veri **gonderilmez**.

| Ihtiyac | Kaynak skill |
|---|---|
| idare hukuku ogretisi — DergiPark *Idare Hukuku ve Ilimleri* dergisi router tarafindan secilir; **ikincil** | `/legal-research:karsilastirmali-doktrin` |

Rehberler: `references/eqanun-mcp-rehberi.md` · `references/lex-scholar-rehberi.md` · `references/resourcecontracts-rehberi.md` · `references/karsilastirmali-hukuk-rehberi.md`

---

## /administrative-legal:ced-itiraz

---
name: ced-itiraz
description: >
  ÇED (Çevresel Etki Değerlendirmesi) ret kararı geldiğinde veya ÇED süreci
  sorunlu olduğunda — büyük endüstriyel tesis için kritik. Çevre K. 2872 + ÇED Yön.
  analizi, ilk derece İdare Mahkemesi (Ankara ya da ilgili il), yürütmenin durdurulması,
  Danıştay 14./10. Daire emsali. Çevre Bakanlığı paralel idari ceza ile koordineli.
user-invocable: true
---

# ÇED İtiraz Hazırlık

## Tetik

İki ana senaryo:
1. **ÇED ret kararı tebliğ edildi** → ⚠️ **İYUK m. 20/A İVEDİ YARGILAMA — 30 gün dava süresi** (m. 7 genel kuralı değil! ÇED için özel rejim)
2. **ÇED süreci sorunlu** → henüz ret yok ama olumsuz gidiyor; proaktif strateji

## ⚠️ KRİTİK: İYUK m. 20/A İVEDİ YARGILAMA USULÜ

ÇED kararları (idari yaptırım/para cezası **HARİÇ**) bu özel rejime tabidir. Genel rejimden farkları:

| Genel rejim (m. 7) | ÇED rejimi (m. 20/A) |
|---|---|
| 60 gün dava süresi | **30 gün** |
| m. 11 üst makama başvuru süreyi durdurur | **m. 11 UYGULANMAZ** |
| İdare Mah. → BİM → Danıştay (3 derece) | İdare Mah. → **DOĞRUDAN Danıştay (15 gün temyiz)** — BİM YOK |
| Bilirkişi/keşif standart | Hızlı yargılama, kısıtlı |

**büyük endüstriyel tesis için bu kritik:** [enerji tesisi / halka açık iştirak] ÇED yenileme + kapasite artırımı dosyalarında **30 günlük süreye** sıkı uyum şart. Geç kalma = hak düşürücü süre = yatırım blokesi.

## Süreç haritası

```
ÇED başvuru →
ÇED inceleme komisyonu (uzman değerlendirme) →
Bakanlık kararı (olumlu / olumsuz / koşullu) →
  [Olumsuz → İYUK 30 gün → İdare Mah. iptal davası]
  [Koşullu → Koşullar problem yaratıyorsa kısmen itiraz]

Paralel: Çevre Bakanlığı idari para cezası (ayrı süreç — `idari-para-cezasi-itiraz`)
```

## Görevli mahkeme (İYUK m. 20/A — BİM YOK)

- **Bakanlık merkez kararı** (büyük yatırım) → **Ankara İdare Mahkemesi** ilk derece (30 gün; yetki İYUK m. 32 genel kuralına göre, proje yeri bakımından m. 34/1 ile ilişkisi tartışmalı: içtihadı `tr_ictihat_ara(courts=["DANISTAYKARAR"], query="ÇED yetkili idare mahkemesi")` ile teyit et) → **DOĞRUDAN Danıştay 14./10./6. Daire temyiz** (15 gün)
- **İl müdürlüğü kararı** (yerel etkili) → ilgili **İl İdare Mahkemesi** ([tesis yeri] için ilgili il İdare Mah.) → **DOĞRUDAN Danıştay temyiz**

⚠️ İstinaf (BİM) aşaması ATLANIR — bu önemli, çünkü genel idari davalarda BİM normal kademe.

## sektöre-özel risk

**büyük endüstriyel tesis sürekli ÇED yenileme + değişiklik süreçlerinde:**
- [büyük enerji tesisi] kapasite artırımı
- halka açık iştirak yeni üretim hattı
- [Müvekkil terminali] kapasite genişleme
- [enerji santral] revizyonları

Her biri ÇED süreci tetikler. **Çevre Bakanlığı'nın ÇED ret kararı**:
- Yatırımı durdurur (büyük maliyet)
- Olası mevcut faaliyet kısıtlaması
- Basın/STK takibi yüksek

## Arthur MCP (`tr_`)

```
tr_ictihat_ara(
  courts=["DANISTAYKARAR"],
  chamber="D14",
  query="+ÇED +ret +iptal +rafineri +petrokimya",
  date_from="2022-01-01"
)

tr_ictihat_ara(
  courts=["DANISTAYKARAR"],
  chamber="D10",
  query="+çevre +etki +değerlendirme",
  date_from="2022-01-01"
)
```

## Hukuki argümanlar (klasik ÇED itiraz)

- **ÇED komisyonu üyelerinin uzmanlığı yetersiz** — şekil itirazı
- **Bağımsız uzman görüşü göz ardı edildi** — sebep ihlali
- **AB / Türk standartlarıyla uyumlu olduğunu ispat** (BAT — best available techniques)
- **Sektör emsali yatırımların ÇED onayı** (benzer [enerji tesisi], neden bu reddedildi?)
- **Bakanlık kendi prosedürüne uymadı** (komisyon toplantı eksik, halk katılımı yetersiz)

## müvekkil koordinasyon

`/administrative-legal:idari-dava-prep` skill ile birlikte çalış — dava dilekçesi taslağı oradan; ÇED-spesifik argümanlar buradan.

**Compliance ekibi:** [Uyum Direktörü] + [Compliance Manager] çevre uyum bilgisi sahipdir — onlarla brief.

**İletişim Başkanlığı:** [İletişim Başkanlığı] — basın ve sosyal medya etkili olacaksa.

**İlgili iş birimi:** [İş Birimi Başkanı] — operasyonel etki bilgisi.

## Çıktı

```markdown
[ÜST BAŞLIK]

# ÇED İtiraz — [Yatırım/Tesis]

## ⚠️ İnceleyen notu
- **Karar:** ÇED ret / koşullu / süreç sorunlu
- **Görevli mahkeme:** Ankara İdare Mah. (Bakanlık merkez) / ilgili il İdare Mah. (yerel)
- **Süre kalan:** [N gün]
- **Yatırım finansal etkisi:** [TL]
- **Üretim duruş riski:** [evet/hayır]
- **Basın etkisi:** [yüksek/orta/düşük]
- **Kaynaklar:** Arthur MCP (`tr_`) (Danıştay 14./10. [N]); Arthur MCP (`tr_`) (Çevre K. 2872 + ÇED Yön.)
- **Reviewer bekleyen:** N adet

## ÇED kararının özeti
[ret gerekçesi + Bakanlığın iddiası]

## Bizim pozisyonumuz
[yatırımın çevre uyumu + BAT + emsal yatırımlar]

## Hukuki argümanlar
[şekil + sebep + konu + amaç itirazları]

## Yürütmenin durdurulması
[telafisi güç zarar = yatırım blokesi; hukuka aykırılık = ...]

## Emsal Danıştay kararları
[Arthur MCP (`tr_`)]

## Sonraki adımlar

> 1. **Dış çevre avukatı brief** — `/litigation-legal:outside-counsel-brief`
> 2. **CLCO eskalasyon** — yatırım blokesi büyük
> 3. **İletişim Başkanlığı koordinasyon** — basın hazırlığı
> 4. **Compliance brief** — [Uyum Direktörü]/[Compliance Manager] ile teknik koordinasyon
> 5. **Daha fazla bilgi** — [...]

**One question I'd ask:** [örn. "Aynı sektörde son 12 ayda Bakanlık ne kadar ÇED onayladı, ne kadar reddetti? Eğilim pozitif mi negatif mi?"]
```

---

## /administrative-legal:cold-start-interview

---
name: cold-start-interview
description: >
  İdari hukuk pratiğini bilgisayara öğret — düzenleyici kurum dialog modeli (EPDK
  proaktif vs defansif), aktif idari dava envanteri (İdare Mah. + BİM + Danıştay
  aşamalarında), birincil yakıcı stres (ÇED/EPDK/Rekabet/KVKK/KİK), outside
  counsel paneli (Ankara odaklı), eskalasyon eşikleri. 2dk hızlı / 10dk tam mod.
user-invocable: true
---

# Cold-Start Interview — Administrative Practice

## Modlar

Argümansız çağrılırsa:

> İki mod:
> - **Hızlı (2 dakika)** — 6 kritik soru
> - **Tam (10 dakika)** — 20+ soru
>
> Hangisi? (`--redo` sıfırlar; `--check-integrations` MCP testi)

## Hızlı mod (6 soru)

1. **Birincil yakıcı stres:** ÇED / EPDK / Rekabet / KVKK / KİK / karma
2. **Düzenleyici kurum dialog:** Proaktif / Defansif / Karma
3. **Aktif idari dava sayısı (üç aşama toplam):**
4. **Birincil dış vekil tipi:** Ankara odaklı uzman / İstanbul büronun Ankara ofisi / Konuya özel / Karma
5. **EPDK ile günlük interface:** Var / Yok / Bazı birim için var
6. **Eskalasyon:** Hangi tutar/konuda otomatik Başkan/CEO eskalasyonu?

## Tam mod (20+ soru, batch'ler)

### Batch 1 — Pratik modeli ve dava envanteri
- Aktif idari dava sayısı (İdare Mah. / BİM / Danıştay aşama dağılımı)
- Pratik alana göre dağılım (ÇED, EPDK, Rekabet, KVKK, KİK, BDDK, SPK, diğer)
- Yıllık yeni dava açma + cevap verme rakamları
- Düzenleyici kurum interface yoğunluğu

### Batch 2 — Outside counsel paneli
- Birincil büro tipi (Ankara/İstanbul + Ankara ofisi/karma)
- Pratik alana göre uzman büro var mı (ÇED için ayrı, EPDK için ayrı, vs.)
- Brief disiplini + aylık rapor
- Vekalet ücreti modeli

### Batch 3 — Eskalasyon ve onay
- Dava açma yetkisi
- İstinaf / temyiz yetkisi
- AYM bireysel başvuru yetkisi
- Yürütmenin durdurulması talep
- EPDK Kurul'a proaktif görüş sunma onayı
- Tutardan bağımsız otomatik eskalasyon listesi

### Batch 4 — Düzenleyici kurum interface
- EPDK proaktif dialog modu (varsa nasıl: toplantı, yazışma, görüş)
- Rekabet Kurumu ile genel ilişki
- Çevre Bakanlığı + il müdürlüğü koordinasyon ([TESİS LOKASYONU] için)
- KVKK Kurumu ile ilişki
- KİK ihale itirazları sıklık
- SPK / BDDK (halka açık iştirak ilgili) ilişki

### Batch 5 — Halka açık ve özel kontroller
- halka açık iştirak ilgili tüm idari konular için KAP koordinasyon
- Yatırımcı ilişkileri ile interface
- Compliance ekibi koordinasyon
- Basın / İletişim Başkanlığı protokolü

## --check-integrations

1. **Arthur MCP (`tr_`)** — test: `tr_ictihat_ara(courts=["DANISTAYKARAR"], chamber="D13", query="+EPDK +lisans")` → cevap geliyor mu?
2. **Arthur MCP (`tr_`)** — test: `tr_mevzuat_ara(number="2577", types=["KANUN"])` → İYUK dönüyor mu?
3. **iManage** + diğerleri

Rapor formatı litigation-legal/tax-legal ile aynı.

## Çıktı

```markdown
## ✓ Administrative practice profile dolduruldu

**Doldurulan:**
- Yakıcı stres: [özet]
- Dava envanteri: [özet]
- Düzenleyici kurum dialog: [özet]
- Outside counsel: [özet]
- Eskalasyon: [özet]

**Hala [DOLDUR]:**
- [liste]

**Sonraki adım önerisi:**
- /administrative-legal:idari-dava-prep — yeni idari işleme karşı dava
- /administrative-legal:epdk-proaktif-gorus — EPDK Kurul'a görüş
- /administrative-legal:ced-itiraz — ÇED ret
- Manuel: ~/.claude/plugins/config/claude-for-legal/administrative-legal/CLAUDE.md
```

---

## /administrative-legal:epdk-proaktif-gorus

---
name: epdk-proaktif-gorus
description: >
  EPDK Kurul'a proaktif görüş/talep sunma. Dava ÖNCESİ çözüm kanalı. [Müvekkil]'ın
  EPDK ile yoğun dialog modelinde temel araç. Kurul kararı çıkmadan önce yorum,
  Tebliğ taslağına görüş, lisans şartı yorumu, görüş başvurusu. [Uyum Direktörü]
  (Compliance Direktörü) + [Compliance Manager] (Regulatory Compliance Manager) ile
  koordineli hazırlanır.
user-invocable: true
---

# EPDK Proaktif Görüş Sunum

## Felsefe

büro pratiğinde **dava açmadan önce EPDK ile dialog kanalı** kullanılır:
- Yapısal Kurul kararı çıkmadan **erken görüş sunma**
- Tebliğ değişikliği taslağına **sektör yorumu**
- Belirsiz lisans şartı için **yorum talebi**
- Olumsuz karar belirtisi varsa **resmi pozisyon** sunma (dava'dan önce)

Bu kanal başarılı olursa **dava açmaktan kaçınılır** — zaman + maliyet + reputational avantaj.

## Tetik

> Hangi durumda EPDK'ya görüş sunuyoruz?
> A. Yayınlanacak Tebliğ taslağına yorum (kamuoyu istişaresi süreci)
> B. Mevcut Tebliğ/yönetmeliğin uygulanması belirsiz, yorum talebi
> C. Bir Kurul kararı çıkacağa benziyor (olumsuz) — pozisyon sunarak etkilemek
> D. Lisans şartı revizyon talebi
> E. Resmi olmayan dialog (toplantı sonrası takip yazısı)

## Adımlar

### 1. Karşı argüman / etkilemek istediğimiz konuyu netle

- **Sorun:** [örn. "Yeni tebliğde belirlenen rapor formatı [Müvekkil] için uygulanamaz çünkü..."]
- **Etki:** [operasyonel + mali]
- **Önerimiz:** [somut alternatif]

### 2. Dayanak araştırma

- **Arthur MCP (`tr_`)** — ilgili kanun/tebliğ + EPDK Kanunu (4628 + 5015 + 4646 + 6446)
- **Arthur MCP (`tr_`) — Danıştay 13. Daire** — benzer konularda Danıştay yorumu (EPDK aleyhine olan emsaller bizim için anchor)
- **GİB özelge** — vergi yönü varsa
- **Sektör emsali** — diğer enerji şirketleri benzer pozisyon mu? (Tüpraş, Aygaz, Akenerji)

```
tr_ictihat_ara(
  courts=["DANISTAYKARAR"],
  chamber="D13",
  query="+EPDK +lisans +şartı +yorumu +emsal",
  date_from="2022-01-01"
)
```

### 3. Görüş sunum metni

```markdown
T.C. ENERJİ PİYASASI DÜZENLEME KURUMU [Daire/Sektör Müdürlüğü]
ANKARA

Konu: [Tebliğ/Karar adı] hakkında [Müvekkil] görüşü

Sayın Yetkilisi,

[Yayınlanan/yayınlanacak tebliğ taslağı/Kurul kararı] hakkındaki şirketimiz
görüşünü aşağıda saygıyla sunarız.

I. KONU VE ETKİ

[Düzenlemenin neyin etkilediği, [Müvekkil]/[enerji tesisi / halka açık iştirak]/[enerji üretim tesisi] üzerindeki
operasyonel ve mali etki — somut rakamlar]

II. ŞİRKETİMİZ GÖRÜŞÜ

A. [Hukuki dayanak — mevcut mevzuat ile uyumluluk değerlendirmesi]
B. [Operasyonel pratikte uygulanabilirlik]
C. [Sektör pratiği ile karşılaştırma]
D. [Önerimiz / alternatif düzenleme]

III. EMSAL UYGULAMALAR

[Danıştay emsali, EPDK'nın geçmiş yorumu, sektör örnekleri]

IV. SONUÇ

Yukarıda açıklanan görüşümüzün dikkate alınmasını ve [düzenleme] taslağında
[değişiklik/yorum/açıklama] yapılmasını saygıyla arz ederiz.

Tarih: GG.AA.YYYY

[Müvekkil]
[Yetkili imza — Compliance Direktörü [Uyum Direktörü] veya CLCO [CLCO ADI]]

Ekler:
1. Operasyonel etki analizi
2. Sektör emsalleri
3. Önerilen alternatif metin (varsa)
```

### 4. Koordinasyon

- **Hukuk:** Senior Legal Counsel — hukuki argümantasyon hazırlar
- **Compliance:** [Uyum Direktörü] + [Compliance Manager] — düzenleyici çerçeve uzmanlığı, EPDK ile ilişki
- **İş birimi:** [İş Birimi Başkanı] veya [Doğal Gaz İş Birimi Başkanı] — operasyonel detay
- **Mali İşler:** CFO ekibi ([CFO ADI]) — mali etki rakamı
- **Onay:** CLCO ([CLCO ADI]) imzalı veya yetkisi devrettiği Direktör

### 5. Takip

EPDK'dan cevap genelde 1-3 ay içinde:
- **Olumlu:** Görüş kabul edildi, taslak/karar revize → dava'ya gerek yok ✓
- **Kısmen kabul:** Müzakere devam ediyor
- **Olumsuz / sessizlik:** Dava planına geç → `/administrative-legal:idari-dava-prep`

### 6. Sektör koalisyon avantajı

Bazı görüşler **sektör koalisyonu** halinde (Türkiye Petrolleri, Tüpraş, Aygaz, vs. ile birlikte) sunulursa daha güçlü. [Müvekkil] + diğerleri ortak görüş = sektör temsili.

`PETDER`, `GAZBİR`, `EBSO` gibi sektör derneklerini koordinasyon kanalı olarak kullan.

## Çıktı

```markdown
[ÜST BAŞLIK — Compliance + Hukuk koordineli iç değerlendirme]

# EPDK Proaktif Görüş — [Konu]

## ⚠️ İnceleyen notu
- **Senaryo:** A/B/C/D/E
- **Hedef:** [Tebliğ değişikliği / Kurul karar etkisi / Yorum alma / Lisans şart revizyonu]
- **Kaynaklar:** Arthur MCP (`tr_`) (Danıştay 13. [N]); Arthur MCP (`tr_`)
- **Compliance koordinasyon:** [Uyum Direktörü] + [Compliance Manager] ✓/⚠
- **İş birimi koordinasyon:** [[İş Birimi Başkanı]/[İş Birimi Başkanı]]
- **Mali etki:** [TL]
- **Sektör koalisyon olası:** [evet/hayır]
- **Reviewer bekleyen:** N adet

## Sorun ve etki
[somut etki açıklaması]

## Hukuki + operasyonel + mali argümantasyon
[A-D]

## Önerimiz
[somut alternatif]

## Görüş sunum metni (taslak)
[yukarıdaki şablon — doldurulmuş]

## Sonraki adımlar

> 1. **Compliance + İş birimi ortak gözden geçirme** — final pozisyon
> 2. **CLCO onayı** — imza için
> 3. **EPDK'ya sunum** — KEP veya yazılı + toplantı talebi
> 4. **Sektör koalisyon koordinasyon** — PETDER/GAZBİR
> 5. **Dava planı paralel hazırlık** — olumsuz cevap senaryosu için
```

---

## /administrative-legal:idari-dava-prep

---
name: idari-dava-prep
description: >
  İdari işleme karşı dava açılacak — KRİTİK İLK ADIM görevli mahkeme tespiti
  (İdare Mahkemesi mi, Danıştay mı ilk derece?), İYUK m. 7 (60/30 gün hak düşürücü)
  süre kontrolü, dava dilekçesi taslağı, yürütmenin durdurulması (m. 27),
  yetkili yer (HMK/İYUK), emsal kararlar (Arthur MCP (`tr_`)). 3 dereceli idari yargı
  yapısına göre.
user-invocable: true
---

# İdari Dava Hazırlık

## ⏰ ÖN-KONTROL — SÜRE (her çalıştırmada)

> İdari işlem/karar **tarafa tebliğ tarihi** nedir?
> İYUK m. 7/1:
> - **İdare mahkemeleri: 60 GÜN** (özel kanun aksini belirtmedikçe)
> - **Vergi mahkemeleri: 30 GÜN** (İYUK m. 7/1)
> - **ÇED kararları: 30 GÜN** (İYUK m. 20/A ivedi yargılama — özel rejim)
> - **Diğer özel rejim** (kamu ihale belirli kategoriler, özelleştirme): m. 20/A kontrolü

Kalan < 5 gün → 🔴 ACİL. Dış vekille derhal koordinasyon.

⚠️ **Sık yapılan hata:** Vergi mahkemesi 30 günü idare mahkemesi davalarına yanlış uygulamak. Her zaman görevli mahkemeyi önce tespit et, sonra süreyi.

## Destination check

- **Mali İşler + Hukuk iç değerlendirme** → "GİZLİDİR – HUKUK MÜŞAVİRLİĞİ DAHİLİ"
- **Dış idari hukuk avukatı brief** → "İDARİ DAVA BRIEF – AVUKATLIK K. m. 36"
- **CEO/Başkan eskalasyon** → 1 sayfa exec summary
- **Mahkemeye sunulacak dilekçe taslak** → "TASLAK" + dış vekil onayı sonrası

## ⚠️ ADIM 0 — GÖREVLİ MAHKEME TESPİTİ (en kritik)

Türk idari yargı **3 dereceli**: İdare Mahkemesi → BİM → Danıştay. **Danıştay genelde TEMYİZ mercii**, sadece dar istisnalarda ilk derece.

### Danıştay ilk derece görevli mi? (Danıştay K. m. 24)

İdari işlem bir aşağıdakilerden biri mi?
- [ ] **Cumhurbaşkanı Kararı** (tek karar, atama, vs.)
- [ ] **CB Kararıyla yürürlüğe konulan düzenleyici işlem** (Bakanlar Kurulu kararı muadili — genel norm)
- [ ] **Bakanlık veya kamu kurumu müsteşarına ilişkin müşterek kararname**
- [ ] **Bakanlık genel tebliği** veya **bakanlık yönetmeliği** (normatif düzenleyici işlem — bireysel idari işlem DEĞİL)
- [ ] EPDK / Rekabet Kurumu / BDDK / SPK gibi **kurumun genel TEBLİĞİ veya YÖNETMELİĞİ** (normatif)

**Evet** → **Doğrudan Danıştay**'a dava (ilgili daire — enerji/finans 13., çevre 10./14., diğer 5./8.)
**Hayır** → **İdare Mahkemesi**'nde ilk derece dava (sonra BİM istinaf, sonra Danıştay temyiz)

### Yetkili yer İdare Mahkemesi (eğer ilk derece İdare Mah. ise)

- **Genel kural (İYUK m. 32):** Davalı idarenin bulunduğu yer İdare Mahkemesi
  - EPDK / Rekabet / KVKK / KİK / BDDK / SPK = **Ankara** (kurumlar Ankara merkez)
  - Bakanlık merkez kararları = **Ankara**
  - İl müdürlüğü kararları (örn. İzmir Çevre İl Müdürlüğü idari ceza) = **İzmir İdare Mahkemesi**
  - [tesis yeri] Belediyesi imar kararları = **taşınmazın bulunduğu yer idare mahkemesi** (İYUK m. 34/1)

- **Özel yetki kuralları (İYUK m. 33-37):**
  - Vergi davası: vergi dairesinin bulunduğu yer (tax-legal kapsamında)
  - Memur statü: memurun görev yaptığı yer veya idarenin yeri
  - Kamulaştırma: taşınmazın bulunduğu yer

⚠️ **Yanlış mahkemeye dava:** İdari yargı içinde görevsiz veya yetkisiz mahkemeye açılan dava görev/yetki yönünden reddedilir ve **dosya görevli/yetkili mahkemeye gönderilir** (İYUK m. 15/1-a); dava ilk açıldığı tarihte açılmış sayılır. Adli yargıya açılıp görevsizlikle reddedilen davada, kararın kesinleşmesinden itibaren **30 gün** içinde görevli idari mahkemede dava açılabilir; görevsiz yargı yerine başvurma tarihi idari yargıya başvurma tarihi sayılır (m. 9/1). Bu 30 gün geçse de idari dava süresi henüz dolmamışsa o süre içinde dava açılabilir (m. 9/2).

## Adımlar

### 1. İdari işlemi analiz et

| Soru | Cevap |
|---|---|
| İdari işlem tipi | Bireysel (lisans iptali, ceza, ret) / Düzenleyici (tebliğ, yönetmelik) |
| İdari işlemi yapan kurum | EPDK / Çevre Bakanlığı / Rekabet / KVKK / KİK / vs. |
| Tebliğ tarihi | GG.AA.YYYY |
| Tebliğ şekli | KEP / e-tebligat (UYAP) / yazılı / Resmi Gazete (düzenleyici işlem için) |
| Hukuki dayanak (idarenin gösterdiği) | [Kanun/Yönetmelik madde no'ları] |
| Talep edilen tutar (varsa) | TL |

### 2. Görevli mahkeme tespiti (ADIM 0 sonucu)

```markdown
**Görevli mahkeme:**
[Ankara X. İdare Mahkemesi — bireysel idari işlem için] VEYA
[Danıştay X. Daire — istisna kapsamında düzenleyici işlem için]

**Yetki gerekçesi:** [İYUK m. 32 — Ankara EPDK Kurul kararı için]
             VEYA  [Danıştay K. m. 24 — bakanlık yönetmeliği için]
```

### 3. Süre hesabı

```markdown
**Tebliğ tarihi:** GG.AA.YYYY
**Dava süresi sonu:** GG.AA.YYYY (kalan: N gün)
**İYUK m. 7 — 60 gün** (vergi mahkemesinde 30; özel kanunda ayrı süre ya da İYUK m. 20/A ivedi usul varsa o) [hak düşürücü]
```

### 4. Hukuki argümanlar

İdari işlemin iptali için klasik gerekçeler:
- **Yetkisizlik:** İdare bu işlemi yapma yetkisinde mi?
- **Şekil eksikliği:** Usul kurallarına uyuldu mu (kanunla aranan açıklamalar, gerekçe, oybirliği/oyçokluğu)?
- **Sebep yokluğu:** İdarenin dayandığı sebep hukuki/fiili olarak var mı?
- **Konu hukuka aykırılığı:** Kanunun açık metnine ters mi?
- **Amaç hukuka aykırılığı:** Kamu yararı dışında bir amaç gözetilmiş mi (örtülü amaç)?

### 5. Yürütmenin durdurulması (İYUK m. 27) — KRİTİK

Talep şart, **otomatik gelmez**. İki şart birden:
- **Telafisi güç veya imkansız zararlar:** EPDK lisans askıya alma → üretim duruş → milyon TL gelir kaybı; ÇED ret → yatırım dondurulur
- **Açıkça hukuka aykırılık:** Yukarıdaki argümanlardan en güçlüsü

**Talep dilekçenin içinde** ayrı bölüm olarak.

### 6. Arthur MCP (`tr_`) — emsal arama

```
# Bireysel idari işlem için Danıştay temyiz emsali
tr_ictihat_ara(
  courts=["DANISTAYKARAR"],
  chamber="D13",  # EPDK/Rekabet/BDDK/SPK/KİK için
  query="<konu> iptal yürütmenin durdurulması",
  date_from="2022-01-01"
)

# Çevre/ÇED için
tr_ictihat_ara(
  courts=["DANISTAYKARAR"],
  chamber="D10",
  query="+çevre +ÇED +idari +para +cezası",
  date_from="2022-01-01"
)

# Danıştay kararları (İdare Mahkemesi/BİM kararları bu araçta YOK; gerekirse metni kullanıcıdan iste)
tr_ictihat_ara(
  query="<konu>",
  courts=["DANISTAYKARAR"],
  date_from="2022-01-01"
)

# İdari kurum birincil kararları
tr_kurum_karari_ara(kurum="rekabet", query="<konu>")
# KİK kararlarını Arthur okumaz (EKAP sayfası, kullanıcının tarayıcısında): kullanıcıya söyle, karar metnini iste
# RG'de yayımlanan düzenleyici Kurul kararları:
tr_resmi_gazete_tara(query="Kamu İhale Kurulu", date_from="<başlangıç>", date_to="<bitiş>")
tr_kurum_karari_ara(kurum="kvkk", query="<konu>")
```

### 7. Dava dilekçesi taslağı

```markdown
[GÖREVLİ MAHKEME BAŞLIĞI — örn. ANKARA X. İDARE MAHKEMESİ BAŞKANLIĞINA
veya DANIŞTAY X. DAİRESİ BAŞKANLIĞINA]

DAVACI:
[Müvekkil] — VKN, sicil, adres
Vekili: [Av. ad, baro sicil, KEP]

DAVALI:
T.C. [Bakanlık / EPDK / Rekabet Kurumu / vs.]
Vekili: [İlgili Bakanlık vekili veya Hazine ve Maliye Bakanlığı genel olarak]

DAVA KONUSU:
[Kurum] tarafından tesis edilen [GG.AA.YYYY tarih, ... sayılı] [karar/işlem]
nın **iptali** ile **yürütmenin durdurulması** talebidir.

İŞLEMİN TARİFİ:
[İdari işlemin tam tarifi, tarih, sayı, içerik]
Tebliğ tarihi: GG.AA.YYYY
Dava süresi: [60 gün — İYUK m. 7; vergi mahkemesinde 30; özel kanun / m. 20/A ivedi usulde 30] → son tarih GG.AA.YYYY

I. OLAYLAR
[Kronoljik olay özeti]

II. HUKUKİ DAYANAKLARIMIZ

A. **Yetkisizlik** (eğer varsa) [argüman]
B. **Şekil eksikliği** [varsa]
C. **Sebep yokluğu** [argüman + emsal Danıştay kararı: `[Arthur MCP (`tr_`) — danistay — daire — esas/karar — GG.AA.YYYY]`]
D. **Konu hukuka aykırılığı** [argüman]
E. **Amaç hukuka aykırılığı** [varsa]

III. YÜRÜTMENİN DURDURULMASI TALEBİMİZ (İYUK m. 27)

1. **Telafisi güç zararlar:**
   [EPDK lisans askıya alma → üretim duruş → günlük X TL kayıp]
   [veya benzeri somut zarar]

2. **Açıkça hukuka aykırılık:**
   [Yukarıdaki en güçlü argüman]

IV. SONUÇ VE TALEP

1. Yürütmenin durdurulmasına,
2. Dava konusu idari işlemin iptaline,
3. Yargılama gideri ve vekalet ücretinin davalı idareye yüklenmesine,

karar verilmesi saygıyla arz ve talep olunur.

Tarih: GG.AA.YYYY
Davacı Vekili: [imza]

EKLER:
1. Vekaletname
2. İdari işlemin tebliğ örneği
3. Konuya ilişkin belgeler
4. Emsal kararlar (Danıştay/BİM)
```

### 8. sektöre-özel kontroller

- [ ] **Tutar > 10M TL** veya **stratejik önem** → CEO + Başkan eskalasyon
- [ ] **halka açık iştirak ilgili** → KAP açıklama kontrolü + IR Başkanlığı
- [ ] **EPDK lisans askıya alma riski** → derhal Başkan + CEO + iş birimi
- [ ] **[TESİS LOKASYONU] İSG/çevre olayı sonrası idari ceza** → litigation-legal `isg-incident-response` ile koordine (üçlü-paralel dava)
- [ ] **Üst yönetim ismi var** → CEO + YK
- [ ] **Basın takibi** → İletişim Başkanlığı ([İletişim Başkanlığı]) koordinasyon
- [ ] **[BORU HATTI PROJESİ] / hükümetlerarası anlaşma alanı** → dış uzman + üst yönetim

## Çıktı

```markdown
[ÜST BAŞLIK]

# İdari Dava Hazırlık — [İdari işlem]

## ⚠️ İnceleyen notu
- **Görevli mahkeme:** [tespit] (gerekçe: [...])
- **Tebliğ tarihi:** GG.AA.YYYY → **Süre sonu: GG.AA.YYYY (kalan: N gün)** 🔴/🟠/🟡
- **Yürütmenin durdurulması:** evet (gerekçe: [...])
- **Kaynaklar:** Arthur MCP (`tr_`) (Danıştay [N] + kurum [N]); Arthur MCP (`tr_`)
- **Eskalasyon:** [tetiklendi mi?]
- **KAP açıklama:** [N/A / hazırlanıyor]
- **Reviewer bekleyen:** N adet

## İdari işlem analizi
[tablo: işlem tipi, kurum, tarih, talep, dayanak]

## Görevli mahkeme tespiti
[karar + İYUK madde gerekçesi]

## Hukuki argümanlar
[A-E: yetkisizlik, şekil, sebep, konu, amaç]

## Yürütmenin durdurulması analizi
[telafisi güç zarar + hukuka aykırılık argümanları]

## Emsal Danıştay/kurum kararları
[Arthur MCP (`tr_`)'den çekilen tablolar]

## Dava dilekçesi taslağı (dış vekil revize için)
[yukarıdaki şablon — doldurulmuş]

## Sonraki adımlar

> 1. **Dış idari avukatı brief** — `/litigation-legal:outside-counsel-brief` (idari dava varyantı)
> 2. **Eskalasyon notu** — Başkan/CEO için 1 sayfa
> 3. **KAP açıklama metni** (halka açık iştirak ilgili büyük etki)
> 4. **EPDK proaktif görüş** alternatifi düşünme — `/administrative-legal:epdk-proaktif-gorus` (dava açmadan önce dialog şansı)
> 5. **Daha fazla bilgi** — [...]

**One question I'd ask:** [örn. "Bu daire son 12 ayda benzer [Müvekkil]/sektör davalarında bir eğilim gösterdi mi? Davayı kazanma ihtimalini değiştirir."]
```

---

## /administrative-legal:idari-para-cezasi-itiraz

---
name: idari-para-cezasi-itiraz
description: >
  Çevre Bakanlığı, EPDK, KVKK, Rekabet, BDDK, SPK gibi düzenleyici kurumların
  idari para cezası kararlarına karşı iptal davası hazırlık. İYUK m. 7 + m. 27
  yürütmenin durdurulması, görevli mahkeme (ilgili il İdare Mahkemesi veya Ankara).
  `idari-dava-prep` skill'inin idari ceza odaklı varyantı.
user-invocable: true
---

# İdari Para Cezası İptal Davası

## ⏰ Süre

İdari para cezası tebliğinden, özel kanunda ayrı süre yoksa **60 gün** (İYUK m. 7 — idare mahkemesi genel kuralı); **Çevre Kanunu idari yaptırımlarında 30 gün** (2872 m. 25 özel hükmü). Kurum bazında özel süre kontrolü şart. Hak düşürücü.

⚠️ **Önce yol:** Dayanak kanun idari yargıyı göstermiyorsa idari para cezasına karşı yol iptal davası değil, Kabahatler K. m. 27'ye göre tebliğden itibaren **15 gün** içinde sulh ceza hâkimliğine başvurudur. KVKK Kurul cezalarında 2024'ten beri idare mahkemesi (6698 m. 18/3).

## Tetik

> Hangi kurumun idari para cezası?
> - Çevre Bakanlığı (2872 ÇK) — [tesis yeri] çevre ihlali
> - EPDK (5015 PPK / 4646 DGPK / 6446 EPK) — lisans şartı ihlali
> - KVKK (6698) — veri ihlali
> - Rekabet Kurumu (4054) — Rekabet ihlali
> - BDDK / SPK / KGK — finansal düzenleyici
> - Çalışma Bakanlığı / SGK — İSG ihlali / sigorta primi

## Önemli: Tahsil + ceza ayrı

İdari para cezası kararı iki ayrı süreç:
1. **İptal davası** (İYUK m. 7 — 60 gün genel / 2872 m. 25 — çevre cezasında 30 gün) → İdare Mahkemesi
2. **Tahsil** (AATUHK 6183) → Vergi Dairesi tarafından

**Tahsil paralel başlar.** İptal davasında **yürütmenin durdurulması (İYUK m. 27)** alınmazsa, dava sürerken para tahsil edilebilir.

## Görevli mahkeme

| Ceza kaynağı | İlk derece |
|---|---|
| Çevre Bakanlığı merkez | Ankara İdare Mah. |
| Çevre İl Müdürlüğü ([tesis yeri]) | İlgili il İdare Mah. |
| EPDK Kurul kararı | Ankara İdare Mah. |
| KVKK Kurul | Ankara İdare Mah. |
| Rekabet Kurulu | Ankara İdare Mah. |
| BDDK | Ankara İdare Mah. |
| SPK | Ankara İdare Mah. |
| ÇSGB (İSG cezası) | İlgili il İdare Mah. ([tesis yeri] için ilgili il) — doğrulanmadı: 6331'de özel yol yoksa Kabahatler K. m. 27 (sulh ceza, 15 gün) |

## Adımlar

### 1. Ceza analiz

| Soru | Cevap |
|---|---|
| Kurum | [...] |
| Karar tarihi + sayı | [...] |
| Ceza tutarı | TL |
| Hukuki dayanak (idarenin gösterdiği) | [Kanun madde] |
| Tebliğ tarihi | GG.AA.YYYY |
| Süre sonu | GG.AA.YYYY (kalan: N gün) |

### 2. Bir önceki uygulama / emsal

```
tr_ictihat_ara(
  courts=["DANISTAYKARAR"],
  chamber="<Danıştay daire kodu, ör. D13, IDDK; iş bölümü değişir, emin değilsen boş bırak>",
  query="<kurum> idari para cezası iptal",
  date_from="2022-01-01"
)
```

### 3. Hukuki argümanlar (idari ceza-spesifik)

- **Yetkisizlik** — kurum bu cezayı vermeye yetkili mi?
- **Şekil eksikliği** — savunma alınmadı, tebligat hatalı, gerekçe yetersiz
- **Sebep yokluğu** — ihlal fiilen gerçekleşti mi (delil yetersiz)?
- **Konu hukuka aykırılığı** — ceza miktarı kanunda öngörülen aralık dışında
- **Amaç hukuka aykırılığı** — kurum başka bir amaç güdüyor
- **Mücbir sebep** — ihlal mücbir sebepten kaynaklandı mı?
- **İdarenin bekletme süresi** — soruşturma çok uzadıysa zaman aşımı

### 4. Yürütmenin durdurulması (m. 27)

**Telafisi güç zarar:** Ceza tutarı yüksekse nakit etkisi; EPDK lisans askıya alma ek tehdit; çevre cezası yatırım+itibar etkisi.

**Açıkça hukuka aykırılık:** Yukarıdaki en güçlü argüman.

### 5. sektöre-özel kontroller

- [ ] **Ceza tutarı > 10M TL** → CLCO + CEO eskalasyon
- [ ] **[TESİS LOKASYONU] İSG/çevre olayı kaynaklı** → litigation-legal `isg-incident-response` ile koordine
- [ ] **halka açık iştirak ilgili** → KAP açıklama kontrolü
- [ ] **EPDK lisans askıya alma riskini içeriyor mu** → derhal CLCO + iş birimi başkanı
- [ ] **Basın etkili** → İletişim Başkanlığı
- [ ] **Compliance koordinasyon** (KVKK → [DPO / Veri Koruma Sorumlusu]; Rekabet/EPDK → [Uyum Direktörü]/[Compliance Manager])

## Çıktı

```markdown
[ÜST BAŞLIK]

# İdari Para Cezası İptal — [Kurum / Karar no]

## ⚠️ İnceleyen notu
- **Kurum + ceza tutarı:** [...]
- **Süre kalan:** [N gün] 🔴/🟠
- **Görevli mahkeme:** [Ankara / ilgili il İdare Mah.]
- **Yürütmenin durdurulması:** evet (gerekçe: [...])
- **Tahsil paralel başladı mı:** evet/hayır → ödeme emri geldiyse tebliğden itibaren 15 gün içinde dava (6183 m. 58) ve o davada yürütmenin durdurulması istemi (İYUK m. 27) ek yol
- **Kaynaklar:** Arthur MCP (`tr_`) (Danıştay [N])
- **Reviewer bekleyen:** N adet

[Ceza analizi + argümanlar + dilekçe taslak]

## Sonraki adımlar

> 1. **Dış idari avukatı brief**
> 2. **CLCO + CFO eskalasyon** (büyük tutar)
> 3. **Compliance koordinasyon** (kurum bazlı)
> 4. **KAP açıklama metni** (halka açık iştirak ilgili)
> 5. **Ödeme emrine karşı dava paralel** (tahsil başladıysa; 6183 m. 58, 15 gün)

**One question I'd ask:** [örn. "Bu ceza kurumun yıllık ortalamasının üstünde mi? Cezalar genelde benzer ölçekte mi yoksa [Müvekkil]'a karşı agresif mi?"]
```

---

## /administrative-legal:istinaf-temyiz-prep

---
name: istinaf-temyiz-prep
description: >
  İlk derece İdare Mahkemesi kararı sonrası BİM istinaf (İYUK m. 45 — 30 gün) veya
  BİM kararı sonrası Danıştay temyiz (İYUK m. 46 — 30 gün) hazırlık. İstinaf vs.
  temyiz seçeneği, daire bağlayıcılığı, kesin karar durumları, dilekçe taslağı.
user-invocable: true
---

# İstinaf / Temyiz Hazırlık

## ⏰ ÖN-KONTROL — SÜRE

> İlk derece veya BİM kararı tebliğ tarihi nedir?
> - **BİM istinaf süresi (İYUK m. 45):** 30 gün
> - **Danıştay temyiz süresi (İYUK m. 46):** 30 gün
> Hak düşürücü.

## Aşama tespiti

> Şu an hangi aşamadayız?
> A. İdare Mahkemesi karar verdi → istinaf (BİM) düşünüyoruz
> B. BİM karar verdi → temyiz (Danıştay) düşünüyoruz
> C. Danıştay temyiz inceledi, bozma kararı → bu durumda mahkemeye dön (m. 50/3)
> D. Danıştay onama → kesinleşti, AYM bireysel başvuru mu (hak ihlali)?

## A: İdare Mahkemesi → BİM İstinaf

### Bazı kararlar istinafa kapalı (kesin)

İYUK + bağımlı kanunlar ile bazı kararlar **kesin** olarak verilir, istinafa kapalı. Örnek:
- Eşik tutarın altındaki vergi davaları (vergi-legal kapsamı)
- Bazı KİK iptal davaları (özel kanunda kesin)

→ Bu durumda **doğrudan AYM bireysel başvuru** (hak ihlali ise) düşünülebilir.

### İstinaf incelemesi tipi

BİM:
- **Maddi olay yeniden inceleme** yetkisi var (Yargıtay'dan farklı olarak)
- Bozma yerine **kendisi karar verebilir**
- İlk derece kararın hem hukuka uygunluğu hem maddi gerçeklik açısından değerlendirilir

### Dilekçe taslağı (BİM istinaf)

```markdown
ANKARA BÖLGE İDARE MAHKEMESİ İDARE DAVA DAİRESİ BAŞKANLIĞINA
(veya ilgili BİM)

İSTİNAF EDEN (DAVACI): [Müvekkil]
Vekili: [...]

KARŞI TARAF (DAVALI): [İdare]

İSTİNAF KONUSU:
[İdare Mahkemesi adı] [tarih, esas, karar no] sayılı kararın
istinaf incelemesi sonucu **kaldırılması** ile [orijinal talebimizin] kabulü talebidir.

KARARIN TARİHİ ve İLAMI:
Tebliğ: GG.AA.YYYY
Süre sonu: GG.AA.YYYY (kalan: N gün)

I. KARARIN HUKUKA AYKIRILIĞI

A. Maddi olay yanlış tespit edilmiştir [argüman + delil]
B. Hukuki dayanak yanlış uygulanmıştır [argüman]
C. Usul kurallarına uyulmamıştır [varsa]

II. SONUÇ

İdare Mahkemesi kararının kaldırılarak [dava dilekçesinin sonuç kısmındaki taleplerin] kabulüne karar verilmesi saygıyla arz olunur.

EKLER:
1. Vekaletname
2. İlk derece kararı + dosya örneği
3. Yeni deliller (varsa — İYUK m. 21)
```

## B: BİM → Danıştay Temyiz

### Bazı BİM kararları kesin (temyize kapalı)

İYUK m. 46 — bazı BİM kararları **temyiz edilemez:**
- Eşik tutarın altındaki (yıllık güncellenir)
- Bazı özel idari konular (kanunla kesin)

→ Kesin BİM kararına karşı **AYM bireysel başvuru** (hak ihlali ispatıyla).

### Danıştay temyiz incelemesi (İYUK m. 49)

Danıştay sadece **hukuka uygunluk** denetler:
- a) Görev / yetki dışı işe bakılmış
- b) Hukuka aykırı karar
- c) Usul hatası — kararı etkileyebilecek nitelikte

**Bozma → kararı veren mercie geri gönderir.** Merci uyabilir veya direnme kararı verebilir → İDDK temyiz.

### Daire seçimi (temyiz aşamasında)

[Müvekkil] ilgili daireler (CLAUDE.md'de detay):

- 13. Daire: EPDK, Rekabet, BDDK, SPK, KİK
- 10. Daire: Çevre genel
- 14. Daire: ÇED
- 8. Daire: İmar/belediye
- 5. Daire: Genel idari (memur, yabancı çalışan izni)

### Dilekçe taslağı (Danıştay temyiz)

```markdown
DANIŞTAY [X.] DAİRESİ BAŞKANLIĞINA
(Kararı veren BİM aracılığıyla — İYUK m. 48)

TEMYİZ EDEN (DAVACI/DAVALI):
[Müvekkil]
Vekili: [...]

KARŞI TARAF: [İdare]

TEMYİZ KONUSU:
[BİM adı + dairesi] [tarih, esas, karar no] sayılı kararın temyizen incelenerek
**bozulması** talebidir.

KARARIN TARİHİ ve TEBLİĞİ:
Tebliğ: GG.AA.YYYY
Süre sonu: GG.AA.YYYY (kalan: N gün — İYUK m. 46)

I. KARARIN HUKUKA AYKIRILIĞI (İYUK m. 49/2)

A. Görev/yetki ihlali (varsa)
B. Hukuka aykırı karar:
   1. [Argüman 1 + emsal Danıştay/İDDK kararı]
   2. [Argüman 2]
C. Usul hatası (varsa)

II. YÜRÜTMENİN DURDURULMASI (devam ediyorsa)

[İlk derece veya BİM kararıyla yürütme durdurmadı ise temyizde tekrar talep]

III. SONUÇ

BİM kararının bozulması ve [orijinal taleplerimizin] kabulü ile davalı idare aleyhine yargılama gideri ve vekalet ücretine hükmedilmesi saygıyla arz olunur.

EKLER:
1. Vekaletname
2. BİM kararı + dosya
3. Yeni emsal kararlar (eğer kararlar sonradan çıktıysa)
```

## C: Danıştay bozma → mahkemeye dönüş (İYUK m. 50)

Danıştay bozdu, dosya BİM'e gönderildi. İki seçenek:
- **BİM uyar** (m. 50/3) — bozmaya uygun yeni karar verir
- **BİM ısrar eder** (m. 50/3) — bozmaya katılmaz, eski kararı tekrar verir
  - Bu durumda ısrar kararı **İDDK'ya temyiz** edilir (m. 50/5)
  - İDDK kararı **bağlayıcıdır** (m. 50/5)

## D: Karar kesinleşti → AYM bireysel başvuru

İdari yargı tükenince ve **temel hak ihlali** varsa (mülkiyet hakkı, adil yargılanma, vs.) AYM bireysel başvuru:
- **30 gün** içinde (kararın kesinleşmesinden)
- Anayasa Mahkemesi'ne, **mülkiyet hakkı** veya **adil yargılanma hakkı ihlali** argümanıyla
- **Stratejik dava** — büyük tutarlı veya ilkesel dosyalarda

## Arthur MCP (`tr_`)

```
# Daire bazlı temyiz emsali
tr_ictihat_ara(
  courts=["DANISTAYKARAR"],
  chamber="<Danıştay daire kodu, ör. D13, IDDK; iş bölümü değişir, emin değilsen boş bırak>",
  query="<konu>",
  date_from="2022-01-01"
)

# İDDK kararları (bağlayıcı)
tr_ictihat_ara(
  courts=["DANISTAYKARAR"],
  chamber="IDDK",
  query="<konu>",
  date_from="2020-01-01"
)

# AYM bireysel başvuru
tr_aym_ara(query="<konu> mülkiyet hakkı ihlali")
```

## sektöre-özel

- Temyiz/istinaf karar dava açma yetkisi — practice profile eskalasyon matriksinde
- halka açık iştirak ilgili → KAP açıklama
- Stratejik bozma kararları → CEO + Başkan bilgi

## Çıktı

```markdown
[ÜST BAŞLIK]

# İstinaf / Temyiz Hazırlık — [Dosya]

## ⚠️ İnceleyen notu
- **Aşama:** A/B/C/D
- **Karar veren merci:** [...]
- **Süre kalan:** [...]  🔴/🟠
- **Bizim için karar:** [İstinaf/Temyiz başvur / Başvurma]
- **Kaynaklar:** Arthur MCP (`tr_`) [N], Arthur MCP (`tr_`)
- **KAP açıklama:** [N/A / hazırlanıyor]
- **Reviewer bekleyen:** N adet

[Aşamaya göre içerik — dilekçe taslak + emsal + yürütmenin durdurulması]

## Sonraki adımlar

> 1. **Dış idari avukatı brief**
> 2. **Eskalasyon notu** (büyük tutar/stratejik)
> 3. **Karar verme paketi** (Direktör/Başkan onayı için)
> 4. **AYM bireysel başvuru paralel hazırlık** (Danıştay onama olasılığı yüksek ise)
> 5. **Daha fazla bilgi** — [...]

**One question I'd ask:** [örn. "BİM'in bu karara karşı geçmişte Danıştay tarafından bozulma oranı nedir? Temyiz başarı şansını etkiler."]
```

---

## /administrative-legal:kik-ihale-itiraz

---
name: kik-ihale-itiraz
description: >
  Kamu ihale süreçleri: ihaleyi yapan idareye şikâyet ve KİK'e itirazen şikâyet
  (4734 m. 54-56), KİK Kurul kararına karşı dava (İYUK m. 20/A ivedi yargılama:
  Ankara İdare Mah. → istinaf yok → Danıştay 13. Daire temyizi). Devlet ihalelerinde teklif veren/itiraz eden
  taraf [Müvekkil] (büyük enerji ihaleleri).
user-invocable: true
---

# KİK İhale İtirazı

## İki süreç paralel

### A. İdari başvuru: idareye şikâyet → KİK'e itirazen şikâyet (4734 m. 54-56)

Şikâyet ve itirazen şikâyet, dava açılmadan önce tüketilmesi zorunlu idari başvuru yollarıdır (m. 54). Doğrudan dava açılamaz; ilk başvuru da KİK'e değil **ihaleyi yapan idareye** yapılır (m. 54, 55):

1. **İdareye şikâyet (m. 55):** Hukuka aykırılığın farkına varıldığı veya varılması gereken tarihi izleyen günden itibaren **10 gün** (21/b-c ihalelerinde **5 gün**) içinde ve sözleşme imzalanmadan önce. İlana yönelik başvuruda süre ilk ilan tarihinden, dokümana yönelik başvuruda dokümanın alındığı tarihten başlar; ilan/doküman şikâyeti en geç ihale veya son başvuru tarihinden **3 iş günü öncesine** kadar yapılabilir.
2. İdare şikâyet üzerine **10 gün** içinde gerekçeli karar verir (m. 55).
3. **KİK'e itirazen şikâyet (m. 55, 56):** İdare kararının bildirimini (süresinde karar verilmezse karar süresinin bitimini) izleyen **10 gün** içinde. Şikâyet ya da itirazen şikâyet üzerine alınan ihalenin iptali kararlarına karşı **5 gün** içinde doğrudan Kuruma başvurulur (m. 56).
4. KİK **20 gün** içinde karar verir; 21/b-c ihalelerinde ve iptal kararına karşı başvurularda **10 iş günü** (m. 56).
5. KİK kararı tatmin etmezse dava (B).

### B. KİK Kurul kararına karşı dava

KİK Kurul kararı **idari işlemdir**; ihale işlemi olduğu için **ivedi yargılama usulüne** tabidir (İYUK m. 20/A-1-a):
- **30 gün** içinde Ankara İdare Mahkemesi'ne iptal davası (m. 20/A-2-a)
- **İstinaf yok** (m. 45/8); nihai karara karşı tebliğden itibaren **15 gün** içinde doğrudan Danıştay 13. Daire temyizi (m. 20/A-2-g)
- Yürütmenin durdurulması istemi hakkındaki kararlara itiraz edilemez (m. 20/A-2-e)
- İhaleden yasaklama kararları ivedi usulün dışındadır (m. 20/A-1-a): genel usul işler (60 gün, istinaf açık)

## sektöre-özel

İhale sıklığı:
- **Devlet ihalelerine teklif veren** (Elektrik üretim teşvik ihaleleri — benzer büyük)
- **Müşteri olarak devlet ihalesi** (TÜPRAŞ rakip, EÜAŞ vs.)
- **Sektörel düzenleyici ihaleler** (EPDK destek ihaleleri)

## Adımlar

### 1. Hangi aşama?

> A. Şartname/ilan henüz yayımlandı, sorunlu — idareye şikâyet: 10 gün, en geç ihale/son başvuru tarihinden 3 iş günü önce
> B. İhaleye katıldık, karar aleyhe çıktı — idareye şikâyet: 10 gün (21/b-c ihalelerinde 5 gün)
> B2. İdare şikâyetimizi reddetti ya da süresinde karar vermedi — KİK'e itirazen şikâyet: 10 gün
> C. KİK itirazen şikâyetimizi reddetti — 30 gün dava (İYUK m. 20/A)
> D. KİK rakibimizin lehine karar verdi (biz kazandık ama itiraz var) — savunma

### 2. İdareye şikâyet dilekçesi (4734 m. 54-55)

Şikâyet **ihaleyi yapan idareye** hitaben yazılır (m. 54). Dilekçede: başvuru sahibinin (varsa vekilin) adı/unvanı ve adresi, ihaleyi yapan idare ve ihalenin adı ya da kayıt numarası, başvuruya konu durumun farkına varıldığı tarih, başvurunun konusu, sebepleri ve delilleri (m. 54).

```markdown
[İHALEYİ YAPAN İDARE] [BAŞKANLIĞINA / MÜDÜRLÜĞÜNE]
[İL]

Konu: [İdare adı] tarafından yapılan [ihale adı + numara] hakkında şikayet

İstekli/İstekli adayı: [Müvekkil] (veya bağlı şirket)
İhaleyi yapan idare: [...]
İhale konusu: [...]
İhale tarih + numara: [...]

ŞİKAYET KONUSU:
[Şartname maddesinde / ilanda / ihale kararında]
[hata/yanlışlık/hukuka aykırılık tarif]

ŞİKAYET GEREKÇELERİ:
1. [Madde — KİK Kanunu / Tebliği]
2. [...]

SONUÇ ve TALEP:
1. Şikayetimizin kabulü
2. [İhale iptali / şartname düzeltilmesi / yeniden değerlendirme]

Tarih: GG.AA.YYYY
İstekli (vekil): [imza]

Ekler:
- Şartname/ilan
- İhale kararı (varsa)
- Belgelerimiz
```

### 2b. KİK'e itirazen şikâyet dilekçesi (4734 m. 54, 56)

İdare şikâyeti reddederse ya da süresinde karar vermezse **10 gün** içinde Kuruma hitaben verilir. Şikâyet dilekçesindeki bilgilere ek olarak idareye yapılan şikâyetin ve varsa idare kararının bildirim tarihi yazılır (m. 54). Dilekçeye eklenecek diğer belgeleri ve elektronik başvuru usulünü Kurum belirler (m. 54); başvurudan önce güncel KİK düzenlemesini kontrol et.

```markdown
KAMU İHALE KURUMU BAŞKANLIĞINA
ANKARA

Konu: [İdare adı] tarafından yapılan [ihale adı + kayıt numarası] hakkında itirazen şikâyet

İtirazen şikâyet eden: [Müvekkil] (veya bağlı şirket) — [adres]
İhaleyi yapan idare: [...]
İdareye şikâyet tarihi: GG.AA.YYYY
İdare kararının bildirim tarihi: GG.AA.YYYY (ya da: idare süresinde karar vermedi)

İTİRAZEN ŞİKÂYET KONUSU VE GEREKÇELERİ:
1. [İdare kararındaki hukuka aykırılık — 4734 / ilgili yönetmelik ve tebliğ maddesi]
2. [...]

SONUÇ ve TALEP:
[Düzeltici işlem belirlenmesi / ihalenin iptali]

Tarih: GG.AA.YYYY
İtirazen şikâyet eden (vekil): [imza]

Ekler:
- İdareye şikâyet dilekçesi
- İdare kararı ve bildirim belgesi
- [Kurumun istediği diğer belgeler]
```

### 3. KİK ret sonrası dava dilekçesi

`/administrative-legal:idari-dava-prep` skill ile birlikte — KİK kararı idari işlemdir ama **ivedi yargılama usulüne** tabidir (İYUK m. 20/A):
- Ankara İdare Mahkemesi
- 30 gün (m. 20/A-2-a)
- Yürütmenin durdurulması talep (karara itiraz yok — m. 20/A-2-e)
- İstinaf yok; nihai karara karşı 15 gün içinde Danıştay temyizi (m. 45/8, 20/A-2-g)

### 4. Arthur MCP (`tr_`)

```
# KİK kararlarını Arthur okumaz (EKAP sorguları insan doğrulaması arkasında; kullanıcı EKAP sayfasını kendi tarayıcısında açar).
# RG'de yayımlanan düzenleyici Kurul kararları (en çok 60 gün):
tr_resmi_gazete_tara(query="Kamu İhale Kurulu", date_from="<başlangıç>", date_to="<bitiş>")

# KİK karar metni yalnız isteğe bağlı TR Legal MCP kuruluysa:
kurum_karari_ara(
  kurum="kik",
  keywords="<konu>",
  tarih_baslangic="2022-01-01"
)

tr_ictihat_ara(
  courts=["DANISTAYKARAR"],
  chamber="D13",
  query="+KİK +karar +iptal +ihale",
  date_from="2022-01-01"
)
```

### 5. müvekkil koordinasyon

- **İhale Komisyonu** (iç) — iş birimi tarafında
- **Senior Legal Counsel** — KİK şikayet + dava hazırlık
- **Direktör ([Hukuk Direktörü])** — onay
- **CLCO** — büyük ihale / stratejik etki
- **Compliance ([Uyum Direktörü])** — kamu ihale uyumu

## Çıktı

```markdown
[ÜST BAŞLIK]

# KİK İhale İtirazı — [İhale]

## ⚠️ İnceleyen notu
- **Aşama:** A/B/C/D
- **Süre kalan:** [10 gün idareye şikâyet / 10 gün KİK'e itirazen şikâyet / 30 gün İdare Mah. dava]
- **İhale değeri:** [TL]
- **Kaynaklar:** Arthur MCP (`tr_`) (Danıştay 13. [N]; 4734 sayılı Kanun); KİK kararları [N]: kullanıcının verdiği metin ya da kuruluysa TR Legal MCP (Arthur MCP'de KİK yok)
- **İhale komisyonu koordinasyon:** [evet/hayır]
- **Reviewer bekleyen:** N adet

[Aşamaya göre içerik — KİK şikayet dilekçesi / dava dilekçesi]

## Sonraki adımlar

> 1. **İdareye şikâyet** (A/B), **KİK'e itirazen şikâyet** (B2) veya **Ankara İdare Mah. dava** (C)
> 2. **İhale komisyonu brief** — iç koordinasyon
> 3. **Dış kamu ihale avukatı brief** (büyük ihale)
> 4. **Direktör onayı**
```

---

## /administrative-legal:kurum-karari-arastirma

---
name: kurum-karari-arastirma
description: >
  Kurum ve kurul kararı araştırması: Arthur'daki bütün kurum ve kurulların kararlarını
  bulur, metnini okur, künyesini ve resmî sayfasını verir. Kaynaklar: Rekabet Kurumu, EPDK,
  SPK bültenleri, BDDK (Kurul kararları, genelge, rehber, Tekdüzen Hesap Planı, taslak ve
  mülga belgeler), KVKK, BTK, GİB özelgeleri, Sigorta Tahkim Komisyonu, TİHEK, TBB Disiplin
  Kurulu, RTÜK, Sayıştay Temyiz Kurulu, Reklam Kurulu, Yüksek Seçim Kurulu, Kamu Görevlileri
  Etik Kurulu, Hâkimler ve Savcılar Kurulu, AİHM kararlarının Türkçe çevirileri, TBMM (kanun
  teklifleri, komisyon raporları, kabul edilen kanunlar) ve Yargıtay ile Danıştay içtihadı
  birleştirme kararları. "Son 5 EPDK kurul kararı", "Sayıştay Temyiz Kurulu kamu zararı
  kararı", "TBB disiplin reklam yasağı", "son 3 RTÜK üst kurul kararı" gibi isteklerde
  kullan. Kaynak listesini sunucudan okur; sunucuya yeni eklenen kurumu da kapsar.
user-invocable: true
---

# Kurum ve Kurul Kararı Araştırması

## Ne zaman

Kullanıcı bir kurumun ya da kurulun kararlarını istiyor: belirli bir karar, bir konudaki kararlar, son kararlar ya da bir dönemin kararları. Bu akış değildir:
- Mevzuat sorusu ("KVKK m. 5", "6446 sayılı Kanun", "haksız rekabet"): `references/mevzuat-mcp-rehberi.md`.
- Mahkeme içtihadı (Yargıtay, Danıştay, AYM, Uyuşmazlık Mahkemesi): `references/yargi-mcp-rehberi.md` bölüm 1 ile 3.
- Bir kararı dava konusu yapmak: bu akıştan sonra gelir (Devir).

Araçlar ve kuruma özgü parametreler: `references/yargi-mcp-rehberi.md` bölüm 1 ve 4. GİB özelgesi talebi ve okunuşu: `references/gib-ozelge-rehberi.md`.

## Adım 1: Kaynak listesini oku

`tr_kurum_listesi` ile kaynakları oku (sohbette bir kez yeter). Her kaynakta `key`, `label`, `tur` (canlı; canlı ve yerel indeks; yalnız yerel indeks), `homepage`, `notes` ve `search_params` vardır. Liste rehberdeki tablodan yenidir: sunucuya yeni eklenen kaynak buradan görünür ve aynı akışla aranır.

Kullanıcının sözünü bu listedeki bir `key`'e eşle. Listede olmayan kurum için arama ya da sonuç uydurma; şunu söyle: "Bu kurumun kararları Arthur araçlarında yok." Sonra seçenek sun: kullanıcı kararı ya da bağlantıyı verir, ya da web araması yapılır (sonuçlar `[web araması, doğrula]` etiketi taşır ve kurumun sitesinden kontrol edilmeden kullanılmaz). Bağlantı uydurma.

## Adım 2: Netleştir

Gereken dört şey: kurum, konu, dönem, kaç karar. Kurum belli değilse ("kurul kararları") ya da iki kaynağa eşlenebiliyorsa tek soru sor, en çok üç seçenek, önerilen başta (ör. "TBB" için TBB Disiplin Kurulu). Konu, dönem ve sayı söylenmediyse sorma: varsayılan en yeni 10 karar, konusuz. İstisna: yalnız yerel indeksle aranan kaynak (`tur` "yerel indeks"; bugün Reklam Kurulu ve İBK) konusuz liste vermez, `query` zorunludur; konu sor.

## Adım 3: Ara

```
tr_kurum_karari_ara(kurum="<key>", query="<konu>", params={...})
```
- Yalnız o kaynağın `search_params` listesindeki parametreleri gönder. Yıl: listede `year` varsa o (Sayıştay'da `year` hesap yılıdır, karar yılı değil), yoksa `date_from` ve `date_to`. Sayı: `limit`, yoksa `page_size`; ikisi de yoksa `page` ile sayfa sayfa (sayfa başına çoğunlukla 10, en çok 5 sayfa).
- Kayıt türü olan kaynakta (`tur` parametresi: YSK `ilke`; Etik Kurulu `ilke`, `ihlal`; HSK `ilke`, `disiplin`; TBMM `teklif`, `rapor`, `kanun`) kullanıcının dediği türü gönder.
- Çok kelimeli ifadeyi tırnakla (Rekabet). EPDK'da `market` ve `category` en güçlü süzgeçtir. SPK'da önce bülten (`year`), sonra `tr_spk_bulten_icinde_ara`.
- Konu canlı listede çıkmazsa ve kaynakta yerel indeks varsa: `tr_semantik_ara(kurum="<key>", query="<konu>")`. Bu sonuç ilgiye göre sıralıdır; bunu söyle.
- Kanca sınırları: istekler tek tek, aralarında en az 2 saniye; aynı kaynakta art arda iki hata alırsan dur ve UYARI yaz. Toplu tarama, dizin indirme, robots ya da güvenlik duvarını aşma yok; yalnız istenen karar ve liste.

## Adım 4: Metni oku

Liste satırı karar değildir. Yorumdan ve alıntıdan önce `tr_kurum_karari_getir(kurum="<key>", id="<aramadan gelen id>")` ile metni oku; uzun metin sayfalıdır. Karar bir kanun ya da yönetmelik hükmüne dayanıyorsa o hükmü `tr_mevzuat_madde_getir` ile oku ve kararla birlikte göster: önce üst norm, sonra karar.

## Adım 5: Kaynağa özgü notlar (cevapta yerinde)

- GİB özelgesi bağlayıcı değildir; idarenin görüşüdür.
- TBMM: kanun teklifi ve komisyon raporu yürürlükte değildir. Kabul edilen kanun Resmî Gazete'de yayımlanınca, yayım tarihinde ya da metninde belirtilen tarihte yürürlüğe girer; yürürlük yalnız Resmî Gazete'den okunur (`tr_resmi_gazete_fihrist` ile künyeyi teyit et, yürürlük maddesini metinden oku). Teklif tarihi ya da kabul tarihi yürürlük tarihi değildir.
- AİHM Türkçe çevirisi Adalet Bakanlığınındır; bağlayıcı metin HUDOC'taki İngilizce ya da Fransızca metindir. Belgenin kendi çeviri notunu aynen ver; HUDOC bağlantısını yalnız araç verdiyse yaz. Arama dava adında yapılır, konu metninde değil.
- İçtihadı birleştirme kararları bağlayıcıdır (dayanak maddesini yazacaksan metni `tr_mevzuat_madde_getir` ile oku). İBK bir kurum anahtarı değildir: Resmî Gazete'den `tr_resmi_gazete_tara(tur="ibk", date_from=..., date_to=...)` ile canlı bak (en çok 60 gün, gün başına bir istek); gün biliniyorsa `tr_resmi_gazete_fihrist(date=..., tur="ibk")`. Okunamayan gün varsa sonuç o günler için eksiktir; "yayımlanmamış" deme.
- Reklam Kurulu: yalnız yerel indeks (toplantı bültenleri); en yeni bülten gecikmeli girer.
- Sayıştay: yalnız Temyiz Kurulu kararları; daire ve Genel Kurul kararları bu araçta yok.
- Etik Kurulu ve HSK: kurumun yayımladığı seçki, tam arşiv değil.
- Kaynağın `notes` alanındaki öteki uyarılar da cevaba girer.

## Adım 6: Sıra

Kaynağın döndürdüğü sırayı koru. "Son" ya da "en yeni" istendiyse tarihe göre sırala; tarihi olmayan kaydı ayrıca söyle. Kaynak ilgiye göre sıralamıyorsa "en ilgili" deme; sıralama uydurma.

## Çıktı

Her karar için:
- **Kurum** · **başlık ya da konu**
- Karar no (TBMM'de esas no), karar tarihi; varsa toplantı, daire, sonuç ya da ceza
- Künye: araçtan dönen `citation` birebir
- Bağlantı: araçtan dönen `url` ya da `source_url`; yoksa kaynağın `homepage`'i
- Kaynağa özgü not (Adım 5)
- Kaynak etiketi: `[Arthur TR: tr_kurum_karari_ara:<key>, GG.AA.YYYY]`

Veri çekilemezse (hata, `unavailable`, `error_code`): `UYARI: veri çekilemedi, teyidiniz gerekli: <kaynağın homepage'i>`. Boş sonuç "karar yok" değildir: "bu araçta bu sorguyla sonuç gelmedi" yaz.

**Atıfları doğrula.** Künyeler araçtan birebir alındı; bir karara dayanmadan önce kurumun sitesinden ya da Resmî Gazete'den doğruluğunu ve güncel durumunu kontrol et.

## Devir

- Kararı dava konusu yapmak: `/administrative-legal:idari-dava-prep`; idari para cezası: `/administrative-legal:idari-para-cezasi-itiraz`; Rekabet Kurulu kararı: `/administrative-legal:rekabet-kurulu-itiraz`.
- EPDK'ya karar öncesi görüş: `/administrative-legal:epdk-proaktif-gorus`.
- Düzenli izleme ve haftalık süzgeç: `/regulatory-legal:reg-feed-watcher`.

## Bu akış ne yapmaz

- Kurum sitesinden toplu indirme ya da otomatik toplama yapmaz; kullanıcının istediği kararı amaçla okur.
- Kararın hukuki sonucunu kesin hüküm olarak vermez; değerlendirme avukatındır.

---

## /administrative-legal:rekabet-kurulu-itiraz

---
name: rekabet-kurulu-itiraz
description: >
  Rekabet Kurulu kararına karşı iptal davası hazırlık — 4054 sayılı Rekabetin
  Korunması Hakkında Kanun. İlk derece Ankara İdare Mahkemesi → BİM → Danıştay 13.
  Daire. [Müvekkil] vertical entegrasyon (rafineri + petrokimya + terminal + dağıtım)
  Rekabet Kurumu dikkati altında.
user-invocable: true
---

# Rekabet Kurulu Kararı İtiraz

## Tetik

Rekabet Kurulu kararı tipleri:
- **Birleşme/devralma izni** red veya koşullu izin
- **Hâkim durum ihlali** kararı + idari para cezası
- **Anlaşma yasağı** ihlali (m. 4)
- **Hâkim durumun kötüye kullanılması** (m. 6)
- **Pazar paylaşımı** soruşturması sonucu

## Süreç

```
Rekabet Kurulu kararı (idari işlem) →
İYUK m. 7 → 60 gün (4054 m. 55'te özel süre yok) →
Ankara İdare Mahkemesi (ilk derece) →
Ankara BİM (istinaf) →
Danıştay 13. Daire (temyiz)
```

⚠️ **Rekabet Kurulu kararı doğrudan Danıştay'a gitmez** (artık eski uygulama değişti). 4054 m. 55 referansı yanlış uygulanmamalı.

## sektöre-özel risk

[Müvekkil] vertical entegrasyon profili Rekabet dikkatinde:
- **[büyük enerji tesisi] (üst kademe)** + **[HALKA AÇIK İŞTİRAK] (orta kademe petrokimya)** + **[Müvekkil terminali] (lojistik)** + **[Müvekkil] Enerji Ticaret (dağıtım)** = baştan sona zincir kontrolü
- **[ÖZEL ENDÜSTRİ BÖLGESİ]** içinde dikey entegre yapı
- **EPC tedarik zinciri** (yan kuruluşlardan tedarik)
- **Doğal gaz dağıtım** ([DAĞITIM İŞTİRAKİ] pazar payı)

Rekabet Kurulu **olası ihlal alanları:**
- Dikey integrasyon → bağımsız oyuncular için pazar erişim engeli
- Bağlı tedarikçi imtiyazları → ayrımcılık
- Fiyat parlatma → predatory pricing
- Pazar paylaşımı (intra-group [Ana ortak / ilişkili taraf] ile)

## Hukuki argümanlar

- **Yetkisizlik:** Rekabet Kurulu bu konuda yetkili mi (sektör düzenleyici EPDK paralel)?
- **Pazar tanımı yanlış:** Kurulun belirlediği ilgili ürün/coğrafi pazar dar mı?
- **Hâkim durum yok:** Pazar payı %X'in altında, hâkim sayılmayız
- **Etki yok:** Eylemimiz rekabeti gerçekten kısıtladı mı?
- **Mücbir sebep / makul gerekçe:** Eylem ticari mantıkla açıklanabilir
- **Ceza orantısız:** Cironun %X'i — kanunda öngörülen aralığın üstünde

## Arthur MCP (`tr_`)

```
tr_kurum_karari_ara(
  kurum="rekabet",
  query="<konu>"
)

tr_ictihat_ara(
  courts=["DANISTAYKARAR"],
  chamber="D13",
  query="+Rekabet +Kurulu +karar +iptal",
  date_from="2022-01-01"
)
```

Rekabet Kurulu kararları **bağlayıcı emsal** değil ama Kurulun tutarlılığı için referans. Danıştay 13. Daire kararları temyiz için.

## müvekkil koordinasyon

- **CLCO ([CLCO ADI])** + dış rekabet avukatı 24h
- **CEO ([CEO ADI])** — büyük tutar / stratejik için
- **İletişim ([İletişim Başkanlığı])** — basın etkili olabilir
- **halka açık iştirak ilgili ise** → KAP açıklama
- **Compliance ([Uyum Direktörü])** — rekabet uyumu kapsamı

## Çıktı

`/administrative-legal:idari-dava-prep` skill'i ile kombine — bu skill rekabet-özel argümanları ekler.

```markdown
[ÜST BAŞLIK]

# Rekabet Kurulu Kararı İtiraz — [Karar no]

## ⚠️ İnceleyen notu
- **Kararın özeti:** [tip + tutar + koşullar]
- **Süre kalan:** [N gün]
- **Vertical entegrasyon ilişkisi:** [evet/hayır]
- **Pazar tanımı doğru mu:** [değerlendirme]
- **Kaynaklar:** Arthur MCP (`tr_`) (Rekabet Kurulu [N], Danıştay 13. [N])
- **CEO bilgisi:** [✓/✗]
- **KAP açıklama:** [N/A / hazırlanıyor]
- **Reviewer bekleyen:** N adet

[Kararın analizi + hukuki argümanlar + emsal + dava dilekçesi taslağı]

## Sonraki adımlar

> 1. **Dış rekabet avukatı brief** — `/litigation-legal:outside-counsel-brief`
> 2. **CEO + CLCO eskalasyon**
> 3. **Compliance + iş birimi koordinasyon** — yapısal etki değerlendirmesi
> 4. **KAP açıklama** ([HALKA AÇIK İŞTİRAK] büyük etki)
> 5. **Avrupa Komisyonu paralel** (eğer AB Rekabet bağlantısı varsa — Madde 102 TFEU)
```

---

