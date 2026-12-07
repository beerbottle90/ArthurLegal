# Çek Cumhuriyeti Hukuku — Kullanım Rehberi (yalnız bağlantı)

> **{{AL_KURUM}} neden gerekli?** Çek Cumhuriyeti AB üyesi; Çek hukukunu governing law seçen
> sözleşmeler, Çek şirket yapıları (s.r.o. / a.s.), Prague ICC/SAC tahkimi, Çek enerji
> sektörü (ČEZ, PRE, RWE CZ) karşı taraf due diligence ve AB mevzuat uyumu referansı.

---

## Durum: yalnız bağlantı (07.12.2026)

Bu yargı çevresinde Arthur metin getirmez. 07.12.2026 canlı denemesinde rehberin dayandığı üçüncü kişi bağlayıcısı (`sbirka-mcp.fastmcp.app`, Arthur'un değil) 401 "Bearer token required" döndü; resmî portal `e-sbirka.cz` adresinden `e-sbirka.gov.cz`'ye taşınmış ve sayfalar JavaScript kabuğu; bağlı veri sayfasında Občanský zákoník § 2910 metni iki adımda gelmedi; Anayasa Mahkemesi arama sistemi (NALUS) form gönderimi istiyor. Portalın kendi `llms.txt` dosyası yapay zekâ istemcilerini resmî REST API'ye (anahtar başvuruyla) ve gecelik açık veriye yönlendiriyor. Bu yüzden çevre "Rehberle" kapsam listesinden çıktı (karar A111); bu dosya yalnız bağlantı ve kavramsal not olarak durur.

Soru bu çevreye dokunduğunda model:
1. Resmî bağlantıyı verir:
   * Mevzuat: https://e-sbirka.gov.cz/
   * Anayasa Mahkemesi: https://nalus.usoud.cz/
2. Şu satırı aynen yazar: `UYARI: veri çekilemedi, teyidiniz gerekli: https://e-sbirka.gov.cz/`
3. Kullanıcıdan ilgili kanun maddesini ya da karar metnini sohbete yapıştırmasını ister; analizi yalnız yapıştırılan metne dayandırır.
4. Model bilgisinden madde metni ya da karar alıntısı yazmaz; WebFetch ile bu portalları denemez, sayfa açılsa bile metin gelmediyse "açıldı" demez.

Üçüncü kişi bağlayıcısı (Sbírka MCP) kullanıcı kendi Claude hesabına eklemişse onun araçları kullanılabilir; Arthur bu bağlayıcıyı kurmaz ve önermez.

Aşağıdaki notlar bağlam içindir, kaynak değildir.

---

## Kapsanan mevzuat türleri

| Çekçe | Türkçe |
|-------|--------|
| Zákony | Kanunlar (parlamento) |
| Ústavní zákony | Anayasal kanunlar |
| Nařízení vlády | Hükümet yönetmelikleri |
| Vyhlášky ministerstev | Bakanlık kararnameleri |
| Nálezy Ústavního soudu | Anayasa Mahkemesi kararları |
| Mezinárodní smlouvy | Uluslararası anlaşmalar |

---

## Örnek kanun numaraları

Kanunlar `{numara}/{yıl} Sb.` biçiminde anılır (ör. 89/2012 Sb. Medeni Kanun, 90/2012 Sb. Şirketler Kanunu).
Bağlantı kalıbı: `https://e-sbirka.gov.cz/eli/cz/sb/{yıl}/{numara}` (kullanıcı tarayıcıda açar).

---

## {{AL_KURUM}} için önemli Çek kanunları

| Konu | Çekçe Ad / Numara | {{AL_KURUM}} Bağlantısı |
|------|-------------------|-----------------|
| **Sözleşme hukuku** | Zákon č. 89/2012 Sb. (Nový OZ) | Governing law CZ seçilmişse |
| **Şirket hukuku** | Zákon č. 90/2012 Sb. (ZOK) | Çek s.r.o. / a.s. yapısı |
| **Enerji** | Zákon č. 458/2000 Sb. | ČEZ, PRE, RWE CZ ile tedarik |
| **Tahkim** | Zákon č. 216/1994 Sb. | Prague seated tahkim (SAC/ICC) |
| **Kişisel Veri** | GDPR + zákon č. 110/2019 Sb. | Çek KVKK eşdeğeri |
| **Rekabet** | Zákon č. 143/2001 Sb. | Piyasa davranışı |
| **Vergi (KV)** | Zákon č. 586/1992 Sb. | Çek kurumlar vergisi + TP |
| **Yabancı yatırım taraması** | Zákon č. 34/2021 Sb. (prověřování zahraničních investic) | Çek'e yabancı sermaye |

---

## Atıf disiplini

- `[CZ Mevzuat — kullanıcı sağladı (e-Sbírka) — Zákon č. {no}/Sb. § {madde} — GG.AA.YYYY]`
- `[CZ Anayasa Mah. — kullanıcı sağladı (NALUS) — Nález {ref} — GG.AA.YYYY]`

**Asla:** Kullanıcının yapıştırmadığı Çek mevzuatını `[CZ Mevzuat]` etiketiyle gösterme →
`UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` kullan.

---

## Sınırlamalar

- **Yalnızca Çekçe:** Tam metin çeviri modele kalır; kritik metinlerde `[review]` ekle.
- **Metin yolu yok:** resmî portal JavaScript kabuğu; WebFetch denenmez.
- **Güncellik:** e-Sbírka resmî kaynaktır; kullanıcının yapıştırdığı metnin tarihini sor.

---

## Versiyon disiplini

- Bu rehber **v1.2.0** (*Sırbistan + Çek Cumhuriyeti Entegrasyonu*) ile eklendi.
- 07.12.2026 canlı denemesi: üçüncü kişi bağlayıcısı 401, portal yeni adreste JS kabuğu; yalnız bağlantıya çevrildi (A111, T091).

---

*Son güncelleme: 31.05.2026, v1.2.0. 07.12.2026'da yalnız bağlantı.*
