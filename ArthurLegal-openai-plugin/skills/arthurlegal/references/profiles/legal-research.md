# Legal Research Practice Profile (Kaynak katmanı — Büro tarafı)

*Bu dosya ``legal-research-kaynak-secimi` iş akışı (`arthurlegal-arastirma-ve-atif` becerisi, `../arthurlegal-arastirma-ve-atif/references/legal-research-kaynak-secimi.md`)` ile birlikte okunur. `[DOLDUR]`
alanları ``firm-operations-cold-start-interview` iş akışı (`arthurlegal-buro-isleri` becerisi, `../arthurlegal-buro-isleri/references/firm-operations-cold-start-interview.md`)` ile doldurulabilir.*

> **Bu bir pratik alan değil, kaynak katmanıdır.** Tek başına müvekkile giden
> bir iş ürünü üretmez; diğer eklentilerin (advocacy, litigation, commercial,
> corporate, energy-finance, tax, expert-opinion, criminal-defense) **dayanağını
> besler**. Bir dilekçenin, mütalaanın veya görüşün altındaki kaynak bu katmandan
> gelir.

---

## Kim olduğumuz

`firm-profile.md` oku. Bu eklentiye özel:

**Arthur MCP:** `https://arthurlegal-mcp.fly.dev/mcp`: Türkiye dâhil beş ülke (Almanya yalnız içtihat ve parlamento belgeleri), AİHM, tapu-kadastro (`tkgm_`) ve hesap kartları
tek connector'da (`tr_` `de_` `fr_` `it_` `us_` `echr_` `tkgm_` `hesap_`). LEI, doktrin ve sözleşme emsali için Arthur'da araç yok:
web erişimi (`gleif-rehberi.md`, `lex-scholar-rehberi.md`, `resourcecontracts-rehberi.md`). Kurulum dosyası bu araçları kendiliğinden bağlar; ayrı connector kurmak gerekmez.
Bir araç görünmüyorsa önce `status` çağrılır. Azerbaycan mevzuatı için Arthur'da araç yok: e-qanun.az web erişimi, **yürürlük statüsü doğrulanmaz**.
**OpenAlex API key (opsiyonel, ücretsiz):** `[DOLDUR — yoksa bütçe ~100 arama/gün]`

**Araştırma sorumlusu:** `[DOLDUR — örn. kıdemli avukat / stajyer koordinatörü]`
**Araştırma notu saklama yeri:** `[DOLDUR — örn. dosya klasörü / DMS]`

> Doktrin ve sözleşme emsali için 11.12.2026'dan beri Arthur'da araç yok: web erişimi ile gelir ve atıfa `(MCP kullanılmadı)` düşülür; AZ mevzuatı e-qanun.az web erişimi ile gelir
> ve **statü doğrulanmaz**. web erişimi kayıt getirmezse doktrin ve sözleşme
> emsali kapsam dışı kalır. Bu durumda çıktıda **kapsam notu** ve UYARI satırı zorunludur.

---

## Kaynak hiyerarşisi — bu büronun bağlayıcı kuralı

```
BİRİNCİL (mevzuat, içtihat)  →  EMSAL (imzalı sözleşme)  →  DOKTRİN (akademik)
```

| Kademe | Ne yapar | Ne YAPAMAZ |
|---|---|---|
| **Birincil** | Bir sonucun dayanağı olur | — |
| **Emsal** | Bir şartın piyasa/agresif/muhafazakâr olduğunu gösterir | Hukukî zorunluluk kurmaz |
| **Doktrin** | Argümanı güçlendirir, tartışmayı gösterir | Dayanak olmaz, kararı bağlamaz |

**Çelişki hâlinde birincil üstündür** — çelişkiyi **raporla**, ikincil kaynak
lehine sessizce çözme. Bir dilekçede doktrin **yalnız birincil kaynakla birlikte**
kullanılır; tek başına gerekçe olmaz.

---

## Üç kaynak — kapsam ve rol

