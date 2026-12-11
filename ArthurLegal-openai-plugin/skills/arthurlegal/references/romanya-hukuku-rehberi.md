# Romanya Hukuku — Kullanım Rehberi (yalnız bağlantı)

> **Ne zaman gerekir?** Romanya bağlantılı iş varsa (ör. Romanya'da iştirak, akaryakıt perakendesi,
> Romanya'ya ihracat): perakende regülasyonu, akaryakıt piyasası ve emtia satış uyuşmazlıkları
> RO hukukuna dokunur.

---

## Durum: yalnız bağlantı (07.12.2026)

Bu yargı çevresinde Arthur metin getirmez. 07.12.2026 canlı denemesinde mevzuat portalı `legislatie.just.ro` robots.txt dahil bağlantıyı kopardı, Anayasa Mahkemesi (`ccr.ro`) 503 JavaScript sınaması, mahkeme portalı `portal.just.ro` 403 güvenlik sınaması, ReJust Blazor kabuğu verdi; Yargıtay (`scj.ro`) açıldı ama içtihat araması form gönderimi istiyor. Medeni Kanun m. 1357 ve karar metni gelmedi. Bu yüzden çevre "Rehberle" kapsam listesinden çıktı (karar A111); bu dosya yalnız bağlantı ve kavramsal not olarak durur.

Soru bu çevreye dokunduğunda model:
1. Resmî bağlantıyı verir:
   * Mevzuat: https://legislatie.just.ro/
   * Yargıtay: https://www.scj.ro/736/Cautare-jurisprudenta
   * Anayasa Mahkemesi: https://www.ccr.ro/
   * Mahkeme portalı: https://portal.just.ro/
2. Şu satırı aynen yazar: `UYARI: veri çekilemedi, teyidiniz gerekli: https://legislatie.just.ro/`
3. Kullanıcıdan ilgili kanun maddesini ya da karar metnini sohbete yapıştırmasını ister; analizi yalnız yapıştırılan metne dayandırır.
4. Model bilgisinden madde metni ya da karar alıntısı yazmaz; web erişimi ile bu portalları denemez, sayfa açılsa bile metin gelmediyse "açıldı" demez.

AB kaynaklı Romen mevzuatı (Romence tam metin dahil) CELLAR üç adımıyla web erişimi'ten gelir; bu yol çalışır (bölüm 1b (a)).

Aşağıdaki notlar bağlam içindir, kaynak değildir.

---


## Kaynak haritası

| Kaynak | Tür | Durum | Dil |
|--------|-----|-------|-----|
| legislatie.just.ro | Resmi mevzuat portalı (N-Lex üyesi) | ❌ bağlantı koptu (07.12.2026) · yalnız bağlantı | RO |
| scj.ro | Yargıtay içtihat araması | açılıyor, sonuç form gönderimiyle · yalnız bağlantı | RO |
| cdep.ro / idrept.ro | Meclis külliyatı · ticari DB | ❌ erişilemez (30.08.2026) | RO |
| ccr.ro | Anayasa Mahkemesi | ❌ 503 JS sınaması (07.12.2026) | RO |
| **AB kaynaklı RO mevzuatı** | CELLAR web erişimi, **RO dilinde tam metin** | ✅ çalışan tek yol (bölüm 1b) | RO + EN |
| portal.just.ro | Mahkeme dosya/karar sorgu | ❌ 403 güvenlik sınaması (07.12.2026) | RO |
| lege5.ro (ücretsiz katman) | Kanun metni — **yayımlandığı hâliyle** | ⚠️ konsolide DEĞİL, değişiklikler yok | RO |
| monitoruloficial.ro | Resmî Gazete | ⚠️ tam metin abonelikli | RO |
| anre.ro | Enerji düzenleyici (ANRE) | ✅ 200 (kök sayfa) | RO (+kısmi EN) |

## 1. legislatie.just.ro (resmî mevzuat portalı): yalnız bağlantı

07.12.2026'da robots.txt dahil bağlantı koptu (30.08.2026 bulgusuyla aynı). Belge adresi kalıbı
kullanıcıya bağlantı olarak verilir: `https://legislatie.just.ro/Public/DetaliiDocument/{id}`
(ör. Medeni Kanun Legea 287/2009 = `109884`). Kullanıcı konsolide sürümü tarayıcıda açıp yapıştırır.

---

## 1b. Çalışan yollar — bunları kullan ✅

**(a) AB-türevli RO mevzuatı → EUR-Lex CELLAR, Romence tam metin.** Enerji, şirketler
hukuku, rekabet, veri koruma, çevre — RO'nun uyum mevzuatının büyük kısmı AB direktif/
tüzüklerinin transpozisyonu. CELLAR **Romence tam metni** veriyor (30.08.2026 test ✅).

Arthur'da AB aracı yok (10.12.2026'da kaldırıldı, T105); Romence tam metin aşağıdaki web erişimi zinciriyle gelir.
Metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://eur-lex.europa.eu/` yazılır.

⚠️ `eur-lex.europa.eu/legal-content/...` URL'leri **web erişimi ile çalışmaz** — JS kabuğu
dönüyor, Resmî Gazete indeksi görünüyor. Çalışan zincir (bkz. `eurlex-cellar-rehberi.md`):

