# ArthurLegal Personal v1.0.1 kurulumu

> Türkçe kurulum rehberi; Azərbaycanca bölmə aşağıda. English → [INSTALLATION.md](INSTALLATION.md)
>
> Hedef ortam: [Claude.ai Projects](https://claude.ai/projects) (web). Süre: yaklaşık 10 dakika.

## Adım 1 · Proje oluşturun

[claude.ai](https://claude.ai) › **Projects** › **Create Project**. Proje adı: `ArthurLegal Bireysel`.

## Adım 2 · Sistem talimatını yapıştırın

Projede **Set custom instructions** › [`SYSTEM_PROMPT.md`](SYSTEM_PROMPT.md) dosyasının tamamını yapıştırın › kaydedin.

## Adım 3 · Bilgi dosyalarını yükleyin

**Add content** › `knowledge/` altındaki dosyaları yükleyin:

```
knowledge/
├─ bireysel-profili.md   ← önce bunu doldurun
└─ references/  (15 dosya)
```

## Adım 4 · Profili doldurun

[`knowledge/bireysel-profili.md`](knowledge/bireysel-profili.md) dosyasını yüklemeden önce `[DOLDURUN]` alanlarını kendi bilginizle doldurun.

## Adım 5 · ArthurLegal MCP bağlayıcısını ekleyin

Claude.ai › **Settings** › **Connectors** › **Add custom connector**, URL `https://arthurlegal-mcp.fly.dev/mcp` (auth yok).
Bağlayıcı yoksa asistan madde ve karar çekemez; dayanakları `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` satırıyla işaretler.

## Adım 6 · Deneyin

Projede şunu yazın: *Ev sahibim kiraya yüzde 60 zam istiyor, kabul etmek zorunda mıyım?*

---

## Azərbaycanca

1. [claude.ai](https://claude.ai) › **Projects** › **Create Project**; ad: `ArthurLegal Fərdi`.
2. **Set custom instructions** › [`SYSTEM_PROMPT.md`](SYSTEM_PROMPT.md) faylının hamısını yapışdırın.
3. **Add content** › `knowledge/` qovluğundakı faylları yükləyin; əvvəlcə `bireysel-profili.md` faylında `[DOLDURUN]` sahələrini doldurun.
4. **Settings** › **Connectors** › **Add custom connector**, URL `https://arthurlegal-mcp.fly.dev/mcp`.

---

**Model:** Minimum Opus 5.5 · Medium / High effort tavsiye ederiz, bağlayıcı değildir.

Kurucular, profesyonel tarafta ideal sonuçlar için Opus 5.5 Extra efor öneriyor.

Güncelleme: yeni sürümde `SYSTEM_PROMPT.md` ve `knowledge/` dosyalarını değiştirin, kendi profil dosyanızı koruyun. Sürüm notları: [CHANGELOG.md](CHANGELOG.md)
