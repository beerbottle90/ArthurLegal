# İspanya Hukuku: Arthur'un İspanya aracı yok (Kullanım Rehberi)

> ⛔ **10.12.2026'dan beri Arthur İspanya kaynağını araçla okumaz (T105, A137).** Arthur MCP'deki beş İspanya aracı (konsolide mevzuat, günlük Resmî Gazete)
> listeden çıktı: 10.12.2026 sağlık yoklamasında metni getiren ama soruyla arandığında sorunun kanununu bulamayan kaynaklar uçtan kalktı (T105, A150). Arthur yalnız soruyu bulan ve metni getiren kaynakları sunar.

---

## Soru İspanya hukukuna dokunduğunda

1. Arthur'da İspanya aracı olmadığını söyle; bu kaynak için araç çağırma.
2. Masaüstü ve Projects paketlerinde web erişimi yolu `ispanya-hukuku-rehberi.md` içindedir; metin gelirse
   o rehberin atıf kalıbıyla ve `(MCP kullanılmadı)` kaydıyla kullan.
3. Metin gelmezse resmî bağlantıyı ver ve şu satırı aynen yaz:
   `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.boe.es/`
4. Kullanıcıdan ilgili maddeyi sohbete yapıştırmasını iste; analizi yalnız yapıştırılan metne dayandır.
5. Model bilgisinden madde metni, resmî numara ya da yürürlük durumu yazma.

Konsolide (değişiklikleri işlenmiş) metin web erişimi ile gelmez: BOE konsolide API'si `Accept: application/xml` başlığı
ister. `xml.php` yolundan gelen metin yayımlandığı hâlidir ve atıfta öyle yazılır (`ispanya-hukuku-rehberi.md`).

## Resmî kaynaklar (kullanıcı tarayıcıda açar)

| Kaynak | Bağlantı |
|---|---|
| BOE (Boletín Oficial del Estado) | https://www.boe.es/ |

## Geri dönüş şartı

Kaynak, resmî kaynağı soruyla arar ve metnin tamamını getirir hâle gelir, canlı doğruluk testinde ölçülmüş bir kalemi
geçerse araçlar yeniden listelenir (A137); o zaman bu rehber de yeniden yazılır.

---

*10.12.2026: İspanya araçları Arthur MCP'den kaldırıldı (T105, A137); önceki sürüm (v1.6.0, 30.08.2026) arşivdedir.*
