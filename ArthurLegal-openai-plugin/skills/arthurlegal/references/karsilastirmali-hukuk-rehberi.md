# Karşılaştırmalı / Sınır-Ötesi Hukuk — Bağlayıcı Rehber

> Bu rehber, v1.6.0 ile eklenen üç yeni connector'ı (UK Legislation, US
> Legislation/GovInfo, CourtListener) ne zaman ve nasıl kullanacağını yönetir.
> **Bağlayıcıdır** — sınır-ötesi bir soruda hangi kaynağa gidileceğini ve birincil
> yargı çevresinin nasıl korunacağını bu rehber belirler.

---

## ⚙️ Connector Sağlık Durumu & Fallback (son canlı test: 2026-06-28)

API/web erişimi jurisdiction connector'larının test sonuçları ve birincil erişilemediğinde kullanılacak **çalışan alternatifler**:

| Jurisdiction | Birincil | Durum | Çalışan alternatif / yöntem |
|---|---|---|---|
| 🇬🇧 UK | Arthur'da araç yok (10.12.2026): **legislation.gov.uk web erişimi** (`uk-legislation-rehberi.md`) | ✅ | metin gelmezse UYARI: https://www.legislation.gov.uk/ |
| 🇺🇸 US mevzuat | **Arthur MCP `us_`** (Federal Register, United States Code tam metni; 09.12.2026); CFR anahtarsız GovInfo bağlantı servisi web erişimi (yıllık baskı) | ✅ | api.govinfo.gov (FR ve USC için API anahtarı); **Cornell LII** `law.cornell.edu/uscode` |
| 🇺🇸 US içtihat | courtlistener.com/api | ✅ | — |
| 🇪🇺 AB | Arthur'da araç yok (10.12.2026): **CELLAR üç adımı** web erişimi (`eurlex-cellar-rehberi.md`) | ✅ | eur-lex `legal-content` yolları web erişimi'te metin döndürmez; metin gelmezse UYARI: https://eur-lex.europa.eu/ |
| 🇪🇺 ECHR | hudoc.echr.coe.int | ⚠️ JS SPA | Query API `hudoc.echr.coe.int/app/query/results` (özel sözdizimi); düz web erişimi çalışmaz |
| 🇩🇪 DE | **Arthur MCP `de_`** (yalnız içtihat: NeuRIS federal mahkemeler, Open Legal Data eyalet mahkemeleri); kanun maddesi için önce **gesetze-im-internet.de** web erişimi | ✅ (aralıklı) | gesetze-im-internet.de bağlanmazsa **dejure.org** zorunlu yedek, atıfta dejure; ikisi de gelmezse UYARI (`germany-legislation-rehberi.md`) |
| 🇫🇷 FR | **Arthur MCP `fr_`** (`fr_get_article`, `fr_search_codes`, Anayasa Konseyi; adli yargı içtihadı için araç yok, 09.12.2026) | ✅ | legifrance.gouv.fr (web erişimi yedeği); Cour de cassation için Judilibre arama sayfası, Danıştay için ArianeWeb bağlantısı |
| 🇮🇹 IT | **Arthur MCP `it_`** (`it_search_articles` madde araması, `it_get_article` tam metin; Normattiva açık verisi, 09.12.2026) | ✅ | normattiva.it bağlantısı; içtihat yalnız bağlantı (`italy-legislation-rehberi.md`) |
| 🇨🇭 CH | **Arthur MCP `ch_`** (Fedlex resmî madde metni, bugün yürürlükteki sürüm; madde metninde ve kararlarda arama OpenCaseLaw açık verisinden, 13.12.2026, T115) | ✅ | OpenCaseLaw.ch ve fedlex-connector MCP (isteğe bağlı ek kaynak, `switzerland-caselaw-rehberi.md`); metin gelmezse UYARI: https://www.fedlex.admin.ch/ |
| 🇦🇹 AT | **Arthur MCP `at_`** (RIS mevzuatı ve içtihadı, bugün yürürlükteki sürüm, resmî madde metni, esas numarasıyla karar; 13.12.2026, T115) | ✅ | RIS OGD API web erişimi (`avusturya-hukuku-rehberi.md`); metin gelmezse UYARI: https://www.ris.bka.gv.at/ |
| 🇳🇱 NL | **Arthur MCP `nl_`** (wetten.overheid.nl metin araması ve Basiswettenbestand resmî madde metni; rechtspraak.nl tam metin içtihat araması, ECLI ile karar; 13.12.2026, T115) | ✅ | açık API web erişimi (`hollanda-hukuku-rehberi.md`); metin gelmezse UYARI: https://wetten.overheid.nl/ ya da https://uitspraken.rechtspraak.nl/ |
| 🇯🇵 JP | Arthur'da araç yok (10.12.2026): **laws.e-gov.go.jp/api** web erişimi (`japan-legislation-rehberi.md`) | ✅ | metin gelmezse UYARI: https://laws.e-gov.go.jp/ |
| 🇷🇺 RU | pravo.gov.ru | ❌ ECONNREFUSED | **consultant.ru** `consultant.ru/document/...` (✅) |
| 🇦🇿 AZ | Arthur'da araç yok (10.12.2026): **e-qanun.az web erişimi** (`azerbaycan-hukuk-rehberi.md`) | ✅ (statü doğrulanmaz) | metin gelmezse UYARI: https://e-qanun.az/ |
| 🇨🇳 CN | HuggingFace dataset | ⚠️ gated/401 | **flk.npc.gov.cn** (resmî DB) / **gov.cn** (✅) |
| 🇷🇸 SR | paragraf.rs | ✅ | — |
| 🇹🇷 KAP | kap.org.tr | ✅ | — |
| 🇹🇷 e-şirket | e-sirket.mkk.com.tr | ⚠️ JS SPA | Halka açıklar → KAP; tescil → ticaretsicil.gov.tr |