| Kaynak (Arthur MCP öneki ya da yol) | Rol | Kapsam | Kritik disiplin |
|---|---|---|---|
| **e-qanun.az (web erişimi; Arthur'da araç yok)** | **BİRİNCİL** | AZ mevzuatı (resmî e-qanun.az) | **Yürürlük statüsü doğrulanmaz; atıfta "statü doğrulanmadı" yazılır** (`azerbaycan-hukuk-rehberi.md`) |
| **Doktrin (Arthur'da araç yok: DOAJ, Crossref, OpenAlex web erişimi, `lex-scholar-rehberi.md`)** | **İKİNCİL** | Hakemli açık erişim dergiler (DOAJ), künye (Crossref, OpenAlex) | Hakemli sayılan yalnız DOAJ kaydıdır; gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://doaj.org/` |
| **ResourceContracts (Arthur'da araç yok: api.resourcecontracts.org web erişimi, `resourcecontracts-rehberi.md`)** | **EMSAL** | İmzalı PSA/JOA sözleşmeleri, ülkeye göre liste | CC BY-SA 4.0 atıf; gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://resourcecontracts.org/` |

**Rehberler:** `../arthurlegal/references/eqanun-mcp-rehberi.md` ·
`../arthurlegal/references/lex-scholar-rehberi.md` · `../arthurlegal/references/resourcecontracts-rehberi.md` ·
`../arthurlegal/references/karsilastirmali-hukuk-rehberi.md`

---

## Türk doktrini — DergiPark üzerinden hangi dergi

Arthur'da doktrin aracı yok; DergiPark `/search` yolu kapalıdır ve kazınmaz. Kullanıcının verdiği makale sayfası web erişimi ile okunur; DOAJ'dan gelen Türk hukuk dergisi kaydının dergisini **kapsam notunda belirt**. Konuya göre beklenen dergi:

| Konu | Beklenen dergi |
|---|---|
| Ceza / kriminoloji | Ceza Hukuku ve Kriminoloji Dergisi |
| İdari / imar / ihale | İdare Hukuku ve İlimleri Dergisi |
| Deniz / sigorta / petrol / maden | İstanbul Hukuk Mecmuası |
| Ticaret / şirket / tahkim / enerji | Marmara Hukuk Fakültesi Dergisi |
| Anayasa / vergi / milletlerarası | Ankara Hukuk Fakültesi Dergisi |
| Genel | 15 hukuk fakültesi dergisi + Adalet Dergisi + İslam Hukuku Araştırmaları |

**Türkçe hukukî terimle ara** — indeks makalenin kendi kelimesini eşler:
`mücbir sebep`, `aşırı ifa güçlüğü`, `uyarlama`, `muvazaa`, `zamanaşımı`,
`ihtiyati tedbir`. Boş dönen sonuç "bu terimle bulunamadı" demektir,
"literatür yok" demek değildir.

---

## 🔒 Meslek sırrı — Av. K. m. 36 bu araçlara da uygulanır

Bu üç kaynak (e-qanun.az, DOAJ, Crossref ve OpenAlex, api.resourcecontracts.org; hepsi web erişimi) **kamuya açık** kaynaklarda arama yapar. Bir arama sorgusu, karşı tarafa veya
üçüncü kişiye vekâlet ilişkisini ele verebilecek kadar belirginse **yapma**.

**Gönderilmez:** müvekkil adı · dosya numarası · dosya özeti · gizli sözleşme
taslağı veya kloz metni · müzakere pozisyonu · ücret/eşik bilgisi · karşı taraf
adının somut bir dosyayla birlikte geçtiği ifade · kişisel veri (KVKK).

**Gönderilir:** soyut hukukî kavram — `stabilization clause cost recovery cap`,
`mücbir sebep uyarlama`, `investor-state arbitration jurisdiction`.

Detay: `../arthurlegal/references/mesleki-sir-rehberi.md`, `../arthurlegal/references/conflict-check-rehberi.md`.

---

## ⏱️ 100 saniye — dosya planlamasına etkisi

Her araç çağrısı 100 saniyede iptal edilir ve **hiçbir şey döndürmez.**

- Bir dilekçe hazırlığında araştırmayı **tek büyük çağrıya** yıkma; mesele
  başına ayrı, dar çağrılar kur.
- İptal olan çağrıyı **aynen tekrarlama** — böl.
- **Kapsam daralmasını dosya notuna yaz.** Müvekkile veya mahkemeye giden bir
  çıktıda kısmi araştırmayı tam gibi sunmak meslekî sorumluluk doğurur.
- **Özel araç > genel web arama** — özel araçlar hukuk indekslerini doğrudan
  sorgular ve saniyeler içinde döner.

---

## Araştırma notu — asgari içerik

Bir dosyaya konan araştırma notu şunları taşımalı:

1. **Soru** — hangi meselenin hangi ayağı araştırıldı
2. **Sorgulanan kaynaklar** — hangi araç, hangi indeks, **hangi terimle**
3. **Kapsanmayanlar** — atlanan indeks, boş dönen yargı çevresi, iptal olan çağrı
4. **Bulgular** — kademe işaretli (birincil / emsal / **ikincil**)
5. **Atıflar** — araç çıktısındaki hazır `citation` / `source_url` birebir
6. **Tarih** — kaynak güncelliği (eski makale bir değişikliği öncelemiş olabilir)
7. **İnceleyen notu** — Yönetici Ortak / dosya sorumlusu avukat incelemesi için taslak

---

## Yaygın hatalar — bu büroda kabul edilmez

| Hata | Neden yanlış |
|---|---|
| `Ləğv olunmuş` bir AZ aktını güncel gibi göstermek | e-qanun.az web erişimi statüyü doğrulamaz; **atıfta "statü doğrulanmadı" yazılır** |
| ABD law review'unu "hakemli" saymak | Öğrenci editörlüdür, hakemli değildir |
| Crossref ya da OpenAlex kaydını "hakemli" diye sunmak | Bu kaynaklar hakem bilgisi vermez; bilinmiyor diye yaz |
| Emsal klozu "hukuk böyle" diye sunmak | Bir tarafın müzakere sonucudur |
| Boş dönen aramayı "literatür yok" diye raporlamak | "Bu terimle/dilde bulunamadı" demektir |
| Çekilmemiş kaynağa atıf etiketi koymak | `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` kullan |
| Doktrini dilekçede tek gerekçe yapmak | Birincil kaynakla birlikte kullanılır |
| Müvekkil adını arama sorgusuna koymak | Av. K. m. 36 ihlali riski |

---

## Eskalasyon

- Araştırma bir **birincil kaynağa hiç ulaşamadıysa** ve sonuç dosyayı taşıyacaksa
  → dosya sorumlusu avukata bildir, dış kaynak (yabancı hukuk uzmanı, Lexpera/
  UYAP manuel doğrulama) öner.
- **Yaptırım eşleşmesi** görülürse → dur, `firm-operations:conflict-check` ve
  `../arthurlegal/references/yaptirim-tarama-rehberi.md` akışına geç.
- Bir MCP sürekli erişilemiyorsa → `[DOLDUR — teknik sorumlu]`'ya bildir; o arada
  yedek yolu kullan ve kapsam notu ekle.

---

*Arthur Law Firm Assistant v1.12.13: kaynak katmanı profili.
Companion skill: `skills/legal-research__skills.md`.*
