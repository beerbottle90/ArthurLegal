# Fransa Mevzuatı ve İçtihadı: Kullanım Rehberi

> **Erişim tipi:** yalnız bağlantı (07.12.2026). Bu rehber, eski `france-dila-rehberi.md` ile birleştirildi.
> **Kapsam:** Fransız kodlar ve yasalar, Anayasa Konseyi, Cour de cassation ve Danıştay kararları
> **[Müvekkil] bağlamı:** Fransız karşı taraflar (Total/TotalEnergies, Paris tahkimi), ICC Paris

---

## Durum: yalnız bağlantı, resmî açık veri dizini hazırlanıyor (07.12.2026)

Bu yargı çevresinde Arthur bugün metin getirmez. 07.12.2026 canlı denemesinde Légifrance her adreste (robots.txt dahil) Cloudflare sınaması verdi, Cour de cassation sitesi JavaScript ve çerez istedi, ArianeWeb boş kabuk döndü; `fr_get_article` "not configured" dedi. Resmî açık veri dizini hazırlanıyor: DILA açık veri dökümleri (Licence Ouverte, hesapsız) üzerinden `fr_` araçlarının cevap vermesi kararlaştırıldı (A115). O güne kadar Fransa "Rehberle" kapsam listesinde değildir (A111).

Soru Fransa hukukuna dokunduğunda model:
1. Önce ilgili `fr_` aracını bir kez çağırır (bölüm 1). Araç sonuç verirse onu kullanır.
2. Araç `configured: false` ya da hata dönerse resmî bağlantıyı verir:
   * Mevzuat: https://www.legifrance.gouv.fr/
   * Cour de cassation (Judilibre): https://www.courdecassation.fr/recherche-judilibre
   * Danıştay (ArianeWeb): https://www.conseil-etat.fr/arianeweb/
3. Şu satırı aynen yazar: `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.legifrance.gouv.fr/`
4. Kullanıcıdan ilgili maddeyi ya da karar metnini sohbete yapıştırmasını ister; analizi yalnız yapıştırılan metne dayandırır.
5. Model bilgisinden madde metni ya da karar alıntısı yazmaz; Légifrance ve Judilibre sayfalarını web erişimi ile denemez; LEGIARTI numarasını ezberden yazmaz.

AB kaynaklı Fransız yükümlülükleri için Arthur'da AB kaynağı yok: AB metni kullanıcıdan istenir, gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://eur-lex.europa.eu/`.

---

## 1. Arthur'un `fr_` araçları

Araç adları sabittir. Bugün sunucuda yapılandırılmamışlardır (`configured: false`) ve UYARI satırı döndürürler. Araç sonuç döndürürse o sonuç kullanılır:

| Araç | Kaynak | Ne verir |
|---|---|---|
| `fr_get_article` | Légifrance API | Kanunname maddesi: `code="Code civil", num="1240"` ya da LEGIARTI kimliği; yürürlük tarihleri, sürümler, `as_of` ile o tarihteki metin |
| `fr_search_codes` | Légifrance API | Yürürlükteki kanunnamelerde madde düzeyinde Fransızca arama; isteğe bağlı kanunname ve tarih |
| `fr_search_constit`, `fr_get_constit_decision` | Légifrance API | Anayasa Konseyi (Conseil constitutionnel) kararları, CONSTEXT kimliğiyle tam metin |

