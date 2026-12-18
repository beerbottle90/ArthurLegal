# Connector Sağlık Durumu & Fallback Rehberi

> Mahkeme **birincil olarak Arthur MCP (`tr_`)** (Mevzuat + Yargı) kullanır. Karşılaştırmalı/yabancı hukuk gerektiğinde Arthur MCP'nin ülke önekli araçları (`de_` içtihat, `fr_`, `it_`, `us_`) kullanılır; Birleşik Krallık, AB, Japonya ve Azerbaycan için Arthur'da araç yoktur (10.12.2026), İrlanda ve Alman kanun maddesi için de yoktur (11.12.2026; İrlanda'da metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.irishstatutebook.ie/`), bu ülkelerde ve öneki olmayan ülkede aşağıdaki API/WebFetch yollarına başvurulur. Metin gelmezse cevaba UYARI satırı yazılır, metin model bilgisinden yazılmaz. Bu rehber, bir kaynak erişilemediğinde **çalışan alternatifi** verir.
> WebFetch satırlarının son canlı testi: **2026-06-28**; MCP satırlarında güncel durum için `status` çağrılır.

## ⚙️ API / WebFetch connector sağlık tablosu

| Jurisdiction | Birincil | Durum | Çalışan alternatif / yöntem |
|---|---|---|---|
| 🇹🇷 TR mevzuat/yargı | Arthur MCP (`tr_`) | ✅ | (MCP — birincil) |
| 🇬🇧 UK | legislation.gov.uk WebFetch (Arthur'da araç yok) | WebFetch | Metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.legislation.gov.uk/` |
| 🇺🇸 US mevzuat | api.govinfo.gov | ⚠️ API key | **Cornell LII** `law.cornell.edu/uscode` (no-key, ✅) |
| 🇺🇸 US içtihat | courtlistener.com/api | ✅ | — |
| 🇪🇺 AB | EUR-Lex CELLAR WebFetch, CELEX ile (Arthur'da araç yok) | WebFetch | `eur-lex.europa.eu` belge yolları JS kabuğu döndürür; metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://eur-lex.europa.eu/` |
| 🇪🇺 ECHR | hudoc.echr.coe.int | ⚠️ JS SPA | Query API `hudoc.echr.coe.int/app/query/results` (özel sözdizimi); düz WebFetch çalışmaz |
| 🇩🇪 DE | Kanun maddesi `gesetze-im-internet.de/{kısaltma}/__{paragraf}.html` WebFetch; içtihat ve NeuRIS Arthur MCP (`de_`) | ⚠️ aralıklı erişim | Bağlanmazsa **dejure.org** `dejure.org/gesetze/{KISALTMA}/{paragraf}.html` (atıfta dejure yazılır); ikisi de gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://www.gesetze-im-internet.de/` |
| 🇫🇷 FR | legifrance.gouv.fr | ✅ | — |
| 🇮🇹 IT | normattiva.it | ✅ | — |
| 🇯🇵 JP | laws.e-gov.go.jp WebFetch (Arthur'da araç yok) | WebFetch | Metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://laws.e-gov.go.jp/` |
| 🇷🇺 RU | pravo.gov.ru | ❌ ECONNREFUSED | **consultant.ru** `consultant.ru/document/...` (✅) |
| 🇦🇿 AZ | `e-qanun.az` WebFetch (Arthur'da araç yok; yürürlük statüsü doğrulanmaz) | ⚠️ anti-bot | Yedek **cis-legislation.com** (11 BDT ülkesi, EN/RU, resmî değil); metin gelmezse `UYARI: veri çekilemedi, teyidiniz gerekli: https://e-qanun.az/` |
| 🇨🇳 CN | HuggingFace dataset | ⚠️ gated/401 | **flk.npc.gov.cn** (resmî DB) / **gov.cn** (✅) |
| 🇷🇸 SR | paragraf.rs | ✅ | — |
| 🇨🇭 CH | Arthur MCP `ch_` (Fedlex resmî madde metni, OpenCaseLaw kararları); isteğe bağlı OpenCaseLaw.ch / Fedlex | (MCP) | metin gelmezse UYARI: https://www.fedlex.admin.ch/ |
| 🇹🇷 KAP | kap.org.tr | ✅ | — |

## Yargısal kullanım notu

- Mahkeme için **birincil kaynak daima Arthur MCP (`tr_`)'dir**; yabancı hukuk yalnızca **karşılaştırmalı** değer taşır ve gerekçede "karşılaştırmalı hukuk — bağlayıcı değil" notuyla anılır.
- ❌/⚠️ işaretliler bu test ortamına özgü olabilir (IP/geo/JS); kritik kullanımda yeniden doğrula.
- Atıf disiplini değişmez: her dayanak ilgili kaynaktan **verbatim** çekilir (`[CourtListener — ...]`, `[OpenCaseLaw.ch — ...]`).

---

> **Toplam 15 dış kaynak** (TR hariç): 6'sı MCP üzerinden · 5 ✅ sağlıklı · 3 ⚠️ kısıtlı/alternatifli · 1 ❌ (alternatif bulundu). Detaylı durum yukarıdaki tabloda.
