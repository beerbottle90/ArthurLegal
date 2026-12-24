# Birleşik Krallık Hukuku: Arthur'un `uk_` araçları (Kullanım Rehberi)

> ✅ **24.12.2026'dan beri Arthur Birleşik Krallık kaynağını yeniden araçla okur (T112).** `uk_` önekinde 5 araç var; hepsi
> resmî kaynağı canlı sorgular, anahtar ve yerel dizin yoktur: mevzuat legislation.gov.uk, içtihat supremecourt.uk ve
> GOV.UK'deki mahkeme (tribunal) kararları. Mevzuat araçları 10.12.2026'da (T105, A150) kalkmıştı; soruyla arayıp resmî
> metni getirdikleri için döndüler, içtihat yenidir.

**Bağlantı:** Bu araçlar Arthur MCP bağlantısıyla gelir (önek `uk_`): masaüstü kurulumunda yerel `arthurlegal-yerel`
sunucusundan, model eklentisinde eklentinin kendi Arthur bağlantısından, sohbet uygulaması Projelerinde KURULUM Adım 4'teki Arthur MCP bağlayıcısından. Bu kaynak için ayrı connector eklenmez.

---

## 1. Araçlar (5)

| Araç | Ne yapar |
|---|---|
| `uk_search_legislation` | legislation.gov.uk metninde arar, sonuç madde (section) düzeyindedir. `query` kanunun kendi İngilizce kelimeleri; `act` biliniyorsa kısa ad ve yıl ("Sale of Goods Act 1979", "UK GDPR"): arama o kanunun içinde kalır |
| `uk_get_provision` | Bir maddenin resmî metni: `act` ve `provision` ("s 98", "reg 4", "art 6", "Sch 1 para 3"). `as_of` ile belirli bir gündeki metin. `amendments_not_in_text` alanı metne henüz işlenmemiş değişiklikleri sayar |
| `uk_get_contents` | Kanunun içindekiler tablosu ya da yalnız verilen kelimelerin geçtiği maddeler |
| `uk_search_caselaw` | Supreme Court, Employment Appeal Tribunal ve Upper Tribunal kararlarında arar; ilk derece (`court: "et"`, `"property"`) yalnız istenince |
| `uk_get_decision` | Kararın tam metni: tarafsız atıf ("[2015] UKSC 67", "[2024] EAT 19") ya da aramadaki `case_id`. `find` karar içinde ifade bulur, uzun karar `offset` ile sürer |

## 2. Soru Birleşik Krallık hukukuna dokunduğunda

1. **Yargı çevresini belirle.** İngiltere ve Galler, İskoçya ve Kuzey İrlanda ayrı hukuk düzenleridir; bir kanunun
   hangisinde geçerli olduğu (extent) kanundan kanuna değişir. "İngiliz hukuku" İngiltere ve Galler hukukudur.
2. **Maddeyi bul.** `uk_search_legislation` ile kanunun kullandığı kelimelerle ara ("satisfactory quality", "unfair
   dismissal"). Site eş anlamlı bilmez; kanun biliniyorsa `act` ver. `acts_not_read` dönerse okunamayan kanunu söyle.
3. **Oku.** `uk_get_provision` ile resmî metni al; cevap arama özetine değil bu metne dayanır.
4. **Güncelliği söyle.** `amendments_not_in_text` doluysa aracın UYARI satırını aynen yaz: yayımlanan metin
   yürürlükteki hukukun gerisinde olabilir. `in_force` boşsa ya da `YALNIZ_ILK_METIN` uyarısı geldiyse madde
   "yürürlükte" diye sunulmaz: sitede yalnız ilk metin vardır, sonradan değişmiş ya da kalkmış olabilir.
5. **İçtihat.** `uk_search_caselaw`, sonra `uk_get_decision` ile tam metin. Supreme Court araması karar metnini değil,
   dava adını, atfı ve konu özetini tarar: sonuç yoksa taraf adıyla ("Makdessi") ya da atıfla dene. Upper Tribunal ve
   EAT kendi altındaki mahkemeleri bağlar; Employment Tribunal ve First-tier Tribunal ilk derecedir, bağlamaz.
6. **Atıf kurulmaz.** `citation` alanı ve tarafsız atıf birebir kopyalanır; madde ya da karar numarası ezberden yazılmaz.

## 3. Arthur'un okumadığı mahkemeler

Court of Appeal, High Court, House of Lords (2009 öncesi), İskoçya ve Kuzey İrlanda mahkemeleri araçta **yoktur**.
Araç bu kararlarda resmî arama bağlantısını verir. Bu durumda:

- "Yüksek Mahkeme ve istinaf içtihadı kontrol edilmedi" de; Supreme Court sonucunu bütün İngiliz içtihadı gibi sunma.
- Aracın döndürdüğü bağlantıyla şu satırı yaz: `UYARI: veri çekilemedi, teyidiniz gerekli: <aracın bağlantısı>`
- Kararın metnini kullanıcıdan iste; analizi yalnız verilen metne dayandır, karar künyesini hafızadan yazma.

## 4. Atıf kalıbı

```
[UK Mevzuat, {kanun ve yıl} {madde}, legislation.gov.uk, metin tarihi GG.AA.YYYY]
[UK İçtihat, {dava adı}, {tarafsız atıf}, {mahkeme}, GG.AA.YYYY]
```

Mevzuat ve kararlar Open Government Licence v3.0 ile yayımlanır; kaynak ve bağlantı yazılır.

## 5. Resmî kaynaklar (kullanıcı tarayıcıda açar)

| Kaynak | Bağlantı |
|---|---|
| legislation.gov.uk (mevzuat) | https://www.legislation.gov.uk/ |
| UK Supreme Court | https://www.supremecourt.uk/cases |
| GOV.UK, Employment Appeal Tribunal kararları | https://www.gov.uk/employment-appeal-tribunal-decisions |
| Find Case Law (bütün mahkemeler; yalnız kullanıcı açar) | https://caselaw.nationalarchives.gov.uk/ |

Metin gelmezse, metin model bilgisinden yazılmaz:
`UYARI: veri çekilemedi, teyidiniz gerekli: https://www.legislation.gov.uk/`
`UYARI: veri çekilemedi, teyidiniz gerekli: https://www.supremecourt.uk/cases`

---

*24.12.2026: Birleşik Krallık araçları Arthur MCP'ye döndü, içtihat eklendi (T112); 10.12.2026'daki kaldırma (T105, A150)
ve önceki sürüm arşivdedir.*
