# firm-operations-sanctions-check

Müvekkil, temsilciler, gerçek faydalanıcılar ve (biliniyorsa) karşı taraf için yaptırım ve PEP taraması. Resmî yaptırım listelerinin (OFAC, AB, UK, BM) sonucunu ve Türk hukukundaki malvarlığı dondurma kararlarını (6415, 7262) ayrı raporlar. Sonuç: ✓ TEMİZ / 🟠 İNCELE / ⛔ HIT.

# Sanctions Check — Yaptırım Taraması

## Tetikleyici

- ``firm-operations-masak-kontrol` iş akışı (`arthurlegal-buro-isleri` becerisi, `../arthurlegal-buro-isleri/references/firm-operations-masak-kontrol.md`)` sonrasında (gerçek faydalanıcı listesi hazırken)
- Yabancı bağlantılı müvekkil veya karşı taraf
- Ödemeyi üçüncü bir kişi yapacaksa
- Uzun süren işte periyodik tekrar (`firm-profile.md`'deki sıklık)

## Dayanak (tr_mevzuat_madde_getir ile doğrulandı — 24.09.2026)

- TERÖRİZMİN FİNANSMANININ ÖNLENMESİ HAKKINDA KANUN (Kanun No. 6415, RG 16.02.2013/28561) m. 5, m. 6, m. 7
- KİTLE İMHA SİLAHLARININ YAYILMASININ FİNANSMANININ ÖNLENMESİNE İLİŞKİN KANUN (Kanun No. 7262, RG 31.12.2020/31351 (Mükerrer)) m. 1, m. 3
- KİŞİSEL VERİLERİN KORUNMASI KANUNU (Kanun No. 6698, RG 07.04.2016/29677) m. 9
- AVUKATLIK KANUNU (Kanun No. 1136, RG sayı 13168) m. 36

## Türk hukukunda dondurma kararları nereden gelir

| Kaynak | Mekanizma | Dayanak |
|---|---|---|
| BMGK 1267 (1999), 1988 (2011), 1989 (2011) ve 2253 (2015) sayılı kararlarla listelenenler | Cumhurbaşkanı kararı Resmî Gazete'de yayımlanır, gecikmeksizin uygulanır | 6415 m. 5/1 |
| Yabancı devlet hükümetinin talebi | Değerlendirme Komisyonu değerlendirir, Cumhurbaşkanı karara bağlar; karşılıklılık gözetilir | 6415 m. 6/1 |
| Türkiye'deki malvarlığı (mahkemelerce terör örgütü olduğuna kesin karar verildikten sonra) | Komisyon önerisiyle Hazine ve Maliye Bakanı ile İçişleri Bakanı birlikte karar verir; karar 48 saat içinde Ankara ağır ceza mahkemesinin onayına sunulur | 6415 m. 7/3-4 |
| BMGK'nın kitle imha silahlarının yayılmasının finansmanına ilişkin kararları | Cumhurbaşkanı kararı Resmî Gazete'de yayımlanır; nihai listeler ilgili kurumların internet sitelerinde yayımlanır | 7262 m. 3/1, m. 3/3 |

AB, ABD (OFAC) ve Birleşik Krallık listeleri 6415 m. 5 ile 7262 m. 3'teki BMGK mekanizmasının parçası değildir. Yabancı devlet talebi için 6415 m. 6 yolu vardır; bu listelerin Türkiye'de doğrudan sonuç doğurduğu başka bir yol bu pakette doğrulanmadı. Yine de müvekkilin bankaları ve yabancı karşı tarafları bakımından iş ve itibar riski taşırlar; raporda **ayrı satırda** göster.

## Akış

### 1. Taranacaklar
- Müvekkil. Gerçek kişide ad, doğum yılı, uyruk; tüzel kişide unvan, ülke, sicil numarası.
- Tüzel müvekkilde temsilciler ve `masak-kontrol`'deki gerçek faydalanıcılar
- Karşı taraf (biliniyorsa) ve ödemeyi yapacak üçüncü kişi

### 2. Veri en azı ve sır
- Sorguya **yalnız tarama için gereken alanlar** girer. İşin konusu, dosya özeti, karşı tarafla ilişki ve talep **gönderilmez** (Av. K. m. 36).
- Resmî listenin dosyasını (CSV/XML) çekip içinde aramak, sorguyu liste sahibine göndermez. Yurt dışındaki bir arama hizmetine (yabancı kurumun çevrimiçi arama formu, ticari tarama hizmeti) kişisel veri girmek **yurt dışına aktarımdır** (KVKK m. 9). Büronun bu aktarım için dayanağı ``firm-operations-kvkk-aydinlatma` iş akışı (`arthurlegal-buro-isleri` becerisi, `../arthurlegal-buro-isleri/references/firm-operations-kvkk-aydinlatma.md`)` kaydında yoksa gerçek kişiyi o hizmette arama: 🟠 İNCELE → Yönetici Ortak.

### 3. Resmî yaptırım listeleri
- Listeler ve adresleri: `../arthurlegal/references/yaptirim-tarama-rehberi.md` (OFAC SDN, AB konsolide listesi, UK OFSI, BM konsolide listesi). Her listeyi ayrı tara; hangi listeye hangi tarihte bakıldığını yaz.
- Anahtar ya da ek connector gerekmez; listeler web erişimi ile çekilir. Bir liste çekilemezse o liste için `UYARI: veri çekilemedi, teyidiniz gerekli: <listenin resmî adresi>` yaz; çekilemeyen listeyi temiz sayma.
- Eşleşme (rehberde Adım 2): aynı ad + aynı ülke + (gerçek kişide) aynı doğum yılı → kesin eşleşme, ⛔; ad benzer ama ayırt edici bilgiler farklı ya da eksik → olası eşleşme, 🟠, ayırt edici bilgilerle (doğum tarihi, uyruk, sicil numarası) teyit et; eşleşme yok → ✓, kaydet.
- PEP: resmî yaptırım listeleri siyasi nüfuz sahibi kişileri (PEP) içermez. PEP kontrolü büronun kullandığı tarama hizmetiyle yapılır (rehberde Adım 2); hizmet yoksa raporda "PEP taraması yapılmadı" yaz.
- Yalnız ad benzerliğiyle hüküm kurma. Eşleşen kaydın doğum tarihi, uyruk ve sicil bilgisini müvekkilinkiyle karşılaştır.

### 4. Türk listeleri
6415 ve 7262 kapsamında yayımlanan kararları ve 7262 m. 3/3 uyarınca kurum sitelerinde yayımlanan nihai listeleri elle kontrol et; kontrol tarihini ve kaynağı yaz.

### 5. Karar

| Sonuç | Anlam | Akış |
|---|---|---|
| ✓ TEMİZ | anlamlı eşleşme yok | kayıt → ``firm-operations-kvkk-aydinlatma` iş akışı (`arthurlegal-buro-isleri` becerisi, `../arthurlegal-buro-isleri/references/firm-operations-kvkk-aydinlatma.md`)` |
| 🟠 İNCELE | olası eşleşme (ad benzerliği), PEP, yabancı liste eşleşmesi | ek teyit + Yönetici Ortak |
| ⛔ HIT | kişi veya kuruluş bir Türk dondurma kararında yer alıyor ya da ayırt edici bilgilerle teyitli kesin eşleşme var | iş kabulü durur → Yönetici Ortak + Ortaklar Kurulu; finansal işlem aracılığı yapılmaz; ``firm-operations-masak-kontrol` iş akışı (`arthurlegal-buro-isleri` becerisi, `../arthurlegal-buro-isleri/references/firm-operations-masak-kontrol.md`)` şüpheli işlem değerlendirmesi |

Savunma hakkı kapsamındaki temsil ile finansal işlem aracılığı ayrı değerlendirilir. Kabul veya ret kararını bu skill vermez, Ortaklar Kurulu verir.

## Çıktı

```markdown
[ÜST BAŞLIK — YAPTIRIM TARAMASI — DAHİLİ]

# Sanctions Check — [takma ad] — GG.AA.YYYY
| Taranan | Kaynak | Sonuç | Eşleşme | Eşleşen liste | Teyit |
|---|---|---|---|---|---|
| Müvekkil | OFAC SDN · AB · UK OFSI · BM | ✓ / 🟠 / ⛔ | [kesin / olası / yok] | [liste, kayıt no] | [doğum tarihi / uyruk / sicil karşılaştırması] |
| GF-1 | OFAC SDN · AB · UK OFSI · BM | ... | | | |
| Müvekkil | PEP (tarama hizmeti) | ✓ / 🟠 | — | [hizmet] | [hizmet yoksa: PEP taraması yapılmadı] |
| Müvekkil | TR dondurma kararları (6415 / 7262) | ✓ / ⛔ | — | [karar, RG tarihi] | elle kontrol GG.AA.YYYY |

Atıf: [Yaptırım listesi — <OFAC SDN / AB / UK OFSI / BM> — <eşleşme yok / kayıt no> — GG.AA.YYYY] (her liste için)
SONUÇ: ✓ TEMİZ / 🟠 İNCELE / ⛔ HIT
```

## Hatalar

- Dosya ayrıntısını sorguya koymak (Av. K. m. 36)
- KVKK m. 9 dayanağı olmadan gerçek kişi verisini yurt dışındaki bir arama hizmetine göndermek
- Teyitsiz ad benzerliğini HIT saymak
- OFAC veya AB eşleşmesini "Türkiye'de malvarlığı dondurulmuş" diye raporlamak
- Çekilemeyen listeyi temiz saymak

Ayrıntı: `../arthurlegal/references/yaptirim-tarama-rehberi.md`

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
> **Meslek sirri (Av. K. m. 36):** doktrin ve emsal sozlesme aramalari (Arthur'da araci yok; web erişimi: DOAJ, Crossref, OpenAlex, api.resourcecontracts.org) kamuya acik kaynaklara gider; muvekkil
> bilgisi, dosya ozeti, karsi taraf adi veya gizli taslak **gonderilmez**. Sorgu
> soyut hukuki kavram olur (`mucbir sebep uyarlama`), dosya alintisi olmaz.
> Ayrica bkz. `../arthurlegal/references/mesleki-sir-rehberi.md`.

| Ihtiyac | Kaynak skill |
|---|---|
| yabanci karsi tarafli veya AZ baglantili yeni is alimi — mevzuat kapsaminin gercekten var olup olmadigini once dogrula | ``legal-research-kaynak-secimi` iş akışı (`arthurlegal-arastirma-ve-atif` becerisi, `../arthurlegal-arastirma-ve-atif/references/legal-research-kaynak-secimi.md`)` |

Rehberler: `../arthurlegal/references/eqanun-mcp-rehberi.md` · `../arthurlegal/references/lex-scholar-rehberi.md` · `../arthurlegal/references/resourcecontracts-rehberi.md` · `../arthurlegal/references/karsilastirmali-hukuk-rehberi.md`
