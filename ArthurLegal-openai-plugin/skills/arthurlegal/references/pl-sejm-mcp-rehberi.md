# Polonya Hukuku: Arthur'un Polonya aracı yok (Kullanım Rehberi)

> ⛔ **09.12.2026'dan beri Arthur Polonya mevzuatını araçla okumaz (T099, A137).** Arthur MCP'deki beş Polonya
> aracı listeden çıktı: canlı yoklamada Sejm API'si arama, künye ve yıl listesi isteklerine güvenlik duvarı
> cevabı ya da çözülemeyen JSON verdi, metin ham HTML geldi, yerel dizin yalnız 2015 ile 2026 arasını tutuyordu
> (1964 Medeni Kanun yoktu). Arthur yalnız metni getiren kaynakları sunar.

---

## Soru Polonya hukukuna dokunduğunda

1. Arthur'da Polonya aracı olmadığını söyle; bu kaynak için araç çağırma.
2. Masaüstü ve Projects paketlerinde web erişimi yolu `polonya-hukuku-rehberi.md` içindedir; metin gelirse
   o rehberin atıf kalıbıyla ve `(MCP kullanılmadı)` kaydıyla kullan.
3. Metin gelmezse resmî bağlantıyı ver ve şu satırı aynen yaz:
   `UYARI: veri çekilemedi, teyidiniz gerekli: https://isap.sejm.gov.pl/`
4. Kullanıcıdan ilgili maddeyi sohbete yapıştırmasını iste; analizi yalnız yapıştırılan metne dayandır.
5. Model bilgisinden madde metni, Dz.U. numarası ya da yürürlük durumu yazma.

AB kaynaklı Polonya yükümlülükleri (yönetmelik, direktif) için Arthur'da AB aracı yok: CELLAR üç adımı (web erişimi, `eu-legislation-rehberi.md`).

## Resmî kaynaklar (kullanıcı tarayıcıda açar)

| Kaynak | Bağlantı |
|---|---|
| ISAP (Internetowy System Aktów Prawnych, Sejm) | https://isap.sejm.gov.pl/ |
| Dziennik Ustaw (resmî gazete) | https://dziennikustaw.gov.pl/ |
| Sejm ELI API (açık veri) | https://api.sejm.gov.pl/eli |

## Geri dönüş şartı

Kaynak, resmî kaynağı arar ve metnin tamamını getirir hâle gelir, canlı doğruluk testinde ölçülmüş bir kalemi
geçerse araçlar yeniden listelenir; o zaman bu rehber de yeniden yazılır.

---

*09.12.2026: Polonya araçları Arthur MCP'den kaldırıldı (T099, A137); önceki sürüm (v1.6.0, 30.08.2026) arşivdedir.*
