# Sürüm Bilgisi

**Sürüm:** 1.2.14
**Yayın tarihi:** 2026-12-24
**Önceki sürüm:** 1.2.13
**Lisans:** Proprietary, Non-Commercial (bkz. [LICENSE](LICENSE)); `claude-for-legal` bileşenleri Apache 2.0

## Semver özeti

- **Major (1.x.x):** Geriye uyumsuz mimari değişiklik
- **Minor (x.1.x):** Geriye uyumlu yeni plugin / dal / rol / referans ekleme
- **Patch (x.x.1):** Hata düzeltme, içerik güncelleme

## Bu sürümde

**v1.2.14 · Birleşik Krallık araçla.** Bağlantı sağlığı rehberi Arthur'un `uk_` araçlarını (mevzuat, Supreme Court ve tribunal kararları) sayar; yabancı kaynak tablosunda Birleşik Krallık içtihat bağlantısı var. Sistem talimatı değişti, elle kurulumda yeniden yapıştırın.

**v1.2.13 · Kaynağı kalmayan ülkeler.** Arthur'da kaynağı kalmayan yargı çevrelerinin rehber yolları rehberlerden ve sistem talimatından çıktı; bu ülkelerde metin kullanıcıdan, yoksa UYARI satırı. Sistem talimatı değişti, elle kurulumda yeniden yapıştırın.

**v1.2.12 · İsviçre içtihadı Arthur'da.** İsviçre kararları Arthur MCP'nin `ch_search_decisions` ve `ch_get_decision` araçlarıyla; atıf aracın kendi künye alanından. `yargi-mcp-rehberi.md` ve bağlantı sağlığı rehberinde `tr_` 26 araç. Sistem talimatı değişti, elle kurulumda yeniden yapıştırılır.

**v1.2.11 · Kaldırılan araçlar ve rehber yolları.** Rehberler metni getirmeyen araçların kaldırılmasına ve onaylı WebFetch yollarına göre güncellendi; sistem talimatında yalnız sürüm satırları değişti.

**v1.2.10 · Ürün adı Arthur.** Sistem talimatında, rehberlerde ve belgelerde ürün adı Arthur, tapu aracı ArthurTapu oldu; sistem talimatı değişti, elle kurulumda yeniden yapıştırılır.

**v1.2.9 · 19 kurum kaynağı.** `yargi-mcp-rehberi.md` kurum ve kurul kararlarında bugün 19 kaynağı anlatır; güncel liste `tr_kurum_listesi`. Sistem talimatında yalnız sürüm satırları değişti.

**v1.2.8 · Lisans (A28).** `LICENSE` §2'ye (e) kendi işi için kullanım eklendi, §9 yenilendi. Sistem talimatında yalnız sürüm satırları değişti.

**v1.2.7 · ArthurMask Mac'te de; gerekçe etiketi; haftalık denetim düzeltmeleri.** Sistem talimatı: ArthurMask notu Windows ya da Apple Silicon Mac. ArthurMask belgeleri ve rehberleri Mac gereksinimini söyler; gerekçede mevzuat etiketi sistem talimatındaki biçimle; `yargi-mcp-rehberi.md` sabit arşiv sayısı yerine `status`; kısayol adlarında orta nokta; README'deki mutlak "uydurmaz" ifadesi kaldırıldı.

**v1.2.6 — İçtihat araştırma disiplini; `tr_ictihat_ara` ilgiye göre sıralar.** Sistem talimatı (Üretim ilkeleri madde 3): soru mahkemenin kendi diliyle ve en az üç ifadeyle aranır, aksi yöndeki karar ayrıca aranır, "karar bulunamadı" denirken sorgu ve okunan aday sayısı yazılır, kıyasla varılan sonuç yerleşik içtihat gibi sunulmaz. `tr_ictihat_ara` sonuçları ilgiye göre sıralar (`sort="ilgi"`), güncel uygulama için `sort="yeni"`; `tr_ictihat_semantik_ara` keşif aracı değildir: `yargi-mcp-rehberi.md`, `mevzuat-mcp-rehberi.md`, `yargi-arastirma` kitapçığı (`emsal-tarama`).

**v1.2.5 — Haftalık denetim düzeltmeleri; hesap kartlarında faiz ve işçilik alacağı.** Sistem talimatı: tapu araçları yerel kurulumda öneksizdir; ArthurMask Windows'ta ve Mac'te (Apple Silicon, macOS 14 ve sonrası) çalışır; Arthur MCP 132 araç, `hesap_faiz` ve `hesap_iscilik_alacagi` eklendi. `tr_ictihat_ara` idari yargıda yalnız Danıştay kararlarını getirir; ÇED Yönetmeliği araması `types=["KKY"]` ile yapılır. Yürürlük tarihi geçen değişiklikler (CMK m. 231, HMK m. 362/1-a, 7589 sayılı Kanun) işlendi (CHANGELOG).

**v1.2.4 — OpenSanctions satırı çıkarıldı.** `connector-saglik-fallback-rehberi.md`'deki OpenSanctions API satırı (anahtar ve kabuk çağrısı) kaldırıldı.

