---
name: legal-research-jp-mevzuat
description: >
  Japon ulusal mevzuatini e-Gov API v2 uzerinden okur; imza veya uyusmazlik
  tarihindeki metin icin as-of-date cekim destekler.
user-invocable: true
---

# Japon Mevzuatı (e-Gov API v2)

## Ne zaman kullanılır

Japon kanunu, kabine kararnamesi veya bakanlık yönetmeliği soruluyorsa; Japon
karşı taraf veya Japon hukuku uygulanacak bir enstrüman kapsamdaysa.

## Yöntem

Arthur MCP'deki Japonya araçları 10.12.2026'da kaldırıldı (T105, A150; dönüş şartı A137). Yol `japan-egov-api-rehberi.md`:

1. Mevzuatı bul: `https://laws.e-gov.go.jp/api/2/keyword?keywords={Japonca terim}` → `law_id` al.
2. Metni çek: `https://laws.e-gov.go.jp/api/2/law_data/{law_id}`.
3. Yürürlük ve tadil durumunu yanıttaki `current_revision_status` ve `repeal_status` alanlarından oku.
4. İmza veya uyuşmazlık tarihindeki metin gerekiyorsa `?asof=YYYY-MM-DD` kullan
   **ve bunu atıfta belirt**.
5. Metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://laws.e-gov.go.jp/`

## Sert kurallar

**Otoritatif metin YALNIZCA Japoncadır.** Japanese Law Translation çevirileri
gayriresmîdir ve bağlayıcı metin olarak atıf verilemez; yalnız anlama yardımcısıdır.

**Japon içtihadı bu API'de YOKTUR.** Sorulursa kontrol edilmiş gibi ima etme,
yokluğunu söyle.

Lisans: Government of Japan Standard Terms of Use v2.0 (CC BY 4.0 uyumlu).

## Atıf

`[JP Mevzuat — e-Gov — {kanun adı} — law_id {id} — asof {tarih} — çekim: GG.AA.YYYY]`

## Bilgi tabanı

`japan-egov-api-rehberi.md` · `japan-legislation-rehberi.md`
