# Alman Hukuku — de-eli MCP (Kullanım Rehberi)

> ✅ **Custom MCP server VAR (v1.5.0).** Alman mevzuatı, içtihadı ve yasama
> belgeleri artık web erişimi kazımasıyla değil, dört resmî/kamusal üst kaynağı tek
> uçta birleştiren bir MCP sunucusu üzerinden okunuyor. **15 araç.**
>
> **BİRİNCİL kaynaktır** — mevzuat ve içtihat için. Buradan dönen bir kanun ya da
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
| **MCP endpoint** | `https://arthurlegal-mcp.fly.dev/mcp` — ArthurLegal MCP (Türkiye ve diğer yargı çevreleri tek uçta; güncel liste için `status`) |
| **Araç öneki** | `de_` |
| **Transport** | Streamable HTTP (`/mcp`, SSE-or-JSON) |
| **Auth** | **Yok** (upstream'lerin hepsi public) |
| **Sunucu kaynağı** | `github.com/matematicsolutions/de-eli-mcp` |
| **Doğrulanmış sürüm** | `de-eli-mcp` 0.5.4 — 15 araç. ArthurLegal MCP'deki `de_` önekinin 17 aracı bu 15 araç ile `de-gii-mcp`'nin (`gesetze-im-internet.de`) `de_norm_getir` ve `de_gesetz_ara` araçlarıdır. |

> 🔴 **Kanun maddesi için önce `de_norm_getir`.** NeuRIS'in mevzuat kümesi henüz
> eksiktir ve temel kanunları (BGB, HGB, StGB, ZPO, StPO, AO …) taşımaz; `de_search`
> bunlar için boş dönebilir. Federal bir kanunun maddesini (`§ 823 BGB`, `Art. 1 GG`)
> `de_norm_getir(kanun, norm)` ile `gesetze-im-internet.de`'den yürürlükteki hâliyle
> çek; kısaltmasını bilmediğin kanunu önce `de_gesetz_ara(sorgu)` ile bul. Atıfta
> yanıttaki `citation` ve `source_url` alanlarını birebir kullan:
> `[DE, citation, source_url, GG.AA.YYYY]`. Metin konsolidedir, resmî (otantik) metin
> yalnız Bundesgesetzblatt'tır. NeuRIS araçları (`de_search`, `de_get_act`,
> `de_get_text`) ELI ile künye, sürüm ve LegalDocML metni gerektiğinde kullanılır;
> onların atıf etiketi `[DE, human_readable_citation, eli_uri, GG.AA.YYYY]`'dir.

**Bağlantı:** Bu araçlar ArthurLegal MCP bağlantısıyla gelir (önek `de_`): masaüstü kurulumunda yerel `arthurlegal-yerel` sunucusundan,
model eklentisinde eklentinin kendi ArthurLegal bağlantısından, sohbet uygulaması Projelerinde KURULUM Adım 4'teki ArthurLegal MCP bağlayıcısından. Bu kaynak için ayrı connector eklenmez.

> ⚠️ **Araç öneki sabittir.** Bu sunucu artık ArthurLegal MCP toplayıcısının
> arkasında; araçları **`de_`** önekiyle çağır. Önek connector adına göre
> değişmez — alttaki sunucularda `get_act` altı ayrı şey demek, önek doğru
> yargı çevresine yönlendiren tek şeydir.


---

## 1. Dört üst kaynak — hangisi ne veriyor, sınırı ne

| Kaynak | Kapsam | Statü |
|---|---|---|
| **NeuRIS** (`rechtsinformationen.bund.de`, BMJV) | Federal mevzuat | **RESMÎ ama BETA** — mevzuat kümesi **eksik** (~2.413 akt). Her yanıt bir `dataset_note` taşır. |
| **rechtsprechung-im-internet.de** (BMJ/juris) | BVerfG, BGH, BAG, BFH, BVerwG, BSG, BPatG | **RESMÎ ve bu yedi mahkeme için TAM** (~83.300 karar) |
| **Open Legal Data** | ~424.000 karar, ~1.119 mahkeme, 16 eyalet dahil | **TOPLULUK agregatörü** (ODbL v1.0), resmî servis **değil**. Eyalet mahkemeleri için tek tam metin araması; federal yüksek mahkemelerde NeuRIS'in `de_case_search`'ü de tam metin arar ve resmîdir, onu öne al. |
| **Bundestag DIP** | ~287.000 Drucksache (Gesetzesbegründungen dahil), genel kurul tutanakları, yasama süreçleri | Resmî parlamento kaydı |