**v1.2.3 — ÖTV davasında yargı yolu.** `otv-rehberi.md`'de ÖTV mahsup ve iade reddine karşı dava ilk derecede vergi mahkemesinde; Danıştay temyiz aşamasıdır. `tr_ictihat_semantik_ara` tarih aralığının iki ucunu da alır.

**v1.2.2 — Madde atfı örneği genel dille.** `mevzuat-mcp-rehberi.md`'deki örnek hata belirli bir belge yerine genel bir buluş klozu üzerinden anlatılıyor; SMK m. 120'nin "tam hak talebi" şartı eklendi.

**v1.2.1 — Madde atfı düzeltmeleri.** Laboratuvardaki madde atfı denetiminden 1.2.0'da eksik kalan düzeltmeler (damga vergisi nüsha kuralı, HMK m. 297 başlığı, kanun kısaltmaları, CMK m. 231/5-6, HMK m. 187 ve 190) ve OpenSanctions API anahtarının bağlantı rehberinden çıkarılması.

**v1.2.0 — Adliye dalgası.** 12 plugin (istinaf daire ve kalemi, ortak araştırma, karar yayımı eklendi), 56 skill, 10 mahkeme türü profili, 7 izleyici, 36 referans. İçtihat künyesi doğrulaması ve karşı görüş taraması. Arthur Windows kurulumunda (Setup 2.5.0) Courthouse modülü: tek dosya, masaüstünde Courthouse, Tapu ve ArthurMask simgeleri. Yazılan her kanun maddesi resmî metinden çekilip başlık ve içerikle eşleştirildi.

**v1.1.1 — Canlı veri uyarısı.** Çekilemeyen bilgi köşeli ayraçlı etiket yerine açıkça `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` ile yazılır; bağlantı resmî giriş sayfasıdır, uydurulmaz.

**v1.1.0 — Tapu-kadastro.** Arthur MCP'nin `tkgm_` araçları kaynak listesinde: parsel TKGM Parsel Sorgu'dan canlı gelir (bilgi amaçlı; bilirkişi raporu ve kadastro kaydı yerine geçmez). `tapu-kadastro-rehberi.md` eklendi. GİB özelge aramasındaki `phrase` süzgeci yoktu (arama metni gitmiyordu), `query` oldu. Türkiye 0.5.0.

**v1.0.5 — Madde doğrulama kapısı.** Gerekçe, tensip zaptı ve usul belgelerinin gövdesindeki her madde numarası da atıftır: bu sohbette çekilmiş olmalı ve maddeye yüklenen içerik başlık ve metinle örtüşmeli. HMK m. 269 ile 278 bilirkişi haritası ve diğer yanlış madde atıfları resmî metne göre düzeltildi (CHANGELOG).

**v1.0.4 — İçtihat tarih süzgeci ve araştırma rehberleri.** Bedesten tek taraflı tarih aralığını sessizce yok sayıyordu; yalnız `date_from` ile yapılan içtihat araması süzgeçsiz dönüyordu. Türkiye backend'i 0.4.0 bunu düzeltti; `yargi-mcp-rehberi.md` ve `mevzuat-mcp-rehberi.md` yenilendi (tarih kontrolü, yerel arşivin kurum bazında gerçek kapsamı, `konu` ön elemesi ve ölçülmüş sınırları). Talimat metni yalnız sürüm etiketinde değişti.

**v1.0.3 — Süre düzeltmeleri.** CMK itiraz, KYOK'a itiraz, istinaf ve temyiz süreleri 7499 s.K.'ya göre iki hafta; istinaf ve temyizde başlangıç gerekçeli hükmün tebliği. 6183 m. 58 ödeme emrine itiraz 15 gün. Talimat metni değişmedi.

**v1.0.2 — ArthurMask.** Dosya belgeleri Claude'a verilmeden önce kullanıcının Windows bilgisayarında maskelenebilir (yalnız Claude Desktop). Sistem talimatına ArthurMask bölümü, `arthur-mask-rehberi.md` referansı, `ARTHUR-MASK.md` kullanım rehberi eklendi.

> **12 plugin kurulu** (toplam 56 skill), 10 mahkeme profili, 7 izleyici, 36 referans. Tamamı yargısal/tarafsız çerçevededir.

v1.0.0 — **Arthur Courthouse** ilk sürüm. Türk **yargı mensubu** (mahkeme hâkimleri + mahkeme kalem memurlukları) için **yargısal / tarafsız** decision-support asistanı. Diğer Arthur paketlerinden farkı: savunuculuk değil, **tarafsızlık + sıfır-halüsinasyon atıf** disiplini.

**Mimari:** 4 dal × 2 rol = **8 plugin** matrisi.

| Dal | Hâkim | Kalem |
|---|---|---|
| Hukuk (HMK) | `hukuk-hakim` | `hukuk-kalem` |
| Ceza (CMK) | `ceza-hakim` | `ceza-kalem` |
| İdari (İYUK) | `idari-hakim` | `idari-kalem` |
| Vergi (VUK+İYUK) | `vergi-hakim` | `vergi-kalem` |

Detay → [CHANGELOG.md](CHANGELOG.md)
