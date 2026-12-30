# Arthur MCP (`tr_`): Yargı, AYM, Uyuşmazlık ve Kurum Kararları Rehberi

> Türkiye Arthur MCP'nin içindedir: aynı connector, `tr_` öneki, kimlik doğrulama yok. Bu rehber içtihat, AYM, Uyuşmazlık Mahkemesi ve düzenleyici kurum araçlarını anlatır; mevzuat, Resmî Gazete ve `konu` süzgeci `mevzuat-mcp-rehberi.md` içindedir. Kararların bağlayıcılığı (`baglayicilik`) bölüm 10'da; mevzuatın kademesi, dayanağı ve AYM iptali `mevzuat-mcp-rehberi.md` bölüm 11'dedir.
> Araç adları ve parametreler 20.09.2026'da Türkiye backend'inin (arthur-tr-hukuk-mcp, eski adı ArthurLegalTR) 0.4.0 sürümünden ve canlı Bedesten, BTK ve GİB çağrılarından doğrulanmış, 23.09.2026'da 0.5.0'ın canlı şemasıyla yeniden karşılaştırılmıştır. `status` çıktısında `backend_status.tr.version` 0.4.0'dan küçükse bölüm 3'teki tarih düzeltmesi o uçta yoktur: tarih aralığının iki ucunu da ver. `search_bedesten_unified`, `ictihat_ara`, `semantik_ictihat_ara`, `aym_ictihat_ara` gibi öneksiz adlar bu connector'da yoktur; her araç `tr_` ile başlar.

## 0. Bağlantı

| Alan | Değer |
|------|-------|
| Endpoint | `https://arthurlegal-mcp.fly.dev/mcp` (tek uç: Türkiye ve diğer yargı çevreleri; güncel liste `status`) |
| Auth | Yok; adresi bilen herkes çağırabilir, kamuya açık kaynaklarda arar |
| Önek | `tr_` (26 araç). `status` tek çağrıda TR sürümünü, indeksini, vektör durumunu ve `konu` modelinin varlığını verir |
| Kaynak | `github.com/beerbottle90/arthurlegal-mcp/tree/master/arthur-tr-hukuk-mcp` (MIT); uç bilgisi saidsurucu/yargi-mcp ve mevzuat-mcp'den (MIT), transport yeniden yazıldı |
| İlk çağrı | Karmaşık soruda `tr_hukuk_arastirma_rehberi` (hangi soru için hangi araç); kurum filtreleri için `tr_kurum_listesi` |

## 1. Araçlar