> **Toplam 16 connector** (MCP'ler hariç): 9 ✅ sağlıklı · 5 ⚠️ kısıtlı/alternatifli · 2 ❌ (alternatif bulundu).
> ❌/⚠️ işaretliler bu test ortamına özgü olabilir (IP/geo/JS); kritik kullanımda yeniden doğrula.

### MCP sunucuları (web erişimi değil — ayrı connector)

| MCP | Endpoint | Auth | Rol | Rehber |
|---|---|---|---|---|
| **Arthur MCP (`tr_`)** | `arthurlegal-mcp.fly.dev/mcp` | Yok | TR mevzuat + yargı — **BİRİNCİL** | `mevzuat-mcp-rehberi.md`, `yargi-mcp-rehberi.md` |
| **OpenCaseLaw.ch** | `mcp.opencaselaw.ch/sse` | Yok | CH içtihat ve Fedlex: isteğe bağlı ek kaynak (CH için birincil yol Arthur MCP `ch_`) | `switzerland-caselaw-rehberi.md` |
| **Arthur MCP** | `arthurlegal-mcp.fly.dev/mcp` | Yok | Türkiye dışındaki yargı çevreleri aynı uçta (güncel liste `status`): Almanya içtihadı, Fransa, İtalya, İsviçre, Avusturya, Hollanda ve ABD federal mevzuatı, AİHM. AZ, ES, FI, UK, AB, JP, PL, CZ, KZ, IL araçları 09 ve 10.12.2026'da (A137, A150, A151); İrlanda, Alman mevzuatı, hukuk doktrini, imzalı sözleşme emsali ve LEI araçları 11.12.2026'da (A171), Bundestag belgeleri 15.12.2026'da kaldırıldı: o konularda ilgili web erişimi rehberi. CH, AT ve NL araçları 13.12.2026'da (T115) döndü | `de-eli-mcp-rehberi.md`, `france-legislation-rehberi.md`, `italy-legislation-rehberi.md`, `switzerland-caselaw-rehberi.md`, `at-ris-mcp-rehberi.md`, `nl-rechtspraak-mcp-rehberi.md`, `us-legislation-rehberi.md (bu eklentide yok: kullanıcı API anahtarı ister)`; web erişimi: `germany-legislation-rehberi.md`, `irlanda-hukuku-rehberi.md`, `gleif-rehberi.md`, `lex-scholar-rehberi.md`, `resourcecontracts-rehberi.md` |

> **Arthur MCP auth'suzdur** — adresi bilen herkes tüm araçları çağırabilir;
> müvekkil adı veya gizli taslak gönderme. Araç adları yargı çevresi önekli
> (`tr_` `de_` `fr_` `it_` `ch_` `at_` `nl_` `us_` `echr_` `tkgm_` `hesap_`);
> `status` aracı her yargı çevresinin indeks kapsamını verir. Bağlantı koparsa
> ilgili rehberin yedek yoluna düş.
>
> ⚠️ **Aynı ortamda iki connector aynı araç adını taşımamalı.** Bir literatür
> sunucusuyla yaşanan `search_articles` çakışması istemcinin şemaları
> karıştırıp `search_articles_2` üretmesine ve çağrıların 400 ile düşmesine yol
> açtı. Arthur'un araçları bu yüzden önekli ve
> ayrıştırılmış adlar taşır. Yeni bir connector eklerken araç adlarını mevcut
> connector'larla karşılaştır.

---

## ⏱️ 100 saniye kuralı — her araç çağrısı için bağlayıcı

Platform her araç çağrısını **100 saniyede iptal eder** ve iptal edilen çağrı
**hiçbir şey döndürmez** — kısmî sonuç bile gelmez. Bu, kapsamı doğrudan etkiler:

- **Sorguyu dar tut:** tek yargı çevresi veya tek mesele; makul `limit`;
  tam metni `offset` / sayfa penceresiyle al.
- Tek bir çağrıdan aynı anda "kanunu bul + öncü kararları özetle + resmî
  URL'leri topla" **isteme**.
- İptal olursa **aynı sorguyu tekrarlama** — böl, ve **hangi kısmın
  kapsanmadığını söyle**. Müvekkile giden bir çıktıda kısmi araştırmayı tam
  gibi sunmak, meslekî sorumluluk doğurur.

**Açık API > genel web arama.** Akademik ve karşılaştırmalı hukuk literatürü için Arthur'da
11.12.2026'dan beri araç yok (A171); DOAJ ve Crossref gibi açık API'ler web erişimi ile doğrudan
sorgulanır (`lex-scholar-rehberi.md`) ve genel web arama sohbetinden çok daha hızlı döner. Genel web
arama sayfaları gezer ve bu limite rutin olarak takılır (25.07.2026 ölçümünde aynı karşılaştırmalı
soru web aramasında iki kez 100 saniyede iptal edildi). Genel web aramasına yalnız hiçbir açık API o
kaynağı kapsamıyorsa git.

**Kaynakların NE TUTMADIĞINI bil.** Literatür uçları hukuk *hakkında* literatür
döndürür — kanunun veya kararın **resmî metnini değil**. Güney Afrika
ve pek çok yabancı birincil kaynak için connector **yoktur** (Almanya'da mevzuat için de araç
yok, 11.12.2026; yol `germany-legislation-rehberi.md`); bu durumda
"resmî metin çekilmedi" de ve literatürü **şerh/yorum** olarak atıfla — resmî
kaynağa bakılmış gibi **ima etme**.

---

## 1. Temel ilke — birincil yargı çevresi Türkiye

[Müvekkil] paketinin **birincil yargı çevresi Türkiye Cumhuriyeti'dir.**
Yeni connector'lar bunu değiştirmez; yalnızca **yabancı hukuk temas eden işlerde**
yardımcı kaynaktır.

- ABD doktrinini (work-product, attorney-client privilege, discovery) Türk
  hukukuna **uygulamadan önce karşılığını kontrol et** — çoğunlukla yoktur veya
  farklıdır. "Privilege" yerine Avukatlık K. m. 36 + TBK m. 396 + TTK m. 55 ticari
  sır rejimi geçerlidir.
- İngiliz/ABD içtihatı bir Türk mahkemesi önündeki uyuşmazlıkta **bağlayıcı
  değildir.** En fazla mukayeseli yorum / ikna edici değerdir.
- **Asla** yabancı hukukun kuralını Türk olgusuna sessizce uygulama. Yargı
  çevresi farkını açıkça belirt ve flag et.

---

## 2. Hangi soruda hangi kaynak — yönlendirme tablosu

| Soru / bağlam | Birincil kaynak | Connector |
|---|---|---|
| Türk kanunu, yönetmeliği, CB kararnamesi | Arthur MCP (`tr_`) (mevzuat) | `mevzuat-mcp-rehberi.md` |
| Türk/idari yargı kararı, Kurul kararı | Arthur MCP (`tr_`) (yargı) | `yargi-mcp-rehberi.md` |
| İngiliz hukuku statüsü (governing law = English law) | Arthur'da araç yok: legislation.gov.uk web erişimi | `uk-legislation-rehberi.md` |
| ABD federal statüsü/yönetmeliği (US/NY hukuku) | Arthur MCP `us_` (Federal Register, USC tam metni); CFR anahtarsız GovInfo bağlantı servisi web erişimi | `us-legislation-rehberi.md (bu eklentide yok: kullanıcı API anahtarı ister)` |
| ABD mahkeme kararı / içtihat | CourtListener MCP (`search`, `analyze_citations`) | `courtlistener-rehberi.md` |
| Yaptırım taraması | Resmî listeler (OFAC SDN, AB, UK OFSI, BM) web erişimi | `yaptirim-tarama-rehberi.md` |
| Azerbaycan mevzuatı (statü doğrulanmaz) | Arthur'da araç yok: e-qanun.az web erişimi | `azerbaycan-hukuk-rehberi.md` |
| Yabancı ve karşılaştırmalı akademik doktrin | Arthur'da araç yok: DOAJ, Crossref web erişimi | `lex-scholar-rehberi.md` |
| Türk akademik doktrini (DergiPark) | Arthur'da araç yok: kullanıcının verdiği makale sayfası web erişimi, DOAJ | `lex-scholar-rehberi.md` |
| İmzalı PSA ve JOA emsali, kloz karşılaştırması | Arthur'da araç yok: api.resourcecontracts.org web erişimi | `resourcecontracts-rehberi.md` |
| ABD eyalet hukuku (Delaware, California vb.) | Web search + `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` | — (connector yok) |
| AB mevzuatı ve içtihadı (CJEU, Genel Mahkeme) | Arthur'da araç yok: CELLAR üç adımı (web erişimi) | `eurlex-cellar-rehberi.md`, `eu-legislation-rehberi.md` |
| İngiliz içtihadı | Web search / BAILII + `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` | — (connector yok) |

**Önce TR.** Bir sorunun Türk hukuku ayağı varsa önce Arthur MCP (`tr_`)'ye git;
yabancı kaynak ek katmandır.

**Kaynak hiyerarşisi — çelişki hâlinde:**
**birincil (mevzuat/içtihat) > emsal sözleşme > doktrin.**
Doktrin veya bir emsal kloz, mevzuatla çelişiyorsa **birincil kaynak üstündür**;
çelişkiyi raporla, doktrin lehine sessizce çözme. Bir emsal sözleşmedeki şart
**bir tarafın müzakere sonucudur**, hukukun emri değil.

**Birden çok araç uygunsa**, açıklaması en net olan **en dar** aracı seç.

---

## 3. Governing-law / uygulanacak hukuk klozu incelemesi

Bir sözleşmenin **uygulanacak hukuk** (governing law) ve **yetki/tahkim** klozu
şu adımlarla incelenir (bkz. `commercial-legal:governing-law-review` skill):

1. **Klozu tespit et.** Uygulanacak hukuk ne? Yetkili mahkeme/tahkim nerede?
2. **[Müvekkil]-default ile karşılaştır.** [Müvekkil] uluslararası sözleşmelerinde
   yaygın tercih: İngiliz hukuku + Londra tahkimi (LCIA/ICC) **veya** Türk hukuku
   + ISTAC. Counterparty'nin tek taraflı dayattığı asimetrik venue 🟠/🔴.
3. **İcra-edilebilirliği çapraz-kontrol et:**
   - Uygulanacak hukuk **İngiliz hukuku** → ilgili statüyü `legislation.gov.uk`'ten
     çek (örn. UCTA 1977, Consumer Rights Act 2015, Arbitration Act 1996).
   - Uygulanacak hukuk **ABD/NY hukuku** → statü için Arthur MCP `us_` (yedek GovInfo), içtihat için
     CourtListener (citation verification ile).
   - Uygulanacak hukuk **Türk hukuku** → Arthur MCP (`tr_`) (TBK/TTK).
4. **Türkiye'de icra ayağı:** Karar/hüküm Türkiye'de icra edilecekse, yabancı
   mahkeme kararı **tanıma-tenfiz** (aşağıda) veya yabancı hakem kararı NY
   Konvansiyonu rejimine tabidir. Bunu mutlaka not et.
5. **Çekemediğin yabancı hukuku** `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` etiketle;
   gerekirse dış yabancı-hukuk uzmanı (İngiliz solicitor / ABD attorney) öner.

---

## 4. Yabancı mahkeme kararının Türkiye'de tanınması ve tenfizi

Yabancı bir **mahkeme kararı** Türkiye'de hüküm doğuracaksa
**5718 sayılı MÖHUK** (Milletlerarası Özel Hukuk ve Usul Hukuku Kanunu)
uygulanır:

- **Tenfiz** (kararın icra edilebilmesi) — MÖHUK m. 50 vd. Yetkili: asliye
  hukuk mahkemesi.
- **Tanıma** (kararın kesin delil/kesin hüküm etkisi) — MÖHUK m. 58 vd.
- Şartlar: mütekabiliyet, kamu düzenine aykırı olmama, savunma hakkı, münhasır
  yetki ihlali olmaması.

Yabancı bir **hakem kararı** (arbitral award) Türkiye'de tenfiz edilecekse:
**1958 New York Konvansiyonu** (Türkiye 1992'den beri taraf) + MÖHUK m. 60 vd.
Detay ve klöz örnekleri: **`istac-rehberi.md`**.

⚠️ governing-law İngiliz/ABD hukuku olsa bile, **Türkiye'de icra** her zaman bu
tanıma-tenfiz süzgecinden geçer. Bir sözleşme analizinde "İngiliz hukuku + Londra
tahkimi" görüldüğünde, Türkiye'de icra ayağını `[review]` ile flag et.

---

## 5. Yabancı hukukun Türk mahkemesinde uygulanması

Türk mahkemesi, MÖHUK bağlama kurallarına göre **yabancı hukuku** uygulamak
zorunda kalabilir (MÖHUK m. 2). Bu durumda yabancı hukukun içeriği connector'larla
araştırılabilir — ama:

- Sonuç **taslaktır**; yabancı hukukun kesin yorumu için o ülke uzmanı gerekir.
- Connector'dan çekilen statü/karar metnini `[UK/US Legislation]` / `[CourtListener]`
  etiketle; çekilmediyse `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>`.

---

## 6. Atıf etiketleri — özet

| Kaynak | Etiket |
|---|---|
| Türk mevzuatı | `[Arthur TR — GG.AA.YYYY]` |
| Türk/idari yargı | `[Arthur TR — kurum — Esas/Karar — GG.AA.YYYY]` |
| İngiliz mevzuatı | `[UK Legislation — <tür yıl> s.<madde> — GG.AA.YYYY]` |
| ABD mevzuatı | `[US Legislation — GovInfo — <atıf> — GG.AA.YYYY]` |
| ABD içtihatı | `[CourtListener — <mahkeme> — <citation> — GG.AA.YYYY]` |
| Yaptırım taraması | `[Yaptırım listesi — <OFAC SDN / AB / UK OFSI / BM> — <eşleşme yok / kayıt no> — GG.AA.YYYY]` |
| AZ mevzuatı | `[AZ Mevzuat — e-qanun.az — <belge> — id:<id> — statü doğrulanmadı — GG.AA.YYYY] (MCP kullanılmadı)` |
| Akademik doktrin | `[<indeks>, <yazar, başlık, dergi, yıl>] doi:<...> (MCP kullanılmadı)`; **ikincil** olarak işaretle |
| Sözleşme emsali | `[ResourceContracts.org — <sözleşme adı> — id <id>] (MCP kullanılmadı)` + `source_url` (CC BY-SA 4.0) |
| Çekilmeyen / model bilgisi | `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` |

**Asla** çekmediğin bir kaynağa atıf yapmış gibi davranma. Connector erişilemezse
ilgili rehberin "Yedek kaynaklar" bölümüne düş ve kesintiyi kullanıcıya bildir.

---

## 7. Severity — sınır-ötesi tetikleyiciler

- 🔴 **Bloklayıcı** — yaptırım rejimi (OFAC/AB/UK) eşleşmesi; Türkiye'de tenfiz
  edilemeyecek asimetrik yabancı venue; kamu düzenine açık aykırılık.
- 🟠 **Yüksek** — counterparty dayatması yabancı governing law + yabancı münhasır
  yetki; yabancı hukuk yorumu kritik ve doğrulanamıyor.
- 🟡 **Orta** — standart İngiliz/ABD hukuku klozu, icra ayağı netleştirilmeli.
- 🟢 **Düşük** — Türk hukuku + ISTAC, bilgi notu.

---

## Versiyon disiplini

- Bu rehber **v1.6.0** (*Cross-Border Connectors*) ile eklendi.
- **v1.4.0 (paket sürümü):** MCP sunucu tablosu, 100 saniye kuralı, kaynak
  hiyerarşisi ve üç yeni atıf etiketi eklendi; AZ satırı web erişimi'ten MCP'ye
  taşındı.
- İlişkili rehberler: `uk-legislation-rehberi.md`, `us-legislation-rehberi.md (bu eklentide yok: kullanıcı API anahtarı ister)`,
  `courtlistener-rehberi.md`, `istac-rehberi.md`, `yaptirim-tarama-rehberi.md`,
  `azerbaycan-hukuk-rehberi.md`, `lex-scholar-rehberi.md`, `resourcecontracts-rehberi.md`.

---

*Son güncelleme: 26.07.2026. Sınır-ötesi connector yönlendirme + MCP haritası + tanıma-tenfiz rehberi.*
