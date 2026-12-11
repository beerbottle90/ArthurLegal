---
name: legal-research-uk-mevzuat
description: >
  UK mevzuatini legislation.gov.uk WebFetch ile okur (Arthur'da UK araci yok);
  madde duzeyinde, yururluk tarihi ve degisiklik zinciriyle.
user-invocable: true
---

# UK Mevzuatı (legislation.gov.uk WebFetch)

## Ne zaman kullanılır

İngiliz hukuku uygulanacak hukuk seçilmişse; UK kanunu, ikincil düzenlemesi veya
belirli bir maddesi soruluyorsa; bir hükmün **belirli tarihteki** hâli gerekiyorsa.

## Ne zaman kullanılmaz

UK **içtihadı** için (Find Case Law ayrı bir servistir ve toplu/hesaplamalı
kullanım için ayrı lisans ister). AB hukuku için → `ab-mevzuat`.

## Yöntem

Arthur MCP'deki UK araçları 10.12.2026'da kaldırıldı (T105, A150; dönüş şartı A137). Yol `uk-legislation-rehberi.md`:

1. Enstrümanı tür/yıl/numara ile kimlikle (ör. `ukpga/2006/46`): `https://www.legislation.gov.uk/{tür}/{yıl}/{numara}`.
2. Madde düzeyine in: `https://www.legislation.gov.uk/{tür}/{yıl}/{numara}/section/{madde}/data.xml`; **yürürlük
   tarihini** kontrol et — UK mevzuatında yürürlüğe girmemiş veya yürürlükten kalkmış
   hükümler aynı sayfada durur.
3. Metne henüz işlenmemiş değişiklikleri (unapplied effects) rehberdeki yolla oku; konsolide metin ile yürürlükteki
   metin aynı olmayabilir.
4. Metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.legislation.gov.uk/`

## Sert kurallar

**Yürürlük durumu atfın içindedir.** "Yürürlükte" demeden önce tarihi doğrula;
UK'de bir hükmün kabul edilmiş ama yürürlüğe konmamış olması yaygındır.

Ham API XML/Atom döndürür — JSON bekleyen bir istemciye doğrudan bağlanmaz; XML'i oku.

Lisans: Open Government Licence v3.0 — atıf yükümlülüğü doğurur.

## Atıf

`[UK Legislation — {enstrüman} {madde} — yürürlük: {tarih} — çekim: GG.AA.YYYY]`

## Bilgi tabanı

`uk-legislation-rehberi.md`
