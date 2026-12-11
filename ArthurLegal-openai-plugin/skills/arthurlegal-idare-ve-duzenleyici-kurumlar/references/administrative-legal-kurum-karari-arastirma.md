# administrative-legal-kurum-karari-arastirma

Kurum ve kurul kararı araştırması: Arthur'daki bütün kurum ve kurulların kararlarını bulur, metnini okur, künyesini ve resmî sayfasını verir. Kaynaklar: Rekabet Kurumu, EPDK, SPK bültenleri, BDDK (Kurul kararları, genelge, rehber, Tekdüzen Hesap Planı, taslak ve mülga belgeler), KVKK, BTK, GİB özelgeleri, Sigorta Tahkim Komisyonu, TİHEK, TBB Disiplin Kurulu, RTÜK, Sayıştay Temyiz Kurulu, Reklam Kurulu, Yüksek Seçim Kurulu, Kamu Görevlileri Etik Kurulu, Hâkimler ve Savcılar Kurulu, AİHM kararlarının Türkçe çevirileri, TBMM (kanun teklifleri, komisyon raporları, kabul edilen kanunlar) ve Yargıtay ile Danıştay içtihadı birleştirme kararları. "Son 5 EPDK kurul kararı", "Sayıştay Temyiz Kurulu kamu zararı kararı", "TBB disiplin reklam yasağı", "son 3 RTÜK üst kurul kararı" gibi isteklerde kullan. Kaynak listesini sunucudan okur; sunucuya yeni eklenen kurumu da kapsar.

# Kurum ve Kurul Kararı Araştırması

## Ne zaman

Kullanıcı bir kurumun ya da kurulun kararlarını istiyor: belirli bir karar, bir konudaki kararlar, son kararlar ya da bir dönemin kararları. Bu akış değildir:
- Mevzuat sorusu ("KVKK m. 5", "6446 sayılı Kanun", "haksız rekabet"): `../arthurlegal/references/mevzuat-mcp-rehberi.md`.
- Mahkeme içtihadı (Yargıtay, Danıştay, AYM, Uyuşmazlık Mahkemesi): `../arthurlegal/references/yargi-mcp-rehberi.md` bölüm 1 ile 3.
- Bir kararı dava konusu yapmak: bu akıştan sonra gelir (Devir).

Araçlar ve kuruma özgü parametreler: `../arthurlegal/references/yargi-mcp-rehberi.md` bölüm 1 ve 4. GİB özelgesi talebi ve okunuşu: `../arthurlegal/references/gib-ozelge-rehberi.md`.

## Adım 1: Kaynak listesini oku

`tr_kurum_listesi` ile kaynakları oku (sohbette bir kez yeter). Her kaynakta `key`, `label`, `tur` (canlı; canlı ve yerel indeks; yalnız yerel indeks), `homepage`, `notes` ve `search_params` vardır. Liste rehberdeki tablodan yenidir: sunucuya yeni eklenen kaynak buradan görünür ve aynı akışla aranır.

Kullanıcının sözünü bu listedeki bir `key`'e eşle. Listede olmayan kurum için arama ya da sonuç uydurma; şunu söyle: "Bu kurumun kararları Arthur araçlarında yok." Sonra seçenek sun: kullanıcı kararı ya da bağlantıyı verir, ya da web araması yapılır (sonuçlar `[web araması, doğrula]` etiketi taşır ve kurumun sitesinden kontrol edilmeden kullanılmaz). Bağlantı uydurma.

## Adım 2: Netleştir

Gereken dört şey: kurum, konu, dönem, kaç karar. Kurum belli değilse ("kurul kararları") ya da iki kaynağa eşlenebiliyorsa tek soru sor, en çok üç seçenek, önerilen başta (ör. "TBB" için TBB Disiplin Kurulu). Konu, dönem ve sayı söylenmediyse sorma: varsayılan en yeni 10 karar, konusuz. İstisna: yalnız yerel indeksle aranan kaynak (`tur` "yerel indeks"; bugün Reklam Kurulu ve İBK) konusuz liste vermez, `query` zorunludur; konu sor.

## Adım 3: Ara

