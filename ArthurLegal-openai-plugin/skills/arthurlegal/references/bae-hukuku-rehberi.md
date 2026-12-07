# BAE Hukuku (onshore + DIFC/ADGM) — Kullanım Rehberi

> **Ne zaman gerekir?** BAE karşı taraflı iş varsa (ör. yenilenebilir enerji ortaklığı ya da paket
> sözleşmesi): BAE karşı taraf hukuku ve DIFC/ADGM seçimli uyuşmazlık çözümü gündeme gelir.

---

## Durum: yalnız bağlantı (07.12.2026)

Bu yargı çevresinde Arthur metin getirmez. 07.12.2026 canlı denemesinde federal portal (`uaelegislation.gov.ae`) 403 güvenlik engeli, Adalet Bakanlığı e-laws zaman aşımı, DIFC hukuk veri tabanı 429 güvenlik denetimi, ADGM (Thomson Reuters) 403 verdi; WIPO Lex BAE profili yalnız fikri mülkiyet mevzuatını içeriyor. DIFC ve ADGM kullanım koşulları otomatik erişimi yasaklıyor. Bu yüzden çevre "Rehberle" kapsam listesinden çıktı (karar A111); bu dosya yalnız bağlantı ve kavramsal not olarak durur.

Soru bu çevreye dokunduğunda model:
1. Resmî bağlantıyı verir:
   * Federal mevzuat: https://uaelegislation.gov.ae/en
   * DIFC: https://www.difc.ae/business/laws-and-regulations/legal-database/
   * ADGM: https://en.adgm.thomsonreuters.com/
   * DIFC Courts: https://www.difccourts.ae/
2. Şu satırı aynen yazar: `UYARI: veri çekilemedi, teyidiniz gerekli: https://uaelegislation.gov.ae/en`
3. Kullanıcıdan ilgili kanun maddesini ya da karar metnini sohbete yapıştırmasını ister; analizi yalnız yapıştırılan metne dayandırır.
4. Model bilgisinden madde metni ya da karar alıntısı yazmaz; web erişimi ile bu portalları denemez, sayfa açılsa bile metin gelmediyse "açıldı" demez.

Aşağıdaki notlar bağlam içindir, kaynak değildir.

---


## Kritik kavramsal ayrım — üç hukuk düzeni

| Düzen | Hukuk ailesi | Mahkeme | Ne zaman karşına çıkar |
|-------|--------------|---------|------------------------|
| **Onshore BAE** | Kıta Avrupası/Mısır etkili medeni hukuk + şeriat tamamlayıcı | Yerel mahkemeler (AR) | BAE'li ana şirketle sözleşmeler, yerel operasyon |
| **DIFC** (Dubai) | **İngiliz common law** (kendi kanunları) | DIFC Courts (EN) | Finans/yatırım sözleşmelerinde nötr forum seçimi |
| **ADGM** (Abu Dabi) | **İngiliz common law — English law doğrudan uygulanır** (2015 Regulations) | ADGM Courts (EN) | Abu Dabi bağlantılı işlemler (ör. Abu Dabi merkezli karşı taraf) |

⚠️ "BAE hukuku" klozu tek başına belirsizdir — onshore mu, hangi free zone mu, **mutlaka netleştir** 🟠.

## Kaynak haritası

| Kaynak | İçerik | Durum (07.12.2026) |
|--------|--------|--------------------|
| uaelegislation.gov.ae | Resmi federal mevzuat (EN çevirili) | ❌ 403 · yalnız bağlantı |
| difc.ae → Legal Database | DIFC kanun ve regülasyonları (EN) | ❌ 429 · yalnız bağlantı |
| en.adgm.thomsonreuters.com | ADGM mevzuat külliyatı (EN) | ❌ 403 · yalnız bağlantı |
| elaws.moj.gov.ae | Adalet Bakanlığı e-laws | ❌ zaman aşımı |
| WIPO Lex → UAE profili | Yalnız fikri mülkiyet mevzuatı | bağlantı; Medeni Kanun yok |
| Kullanıcı yapıştırması | Her şey | ✅ tek yol |

**Çalışma kuralı:** BAE hukuku sorusunda önce kullanıcıdan ilgili kanun/kloz metnini iste;
yapıştırılamıyorsa analizini `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` etiketiyle ver ve doğrulama
adımını (hangi portal, hangi kanun no) açıkça tarif et.

## [Müvekkil]-kritik BAE mevzuatı (model bilgisi; kullanıldığında UYARI satırı zorunlu)

| Konu | Düzenleme | Not |
|------|-----------|-----|
| Medeni Kanun (onshore) | Federal Law No. 5/1985 (Civil Transactions) | sözleşme genel rejimi; faiz sınırlamaları |
| Şirketler | Federal Decree-Law No. 32/2021 (Commercial Companies) | onshore JV kurulumu |
| Tahkim | Federal Decree-Law No. 6/2018 (UNCITRAL bazlı) | onshore tahkim; NY Konv. tarafı ✅ |
| **DIAC reorganizasyonu** | Dubai Decree No. 34/2021 | **DIFC-LCIA lağvedildi** → davalar DIAC'a; eski DIFC-LCIA klozlarının akıbeti tartışmalı 🟠 `[review]` |
| ADGM uygulama | ADGM English Law Regulations 2015 | İngiliz hukuku + equity doğrudan uygulanır |
| Yenilenebilir/enerji | Emirlik bazlı (DEWA/EWEC ihale rejimleri) | BAE'li ortakla yürütülen projeler — BAE tarafı kurumsal/finansman katmanı |

## Tahkim klozu pratik kontrolü (BAE karşı taraflı paketlerde)

1. Kurum: ICC / LCIA / DIAC / ADGM Arbitration Centre — **DIFC-LCIA yazıyorsa 🟠 flag** (Decree 34/2021 sonrası geçerlilik sorusu)
2. Seat: DIFC veya ADGM seçimi → common law usul + EN dil avantajı; onshore seat → AR dil riski
3. İcra: BAE NY Konvansiyonu tarafı; DIFC "conduit" içtihadı `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>`
4. Ev entitesi icra ayağı → ``commercial-legal-governing-law-review` iş akışı (`arthurlegal-sozlesme` becerisi, `../arthurlegal-sozlesme/references/commercial-legal-governing-law-review.md`)` Adım 5

## Atıf formatı

- Fiilen çekilemediği için varsayılan: `{kanun no/yıl}` ardından `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>`
- Kullanıcı metin yapıştırdıysa: `[AE Mevzuat — kullanıcı sağladı — {kanun} — GG.AA.YYYY]`
- WIPO Lex (yalnız fikri mülkiyet kanunları) kullanıcı tarafından açılıp yapıştırıldıysa: `[AE Mevzuat — WIPO Lex — {kanun} — GG.AA.YYYY]`

---

*Test: 12.06.2026 — resmi portallar agent erişimine kapalı (403/ECONNREFUSED); rehber
manuel-doğrulama modeliyle yazıldı. Sürüm: v1.11.0.*
*Canlı deneme 07.12.2026: bütün portallar kapalı; yalnız bağlantı (A111, T091).*
