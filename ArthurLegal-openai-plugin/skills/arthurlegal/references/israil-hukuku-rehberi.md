# İsrail Hukuku — Kullanım Rehberi

> **Ne zaman gerekir?** İsrail bağlantılı iş varsa (ör. Doğu Akdeniz offshore arama ortaklığı):
> offshore petrol/gaz lisans rejimi, ihracat kısıtları ve İsrail sözleşme hukuku katmanı bu
> dosyalarda gündeme gelir.

---

## Durum: yalnız bağlantı (07.12.2026)

Bu yargı çevresinde Arthur metin getirmez. 07.12.2026 canlı denemesinde `gov.il` 403 güvenlik sınaması, Knesset İngilizce mevzuat sayfası bot sınaması (boş gövde) verdi; WIPO Lex İsrail profili yalnız fikri mülkiyet; Yüksek Mahkeme karar araması JavaScript ile çalışıyor. Nevo'nun mevzuat sayfaları ücretsiz açıldı ama belge arama istiyor ve Nevo'nun kullanım koşulları okunmadı; koşullar okunana kadar Nevo yolu önerilmez. Bu yüzden çevre "Rehberle" kapsam listesinden çıktı (karar A111); bu dosya yalnız bağlantı ve kavramsal not olarak durur.

Soru bu çevreye dokunduğunda model:
1. Resmî bağlantıyı verir:
   * Knesset ulusal mevzuat: https://main.knesset.gov.il/
   * Devlet portalı: https://www.gov.il/en
   * Yüksek Mahkeme: https://supreme.court.gov.il/
2. Şu satırı aynen yazar: `UYARI: veri çekilemedi, teyidiniz gerekli: https://main.knesset.gov.il/`
3. Kullanıcıdan ilgili kanun maddesini ya da karar metnini sohbete yapıştırmasını ister; analizi yalnız yapıştırılan metne dayandırır.
4. Model bilgisinden madde metni ya da karar alıntısı yazmaz; web erişimi ile bu portalları denemez, sayfa açılsa bile metin gelmediyse "açıldı" demez.

Aşağıdaki notlar bağlam içindir, kaynak değildir.

---


## Kaynak haritası

| Kaynak | İçerik | Durum (07.12.2026) |
|--------|--------|--------------------|
| gov.il (Enerji Bak. dahil) | Resmi kurum sayfaları, lisans rejimi | ❌ 403 · yalnız bağlantı |
| Knesset ulusal mevzuat DB | Tüm İsrail kanunları (İbranice) | ❌ bot sınaması · yalnız bağlantı |
| Nevo (nevo.co.il) | İçtihat ve mevzuat | mevzuat sayfaları ücretsiz açıldı (kararlar ayrı); kullanım koşulları okunmadı, önerilmez |
| WIPO Lex → IL profili | Yalnız fikri mülkiyet mevzuatı | bağlantı; kapsam dar |
| Kullanıcı yapıştırması | Her şey | ✅ tek yol |

**Dil gerçeği:** Bağlayıcı metin İbranicedir; resmi İngilizce çeviri istisnadır. EN çeviri
kullanıldığında "non-binding translation" notu düş.

## [Müvekkil]-kritik İsrail mevzuatı (model bilgisi; kullanıldığında UYARI satırı zorunlu)

| Konu | Düzenleme | Not |
|------|-----------|-----|
| **Petrol rejimi** | Petroleum Law 5712-1952 + Petroleum Regulations | arama lisansı (license) → keşif sonrası lease; Petroleum Commissioner (Enerji Bak.) onayları |
| Offshore politika | Tzemach Komitesi kararları + ihracat kotaları (hükümet kararları) | üretimin iç pazar payı yükümlülüğü — offtake planını etkiler 🟠 |
| Sözleşme genel | Contracts Law (General Part) 5733-1973 + (Remedies) 5731-1970 | common law etkili karma sistem |
| Şirketler | Companies Law 5759-1999 | JV/SPV kurulumu |
| Tahkim | Arbitration Law 5728-1968; NY Konv. tarafı ✅ | uluslararası işlemde yabancı seat yaygın |
| Doğal kaynak vergisi | Petroleum Profits Taxation Law 5771-2011 ("Sheshinski vergisi") | windfall/levy katmanı — ekonomik modellemede kritik 🟠 |
| Yabancı yatırım taraması | Hükümet içi danışma komitesi mekanizması | enerji altyapısında devlet onay katmanı `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` |

## Offshore arama programı pratik kontrol listesi

1. **Lisans zinciri:** license → lease dönüşüm şartları ve süreleri; Commissioner onayı
   gereken devirler (farm-in/out)
2. **Ortaklık yapısı:** İsrail JOA pratiği AIPN modeline yakındır — ``energy-finance-jv-agreement-review` iş akışı (`arthurlegal-enerji-ve-proje-finansmani` becerisi, `../arthurlegal-enerji-ve-proje-finansmani/references/energy-finance-jv-agreement-review.md`)`
   JOA adımını uygula (İsrail'de PSA değil **vergi-royalty rejimi** geçerli; profit split yok)
3. **İhracat izni:** kota/iç pazar yükümlülüğü — Türkiye/AB'ye gaz ihracat senaryosunda 🟠
4. **Güvenlik/jeopolitik FM:** bölgesel çatışma force majeure klozu — sigorta (war risk) katmanı
5. **Yaptırım/uyum:** Arap Ligi boykot mevzuatı ile etkileşim — çok-uluslu konsorsiyumda
   ortakların kendi rejimleri çelişebilir 🟠 grup uyum birimi görüşü
6. İcra ayağı → ``commercial-legal-governing-law-review` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-governing-law-review.md`)` Adım 5 (ev = aktif entite)

## Atıf formatı

- Varsayılan: `{kanun adı + yıl}` ardından `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>`
- Kullanıcı yapıştırdıysa: `[IL Mevzuat — kullanıcı sağladı — {kanun} — GG.AA.YYYY]`
- WIPO Lex çevirisi kullanıcı tarafından yapıştırıldıysa: `[IL Mevzuat — WIPO Lex (EN çeviri, bağlayıcı değil) — {kanun} — GG.AA.YYYY]`

---

*Test: 12.06.2026 — gov.il 403 · Knesset EN boş · Nevo ücretli · WIPO Lex girişi ✅.
Sürüm: v1.11.0.*
*Canlı deneme 07.12.2026: gov.il ve Knesset bot sınaması; yalnız bağlantı (A111, T091).*
