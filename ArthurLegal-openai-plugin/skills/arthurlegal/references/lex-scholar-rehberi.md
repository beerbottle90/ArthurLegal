# Açık Erişimli Hukuk Literatürü: Arthur'un doktrin aracı yok (Kullanım Rehberi, web erişimi)

> ⛔ **11.12.2026'dan beri Arthur'da doktrin (öğreti) aracı yok (A171).** Arthur MCP'deki altı literatür
> aracı listeden çıktı: Arthur yalnız iddiasında yer alan ve canlı denenen kaynakları araçla sunar.
> Doktrin gerektiğinde aşağıdaki açık uçlar web erişimi ile okunur; buradan üretilen atıfa
> **`(MCP kullanılmadı)`** kaydını düş. Kayıt gelmezse şu satırı aynen yaz, yazar, başlık ya da DOI'yi
> model bilgisinden yazma: `UYARI: veri çekilemedi, teyidiniz gerekli: https://doaj.org/`
>
> **İKİNCİL ve KARŞILAŞTIRMALI kaynaktır.** Mevzuat (`mevzuat-mcp-rehberi.md`) ve içtihat
> (`yargi-mcp-rehberi.md`) yerine **geçmez**.

---

## Soru doktrine dokunduğunda

1. Arthur'da doktrin aracı olmadığını söyle; bu iş için araç çağırma.
2. Masaüstü ve Projects paketlerinde aşağıdaki uçlardan birini web erişimi ile oku (anahtar yok).
3. Kullanıcı makaleyi ya da bağlantısını verirse yalnız o metne dayan.
4. Metin gelmezse yukarıdaki UYARI satırını yaz; makale adı, yazar, sayfa ya da DOI uydurma.

## web erişimi uçları (11.12.2026 canlı denendi)

| Uç | Ne verir | İstek |
|---|---|---|
| **DOAJ** | Hakemli açık erişim dergilerde makale künyesi ve özeti | `GET https://doaj.org/api/search/articles/bibjson.subject.term%3Alaw%20AND%20{terim}?pageSize=10` |
| **Crossref** | DOI ile künye doğrulama | `GET https://api.crossref.org/works?query={terim}&rows=5` ya da `GET https://api.crossref.org/works/{doi}` |
| **OpenAlex** | Geniş künye evreni, açık erişim bağlantısı | `GET https://api.openalex.org/works?search={terim}&per-page=5` |

> **OpenAlex ölçülüdür.** Anahtarsız istekler aynı IP'deki herkesle küçük bir günlük bütçeyi paylaşır
> (yanıttaki `meta.notice`). Önce DOAJ ve Crossref; OpenAlex'i son çare olarak ve az istekle kullan.

**Türk doktrini.** DergiPark'ta Türk hukuk dergileri yayımlanır (https://dergipark.org.tr/). Sitenin
`/search` yolu `robots.txt` ile kapalıdır, **kazınmaz**. Kullanıcının verdiği makale sayfası web erişimi ile
okunabilir; DOAJ'da 20 civarında hakemli Türk hukuk dergisi de listelenir.

**Kapsam notu.** Bazı yargı çevrelerinde açık erişimli hukuk dergisi hiç yoktur (AZ, IN, JP, AE).
**Literatürün yokluğu, hukukun yokluğu değildir**: raporla.

---

## ATIF DİSİPLİNİ (zorunlu)

Künyeyi yanıttaki alanlardan **birebir** kur:

```
[{indeks}, {yazar, başlık, dergi, yıl}] doi:{...} (MCP kullanılmadı)
```

- **Hakemlilik:** DOAJ yalnız hakemli açık erişim dergileri listeler. Crossref ve OpenAlex hakem bilgisi
  vermez: bu kayıtları "hakemli araştırma" diye sunma. ABD öğrenci editörlü law review'lar hakemli değildir.
- web erişimi döndürmediyse kaynak **uydurma**; UYARI satırını yaz.
- Yazarın görüşünü **yazara atfet** ("[Yazar]'a göre"), "hukuk şöyle der" diye sunma.
- Öğreti **argümandır, otorite değildir.** Mevzuatla çelişirse birincil kaynak üstündür; çelişkiyi
  **raporla**, makale lehine çözme.
- Güncellik: eski bir makale bir değişikliği öncelemiş olabilir; kanunun yürürlükteki metnini birincil
  araçla teyit et.
- Çıktılar **hukuki tavsiye değildir**.

## Lisans ve uyum

- **DOAJ `robots.txt`: `ai-train=no`.** API ayrı belgelenmiş makine arayüzüdür, künye verisi CC0:
  getir ve atıf ver uyumlu; model eğitimi yok.
- Kısa alıntı ve atıf; **toplu çoğaltma yok**.
- Kuruma ait gizli taslakları bu uçlara **gönderme**: hepsi açık literatür aramasıdır.

## Diğer rehberlerle ilişki

| İhtiyaç | Kaynak |
|---|---|
| TR mevzuat ve içtihat | `mevzuat-mcp-rehberi.md`, `yargi-mcp-rehberi.md` (BİRİNCİL) |
| Karşılaştırmalı hukuk sırası | `karsilastirmali-hukuk-rehberi.md` |
| AZ mevzuatı | `azerbaycan-hukuk-rehberi.md` (e-qanun.az web erişimi, statü doğrulanmaz) |
| İmzalı sözleşme emsali (PSA, JOA) | `resourcecontracts-rehberi.md` (web erişimi) |
| İsviçre içtihadı ve doktrini | `switzerland-caselaw-rehberi.md` (OpenCaseLaw.ch) |
| ABD içtihadı | `courtlistener-rehberi.md` |

## Geri dönüş şartı

Doktrin kaynağı Arthur'un iddiasına alınır ve canlı doğruluk testinde ölçülmüş bir kalemi geçerse araçlar
yeniden listelenir; o zaman bu rehber de yeniden yazılır.

---

*11.12.2026: literatür araçları Arthur MCP'den kaldırıldı (A171); DOAJ, Crossref ve OpenAlex uçları aynı gün
canlı denendi. Önceki sürüm (v1.4.0, 26.07.2026) git geçmişindedir.*
