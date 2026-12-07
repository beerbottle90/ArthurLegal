# ArthurLegal Personal v1.0.1 installation

> English installation guide. Türkçe → [KURULUM.md](KURULUM.md)
>
> Target: [Claude.ai Projects](https://claude.ai/projects) (web). Time: about 10 minutes.

1. [claude.ai](https://claude.ai) › **Projects** › **Create Project**. Name: `ArthurLegal Personal`.
2. **Set custom instructions** › paste the whole of [`SYSTEM_PROMPT.md`](SYSTEM_PROMPT.md) › save.
3. **Add content** › upload the files under `knowledge/` (15 references and `bireysel-profili.md`). Fill in the `[DOLDURUN]` fields of the profile first.
4. **Settings** › **Connectors** › **Add custom connector**, URL `https://arthurlegal-mcp.fly.dev/mcp` (no auth). Without it the assistant cannot fetch articles or decisions and marks every basis with `UYARI: veri çekilemedi, teyidiniz gerekli: <link>`.
5. Try: *My landlord wants a 60 percent rent increase. Do I have to accept it?*

**Model:** Minimum Opus 5.5 · Medium / High effort tavsiye ederiz, bağlayıcı değildir.

Kurucular, profesyonel tarafta ideal sonuçlar için Opus 5.5 Extra efor öneriyor.

Updating: replace `SYSTEM_PROMPT.md` and `knowledge/` with the new version and keep your own profile file. Release notes: [CHANGELOG.md](CHANGELOG.md)