Adli yargı kararları (Cour de cassation, cours d'appel, tribunaux judiciaires, ticaret ve iş mahkemeleri) için Arthur'da araç yok (09.12.2026, T099): Judilibre araçları API anahtarı olmadan cevap vermediği için listeden çıktı. Bu kararlar için resmî Judilibre arama sayfası verilir, `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.courdecassation.fr/recherche-judilibre` satırı aynen yazılır ve kullanıcıdan karar metni istenir.

Kurallar:
* Her sonuçtaki `citation`, `url` ve `licence` satırı birebir kullanılır. Légifrance metni resmî yayın değildir; resmî metin Journal officiel'dedir.
* Fransız hukuku hâkim ve zabıt kâtibi kimliğinin uygulamalarını değerlendirmek, karşılaştırmak ya da öngörmek için kullanılmasını suç sayar (COJ L111-13, CJA L10). Hâkim adına göre arama, gruplama ya da analiz yapılmaz; araçlar bu alanları döndürmez.
* Danıştay (Conseil d'État) ve idare mahkemeleri bu araçlarda yoktur: ArianeWeb (`https://www.conseil-etat.fr/arianeweb/`) ve idari yargı açık verisi (`https://opendata.justice-administrative.fr/`) bağlantısı verilir (bkz. bölüm 4).
* Araç `configured: false` ya da hata dönerse cevap ezberden yazılmaz; dönen `UYARI: veri çekilemedi, teyidiniz gerekli: ...` satırı aynen yazılır ve kullanıcıdan metin istenir. web erişimi denenmez.

---

## 2. Bağlantı tablosu (kullanıcı tarayıcıda açar)

| Mevzuat | Bağlantı |
|---|---|
| Code civil | `https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006070721/` |
| Code de commerce | `https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000005634379/` |
| Code du travail | `https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006072050/` |
| Code de l'énergie | `https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000023983208/` |
| Code de la propriété intellectuelle | `https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000006069414/` |
| RGPD (FR uygulama) | `https://www.legifrance.gouv.fr/loda/id/JORFTEXT000037085952/` |

Sözleşmelerin bağlayıcı gücü 2016 reformundan (Ordonnance 2016-131, yürürlük 01.10.2016) sonra Code civil m. 1103'tedir, önce m. 1134'teydi. Madde metni ve sürümü kullanıcının yapıştırdığı sayfadan okunur ("en vigueur" ibaresi kontrol edilir).

İdare yargısı: ArianeWeb (`https://www.conseil-etat.fr/arianeweb/`) ve idari yargı açık verisi (`https://opendata.justice-administrative.fr/`). Fransız şirket sicili (KBIS): `https://data.inpi.fr/`.

---

## 3. DILA açık veri dökümleri (eski `france-dila-rehberi.md`)

DILA (Direction de l'information légale et administrative), Légifrance'ı işleten resmî yayın idaresidir. `https://echanges.dila.gouv.fr/OPENDATA/` adresinde Légifrance'ın arkasındaki tabanların tam dökümlerini (`Freemium_{taban}_global_YYYYMMDD-HHMMSS.tar.gz`) ve artımlı deltalarını (`{TABAN}_YYYYMMDD-HHMMSS.tar.gz`) hesapsız yayımlar. Lisans: "Licence Ouverte / Open Licence" (data.gouv.fr LEGI kaydı, üretici Premier ministre). 07.12.2026'da LEGI dizini açıldı (son tam döküm 08.11.2026, son delta 06.12.2026).

| Dizin | İçerik |
|---|---|
| `LEGI` | Konsolide kanun ve kod metinleri, madde sürüm geçmişiyle |
| `JORF` | Journal officiel (Resmî Gazete) |
| `KALI` | Toplu iş sözleşmeleri |
| `CASS` + `INCA` | Cour de cassation kararları (yayımlanmış ve yayımlanmamış) |
| `JADE` | Conseil d'État ve idari istinaf mahkemeleri kararları |
| `CAPP` | İstinaf mahkemeleri hukuk daireleri kararları |
| `CONSTIT` | Conseil constitutionnel kararları |
| `DOLE` | Yasama süreci dosyaları (gerekçe ve tarihçe) |

Dökümler tar.gz ve XML'dir; sohbette web erişimi ile okunmaz, yalnız indirilip dizinlenerek kullanılır. Bu dizin hazırlanınca `fr_` araçları cevabı kaynak ve döküm tarihi satırıyla verir.

Kurallar:
* İçtihat tabanları (CASS, INCA, JADE, CAPP) kanunen takma adlıdır (pseudonymisé); kişileri yeniden tanımlamaya yönelik kullanım yapılmaz.
* Döküm verisi tanımı gereği anlık görüntüdür; atıfta döküm tarihi (uygulanmış son delta) yazılır.
* Üçüncü kişi ağ geçitleri (pylegifrance ve mcp-server-legifrance'ın anahtar geçidi, justicelibre) resmî değildir; Arthur bunları kaynak olarak kullanmaz.

---

## Atıf formatı

```
[FR Mevzuat — {Kanun adı} Art.{no} — fr_ aracı ya da kullanıcı sağladı — GG.AA.YYYY]
[DILA LEGI — {kod, madde, sürüm yürürlük tarihi} — döküm: GG.AA.YYYY]
[Cass. — {Daire} — {Karar no/tarih} — GG.AA.YYYY]
[CE — {Daire} — {Karar no} — GG.AA.YYYY]
```

Metin araçtan ya da kullanıcıdan gelmediyse atıf yerine UYARI satırı yazılır.

---

## [Müvekkil] için özel notlar

- TotalEnergies (Paris merkezli) ile olası işbirliği veya rakip pozisyonlarda **droit français** klozları
- **ICC Tahkim Kuralları** Paris merkezli — Fransız PACI (Arbitration) hukuku uygulanabilir
- **Code de l'énergie** — Fransız enerji lisansları ve piyasa erişimi
- Fransız şirketler için KBIS (ticaret sicil belgesi) kamuya açık: `https://data.inpi.fr/`

*Son güncelleme: 29.05.2026, v1.7.0. Rehber revizyonu 02.12.2026: canlı `fr_` araçları.*
*07.12.2026: canlı denemeyle yalnız bağlantıya çevrildi, `france-dila-rehberi.md` bu rehberle birleşti (A111, A115, T091).*