| Araç | Ne yapar | Kritik parametreler |
|---|---|---|
| `tr_ictihat_ara` | Yargıtay, Danıştay, yerel hukuk, istinaf hukuk ve KYB kararlarında arama (Bedesten) | `query` (Bedesten diyalekti), `courts` (`YARGITAYKARARI`, `DANISTAYKARAR`, `YERELHUKUK`, `ISTINAFHUKUK`, `KYB`; varsayılan ilk ikisi), `chamber` (daire kodu), `date_from`, `date_to` (ISO; bölüm 3), `page`, `page_size` (en çok 10), `sort` (`ilgi` varsayılan: konuyla en ilgili karar önce; `yeni`: en yeni karar önce; `eski`: en eski önce; bölüm 2 madde 5) |
| `tr_ictihat_getir` | Bir kararın tam metni, sayfalı | `document_id` (aramadan), `page`, `page_chars` |
| `tr_ictihat_semantik_ara` | Keşif aracı değildir: `initial_keyword` ile ilgiye göre gelen ilk kararları (en çok 10) okuyup doğal dil sorusuna göre yeniden sıralar; okunmayan aday kalırsa yanıtta `uyari` | `query` (doğal dil cümle), `initial_keyword` (Bedesten'e gidecek 1 ile 3 terim), `courts`, `chamber`, `date_from`, `date_to`, `max_docs` (varsayılan 5; karar başına 4 saniye) |
| `tr_aym_ara` | Anayasa Mahkemesi norm denetimi veya bireysel başvuru | `query` (düz kelime), `kind` (`norm` veya `bireysel`), `page`, `page_size` |
| `tr_aym_getir` | AYM karar tam metni | `id` (aramadan, UUID), `kind`, `page` |
| `tr_uyusmazlik_ara` | Uyuşmazlık Mahkemesi kararları (adli, idari görev uyuşmazlığı) | `query`, `scope` (`All`, `EsasNo`, `KararNo`), `page` |
| `tr_uyusmazlik_getir` | Karar PDF metni | `document_url` (aramadan) |
| `tr_kurum_karari_ara` | Kurum ve kurul kararlarında arama, tek arayüz (09.12.2026'da 27 kurum, hepsi karar getirir; güncel liste `tr_kurum_listesi`) | `kurum` (zorunlu), `query`, kuruma özgü filtreler (aşağıda) |
| `tr_kurum_karari_getir` | Kurum kararı veya belgesi tam metni, sayfalı | `kurum`, `id` (aramadan), `page` |
| `tr_kurum_listesi` | Kurumlar, kapsamları, canlı veya yerel durumu, arama parametreleri | parametre yok |
| `tr_spk_bulten_icinde_ara` | Bir SPK haftalık bülteni içinde bölüm bazında arama | `bulten` (`2026/27` biçimi), `query`, `limit` |
| `tr_semantik_ara` | Yerel indekste hibrit arama (BM25, trigram, vektör): kurum kararları, SPK bültenleri, Sigorta Tahkim dergileri. Hangi kurumda metnin, hangisinde yalnız başlığın arandığı bölüm 4'te | `query`, `kurum` (daraltma), `mode` (`hybrid`, `lexical`, `semantic`, `fuzzy`), `limit`, `date_from`, `date_to` |
| `tr_belge_getir` | Yerel indeksteki belgenin tam metni | `ref` (semantik aramadan) |
| `tr_hukuk_arastirma_rehberi` | Sunucunun kendi yönlendirme kılavuzu | parametre yok; sohbette en çok bir kez |

`kurum` değerleri (06.12.2026; kaynak listesinin doğrusu her zaman `tr_kurum_listesi`, yeni kaynak oradan görünür):
* Piyasa ve düzenleyici kurumlar: `rekabet` (Rekabet Kurulu), `epdk` (EPDK Kurul kararları), `spk` (SPK haftalık bültenleri), `bddk` (BDDK Kurul kararları), `btk` (BTK Kurul kararları), `rtuk` (RTÜK Üst Kurul kararları), `reklam_kurulu` (Ticaret Bakanlığı Reklam Kurulu toplantı bültenleri), `sigorta_tahkim` (Hakem Karar Dergisi), `gib` (GİB özelgeleri).
* Haklar, meslek ve disiplin: `kvkk` (KVK Kurulu karar özetleri), `tihek` (TİHEK Kurul ve Daire kararları), `aihm_ceviri` (Türkiye hakkındaki AİHM kararlarının Adalet Bakanlığı Türkçe çevirileri), `tbb_disiplin` (TBB Disiplin Kurulu kararları), `hsk` (HSK örnek disiplin kararları ve ilke kararları), `etik_kurulu` (Kamu Görevlileri Etik Kurulu kararları).
* Yasama, seçim, denetim ve içtihadı birleştirme: `tbmm` (kanun teklifleri, komisyon raporları, kabul edilen kanunlar), `ysk` (YSK kararları ve ilke kararları), `sayistay` (Sayıştay Temyiz Kurulu kararları). İçtihadı birleştirme kararları kurum anahtarı değildir: Resmî Gazete'den canlı gelir, `tr_resmi_gazete_tara(tur="ibk", date_from, date_to)` ya da gün biliniyorsa `tr_resmi_gazete_fihrist(date, tur="ibk")`.

Bu connector'da olmayanlar ve neden: KİK Kurul kararları ve itirazen şikâyet kararları (EKAP sorguları insan doğrulaması arkasında; Arthur bunları okumaz, kullanıcı EKAP sayfasını kendi tarayıcısında açar: https://ekapv2.kik.gov.tr/sorgulamalar/kurul-kararlari; Resmî Gazete'de yayımlanan düzenleyici Kurul kararları `tr_resmi_gazete_tara(query="Kamu İhale Kurulu", date_from, date_to)` ile gelir), TÜRKPATENT (karar veritabanı yok, portal reCAPTCHA'lı), İSTAÇ (site erişilemez), KDK (kapsam dışı); Sayıştay daire ve Genel Kurul kararları (yalnız Temyiz Kurulu var); AİHM'in özgün İngilizce ve Fransızca kararları (yalnız Türkçe çeviriler var, bağlayıcı metin HUDOC'ta). Bunlar için isteğe bağlı ikinci connector TR Legal MCP (yargi-mcp-pro, OAuth) kurulmuşsa oradaki `aihm_ictihat_ara` ve `kurum_karari_ara(kurum="kik" | "kdk")` kullanılır; kurulu değilse kaynak web erişimi ile veya hiç çekilemez ve çıktıda "çekilmedi" denir. Çalışmayan kaynak çalışıyormuş gibi gösterilmez.

## 2. Arama diyalekti

1. `tr_ictihat_ara.query` Bedesten diyalektidir: çıplak kelimeler, `"tam öbek"`, `+zorunlu`, `-hariç`, büyük harf `AND`, `OR`, `NOT`; joker ve yakınlık operatörü yoktur. Kullanıcının cümlesini yapıştırma; 2 ile 5 hukuki terim çıkar ve kavramları `+` ile zorunlu kıl: `+"işe iade" +"kıdem tazminatı"`.
2. `tr_aym_ara.query` düz kelime alır; operatör yok. Her ek kelime kümeyi daraltır.
3. `tr_ictihat_semantik_ara.query` operatör almaz; hukuki fikri tek cümleyle anlat. `initial_keyword` Bedesten'e gider ve adayları belirler; anlamsal sıralama yalnız çekilen metinler üzerindedir, keşif aracı değildir. Yanıttaki `uyari` ("N adaydan yalnız ilk M karar okundu") okunmayan adayı söyler: burada sonuç çıkmaması karar olmadığını göstermez; keşif `tr_ictihat_ara` ile yapılır.
4. `tr_semantik_ara.query` doğal dil; kelime paylaşmayan belgeyi de bulur. Yanıttaki `retrieval.semantic` alanı `off` ise sonuçlar anahtar kelime eşleşmesidir; `mode="semantic"` ile tekrar dene veya eş anlamlı terim kullan.
5. Sıralama ve arama yöntemi (arthur-tr-hukuk-mcp 0.8.0). `tr_ictihat_ara` sonuçları ilgiye göre sıralar (`sort="ilgi"`, varsayılan); önceki sürümler tarihe göre sıralıyordu ve konuyu çözen eski tarihli karar ilk sayfada çıkmayabiliyordu. Güncel uygulama için aynı sorgu `sort="yeni"` ile yinelenir; yanıttaki `siralama` uygulanan sırayı, `siralama_notu` öteki sıralamayı söyler. Soru mahkemenin kendi diliyle ve en az üç farklı ifadeyle aranır; bulunan ilgili kararın kalıp cümlesi tırnak içinde yeniden aratılır. İstenen sonucu destekleyen kararla yetinilmez, aksi yöndeki karar ayrıca aranır. Tırnaklı ifadenin yanındaki işaretsiz kelimeyi Bedesten VEYA ile birleştirir; hepsi geçsin diye her terime `+` konur (yanıt bunu `onerilen_sorgu` ile önerir). `status`'ta `backend_status.tr.version` 0.8.0'dan küçükse sıralama tarihe göredir ve `sort` yalnız `desc` ya da `asc` alır.

Türkçe diyakritikler korunur; klavyesiz yazılan `aydinlatma` da `aydınlatma`yı bulur (noktasız ı genişletmesi yalnız yerel indekste).

## 3. Filtreler

Mahkeme: `courts` varsayılanı Yargıtay ve Danıştay. İstinaf için `ISTINAFHUKUK`, yerel için `YERELHUKUK`, kanun yararına bozma için `KYB` açıkça verilir. İstinaf ve yerel kapsam kısmidir; sıfır sonuç yokluğun kanıtı değildir.

Daire: `chamber` kod alır: Yargıtay hukuk `H1` ile `H23`, ceza `C1` ile `C23`, `HGK`, `CGK`, `BGK`; Danıştay `D1` ile `D17`, `IDDK`, `VDDK`, `IBK`. Tam Türkçe ad da kabul edilir. Genel kurul kararı tek daire kararından ağırdır.

Dosya numarası: ayrı `esas_no` filtresi yoktur. Numarayı yıl ile sıra numarası arasında **boşlukla**, tırnak içinde `query`'ye yaz (`"2024 4785"`) ve `courts` ile, biliniyorsa `chamber` ile daralt. Eğik çizgili biçim (`2024/4785`) Bedesten'de "Sadece harf ve rakam içeren aramalar yapılabilir" hatası verir ve sonuç dönmez. Dönen kararın esas ve karar numarasını `tr_ictihat_getir` ile açtığın metinde kontrol et; aynı sayı dizisi başka bir kararda da geçebilir.

Tarih: `date_from` ve `date_to` ISO `YYYY-MM-DD`, karar tarihine göre. Bedesten tek taraflı tarih aralığını sessizce yok sayar: 20.09.2026'da ölçüldü, `+"işe iade"` için yalnız `date_from="2025-01-01"` verildiğinde 1.048 yerine süzgeçsiz 52.993 karar dönüyordu ve hiçbir uyarı gelmiyordu. `tr_ictihat_semantik_ara` yalnız `date_from` aldığı için tarih süzgeci o araçta hiç çalışmamıştı. Sunucu 0.4.0'dan itibaren eksik ucu kendisi doldurur. Kural: tarih süzgeci kullandığında dönen kararların `karar_tarihi` alanına bak; aralık dışı karar görürsen süzgeç uygulanmamıştır, iki ucu da vererek yeniden ara ve "en güncel içtihat" sonucuna o kontrolü yapmadan varma. BTK ve GİB tarih süzgeçleri tek uçla doğru çalışır (aynı gün ölçüldü). Sayfalama `page`; `page_size` en çok 10 (Bedesten sınırı).

Hız sınırı: Bedesten IP başına 30 saniyede 10 istek kabul eder; sunucu istekleri 3,5 saniye aralıkla gönderir. Art arda 5'ten fazla arama yapma; `retry: true` gelirse birkaç saniye bekle. Karar listesi metin içermez: yorum yapmadan önce `tr_ictihat_getir` ile metni oku.

## 4. Kurum filtreleri ve yerel arşivin gerçek kapsamı

| `kurum` | Canlı arama neyi arar | Filtreler | `id` (getir) | Yerel arşivde (`tr_semantik_ara`) |
|---|---|---|---|---|
| `rekabet` | Karar PDF'lerinin metni (rekabet.gov.tr) | `query`, `decision_type` (`birlesme_devralma`, `rekabet_ihlali`, `muafiyet_menfi_tespit`, `ozellestirme`, `diger`), `decision_number`, `decision_date`, `page` | `karar_id` | kararlar; neredeyse tamamında karar metni, metni çıkmayan birkaç kararda yalnız başlık |
| `epdk` | Kurul kararları ağacında konu ve kategori satırı: elektrik, doğal gaz, petrol, LPG, denetim | `query`, `market`, `category` (`lisans`, `tarife`, `YEKDEM`), `decision_no`, `year`, `limit` | `documents[0].url` | kararlar; neredeyse tamamında tam metin, kalanında konu satırı |
| `spk` | Bülten listesi; içerik için `tr_spk_bulten_icinde_ara` | `year`, `number` | bülten no `2026/27` | 2022 ile 2026 bültenleri, bölüm bölüm, tam metin |
| `bddk` | Karar BAŞLIĞI; iki liste (RG'de yayımlanan, yayımlanmayan) | `query` (başlıkta), `list` (`rg`, `diger`), `year`, `limit` | `id` (DokumanGetir kimliği) | kararlar, tam metin |
| `kvkk` | Son sayfalardaki karar özetleri | `query`, `scan_pages` | `id` (içerik kimliği) | özetler, tam metin |
| `btk` | Karar BAŞLIĞI | `query`, `decision_no`, `decision_date`, `date_from`, `date_to`, `unit`, `page` | `pdf_url` | kararlar; neredeyse tamamında tam metin, kalanında başlık (taranmış PDF) |
| `gib` | Özelge metni (18.000'den fazla) | `query`, `ozelge_no`, `kanun_id`, `date_from`, `date_to`, `page` | `ozelge_no` | yok; yalnız canlı |
| `sigorta_tahkim` | Tek dergi sayısının metni | `query`, `issue` (sayı, varsayılan son), `limit` | `"<sayı>:<karar başlığı>"` | dergi sayıları ve kararları, tam metin |
| `tihek` | Karar başlığı ve özeti; tam metin PDF'ten | `query`, `year`, `year_from`, `year_to`, `sonuc`, `page`, `limit` | `id` | yok; yalnız canlı |
| `tbb_disiplin` | Konu, karar no ve esas no; sayfa başına 10 | `query`, `year`, `page` | `id` | yok; yalnız canlı |
| `rtuk` | Karar metni; form ilk 30 eşleşmeyi verir | `query`, `konu`, `toplanti_no`, `decision_no`, `date_from`, `date_to`, `serh`, `page`, `limit` | `id` | yok; yalnız canlı |
| `sayistay` | Temyiz Kurulu karar metni; liste tutanak numarası vermez | `query`, `daire`, `year` (hesap yılı), `dosya_no`, `tutanak_no`, `page`, `limit` | `id` | yok; yalnız canlı |
| `reklam_kurulu` | Canlı arama yok: yalnız yerel indeks (toplantı bültenleri, 2008'den beri); `query` zorunlu | `query`, `date_from`, `date_to`, `limit` | `id` | bültenler, tam metin |
| `ysk` | Karar listesi (konu, numara, özet, kavram); tam metin PDF'ten | `query`, `tur` (`ilke`), `karar_no`, `year`, `date_from`, `date_to`, `page`, `limit` | `id` | taranan kararlar |
| `etik_kurulu` | Liste (konu, anahtar kelimeler); kurulun yayımladığı seçki | `query`, `tur` (`ilke`, `ihlal`), `year`, `page`, `limit` | `id` | kararlar, tam metin |
| `hsk` | Örnek disiplin kararları ve ilke kararları; seçki, tam arşiv değil | `query`, `tur` (`ilke`, `disiplin`), `page`, `limit` | `id` | kararlar, tam metin |
| `aihm_ceviri` | Çevirinin dava adı (konu metni değil) | `query`, `year`, `date_from`, `date_to`, `page`, `limit` | `id` | çeviriler, tam metin |
| `tbmm` | Teklif, rapor (sıra sayısı) ve kabul edilen kanun | `query`, `tur` (`teklif`, `rapor`, `kanun`), `donem`, `kanun_no`, `gecmis_donem`, `page`, `limit` | `id` | yok; yalnız canlı |

Belge sayıları burada yazılmaz, çünkü her taramada artar: güncel toplam ve kurum başına sayı `status` → `local_index` (`documents`, `by_kurum`) alanındadır. Arşiv dönemsel tazelenir ve yalnız yeni kararlar eklenir; `status` çıktısındaki `local_index` güncel sayıları, son tarama tarihini (`last_crawl`) ve her kurumun son karar tarihini verir.

Bu tablonun söylediği şey: bir kararın METNİNE dair soru her kurumda aynı araçla sorulmaz.

1. BDDK ve BTK: canlı arama yalnız başlıktadır; başlıkta geçmeyen içerik arşive sorulur. Ölçüldü (20.09.2026): "idari para cezası" 419 BTK kararının metninde geçer, yalnız 9'unun başlığında geçer; "dolaylı pay sahipliği" 60 BDDK kararının metninde geçer, hiçbirinin başlığında geçmez. Bu soruları `tr_semantik_ara(kurum="btk" | "bddk", …)` ile sor. İki kurumun karar metinleri arşive 20.09.2026'da eklendi; o tarihten önce arşiv bu kurumlarda yalnız başlıkları arıyordu.
2. Rekabet: metin iki tarafta da aranır. Canlı arama (`tr_kurum_karari_ara(kurum="rekabet", query=…)`) karar PDF'inin içinde arar. Yerel arşiv de kararların metnini taşır (vektörler başlık ve metnin ilk 8.000 karakterinden): `tr_semantik_ara(kurum="rekabet")` gerekçede de arar. Arşivde çıkmayan bir sonucu "karar yok" diye kapatma; canlı aramayı da dene.
3. KVKK, SPK ve Sigorta Tahkim: başlıklar bilgi taşımaz ("KVKK Kurul Kararı <yıl/sıra>", bülten bölüm adı, K numarası); soru her zaman metne sorulur, `tr_semantik_ara` ve `tr_spk_bulten_icinde_ara` bunun içindir.
4. EPDK: `market` ve `category` en güçlü süzgeçtir; metni indekslenmemiş kararlar için `tr_kurum_karari_getir` ile belgeyi aç.
5. Kaynağa özgü statü (cevapta yerinde söylenir): GİB özelgesi bağlayıcı değildir, idarenin görüşüdür. TBMM'de kanun teklifi ve komisyon raporu yürürlükte değildir; kabul edilen kanun da Resmî Gazete'de yayımlanınca, yayım tarihinde ya da metninde belirtilen tarihte yürürlüğe girer, yürürlük yalnız Resmî Gazete'den okunur. AİHM Türkçe çevirisinin bağlayıcı metni HUDOC'taki İngilizce ya da Fransızca metindir; çeviri notu aynen verilir. İçtihadı birleştirme kararları bağlayıcıdır; dizinde olmaması kararın olmadığı demek değildir. Etik Kurulu ve HSK kararları kurumun yayımladığı seçkidir. Reklam Kurulu ve İBK yalnız yerel indekstir: en yeni bülten ya da karar indekse gecikmeli girer.
6. Kurum zaten konudur: `kurum="epdk"` enerji, `kurum="kvkk"` kişisel veri demektir. Resmî Gazete ve mevzuattaki `konu` süzgeci (enerji, rekabet, vergi, icra) kurum kararlarında yoktur ve gerekmez; ölçüldü, kurum kararı başlıklarında bu dört konunun kelimeleri kurumun kendi alanı dışında yüzde 2'nin altında geçiyor.

## 5. Tipik kullanım

İş davası içtihadı (Yargıtay 9. Hukuk Dairesi, 2023 ile 2024):

```
tr_ictihat_ara(
  query="+\"işe iade\" +\"kıdem tazminatı\"",
  courts=["YARGITAYKARARI"],
  chamber="H9",
  date_from="2023-01-01",
  date_to="2024-12-31"
)
tr_ictihat_getir(document_id="<document_id>")
```

AYM bireysel başvuru (mülkiyet hakkı, kamulaştırma):

```
tr_aym_ara(query="mülkiyet hakkı kamulaştırma", kind="bireysel")
tr_aym_getir(id="<uuid>", kind="bireysel")
```

KVKK Kurulu kararı ve Danıştay denetimi:

```
tr_kurum_karari_ara(kurum="kvkk", query="veri ihlali bildirim")
tr_semantik_ara(query="veri ihlali bildiriminin 72 saat içinde yapılmaması", kurum="kvkk", limit=5)
tr_ictihat_ara(query="+KVKK +\"idari para cezası\"", courts=["DANISTAYKARAR"], chamber="D10")
```

Rekabet Kurulu kararı (karar türü filtresiyle, PDF metninde) ve tam metin:

```
tr_kurum_karari_ara(kurum="rekabet", query="dikey entegrasyon petrol", decision_type="rekabet_ihlali")
tr_kurum_karari_getir(kurum="rekabet", id="<karar_id>", page=1)
```

BDDK ve BTK kararının içeriğine dair soru (başlıkta geçmeyen kavram; canlı arama bunu bulamaz):

```
tr_semantik_ara(query="dolaylı pay sahipliği değişikliğine izin", kurum="bddk", mode="hybrid", limit=5)
tr_semantik_ara(query="hizmet kalitesi yükümlülüğüne aykırılık nedeniyle idari para cezası", kurum="btk", mode="hybrid", limit=5)
tr_belge_getir(ref="<semantik aramadan>")
tr_kurum_karari_getir(kurum="btk", id="<pdf_url>")                   # kararın kendisi, atıf için
```

GİB özelgesi ve Danıştay vergi dairesi:

```
tr_kurum_karari_ara(kurum="gib", query="transfer fiyatlandırması ilişkili taraf", date_from="2023-01-01")
tr_kurum_karari_getir(kurum="gib", id="<ozelge_no>")
tr_ictihat_ara(query="+\"transfer fiyatlandırması\" +\"örtülü kazanç\"", courts=["DANISTAYKARAR"], chamber="D4")
```

EPDK Kurul kararı (piyasa ve kategori filtresi; ilk çağrı piyasa başına onlarca istek atar, sonra önbellek):

```
tr_kurum_karari_ara(kurum="epdk", query="lisans iptal", market="elektrik", params={"category": "lisans"})
tr_kurum_karari_getir(kurum="epdk", id="<documents[0].url>")
tr_resmi_gazete_fihrist(date="<rg_date>")
```

SPK bülteni:

```
tr_kurum_karari_ara(kurum="spk", year=2026)
tr_spk_bulten_icinde_ara(bulten="2026/27", query="halka arz")
```

Sigorta Tahkim (tek sayı canlı, arşiv semantik):

```
tr_kurum_karari_ara(kurum="sigorta_tahkim", query="kasko", issue=66)
tr_semantik_ara(query="araç hasarında sigortacının ödeme yükümlülüğü", kurum="sigorta_tahkim", mode="semantic", limit=5)
tr_kurum_karari_getir(kurum="sigorta_tahkim", id="66:<karar başlığı>")
```

Kavram araması ve doğrulama:

```
tr_ictihat_semantik_ara(query="kira sözleşmesinde ihtiyaç sebebiyle tahliyede samimiyet şartı", initial_keyword="ihtiyaç tahliye samimiyet", courts=["YARGITAYKARARI"], max_docs=5)
```

## 6. Atıf

Kararı yalnız o oturumda fiilen çektiysen etiketle; alanlar virgülle ayrılır ve araç çıktısındaki `citation` alanı birebir kullanılır:

```
[Arthur TR, Yargıtay <daire>, E. <yıl/sıra>, K. <yıl/sıra>, GG.AA.YYYY]
[Arthur TR, Danıştay <daire>, E. <yıl/sıra>, K. <yıl/sıra>, GG.AA.YYYY]
[Arthur TR, AYM, B. No: <yıl/sıra>, GG.AA.YYYY]
[Arthur TR, Rekabet Kurulu, GG.AA.YYYY tarih ve <sayı> sayılı karar]
[Arthur TR, EPDK, GG.AA.YYYY tarihli ve <sayı> sayılı Kurul Kararı (RG GG.AA.YYYY/<sayı>)]
[Arthur TR, GİB, GG.AA.YYYY tarih ve <no> sayılı özelge]
```

Araç çıktısında `source_url` varsa atıfa eklenir; yoksa URL uydurulmaz. Çekmediğin kararı çekmiş gibi gösterme; çekemiyorsan `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` yaz; bağlantı aracın `source_url`'si veya kaynağın resmî giriş sayfasıdır (ör. https://karararama.yargitay.gov.tr/, https://karararama.danistay.gov.tr/, https://kararlarbilgibankasi.anayasa.gov.tr/). Köşeli parantez içindeki yer tutucular örnektir; gerçek künye yalnız araç çıktısından alınır.

## 7. Disiplin

1. Önce kanun, sonra karar: `tr_mevzuat_ara` ile maddeyi bul, sonra o maddenin yorumunu ara. Karar bulunca atıf yaptığı maddenin güncel metnini ve geçici maddeleri kontrol et.
2. Yürürlükten kaldırma önceki içtihadı kendiliğinden geçersiz kılmaz; geçici maddelere bak. Lex mitior yalnız ceza hukuku ilkesidir (TCK m. 7).
3. `error`, `upstream_blocked` veya `unavailable` alanı taşıyan yanıt boş sonuç değildir; kaynağın erişilemediğini söyle.
4. Özelge bağlayıcı değildir, idarenin görüşüdür. Rekabet, EPDK ve BDDK kararlarının RG'de yayımlandığını `tr_resmi_gazete_fihrist` ile ve `query` kullanarak teyit et; yayım teyidinde `konu` süzgeci kullanılmaz.
5. Her araç çağrısı 100 saniyede iptal edilir ve hiçbir şey döndürmez; sorguyu dar tut, iptal olursa böl.
6. Her araştırma kanun metni (mevzuat araçları), yargı veya idari yorum (bu rehber) ve playbook üçgeninde sentezlenir.
7. Tarih süzgeci verdiysen sonucu tarihine bakarak doğrula (bölüm 3). Yerel arşivde bir kurumun yalnız başlığı varsa (bölüm 4) "arşivde bulunamadı" sonucunu metin için geçerli sayma.

## 8. Tipik başvurular

| Konu | Araç ve filtre |
|---|---|
| İş davası içtihadı (işe iade, kıdem, fazla mesai) | `tr_ictihat_ara`, `chamber` `H9` veya `H22` |
| İş kazası tazminatı ve ceza boyutu | `tr_ictihat_ara`, hukuk için `H10`, ceza için `C12`, genel kurul için `HGK` ve `CGK` |
| EPDK lisans iptali, enerji idari yargısı | `tr_kurum_karari_ara(kurum="epdk")`, sonra `tr_ictihat_ara` `courts` `DANISTAYKARAR`, `chamber` `D13` |
| SPK düzenlemesine itiraz | `tr_kurum_karari_ara(kurum="spk")` ve `tr_spk_bulten_icinde_ara`; sonra `tr_ictihat_ara` `D13` veya `D10` |
| Rekabet Kurulu kararı ve Danıştay denetimi | `tr_kurum_karari_ara(kurum="rekabet")` (PDF metninde), sonra `tr_ictihat_ara` `D13` |
| KVKK idari para cezası emsali | `tr_kurum_karari_ara(kurum="kvkk")`, arşiv için `tr_semantik_ara(kurum="kvkk")` |
| Vergi ve transfer fiyatlandırması | `tr_kurum_karari_ara(kurum="gib")`, `tr_ictihat_ara` `D3`, `D4`, `VDDK` |
| Banka ve finans kuruluşu izinleri, karar içeriği | başlık için `tr_kurum_karari_ara(kurum="bddk")`, içerik için `tr_semantik_ara(kurum="bddk")` |
| Telekomünikasyon, karar içeriği | başlık için `tr_kurum_karari_ara(kurum="btk")`, içerik için `tr_semantik_ara(kurum="btk")` |
| Sigorta tazminatı hakem kararı | `tr_kurum_karari_ara(kurum="sigorta_tahkim")` |
| Adli ve idari yargı görev uyuşmazlığı | `tr_uyusmazlik_ara` |
| ÇED ve çevre cezası | `tr_ictihat_ara`, `D14` ve `D10` |
| Bir dönemde belirli bir kanunu değiştiren düzenlemeler | `tr_mevzuat_ara(types=["KANUN"], rg_date_from=…, konu=…)`; `mevzuat-mcp-rehberi.md` bölüm 4 |
| Kamu zararı ve Sayıştay Temyiz Kurulu | `tr_kurum_karari_ara(kurum="sayistay", query=…)`, metin için `tr_kurum_karari_getir` |
| Avukatlık disiplini, reklam yasağı | `tr_kurum_karari_ara(kurum="tbb_disiplin", query=…)` |
| Yayın ihlali yaptırımı | `tr_kurum_karari_ara(kurum="rtuk", query=…)` |
| Aldatıcı reklam, haksız ticari uygulama | `tr_kurum_karari_ara(kurum="reklam_kurulu", query=…)` (yerel indeks) |
| Ayrımcılık başvurusu | `tr_kurum_karari_ara(kurum="tihek", query=…)` |
| Türkiye hakkında AİHM kararı (Türkçe) | `tr_kurum_karari_ara(kurum="aihm_ceviri", query=<dava adı>)`; bağlayıcı metin HUDOC |
| Kanun teklifinin durumu, gerekçe | `tr_kurum_karari_ara(kurum="tbmm", query=…, params={"tur": "teklif"})`; yürürlük RG'den |
| İçtihadı birleştirme kararı | `tr_resmi_gazete_tara(tur="ibk", date_from, date_to)`; gün biliniyorsa `tr_resmi_gazete_fihrist(date, tur="ibk")`; metin `tr_resmi_gazete_getir(url)` |
| İhale itirazı (KİK) | Arthur KİK kararlarını okumaz (EKAP sayfası, kullanıcının tarayıcısında); düzenleyici Kurul kararları `tr_resmi_gazete_tara(query="Kamu İhale Kurulu", date_from, date_to)`; isteğe bağlı TR Legal MCP kuruluysa oradan, aksi hâlde "çekilmedi" |

## 9. Sınırlar

1. Karar metinleri özet değildir; uzun olabilir, sayfalıdır.
2. Bazı kararlarda gizli kısımlar karartılmıştır (KVKK, AYM bireysel başvuru).
3. Yeni kararlar yayımdan sonra indekse girer; birkaç gün gecikme olabilir. Yerel arşiv dönemsel tazelenir (son tarama: `status` → `local_index.last_crawl`); Rekabet Kurumu gerekçeli kararları aylar sonra yayımladığı için en yeni Rekabet kararları arşivde de canlı listede de geç görünür.
4. Araç metni getirir; içtihat ağırlığını ve güncelliğini sen değerlendirirsin.
5. Yerel ve istinaf kapsamı bölgeye göre değişir; yokluk kanıtı değildir.
6. Yerel indeks (`tr_semantik_ara`) taranmış kadarıyla vardır ve kurumdan kuruma derinliği farklıdır (bölüm 4); kapsamı `status` söyler.
7. İçtihatta konu süzgeci yoktur. Bedesten karar listesi metin taşımaz; yerel bir modelin eleyeceği bir girdi bulunmaz. Konuya göre daraltma `chamber` ve `query` ile yapılır.

## 10. Bağlayıcılık: `baglayicilik`

Alan varsa kullanılır. Alan sunucuya yeni giriyor; yanıtta yoksa bugünkü yol sürer: bağlayıcılık mahkemeden ve karar türünden okunur (AYM kararı, Yargıtay ve Danıştay içtihadı birleştirme kararı bağlayıcı, ötekiler yol gösterici), okunamıyorsa karar metninden ve RG yayımından teyit edilmesi yazılır. Alan yokken değer tahminle yazılmaz.

İçtihat araçları (`tr_ictihat_ara`, `tr_ictihat_getir`, `tr_ictihat_semantik_ara`, önbellek araması), `tr_aym_ara`, `tr_aym_getir`, `tr_uyusmazlik_ara`, `tr_uyusmazlik_getir` ve Resmî Gazete Yargı Bölümü kalemleri her karara `baglayicilik` yazar. Değer kaynağın kendi alanlarından (mahkeme, daire, kurul; karar metninin ilk satırı; RG bölüm ve fihrist başlığı) okunur (`baglayicilik_kaynagi`).

1. "bağlayıcı": AYM kararı (Anayasa m. 153/6); Yargıtay içtihadı birleştirme kararı (2797 sayılı Kanun m. 45/5); Danıştay içtihadı birleştirme kararı (2575 sayılı Kanun m. 40/4); Uyuşmazlık Mahkemesi kararı, verildiği görev ya da hüküm uyuşmazlığında (2247 sayılı Kanun m. 28/2 ve m. 29; Anayasa m. 158/1).
2. "yol gösterici": öteki daire ve kurul kararları.
3. "belirsiz": kaynağın alanları söylemiyor; Yargıtay Büyük Genel Kurulu kararları da belirsizdir, çünkü kurul içtihadı birleştirme dışında da karar verir. BB uyarısı gelir.

Okunuş ve cevapta kullanım:

1. Bağlayıcı karar cevapta ayrıca söylenir: değer ve dayanak maddesi bir kez yazılır. Dayanak maddenin metni `baglayicilik_dayanagi`'ndadır (listede yalnız atfedilenler için `baglayicilik_dayanaklari`); liste yanıtında üç dilli değerler ve notlar başta bir kez durur.
2. Uyuşmazlık Mahkemesi kararı o uyuşmazlıkta bağlayıcıdır; `baglayicilik_notu` benzer başka işlerde yol gösterici olduğunu söyler. Cevapta ikisi birlikte yazılır: "verildiği uyuşmazlıkta bağlayıcı, benzer işlerde yol gösterici"; somut olaya etkisinin değerlendirmesi avukatındır.
3. AYM kararında kaynak sonucu veriyorsa `karar_sonucu` gelir (norm denetiminde "Esas - Ret", bireysel başvuruda "Esas (İhlal)" gibi); vermiyorsa ret kararının ve bireysel başvurunun etkisinin ayrıca değerlendirileceğini söyleyen not gelir ve cevaba girer. Bağlayıcılık sonucun kendisi değildir: ret kararı normu iptal etmez.
4. Resmî Gazete fihristindeki içtihadı birleştirme kaleminde sonuç başlıktan bilinmez; karar "içtihadı birleştirmeye yer olmadığına" da olabilir, sonuç karar metninden teyit edilir.
5. Bağlayıcı karar ilgisi düşük diye listeden düşmez: kısaltılmış, eşikle süzülmüş ya da anlamca daraltılmış listeye sonradan eklenen bağlayıcı karar `baglayici_korundu: true` taşır ve okunur.
6. "belirsiz" gelirse "bağlayıcılık: belirsiz" yazılır ve BB uyarısının kullanıcının dilindeki metni (`uyari_diller`) eklenir; karar bağlayıcı ya da yol gösterici diye tahmin edilmez.

*Son güncelleme: 28.12.2026: bölüm 10 (kararların bağlayıcılığı, `baglayicilik` alanı). Önceki: 06.12.2026: kurum kaynakları 19'a çıktı (bölüm 1 ve 4, `tr_kurum_listesi` ile canlı okundu); kaynağa özgü statü notları ve tipik başvurular eklendi. Önceki: 18.11.2026: `tr_ictihat_ara` sıralaması (`sort`: `ilgi`, `yeni`, `eski`) ve `tr_ictihat_semantik_ara`'nın `uyari` alanı arthur-tr-hukuk-mcp 0.8.0'a göre işlendi (bölüm 1 ve 2). Önceki: 23.09.2026: araç adları ve örnek çağrı parametreleri 0.5.0'ın canlı şemasıyla karşılaştırıldı, EPDK örneğinde `category` `params` içine alındı. Önceki: 20.09.2026. Araç listesi ve parametreler arthur-tr-hukuk-mcp (eski adı ArthurLegalTR) 0.4.0 kaynak kodu, 33 çevrimdışı test ve canlı Bedesten, BTK ve GİB çağrılarıyla doğrulandı.*