---

## 2. Araçlar (15) — bağlanınca otomatik keşfedilir

**Mevzuat (NeuRIS)**

| Araç | Ne yapar |
|---|---|
| `de_search` | Terim ve tarihle federal mevzuat araması |
| `de_get_act` | ELI ile akt künyesi |
| `de_get_text` | Aktın tam metni (`html` veya LegalDocML.de `xml`) |
| `de_list_publishers` | Yayın organları (BGBl I/II, Bundesanzeiger) |
| `de_recent_changes` | Belirli tarihten sonra yayımlanan aktlar, yeniden eskiye |
| `de_coverage` | NeuRIS mevzuat kümesinin kapsamı ve bilinen boşlukları; bir aktın bulunmaması yokluğunun kanıtı değildir |

**İçtihat — yedi federal yüksek mahkeme (RII)**

| Araç | Ne yapar |
|---|---|
| `de_rii_case_search` | Yedi federal mahkemede karar araması |
| `de_rii_get_case_text` | Kararın tam metni |

**İçtihat — NeuRIS beta dilimi**

| Araç | Ne yapar |
|---|---|
| `de_case_search` · `de_get_decision` · `de_get_decision_text` | Beta karar kümesi |

**İçtihat — eyalet mahkemeleri ve tam metin taraması (Open Legal Data)**

| Araç | Ne yapar |
|---|---|
| `de_oldp_case_search` · `de_oldp_get_case` | 16 eyalet dahil geniş külliyat, tam metin araması |

**Parlamento (Bundestag DIP)**

| Araç | Ne yapar |
|---|---|
| `de_dip_search` · `de_dip_get_document` | Drucksachen, gerekçeler, tutanaklar, yasama süreçleri |

---

## 3. Kullanım disiplini — üç sert kural

**1) Alman atıf dizesi ASLA kurulmaz.** Her yanıt `eli_uri` (içtihatta `ECLI`),
`human_readable_citation` ve doğrulanabilir `source_url` taşır. Bu alanları
**birebir** kullan. Uydurulmuş bir ELI veya ECLI son derece makul görünür — bu
sunucunun var oluş sebebi tam olarak o hatayı önlemektir.

**2) Yedi federal mahkeme için `de_rii_*` tercih edilir.** RII o mahkemeler için
resmî ve tamdır; NeuRIS'in içtihat dilimi beta bir örneklemdir. Aynı kararı iki
kaynaktan aramak zaman kaybı değil, yanlış kapsam iddiasıdır.

**3) Open Legal Data nihai otorite değildir.** Topluluk agregatörüdür (ODbL v1.0).
Eyalet içtihadı ve tam metin taraması için kullan; sonuç yük taşıyacaksa resmî
kaynaktan teyit et. ODbL, yeniden yayımlanan alıntılarda **atıf ve aynı lisansla
paylaşım** yükümlülüğü doğurur.

**Ek uyarı — NeuRIS eksikliği:** Bir aktın burada bulunmaması, o aktın var
olmadığının kanıtı **değildir**. `dataset_note` alanını oku ve kapsam sınırını
cevaba taşı.

---

## 4. Atıf kalıbı

```
[Alman Mevzuatı — de-eli MCP — {human_readable_citation} — {eli_uri} — GG.AA.YYYY]
[Alman İçtihadı — de-eli MCP — {mahkeme} — {ECLI} — GG.AA.YYYY]
[Bundestag DIP — {belge türü} {numara} — GG.AA.YYYY]
```

MCP'ye erişilemiyorsa Alman kaynakları `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` etiketi
taşır; `germany-legislation-rehberi.md` içindeki web erişimi rotaları yedektir.

---

## 5. [Müvekkil] için neden gerekli?

Almanya iki ayrı eksende iş üretir: **karşılaştırmalı hukuk analizinde referans
yargı çevresi** (Alman doktrini ve içtihadı Türk hukukunun kaynaklarından biridir)
ve **AB enerji/rekabet düzenlemesinin ulusal uygulaması**. Alman karşı taraflarla
sözleşme, Alman hukukunun uygulanacak hukuk seçildiği anlaşmalar, ve AB
tüzüklerinin Almanya'da nasıl uygulandığı sorusu bu araca düşer.

**Bağlantılı rehberler:** `germany-legislation-rehberi.md` (web erişimi yedeği ve
kaynak haritası) · `eu-legislation-rehberi.md` (AB düzeyi) ·
`karsilastirmali-hukuk-rehberi.md` (yargı çevresi yönlendirme).