```
tr_kurum_karari_ara(kurum="<key>", query="<konu>", params={...})
```
- Yalnız o kaynağın `search_params` listesindeki parametreleri gönder. Yıl: listede `year` varsa o (Sayıştay'da `year` hesap yılıdır, karar yılı değil), yoksa `date_from` ve `date_to`. Sayı: `limit`, yoksa `page_size`; ikisi de yoksa `page` ile sayfa sayfa (sayfa başına çoğunlukla 10, en çok 5 sayfa).
- Kayıt türü olan kaynakta (`tur` parametresi: YSK `ilke`; Etik Kurulu `ilke`, `ihlal`; HSK `ilke`, `disiplin`; TBMM `teklif`, `rapor`, `kanun`) kullanıcının dediği türü gönder.
- Çok kelimeli ifadeyi tırnakla (Rekabet). EPDK'da `market` ve `category` en güçlü süzgeçtir. SPK'da önce bülten (`year`), sonra `tr_spk_bulten_icinde_ara`.
- Konu canlı listede çıkmazsa ve kaynakta yerel indeks varsa: `tr_semantik_ara(kurum="<key>", query="<konu>")`. Bu sonuç ilgiye göre sıralıdır; bunu söyle.
- Kanca sınırları: istekler tek tek, aralarında en az 2 saniye; aynı kaynakta art arda iki hata alırsan dur ve UYARI yaz. Toplu tarama, dizin indirme, robots ya da güvenlik duvarını aşma yok; yalnız istenen karar ve liste.

## Adım 4: Metni oku

Liste satırı karar değildir. Yorumdan ve alıntıdan önce `tr_kurum_karari_getir(kurum="<key>", id="<aramadan gelen id>")` ile metni oku; uzun metin sayfalıdır. Karar bir kanun ya da yönetmelik hükmüne dayanıyorsa o hükmü `tr_mevzuat_madde_getir` ile oku ve kararla birlikte göster: önce üst norm, sonra karar.

## Adım 5: Kaynağa özgü notlar (cevapta yerinde)

- GİB özelgesi bağlayıcı değildir; idarenin görüşüdür.
- TBMM: kanun teklifi ve komisyon raporu yürürlükte değildir. Kabul edilen kanun Resmî Gazete'de yayımlanınca, yayım tarihinde ya da metninde belirtilen tarihte yürürlüğe girer; yürürlük yalnız Resmî Gazete'den okunur (`tr_resmi_gazete_fihrist` ile künyeyi teyit et, yürürlük maddesini metinden oku). Teklif tarihi ya da kabul tarihi yürürlük tarihi değildir.
- AİHM Türkçe çevirisi Adalet Bakanlığınındır; bağlayıcı metin HUDOC'taki İngilizce ya da Fransızca metindir. Belgenin kendi çeviri notunu aynen ver; HUDOC bağlantısını yalnız araç verdiyse yaz. Arama dava adında yapılır, konu metninde değil.
- İçtihadı birleştirme kararları bağlayıcıdır (dayanak maddesini yazacaksan metni `tr_mevzuat_madde_getir` ile oku). İBK bir kurum anahtarı değildir: Resmî Gazete'den `tr_resmi_gazete_tara(tur="ibk", date_from=..., date_to=...)` ile canlı bak (en çok 60 gün, gün başına bir istek); gün biliniyorsa `tr_resmi_gazete_fihrist(date=..., tur="ibk")`. Okunamayan gün varsa sonuç o günler için eksiktir; "yayımlanmamış" deme.
- Reklam Kurulu: yalnız yerel indeks (toplantı bültenleri); en yeni bülten gecikmeli girer.
- Sayıştay: yalnız Temyiz Kurulu kararları; daire ve Genel Kurul kararları bu araçta yok.
- Etik Kurulu ve HSK: kurumun yayımladığı seçki, tam arşiv değil.
- Kaynağın `notes` alanındaki öteki uyarılar da cevaba girer.

## Adım 6: Sıra

Kaynağın döndürdüğü sırayı koru. "Son" ya da "en yeni" istendiyse tarihe göre sırala; tarihi olmayan kaydı ayrıca söyle. Kaynak ilgiye göre sıralamıyorsa "en ilgili" deme; sıralama uydurma.

## Çıktı

Her karar için:
- **Kurum** · **başlık ya da konu**
- Karar no (TBMM'de esas no), karar tarihi; varsa toplantı, daire, sonuç ya da ceza
- Künye: araçtan dönen `citation` birebir
- Bağlantı: araçtan dönen `url` ya da `source_url`; yoksa kaynağın `homepage`'i
- Kaynağa özgü not (Adım 5)
- Kaynak etiketi: `[Arthur TR: tr_kurum_karari_ara:<key>, GG.AA.YYYY]`

Veri çekilemezse (hata, `unavailable`, `error_code`): `UYARI: veri çekilemedi, teyidiniz gerekli: <kaynağın homepage'i>`. Boş sonuç "karar yok" değildir: "bu araçta bu sorguyla sonuç gelmedi" yaz.

**Atıfları doğrula.** Künyeler araçtan birebir alındı; bir karara dayanmadan önce kurumun sitesinden ya da Resmî Gazete'den doğruluğunu ve güncel durumunu kontrol et.

## Devir

- Kararı dava konusu yapmak: ``administrative-legal-idari-dava-prep` iş akışı (`arthurlegal-idare-ve-duzenleyici-kurumlar` becerisi, `../arthurlegal-idare-ve-duzenleyici-kurumlar/references/administrative-legal-idari-dava-prep.md`)`; idari para cezası: ``administrative-legal-idari-para-cezasi-itiraz` iş akışı (`arthurlegal-idare-ve-duzenleyici-kurumlar` becerisi, `../arthurlegal-idare-ve-duzenleyici-kurumlar/references/administrative-legal-idari-para-cezasi-itiraz.md`)`; Rekabet Kurulu kararı: ``administrative-legal-rekabet-kurulu-itiraz` iş akışı (`arthurlegal-idare-ve-duzenleyici-kurumlar` becerisi, `../arthurlegal-idare-ve-duzenleyici-kurumlar/references/administrative-legal-rekabet-kurulu-itiraz.md`)`.
- EPDK'ya karar öncesi görüş: ``administrative-legal-epdk-proaktif-gorus` iş akışı (`arthurlegal-idare-ve-duzenleyici-kurumlar` becerisi, `../arthurlegal-idare-ve-duzenleyici-kurumlar/references/administrative-legal-epdk-proaktif-gorus.md`)`.
- Düzenli izleme ve haftalık süzgeç: ``regulatory-legal-reg-feed-watcher` iş akışı (`arthurlegal-idare-ve-duzenleyici-kurumlar` becerisi, `../arthurlegal-idare-ve-duzenleyici-kurumlar/references/regulatory-legal-reg-feed-watcher.md`)`.

## Bu akış ne yapmaz

- Kurum sitesinden toplu indirme ya da otomatik toplama yapmaz; kullanıcının istediği kararı amaçla okur.
- Kararın hukuki sonucunu kesin hüküm olarak vermez; değerlendirme avukatındır.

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
> **Gizlilik:** doktrin ve emsal sozlesme aramalari (Arthur'da araci yok; web erişimi: DOAJ, Crossref, OpenAlex, api.resourcecontracts.org) kamuya acik kaynaklara gider; gizli taslak, muzakere
> pozisyonu veya kisisel veri **gonderilmez**.

| Ihtiyac | Kaynak skill |
|---|---|
| idare hukuku ogretisi — DergiPark *Idare Hukuku ve Ilimleri* dergisi router tarafindan secilir; **ikincil** | ``legal-research-karsilastirmali-doktrin` iş akışı (`arthurlegal-arastirma-ve-atif` becerisi, `../arthurlegal-arastirma-ve-atif/references/legal-research-karsilastirmali-doktrin.md`)` |

Rehberler: `../arthurlegal/references/eqanun-mcp-rehberi.md` · `../arthurlegal/references/lex-scholar-rehberi.md` · `../arthurlegal/references/resourcecontracts-rehberi.md` · `../arthurlegal/references/karsilastirmali-hukuk-rehberi.md`
