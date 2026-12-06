"""T078 Windows denemesinin yardımcısı (t078_windows_denemesi.ps1 çağırır; pakete girmez).

Bilgisayardaki Python'la (kurulumun gömülü Python'una dayanmaz: kurulum deneme sırasında silinir) çalışır, depodaki
istemci kodunu (ortak, al_arayuz, claude_ayari) kullanır. Her komut stdout'a tek satır JSON yazar; hata olursa
{"hata": ...} yazar ve 1 döner. Kayıt içeriği yazılmaz, yalnız kimlik, başlık ve sayılar.

    yaz --kok K --soru S [--soru S2 ...]   kurulu yerel sunucuyu (Claude Desktop'un girdisiyle) başlatır, her soru için
                                           al_masaya_yaz çağırır, sonra al_gecmis listesini döner
    liste --kok K                          kurulu yerel sunucunun al_gecmis listesi (Geçmiş ekranının listesi)
    eski-yaz --klasor F --baslik B         F'ye (3.6.0'ın yeri: <kök>\\veri\\masa-gecmisi) al_arayuz.Gecmis ile bir kayıt
    sahte-eski --kaynak DOSYA --hedef F --kimlik ID --baslik B
                                           kaynak kaydın kopyası, kimliği ve başlığı değişmiş olarak F'ye
    say --klasor F                         F'deki kayıt dosyaları (2*.json): sayı ve kimlikler
    sil --klasor F --baslik-onek P         F'de başlığı P ile başlayan kayıtları Gecmis.sil ile siler (yalnız deneme kayıtları)
    geri-yukle --kaynak S                  S'deki kayıtları ortak.masa_gecmisini_tasi ile yeni yere taşır (dizin birleşir)
"""
from __future__ import annotations

import argparse
import json
import os
import queue
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

ISTEMCI = Path(__file__).resolve().parents[2] / "istemci"
sys.path.insert(0, str(ISTEMCI))
sys.path.insert(0, str(ISTEMCI / "arayuz"))
KAYIT = re.compile(r"^\d{8}-\d{6}-[0-9a-f]{6}\.json$")


def yaz_json(veri) -> None:
    sys.stdout.write(json.dumps(veri, ensure_ascii=True) + "\n")
    sys.stdout.flush()


