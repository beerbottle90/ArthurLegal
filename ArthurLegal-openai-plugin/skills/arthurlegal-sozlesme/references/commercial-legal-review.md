# commercial-legal-review

Gelen ticari sözleşmeyi (hizmet/tedarikçi sözleşmesi, gizlilik sözleşmesi, SaaS/abonelik) playbook'a göre inceler. Önce belge yapısını başlıklardan okur, doğru inceleme skill'ine (vendor-agreement-review, nda-review, saas-msa-review) yönlendirir, tarafların tacir olup olmadığını ve seçilen hukuku tarar, çıktıyı tek notta birleştirir. "Bu sözleşmeyi incele", "çerçeve sözleşmeye bak", "bu NDA uygun mu", "SaaS sözleşmesini kontrol et" denince ya da gelen bir sözleşme eklendiğinde kullan.

# /review — Sözleşme İncelemesi (yönlendirici)

Gelen sözleşmeyi `Hafıza › Pratik/commercial-legal/PROFIL.md`'deki playbook'a göre inceler. Hangi skill'in çalışacağına belge başlıklarından karar verir; `confirm_routing` açıksa önce kullanıcıya teyit ettirir. Esas Türk hukukudur; yabancı hukuk ya da yabancı yargı yeri seçilmişse tespitler o hukuka taşınmaz, ``commercial-legal-governing-law-review` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-governing-law-review.md`)`e yönlendirilir.

## Adımlar

1. **Eklenti ayarını ve `firm-profile.md`'i yükle.** Yer tutucu varsa dur: "Önce ``commercial-legal-cold-start-interview` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-cold-start-interview.md`)` çalıştırın — playbook'unuzu öğrenmeden ona göre inceleyemem." `## Review preferences` → `confirm_routing` oku; alan yoksa `true` say.

2. **Sözleşmeyi al:** dosya, Drive bağlantısı, [CLM ID] ya da yapıştırılmış metin. Yoksa iste.

3. **Önce başlıkları oku.** Gövdeye geçmeden çıkar: ana sözleşmenin başlığı; tüm ek, ek protokol, sipariş formu, teknik şartname, iş emri başlıkları. Yönlendirme sinyali budur — 40 sayfalık çerçeve sözleşmede "gizli" kelimesinin sık geçmesi onu NDA yapmaz.

