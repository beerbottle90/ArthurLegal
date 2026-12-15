# Avusturya Hukuku: Arthur'un `at_` araçları (Kullanım Rehberi)

> ✅ **13.12.2026'dan beri Arthur Avusturya kaynağını yeniden araçla okur (T115).** `at_` önekinde 5 araç var; hepsi
> RIS'i (Rechtsinformationssystem des Bundes, Federal Başbakanlık, CC BY 4.0) canlı sorgular, anahtar gerekmez. Araçlar
> 10.12.2026'da (T105, A150) kalkmıştı; T115 ile bugün yürürlükteki sürümü, resmî madde metnini ve kararın kendisini
> getirdikleri için döndüler. web erişimi yolu (`avusturya-hukuku-rehberi.md`) yalnız yedektir.

**Bağlantı:** Bu araçlar Arthur MCP bağlantısıyla gelir (önek `at_`): masaüstü kurulumunda yerel `arthurlegal-yerel`
sunucusundan, model eklentisinde eklentinin kendi Arthur bağlantısından, sohbet uygulaması Projelerinde KURULUM Adım 4'teki Arthur MCP bağlayıcısından. Bu kaynak için ayrı connector eklenmez.

---

## 1. Araçlar (5)

| Araç | Ne yapar |
|---|---|
| `at_search_legislation` | Federal mevzuatta (BrKons), resmî gazetede (BgblAuth) ve eyalet mevzuatında arar. Bugün (Viyana saatiyle) yürürlükteki sürüm; `as_of` ile geçmiş bir gün. Bütün kelimelerle sonuç yoksa birer kelime bırakarak yeniden arar (`relaxed`, her sonuçta `dropped_term`) |
| `at_get_provision` | Kanun kısaltması ya da adı ve madde (`ABGB` `§ 1295`, `MRG` `§ 30`, `B-VG` `Art. 7`) ile bugün yürürlükteki **resmî** madde metni ve tarihli `citation` |
| `at_search_caselaw` | OGH, VwGH, VfGH, BVwG ve LVwG içtihadında arar: terimler, uygulanan norm (`norm`: `MRG §30`), esas numarası ve tarih süzgeci. Varsayılan yalnız kararlar; `rechtssatz` istenirse ilkeler |
| `at_get_decision` | Esas numarasıyla (Geschäftszahl: `3Ob171/26g`, `Ra 2026/06/0226`) kararın metni, `citation` ve `ecli` |
| `at_fetch_document` | Bir arama sonucunun `formats` ya da `url` alanındaki RIS belgesini metin olarak getirir |

## 2. Soru Avusturya hukukuna dokunduğunda

1. Maddeyi bul: `at_search_legislation` ile **kanunun kendi kullandığı** iki ile dört Almanca kelime (RIS her kelimeyi
   arar: "Kündigungsgrund dringend benötigt Vermieter" MRG § 30'u bulur, avukatın "Eigenbedarf" kelimesi bulmaz) ya da
   `title` ile kanunun adı veya kısaltması. Sonuç `relaxed` taşıyorsa bunu söyle ya da kanunun kelimeleriyle yeniden ara.
2. Oku: `at_get_provision` ile resmî metni al; `citation`'ı tarihiyle birebir yaz.
3. İçtihat: `at_search_caselaw` (terim ve/veya `norm`), sonra `at_get_decision` ile kararın kendisi.
4. **Rechtssatz karar değildir.** OGH kayıtlarının çoğu karar dizisinden soyutlanmış ilkedir; karara atıf gerekiyorsa
   Rechtssatz'ın uygulandığı kararlardan biri `at_get_decision` ile okunur.
5. `citation` ve `ecli` alanları birebir kopyalanır; Avusturya esas numarası ya da ECLI kurulmaz.
6. Araç cevap vermezse `avusturya-hukuku-rehberi.md` web erişimi yolu denenir (atıfa `(MCP kullanılmadı)` kaydı); o da
   gelmezse şu satır aynen yazılır, metin model bilgisinden yazılmaz:
   `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.ris.bka.gv.at/`

## 3. Atıf kalıbı

```
[AT Mevzuat, {Kurztitel} {§/Art.} {no}, RIS, Fassung GG.AA.YYYY]
[AT İçtihat, {mahkeme}, {Geschäftszahl}, {ECLI}, GG.AA.YYYY]
```

## 4. Resmî kaynak (kullanıcı tarayıcıda açar)

| Kaynak | Bağlantı |
|---|---|
| RIS (Rechtsinformationssystem des Bundes) | https://www.ris.bka.gv.at/ |

---

*13.12.2026: Avusturya araçları Arthur MCP'ye döndü (T115); 10.12.2026'daki kaldırma (T105, A150) ve önceki sürüm
(v1.6.0, 30.08.2026) arşivdedir.*
