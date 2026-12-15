# Hollanda Hukuku: Arthur'un `nl_` araçları (Kullanım Rehberi)

> ✅ **13.12.2026'dan beri Arthur Hollanda kaynağını yeniden araçla okur (T115).** `nl_` önekinde 4 araç var; hepsi
> resmî kaynağı canlı sorgular, anahtar ve yerel dizin yoktur: mevzuat wetten.overheid.nl ve Basiswettenbestand,
> içtihat rechtspraak.nl. Mevzuat aracı 09.12.2026'da (T099), içtihat araçları 10.12.2026'da (T105, A151) kalkmıştı;
> T115 ile soruyla arayıp resmî metni getirdikleri için döndüler. web erişimi yolu (`hollanda-hukuku-rehberi.md`) yalnız
> yedektir.

**Bağlantı:** Bu araçlar Arthur MCP bağlantısıyla gelir (önek `nl_`): masaüstü kurulumunda yerel `arthurlegal-yerel`
sunucusundan, model eklentisinde eklentinin kendi Arthur bağlantısından, sohbet uygulaması Projelerinde KURULUM Adım 4'teki Arthur MCP bağlayıcısından. Bu kaynak için ayrı connector eklenmez.

---

## 1. Araçlar (4)

| Araç | Ne yapar |
|---|---|
| `nl_search_legislation` | Bugün (ya da `as_of` gününde) geçerli konsolide mevzuatın **metninde** arar (wetten.overheid.nl). Önce tam ifade (`match: "phrase"`), sonra bütün kelimeler, sonra birer kelime bırakarak (`relaxed`). Site sıralamaz: sonuçlar türe, sonra başlığa göre gelir; tam ifade eşleşmesi en güçlü işarettir |
| `nl_get_provision` | Basiswettenbestand XML'inden bir maddenin **resmî** metni: bugün (ya da `as_of`) geçerli sürüm, maddenin yürürlük tarihi, değiştiren kanun ve tarihli `citation`. `act`: arama sonucundaki BWBR kimliği, kanun adı ya da kısaltması (`Burgerlijk Wetboek Boek 6`, madde `162`) |
| `nl_search_caselaw` | rechtspraak.nl'de yayımlanan kararlarda mahkemelerin kendi tam metin araması, ilgiye göre sıralı. Varsayılan yalnız kararlar; `kind: "opinions"` Advocaat-Generaal görüşleri. `court` (hr, rvs, crvb, cbb, gerechtshof, rechtbank) ve tarih süzgeci |
| `nl_get_decision` | ECLI ile kararın tam metni ve künyesi (data.rechtspraak.nl); `document_kind` karar mı görüş (`conclusie`) mü söyler |

## 2. Soru Hollanda hukukuna dokunduğunda

1. Maddeyi bul: `nl_search_legislation` ile **kanunun kendi kullandığı** Felemenkçe kelimeler ("dringend eigen
   gebruik", "onrechtmatige daad"). Sonuç `relaxed` taşıyorsa bunu söyle ya da kanunun kelimeleriyle yeniden ara.
2. Oku: `nl_get_provision` ile resmî metni al; atıfı tarihiyle ("geldend op") yaz.
3. İçtihat: `nl_search_caselaw`, sonra `nl_get_decision` ile ECLI'den tam metin. "Art. 81 lid 1 RO" ile özetlenen
   Hoge Raad kararı gerekçe vermez: atıf yaptığı görüşü (`related`) oku.
4. `citation` ve `ecli` birebir kopyalanır; ECLI ya da BWBR kimliği kurulmaz.
5. Araç cevap vermezse `hollanda-hukuku-rehberi.md` web erişimi yolu denenir (atıfa `(MCP kullanılmadı)` kaydı); o da
   gelmezse şu satırlardan uygun olanı aynen yazılır, metin model bilgisinden yazılmaz:
   `UYARI: veri çekilemedi, teyidiniz gerekli: https://wetten.overheid.nl/`
   `UYARI: veri çekilemedi, teyidiniz gerekli: https://uitspraken.rechtspraak.nl/`

## 3. Atıf kalıbı

```
[NL Mevzuat, {kanun} art. {madde}, {BWB kimliği}, geldend op GG.AA.YYYY]
[NL İçtihat, {ECLI}, {merci}, GG.AA.YYYY]
```

## 4. Resmî kaynaklar (kullanıcı tarayıcıda açar)

| Kaynak | Bağlantı |
|---|---|
| Wetten.overheid.nl (mevzuat) | https://wetten.overheid.nl/ |
| Rechtspraak (içtihat) | https://uitspraken.rechtspraak.nl/ |

---

*13.12.2026: Hollanda araçları Arthur MCP'ye döndü (T115); 09 ve 10.12.2026'daki kaldırma (T099, T105, A151) ve önceki
sürüm (v1.6.0, 30.08.2026) arşivdedir.*