4. **Skill'i belge yapısına göre seç.**

   | Başlıkta geçen | Skill |
   |---|---|
   | Gizlilik Sözleşmesi, Gizlilik Taahhütnamesi, NDA, Confidentiality Agreement (*ana* sözleşme olarak) | **nda-review** |
   | Hizmet Sözleşmesi, Çerçeve Sözleşme, Master Services Agreement, Danışmanlık, Proje Sözleşmesi, İş Emri / Statement of Work, Satın Alma Sözleşmesi | **vendor-agreement-review** |
   | Abonelik, SaaS, Bulut Hizmeti, Kullanım Koşulları, otomatik yenilemeli Sipariş Formu, yinelenen bedelli Yazılım Lisansı | **saas-msa-review** (vendor-agreement-review'un üstüne katman) |
   | Kişisel Verilerin İşlenmesine İlişkin Ek Protokol, Veri İşleme Sözleşmesi, DPA (ek ya da ayrı) | vendor-agreement-review'da veri koruma başlığında işaretle + ``privacy-legal-dpa-review` iş akışı (`arthurlegal-kisisel-veriler` becerisi, `../arthurlegal-kisisel-veriler/references/privacy-legal-dpa-review.md`)` öner |
   | Hizmet Seviyesi Sözleşmesi (HSS), SLA (ek olarak) | saas-msa-review → HSS bölümü |
   | NDA ama bağlam işçi, yatırım ya da şirket alımı | Bu eklentinin işi değil → ``employment-legal-hiring-review` iş akışı (`arthurlegal-is-hukuku` becerisi, `../arthurlegal-is-hukuku/references/employment-legal-hiring-review.md`)` ya da `/corporate-legal:` skill'leri; avukata |

   Birden çok skill uygulanabilir: çerçeve sözleşme + KVKK eki → vendor-agreement-review (veri eki işaretli); abonelik + sipariş formu + HSS eki → saas-msa-review (üçünü kapsar); çerçeve sözleşme + otomatik yenilemeli sipariş formu → vendor-agreement-review + saas-msa-review katmanı. Başlıklar yetmiyorsa (yalnız "Sözleşme", ek listesi yok) gövdenin ilk iki sayfasını oku, karar ver, dur.

5. **Ön tarama (yönlendirmeyle birlikte, her sözleşmede):**
   - **Taraflar tacir mi?** Bir ticari işletmeyi ilgilendiren işlem ticari iştir (TTK m. 3); her iki tarafın ticari işletmesiyle ilgili uyuşmazlık ticari davadır (TTK m. 4/1). Sonuçları: fesih ve temerrüt bildirimlerinin şekli (TTK m. 18/3), cezai şartın indirilememesi (TTK m. 22), para alacaklarında dava şartı arabuluculuk (TTK m. 5/A). İnceleme skill'leri bunları kullanır; tacir sıfatını notun başına yaz.
   - **Karşı taraf tüketici mi?** Ticari veya mesleki olmayan amaçla hareket eden kişi tüketicidir (6502 m. 3/1-k). O zaman playbook yetmez: haksız şartlar kesin hükümsüzdür (6502 m. 5/2), abonelikte otomatik uzatma ve fesih kuralları emredicidir (6502 m. 52/3-4) → avukata, ayrıca işaretle.
   - **Uygulanacak hukuk ve uyuşmazlık çözümü.** Türk hukuku dışında bir hukuk, yabancı mahkeme ya da yurt dışında tahkim seçilmişse ya da yetki kaydı tek tarafa seçim hakkı veriyorsa → hukuk seçimi MÖHUK m. 24/1'e tabidir; yabancılık unsuru olmayan saf iç sözleşmede yabancı hukuk seçiminin geçerliliği **tartışmalı — içtihadı kontrol et**. Bu incelemenin Türk hukuku tespitlerinin o hukuka geçmediğini nota yaz ve ``commercial-legal-governing-law-review` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-governing-law-review.md`)` öner.

6. **Yönlendirmeyi teyit et** (`confirm_routing: true` ya da alan yoksa):

   ```
   Bunu şöyle inceleyeceğim: [sözleşme türü/türleri]. Taraflar: [tacir–tacir / tüketici var].

   Tespit edilen belgeler:
   - [Ana sözleşme başlığı] → [skill]
   - [Ek 1 başlığı] → [nasıl ele alınacak]
   - [Ek 2 başlığı] → [nasıl ele alınacak]

   Doğru mu? (evet / hayır — ya da neyi yanlış anladığımı söyleyin)
   ```

   Teyit bekle; kullanıcı düzeltirse onun talimatıyla devam et. `confirm_routing: false` ise sessizce devam et, yönlendirme kararını notun en üstüne yaz.

7. **Skill(ler)i çalıştır.** Her birinin akışını eksiksiz izle. Birden çok skill varsa sırayla çalıştır ve **tek not** üret; ayrı notlar çıkarma.

8. **Eskalasyon:** Bir bulgu inceleyenin yetkisini aşıyorsa (`## Escalation` matrisi) ``commercial-legal-escalation-flagger` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-escalation-flagger.md`)` ile yönlendir ve talebi taslakla.

9. **Takip öner:**
   - İş birimine özet → ``commercial-legal-stakeholder-summary` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-stakeholder-summary.md`)`
   - İzlenen değişikliklerle redline .docx
   - [CLM] kaydı (bağlıysa)
   - Otomatik yenileme bulunduysa yenileme kaydı → ``commercial-legal-renewal-tracker` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-renewal-tracker.md`)`
   - Yabancı hukuk, yabancı yargı yeri ya da asimetrik yetki/tahkim → ``commercial-legal-governing-law-review` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-governing-law-review.md`)` (yabancı kural ülke rehberindeki yolla çekilir: İngiltere legislation.gov.uk web erişimi, Almanya gesetze-im-internet.de ya da dejure.org, AB CELLAR üç adımı; listede olmayan ülke için "Arthur'da bu ülkenin kaynağı yok; yerel hukukçu görüşü al")
   - Damga vergisi sorusu → `/tax-legal` skill'leri (oran ve tutar bu eklentide yazılmaz)

