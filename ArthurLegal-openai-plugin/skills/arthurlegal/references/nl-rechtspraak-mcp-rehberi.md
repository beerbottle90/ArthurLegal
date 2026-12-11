# Hollanda Hukuku: Arthur'un Hollanda aracı yok (Kullanım Rehberi)

> ⛔ **10.12.2026'dan beri Arthur Hollanda kaynağını araçla okumaz (T105, A137).** Arthur MCP'deki üç Hollanda içtihat aracı (süzgeçle göz atma, ECLI ile karar, süzgeç sözlüğü)
> listeden çıktı: soruyla arama yapmıyorlardı; yalnız süzgeçle göz atma ve ECLI ile karar getirme vardı (T105, A151). Mevzuat aracı ve anahtar sözcükle içtihat araması 09.12.2026'da kalkmıştı (T099).

---

## Soru Hollanda hukukuna dokunduğunda

1. Arthur'da Hollanda aracı olmadığını söyle; bu kaynak için araç çağırma.
2. Masaüstü ve Projects paketlerinde web erişimi yolu `hollanda-hukuku-rehberi.md` içindedir; metin gelirse
   o rehberin atıf kalıbıyla ve `(MCP kullanılmadı)` kaydıyla kullan.
3. Metin gelmezse resmî bağlantıyı ver ve şu satırı aynen yaz (mevzuat ya da içtihat):
   `UYARI: veri çekilemedi, teyidiniz gerekli: https://wetten.overheid.nl/`
   `UYARI: veri çekilemedi, teyidiniz gerekli: https://data.rechtspraak.nl/`
4. Kullanıcıdan ilgili maddeyi sohbete yapıştırmasını iste; analizi yalnız yapıştırılan metne dayandır.
5. Model bilgisinden madde metni, resmî numara ya da yürürlük durumu yazma.

ECLI kurulmaz: kullanıcıdan, doktrinden (web erişimi, `lex-scholar-rehberi.md`) ya da resmî API yanıtından birebir alınır.

## Resmî kaynaklar (kullanıcı tarayıcıda açar)

| Kaynak | Bağlantı |
|---|---|
| Wetten.overheid.nl (mevzuat) | https://wetten.overheid.nl/ |
| Rechtspraak açık veri (içtihat) | https://data.rechtspraak.nl/ |

## Geri dönüş şartı

Kaynak, resmî kaynağı soruyla arar ve metnin tamamını getirir hâle gelir, canlı doğruluk testinde ölçülmüş bir kalemi
geçerse araçlar yeniden listelenir (A137); o zaman bu rehber de yeniden yazılır.

---

*10.12.2026: Hollanda araçları Arthur MCP'den kaldırıldı (T105, A137); önceki sürüm (v1.6.0, 30.08.2026) arşivdedir.*
