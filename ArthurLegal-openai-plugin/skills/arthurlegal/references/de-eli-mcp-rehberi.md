# Alman Hukuku — de-eli MCP (Kullanım Rehberi)

> ✅ **Custom MCP server VAR (v1.5.0).** Alman içtihadı iki üst kaynağı (NeuRIS, Open Legal Data) tek uçta
> birleştiren bir MCP sunucusu üzerinden okunuyor. **5 araç** (15.12.2026'dan beri; mevzuat araçları 11.12.2026'da,
> A171; Bundestag DIP araçları 15.12.2026'da kalktı).
>
> **BİRİNCİL kaynaktır**: Alman içtihadı için. Buradan dönen bir kanun ya da
> karar hukukun kendisidir ve bir sonucun dayanağı olabilir.
>
> **Erişim sorununu da çözer.** `germany-legislation-rehberi.md` içinde kayıtlı
> ölçüm, `gesetze-im-internet.de` ve NeuRIS domain'lerinin bazı ortamlardan
> **ECONNREFUSED** döndürdüğünü gösteriyor. MCP sunucusu bu çağrıları **kendi
> tarafında** yapar; istemcinin çıkış ağı devreye girmez.

---

## 0. Bağlantı bilgileri (ÖNCE BUNU GİR)

| Alan | Değer |
|------|-------|
| **MCP endpoint** | `https://arthurlegal-mcp.fly.dev/mcp` — Arthur MCP (Türkiye ve diğer yargı çevreleri tek uçta; güncel liste için `status`) |
| **Araç öneki** | `de_` |
| **Transport** | Streamable HTTP (`/mcp`, SSE-or-JSON) |
| **Auth** | **Yok** (upstream'lerin hepsi public) |
| **Sunucu kaynağı** | `github.com/matematicsolutions/de-eli-mcp` |
| **Doğrulanmış sürüm** | `de-eli-mcp` 0.5.4. Arthur MCP'deki `de_` önekinde 15.12.2026'dan beri 5 araç var: Bundestag DIP'in iki aracı 15.12.2026'da, NeuRIS'in altı mevzuat aracı 11.12.2026'da kaldırıldı (A171). Daha önce federal mahkeme RII'sine giden iki araç ve gesetze-im-internet.de'den kanun maddesi getiren ayrı sunucunun iki aracı kalkmıştı (T105, A150; dönüş şartı A137). |

> 🔴 **Alman mevzuatı için Arthur aracı yok (11.12.2026, A171).** Kanun maddesi araçları 10.12.2026'da
> (T105, A150), NeuRIS mevzuat araçları 11.12.2026'da kalktı. Federal bir kanunun maddesi (`§ 823 BGB`, `Art. 1 GG`) için
> yol `germany-legislation-rehberi.md`'dedir: önce `https://www.gesetze-im-internet.de/{kısaltma}/__{paragraf}.html`,
> site bağlanmazsa zorunlu yedek `https://dejure.org/gesetze/{KISALTMA}/{paragraf}.html`, ikisi de gelmezse
> `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.gesetze-im-internet.de/`. Atıfta metnin geldiği site
> yazılır: `[DE Mevzuat, kanun, paragraf, gesetze-im-internet.de ya da dejure.org, GG.AA.YYYY]`. Metin
> konsolidedir, resmî (otantik) metin yalnız Bundesgesetzblatt'tır.

**Bağlantı:** Bu araçlar Arthur MCP bağlantısıyla gelir (önek `de_`): masaüstü kurulumunda yerel `arthurlegal-yerel` sunucusundan,
model eklentisinde eklentinin kendi Arthur bağlantısından, sohbet uygulaması Projelerinde KURULUM Adım 4'teki Arthur MCP bağlayıcısından. Bu kaynak için ayrı connector eklenmez.

> ⚠️ **Araç öneki sabittir.** Bu sunucu artık Arthur MCP toplayıcısının
> arkasında; araçları **`de_`** önekiyle çağır. Önek connector adına göre
> değişmez — alttaki sunucularda `get_act` altı ayrı şey demek, önek doğru
> yargı çevresine yönlendiren tek şeydir.


---

## 1. Üst kaynaklar: hangisi ne veriyor, sınırı ne

| Kaynak | Kapsam | Statü |
|---|---|---|
| **NeuRIS** (`rechtsinformationen.bund.de`, BMJV) | Federal içtihat (beta dilimi); federal mevzuat | **RESMÎ ama BETA.** Arthur'da yalnız içtihat aracı var; mevzuat araçları 11.12.2026'da kalktı (A171). |
| **rechtsprechung-im-internet.de** (BMJ/juris) | BVerfG, BGH, BAG, BFH, BVerwG, BSG, BPatG | **RESMÎ ve bu yedi mahkeme için TAM** (~83.300 karar). Arthur'da bu kaynağın aracı yok (10.12.2026); site robots.txt ile otomatik istemciye kapalı, kullanıcı tarayıcıda açar |
| **Open Legal Data** | ~424.000 karar, ~1.119 mahkeme, 16 eyalet dahil | **TOPLULUK agregatörü** (ODbL v1.0), resmî servis **değil**. Eyalet mahkemeleri için tek tam metin araması; federal yüksek mahkemelerde NeuRIS'in `de_case_search`'ü de tam metin arar ve resmîdir, onu öne al. |
| **Bundestag DIP** | Drucksache (Gesetzesbegründungen dahil), genel kurul tutanakları, yasama süreçleri | Resmî parlamento kaydı. **Arthur'da aracı yok (15.12.2026):** kullanıcı `https://dip.bundestag.de/` adresini tarayıcıda açar; gerekçe metni gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://dip.bundestag.de/` |

---

## 2. Araçlar (5): bağlanınca otomatik keşfedilir

**İçtihat — NeuRIS (federal mahkemeler; beta dilimi)**

| Araç | Ne yapar |
|---|---|
| `de_case_search` · `de_get_decision` · `de_get_decision_text` | Beta karar kümesi |

**İçtihat — eyalet mahkemeleri ve tam metin taraması (Open Legal Data)**

| Araç | Ne yapar |
|---|---|
| `de_oldp_case_search` · `de_oldp_get_case` | 16 eyalet dahil geniş külliyat, tam metin araması |

---

## 3. Kullanım disiplini — üç sert kural

**1) Alman atıf dizesi ASLA kurulmaz.** Her karar yanıtı `ECLI`,
`human_readable_citation` ve doğrulanabilir `source_url` taşır. Bu alanları
**birebir** kullan. Uydurulmuş bir ECLI son derece makul görünür — bu
sunucunun var oluş sebebi tam olarak o hatayı önlemektir.

**2) Federal mahkeme kararı için `de_case_search` (NeuRIS) kullanılır.** RII'ye giden
iki araç 10.12.2026'da kaldırıldı. NeuRIS'in içtihat dilimi betadır: bir kararın burada
bulunmaması yokluğunun kanıtı değildir; kapsam sınırını cevaba taşı, gerekirse kullanıcıdan
kararın metnini ya da ECLI'sini iste.