## confirm_routing ayarı

`Hafıza › Pratik/commercial-legal/PROFIL.md` → `## Review preferences`:

```markdown
## Review preferences

confirm_routing: true   # Set to false to skip routing confirmation and proceed automatically
```

Cold-start görüşmesi bu tercihi sorar. Varsayılan `true`; güven oluştukça kullanıcı `false` yapabilir.

## Arthur MCP (`tr_`)

```
tr_mevzuat_madde_getir(number="6102", madde_no=["3","4","5/A","18","22"])
tr_mevzuat_madde_getir(number="6502", madde_no=["3","5","52"])
```

Atıf etiketi: `[Arthur TR — 6102 m. X — GG.AA.YYYY]`; ezberden gelen için `[model bilgisi — doğrula]`; kullanıcıdan gelen için `[kullanıcı verdi]`. Çekilemeyen madde: "UYARI: veri çekilemedi, teyidiniz gerekli: https://www.mevzuat.gov.tr/".

## Örnekler

```
`commercial-legal-review` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-review.md`) hizmet-cerceve-sozlesmesi.pdf
`commercial-legal-review` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-review.md`) https://drive.google.com/file/d/ABC123
`commercial-legal-review` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-review.md`)
[sözleşme metnini yapıştırın]
```

## Çıktı

İlgili skill'in biçiminde tam inceleme notu. En üstte: yönlendirme kararı, uygulanan playbook tarafı (satış / alım), taraf sıfatı (tacir / tüketici), seçilen hukuk. Sapma sapma bulgu, somut redline metni, adıyla onaylayıcı. Not, `## House style` → iş ürününün gideceği yere kaydedilir.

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
| governing law = Azerbaycan hukuku ise akt lafzi + **yururluk statusu** (`Quvvededir`/`Legv olunmus`) — statusuz akt dayanak yapilmaz | ``legal-research-az-mevzuat` iş akışı (`arthurlegal-arastirma-ve-atif` becerisi, `../arthurlegal-arastirma-ve-atif/references/legal-research-az-mevzuat.md`)` |
| kloz benchmark, yalniz petrol, gaz ve maden sozlesmelerinde (PSA/JOA, imtiyaz) — bir sartin piyasa/agresif/muhafazakar oldugunu imzali emsallerle olc (tahkim, uygulanacak hukuk, sorumluluk tavani); ticari NDA/SaaS/tedarik klozu icin emsal tabani degildir | ``legal-research-sozlesme-emsali` iş akışı (`arthurlegal-arastirma-ve-atif` becerisi, `../arthurlegal-arastirma-ve-atif/references/legal-research-sozlesme-emsali.md`)` |
| sinir-otesi kavramlarda (mucbir sebep, uyarlama, stabilizasyon) karsilastirmali ogreti — **ikincil**, redline gerekcesi olamaz | ``legal-research-karsilastirmali-doktrin` iş akışı (`arthurlegal-arastirma-ve-atif` becerisi, `../arthurlegal-arastirma-ve-atif/references/legal-research-karsilastirmali-doktrin.md`)` |

Rehberler: `../arthurlegal/references/eqanun-mcp-rehberi.md` · `../arthurlegal/references/lex-scholar-rehberi.md` · `../arthurlegal/references/resourcecontracts-rehberi.md` · `../arthurlegal/references/karsilastirmali-hukuk-rehberi.md`

---
