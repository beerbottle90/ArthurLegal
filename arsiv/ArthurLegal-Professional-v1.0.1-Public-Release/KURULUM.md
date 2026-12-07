# ArthurLegal Professional v1.0.1 kurulumu

> Türkçe kurulum rehberi; Azərbaycanca bölmə aşağıda. English → [INSTALLATION.md](INSTALLATION.md)
>
> Hedef ortam: [Claude.ai Projects](https://claude.ai/projects) (web). Süre: yaklaşık 10 dakika. Paket şimdilik ücretsizdir.

## Adım 1 · Proje oluşturun

[claude.ai](https://claude.ai) › **Projects** › **Create Project**. Proje adı: `ArthurLegal Profesyonel`.

## Adım 2 · Sistem talimatını yapıştırın

Projede **Set custom instructions** › [`SYSTEM_PROMPT.md`](SYSTEM_PROMPT.md) dosyasının tamamını yapıştırın › kaydedin.

## Adım 3 · Bilgi dosyalarını yükleyin

**Add content** › `knowledge/` altındaki dosyaları yükleyin:

```
knowledge/
├─ profesyonel-profili.md   ← önce bunu doldurun
└─ references/  (19 dosya)
```

## Adım 4 · Profili doldurun

[`knowledge/profesyonel-profili.md`](knowledge/profesyonel-profili.md) dosyasını yüklemeden önce `[DOLDURUN]` alanlarını kendi bilginizle doldurun.

## Adım 5 · ArthurLegal MCP bağlayıcısını ekleyin

Claude.ai › **Settings** › **Connectors** › **Add custom connector**, URL `https://arthurlegal-mcp.fly.dev/mcp` (auth yok).
Bağlayıcı yoksa asistan madde ve karar çekemez; dayanakları `UYARI: veri çekilemedi, teyidiniz gerekli: <bağlantı>` satırıyla işaretler.

## Adım 6 · Deneyin

Projede şunu yazın: *Şirketimiz 30 kişilik, az tehlikeli sınıfta. İş güvenliği uzmanı görevlendirmek zorunda mıyız?*

---

## Azərbaycanca

Paket hələlik pulsuzdur.

1. [claude.ai](https://claude.ai) › **Projects** › **Create Project**; ad: `ArthurLegal Peşəkar`.
2. **Set custom instructions** › [`SYSTEM_PROMPT.md`](SYSTEM_PROMPT.md) faylının hamısını yapışdırın.
3. **Add content** › `knowledge/` qovluğundakı faylları yükləyin; əvvəlcə `profesyonel-profili.md` faylında `[DOLDURUN]` sahələrini doldurun.
4. **Settings** › **Connectors** › **Add custom connector**, URL `https://arthurlegal-mcp.fly.dev/mcp`.

---

**Model:** Minimum Opus 5.5 · Medium / High effort tavsiye ederiz, bağlayıcı değildir.

Kurucular, profesyonel tarafta ideal sonuçlar için Opus 5.5 Extra efor öneriyor.

Güncelleme: yeni sürümde `SYSTEM_PROMPT.md` ve `knowledge/` dosyalarını değiştirin, kendi profil dosyanızı koruyun. Sürüm notları: [CHANGELOG.md](CHANGELOG.md)