**3) Open Legal Data nihai otorite değildir.** Topluluk agregatörüdür (ODbL v1.0).
Eyalet içtihadı ve tam metin taraması için kullan; sonuç yük taşıyacaksa resmî
kaynaktan teyit et. ODbL, yeniden yayımlanan alıntılarda **atıf ve aynı lisansla
paylaşım** yükümlülüğü doğurur.

---

## 4. Atıf kalıbı

```
[Alman İçtihadı — de-eli MCP — {mahkeme} — {ECLI} — GG.AA.YYYY]
```

Kanun maddesinin atıf kalıbı `germany-legislation-rehberi.md`'dedir. MCP'ye erişilemiyorsa Alman kaynakları
`UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` etiketi taşır.

---

## 5. [Müvekkil] için neden gerekli?

Almanya iki ayrı eksende iş üretir: **karşılaştırmalı hukuk analizinde referans
yargı çevresi** (Alman doktrini ve içtihadı Türk hukukunun kaynaklarından biridir)
ve **AB enerji/rekabet düzenlemesinin ulusal uygulaması**. Alman karşı taraflarla
sözleşme, Alman hukukunun uygulanacak hukuk seçildiği anlaşmalar, ve AB
tüzüklerinin Almanya'da nasıl uygulandığı sorusu bu araca düşer.

**Bağlantılı rehberler:** `germany-legislation-rehberi.md` (federal kanun maddesi için
tek yol, web erişimi) · `eu-legislation-rehberi.md` (AB düzeyi) ·
`karsilastirmali-hukuk-rehberi.md` (yargı çevresi yönlendirme).