class Sunucu:
    """Claude Desktop'un yaptığı gibi: yapılandırmadaki komutu başlatır, stdio üzerinden JSON-RPC konuşur
    (tests/mac_kurulum_denetimi.py ile aynı)."""

    def __init__(self, girdi: dict):
        bayrak = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self.p = subprocess.Popen([girdi["command"], *girdi["args"]], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, env={**os.environ, **girdi.get("env", {})}, text=True,
                                  encoding="utf-8", creationflags=bayrak)
        self.kuyruk: queue.Queue = queue.Queue()
        self.no = 0
        threading.Thread(target=self._oku, daemon=True).start()
        threading.Thread(target=self._hata_oku, daemon=True).start()
        self.hata = []

    def _oku(self):
        for satir in self.p.stdout:
            try:
                self.kuyruk.put(json.loads(satir))
            except ValueError:
                pass

    def _hata_oku(self):
        for satir in self.p.stderr:
            self.hata.append(satir)
            del self.hata[:-40]

    def _gonder(self, ileti: dict):
        self.p.stdin.write(json.dumps(ileti) + "\n")
        self.p.stdin.flush()

    def iste(self, metod: str, params: dict | None = None, zaman: float = 120) -> dict:
        self.no += 1
        self._gonder({"jsonrpc": "2.0", "id": self.no, "method": metod, "params": params or {}})
        bitis = time.time() + zaman
        while time.time() < bitis:
            try:
                m = self.kuyruk.get(timeout=max(0.1, bitis - time.time()))
            except queue.Empty:
                break
            if m.get("id") == self.no:
                if "error" in m:
                    raise RuntimeError(f"{metod}: {m['error']}")
                return m
        raise TimeoutError(f"{metod}: {zaman} sn içinde cevap gelmedi")

    def el_sikis(self) -> None:
        self.iste("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                 "clientInfo": {"name": "t078-windows-denemesi", "version": "1"}})
        self._gonder({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def kapat(self) -> str:
        try:
            self.p.stdin.close()
            self.p.wait(20)
        except (OSError, subprocess.TimeoutExpired):
            self.p.kill()
        return "".join(self.hata)[-600:]


def sunucu_girdisi(kok: Path) -> dict:
    """Claude Desktop yapılandırmasındaki arthurlegal-yerel girdisi; bulunamazsa kurulumun kendi komutu."""
    try:
        import claude_ayari
        for yol in claude_ayari.yapilandirma_yollari():
            try:
                girdi = json.loads(Path(yol).read_text(encoding="utf-8"))["mcpServers"]["arthurlegal-yerel"]
            except (OSError, ValueError, KeyError, TypeError):
                continue
            if Path(girdi["command"]).exists():
                return girdi
    except Exception:  # noqa: BLE001 (yedek yol aşağıda)
        pass
    return {"command": str(kok / "runtime" / "python.exe"), "args": ["-B", str(kok / "bin" / "al.py"), "sunucu"]}


def gecmis_listesi(s: Sunucu) -> list:
    r = s.iste("tools/call", {"name": "al_gecmis", "arguments": {"islem": "listele", "en_fazla": 500}})["result"]
    return [{"id": k.get("id"), "baslik": k.get("baslik")} for k in r["structuredContent"]["kayitlar"]]


def komut_yaz(a) -> dict:
    s = Sunucu(sunucu_girdisi(Path(a.kok)))
    try:
        s.el_sikis()
        for soru in getattr(a, "soru", None) or []:
            r = s.iste("tools/call", {"name": "al_masaya_yaz", "arguments": {"soru": soru, "cevap": "T078 deneme cevabı."}})
            if r.get("result", {}).get("isError"):
                raise RuntimeError(f"al_masaya_yaz hata döndü: {soru}")
        liste = gecmis_listesi(s)
    finally:
        hata = s.kapat()
    return {"liste": liste, "sayi": len(liste), "sunucu_stderr_sonu": hata[-300:] if not liste else ""}


def komut_eski_yaz(a) -> dict:
    import al_arayuz
    r = al_arayuz.Gecmis(a.klasor).kaydet({"ekran": "sohbet", "kategori": "claude", "tur": "cevap", "baslik": a.baslik})
    return {"id": r["id"]}


def komut_sahte_eski(a) -> dict:
    veri = json.loads(Path(a.kaynak).read_text(encoding="utf-8"))
    veri["id"], veri["baslik"] = a.kimlik, a.baslik
    hedef = Path(a.hedef)
    hedef.mkdir(parents=True, exist_ok=True)
    (hedef / (a.kimlik + ".json")).write_text(json.dumps(veri, ensure_ascii=False, separators=(",", ":")),
                                               encoding="utf-8")
    return {"id": a.kimlik}


def komut_say(a) -> dict:
    try:
        adlar = sorted(x for x in os.listdir(a.klasor) if KAYIT.match(x))
    except FileNotFoundError:
        return {"var": False, "sayi": 0, "kimlikler": []}
    return {"var": True, "sayi": len(adlar), "kimlikler": [x[:-5] for x in adlar]}


def komut_sil(a) -> dict:
    import al_arayuz
    g = al_arayuz.Gecmis(a.klasor)
    silinen = []
    for ad in sorted(os.listdir(a.klasor)) if os.path.isdir(a.klasor) else []:
        if not KAYIT.match(ad):
            continue
        try:
            baslik = str(json.loads(Path(a.klasor, ad).read_text(encoding="utf-8")).get("baslik") or "")
        except (OSError, ValueError):
            continue
        if baslik.startswith(a.baslik_onek):
            g.sil(ad[:-5])
            silinen.append(ad[:-5])
    return {"silinen": silinen, "sayi": len(silinen)}


def komut_geri_yukle(a) -> dict:
    import ortak
    if ortak.MASA_GECMISI is None:
        raise RuntimeError("ev klasörü bulunamadı (ortak.MASA_GECMISI yok)")
    return {"sonuc": ortak.masa_gecmisini_tasi(eski=Path(a.kaynak)), "yeni": str(ortak.MASA_GECMISI)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    alt = ap.add_subparsers(dest="komut", required=True)
    p = alt.add_parser("yaz"); p.add_argument("--kok", required=True); p.add_argument("--soru", action="append")
    p = alt.add_parser("liste"); p.add_argument("--kok", required=True)
    p = alt.add_parser("eski-yaz"); p.add_argument("--klasor", required=True); p.add_argument("--baslik", required=True)
    p = alt.add_parser("sahte-eski")
    for ad in ("--kaynak", "--hedef", "--kimlik", "--baslik"):
        p.add_argument(ad, required=True)
    p = alt.add_parser("say"); p.add_argument("--klasor", required=True)
    p = alt.add_parser("sil"); p.add_argument("--klasor", required=True); p.add_argument("--baslik-onek", required=True)
    p = alt.add_parser("geri-yukle"); p.add_argument("--kaynak", required=True)
    a = ap.parse_args(argv)
    try:
        yaz_json({"yaz": komut_yaz, "liste": komut_yaz, "eski-yaz": komut_eski_yaz, "sahte-eski": komut_sahte_eski,
                  "say": komut_say, "sil": komut_sil, "geri-yukle": komut_geri_yukle}[a.komut](a))
        return 0
    except Exception as e:  # noqa: BLE001 (betik hatayı rapora yazar)
        yaz_json({"hata": f"{type(e).__name__}: {e}"[:600]})
        return 1


if __name__ == "__main__":
    sys.exit(main())
