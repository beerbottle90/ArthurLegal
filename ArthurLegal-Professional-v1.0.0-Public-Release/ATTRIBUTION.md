# Atıf · ArthurLegal Professional v1.0.0

## ArthurLegal Professional (Profesyonel)

* **Author** (kod ve içerik üretimi): Claude (Anthropic), Opus 5.5 (`claude-opus-5-5`)
* **Knowledge base** (temel iskelet): Anthropic, [claude-for-legal](https://github.com/anthropics/claude-for-legal) (Apache 2.0)

## Türetme notu

Paylaşılan referanslar (MCP entegrasyon rehberleri, kanun kısaltmaları ve konu rehberleri) öteki ArthurLegal
paketleriyle tek kaynaktan (`ortak-rehberler/`) üretilir. Pakete özgü rehberler bu paket için yazıldı; dayandıkları
maddeler 2026-12-04 tarihinde mevzuat.gov.tr'den canlı okundu.

## Lisans

Paketin lisansı için bkz. [LICENSE](LICENSE). Paketin türetildiği üçüncü taraf bilgi tabanı (Anthropic
`claude-for-legal`) **Apache License 2.0** altındadır; bildirim
[LICENSE-APACHE-2.0-THIRD-PARTY.txt](LICENSE-APACHE-2.0-THIRD-PARTY.txt) dosyasında korunur ve kaldırılamaz.

## Veri kaynakları

**MCP:** ArthurLegal MCP; Türkiye ucu [`arthur-tr-hukuk-mcp`](https://github.com/beerbottle90/arthurlegal-mcp/tree/master/arthur-tr-hukuk-mcp) (MIT; uç bilgisi [saidsurucu](https://github.com/saidsurucu)'nun yargi-mcp ve mevzuat-mcp projelerinden).

**Tapu-kadastro:** TKGM Parsel Sorgu (bilgi amaçlı; malik, şerh, rehin içermez), ArthurTapu (`tkgm-mcp`, MIT) üzerinden; OpenStreetMap Nominatim (© OpenStreetMap katkıcıları, ODbL).

> **Bu paket hiçbir API anahtarı ve gerçek kişi ya da kurum verisi içermez.** Profil alanları `[DOLDURUN]` yer tutucusuyla gelir.

## Önemli

Çıktılar bilgilendirmedir, hukuki görüş değildir. Model hata yapabilir; önemli kararlardan önce bir avukata danışın.