```
1) web erişimi: https://publications.europa.eu/resource/celex/{CELEX}
   → 303 döner; redirect URL'sindeki cellar UUID'sini al
2) SPARQL ile o dilin manifestation URI'sini çöz (dil = lang:RON)
3) web erişimi: {manifestation_uri}/DOC_1     ← Romence tam metin
```
Doğrulanmış örnek — Direktif (AB) 2019/944 (elektrik iç pazarı):
`http://publications.europa.eu/resource/cellar/8594f013-8e7c-11e9-9369-01aa75ed71a1.0020.03/DOC_1`
→ "DIRECTIVA (UE) 2019/944 A PARLAMENTULUI EUROPEAN ȘI A CONSILIULUI..." ✅

**(b) RO mahkeme kararı → yalnız bağlantı.** `portal.just.ro` 07.12.2026'da 403; `scj.ro` araması
form istiyor. Bağlantı, UYARI satırı, kullanıcıdan karar metni.

**(c) ANRE enerji düzenlemesi → `https://anre.ro/`** (bağlantı; 07.12.2026'da denenmedi).

**(d) Konsolide olmayan kanun metni → `lege5.ro` ücretsiz katman** (ticari, resmî değil; 07.12.2026'da denenmedi).
⚠️ **Kritik uyarı:** ücretsiz sürüm metni *"yayımlandığı hâliyle"* verir, **sonraki
değişiklikleri içermez**. Konsolide metin abonelik arkasında. Bu katmandan alınan
metni **asla "yürürlükteki hâli" diye atıfla** — "yayım tarihli hâli, değişiklikler
doğrulanmadı" kaydı düş.

**(e) Hiçbiri yetmiyorsa → kullanıcıdan metin iste.** RO hukuku kritik bir
uyuşmazlığın merkezindeyse, RO barosundan yerel görüş almadan nihai değerlendirme yazma.

> **Atıf kuralı:** konsolide/yürürlük durumu doğrulanamayan RO metinlerinde atıfa
> **`(konsolidasyon doğrulanmadı)`** ibaresini ekle.

## 2. [Müvekkil]-kritik RO mevzuatı

| Konu | Kanun | [Müvekkil] bağlantısı |
|------|-------|------------------|
| Medeni Kanun | Legea 287/2009 (Noul Cod Civil) — id 109884 ✅ | sözleşme genel rejimi (tedarik/satış) |
| **Enerji & gaz piyasası** | Legea 123/2012 (energiei electrice și a gazelor naturale) | ANRE lisansları, perakende yükümlülükleri |
| Petrol | Legea petrolului 238/2004 | depolama/dağıtım imtiyazları |
| Akaryakıt stok | AB 2009/119 uyumu (zorunlu stok) | perakende iştiraki stok yükümlülüğü |
| Rekabet | Legea concurenței 21/1996 | akaryakıt fiyatlama soruşturma pratiği 🟠 |
| Tüketici | OG 21/1992 + AB tüketici müktesebatı | istasyon perakende tarafı |
| Şirketler | Legea societăților 31/1990 | RO iştirak yönetişimi |

**AB üyeliği notu:** RO tam AB üyesi — tüketici, rekabet, enerji ve yaptırım katmanlarında
**önce AB metni, CELLAR web erişimi** (tüzükler doğrudan uygulanır); ulusal aktarım metni kullanıcıdan istenir (legislatie.just.ro bağlantısı).
AB yaptırım tüzükleri (833/2014 vb.) RO operasyonunda doğrudan bağlayıcıdır.

## 3. ANRE — enerji düzenleyicisi

Autoritatea Națională de Reglementare în Domeniul Energiei — lisans kararları, tarife
metodolojileri, piyasa izleme. `https://anre.ro/` (kök sayfa ✅; alt yollar 404 verebilir, `www.` önekiyle sertifika hatası verir).
Perakende lisans şartı sorularında ANRE kararı + Legea 123/2012 maddesi birlikte okunur.

## 4. Atıf formatları

- `[RO Mevzuat — kullanıcı sağladı (legislatie.just.ro/{id}) — {kanun no/yıl + madde} — GG.AA.YYYY]`
- AB katmanı → `[EU Legislation — CELEX:{no} — GG.AA.YYYY]` (mevcut kural)
- ANRE kararı → `[RO Düzenleme — ANRE — {karar no} — GG.AA.YYYY]`
- Çekilemeyen → `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>`

## 5. Pratik notlar

- Konsolide metin tarihini HER atıfta belirt — portal birden çok konsolidasyon sunar.
- RO mahkeme kararları için merkezi ücretsiz tam-metin DB sınırlıdır (ReJust/portal.just.ro
  `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>`); uyuşmazlık analizinde yerel vekil teyidi şart.
- NY Konvansiyonu + AB üyesi: tenfiz ayağı görece öngörülebilir →
  ``commercial-legal-governing-law-review` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-governing-law-review.md`)` Adım 5.

---

*Test: 30.08.2026 — legislatie.just.ro / cdep.ro / scj.ro / idrept.ro **erişilemez**
(bağlantı düşüyor); ccr.ro 503. Çalışanlar: EUR-Lex CELLAR Romence tam metin ✅,
portal.just.ro ✅, just.ro/legislatie ✅, anre.ro ✅, lege5.ro ücretsiz katman ⚠️.
Birincil kaynak EUR-Lex CELLAR'a taşındı; legislatie.just.ro desen arşivine düşürüldü.
Kalıcı çözüm önerisi: kendi egress'i olan `ro-legislatie-mcp`. Sürüm: v1.12.0.*
*Canlı deneme 07.12.2026: portal.just.ro artık 403; ulusal kanun ve karar için çalışan yol yok, yalnız bağlantı (A111, T091).*
