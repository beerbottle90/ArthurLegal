"""Bozuk girdi yerel sunucuyu ve tembel başlatıcıyı kapatmaz: derin iç içe JSON, geçersiz UTF-8 baytı, nesne olmayan
params ve arguments, eşlenmemiş vekil karakter ve çok uzun hata metni. arthurlegal-mcp'deki mcpcore düzeltmesinin
(bozuk girdi oturumu düşürmez) yerel karşılığı.

Yerel sunucu gerçek süreç olarak (al.py sunucu) sahte kökte koşar, test_istemci.py'deki gibi; uzak uç kapalı bir
porttur, ağa çıkılmaz. Tembel başlatıcı test_tembel.py'deki sahte sunucuyla koşar.

    python -m unittest tests.test_yerel_saglamlik
"""

from __future__ import annotations

import json
import os
import queue
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

BURASI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BURASI / "tests"))

from test_istemci import ENV, sahte_kok  # noqa: E402
from test_tembel import SAHTE, Oturum  # noqa: E402

DERIN = 100_000  # iç içe dizi düzeyi; yorumlayıcının özyineleme sınırının çok üstünde


def _derin(kimlik) -> bytes:
    return ('{"jsonrpc": "2.0", "id": %d, "method": "ping", "params": {"x": ' % kimlik
            + "[" * DERIN + "]" * DERIN + "}}\n").encode("utf-8")


def _satir(m) -> bytes:
    return json.dumps(m).encode("utf-8") + b"\n"


class YerelSunucuTesti(unittest.TestCase):
    def test_bozuk_satirlar_sunucuyu_kapatmaz(self):
        with tempfile.TemporaryDirectory() as t:
            kok = Path(t) / "kok"
            sahte_kok(kok)
            surec = subprocess.Popen([sys.executable, "-B", str(kok / "bin" / "al.py"), "sunucu"],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=ENV)
            kuyruk = queue.Queue()
            threading.Thread(target=lambda: [kuyruk.put(json.loads(s)) for s in surec.stdout], daemon=True).start()
            try:
                satirlar = [
                    _derin(1),                                                        # derin iç içe
                    b'{"jsonrpc": "2.0", "id": 2, "method": "ping", "x": "\xff"}\n',  # geçersiz UTF-8 baytı
                    _satir({"jsonrpc": "2.0", "id": 3, "method": "ping", "params": [1]}),
                    _satir({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
                            "params": {"name": "arthurlegal_durum", "arguments": ["a"]}}),
                    _satir({"jsonrpc": "2.0", "id": 5, "method": "prompts/get", "params": {"name": "A" * 1_000_000}}),
                    # "\ud800" geçerli bir JSON kaçışı; hata metni onu geri verir
                    b'{"jsonrpc": "2.0", "id": 6, "method": "prompts/get", "params": {"name": "\\ud800"}}\n',
                    _satir({"jsonrpc": "2.0", "id": 9, "method": "ping"}),
                ]
                for s in satirlar:
                    surec.stdin.write(s)
                    surec.stdin.flush()
                gelen = {}
                while 9 not in gelen or 6 not in gelen or 5 not in gelen:
                    m = kuyruk.get(timeout=30)
                    gelen.setdefault(m.get("id"), []).append(m)
                self.assertEqual(gelen[None][0]["error"]["code"], -32700)          # derin iç içe: geçersiz JSON
                self.assertEqual(gelen[2][0]["result"], {})                         # bayt "?" oldu, istek işlendi
                self.assertEqual(gelen[3][0]["error"]["code"], -32602)
                self.assertEqual(gelen[4][0]["error"]["code"], -32602)
                uzun = gelen[5][0]["error"]["message"]
                self.assertLess(len(uzun), 2100)
                self.assertIn("kırpıldı, ", uzun)
                self.assertIn("Bilinmeyen istem: ?", gelen[6][0]["error"]["message"])
                self.assertEqual(gelen[9][0]["result"], {})                         # sunucu çalışıyor
                self.assertIsNone(surec.poll())
            finally:
                surec.stdin.close()
                surec.wait(10)


class TembelTesti(unittest.TestCase):
    def test_bozuk_satirlar_baslaticiyi_kapatmaz(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "sahte.py").write_text(SAHTE, encoding="utf-8")
            ortam = {"SAYAC": str(t / "sayac.txt"), "GECIKME": "0", "ARACLAR": "a"}
            eski = {k: os.environ.get(k) for k in ortam}
            try:
                o = Oturum(t, ortam)
                o.giris.write(_derin(1))
                o.giris.write(b"[1, 2]\n5\n")
                o.giris.flush()
                o.gonder({"jsonrpc": "2.0", "id": 2, "method": "ping", "params": [1]})
                o.gonder({"jsonrpc": "2.0", "id": 3, "method": "initialize",
                          "params": {"protocolVersion": "2025-06-18", "clientInfo": "metin"}})
                self.assertEqual(o.bekle(lambda m: m.get("id") == 2)["error"]["code"], -32602)
                self.assertEqual(o.bekle(lambda m: m.get("id") == 3)["result"]["serverInfo"]["name"], "sahte")
                # başlatıcı çalışıyor (gerçek sunucu açıldı; istek ona aktarılır)
                self.assertEqual(o.istek(4, "tools/list")["result"]["tools"][0]["name"], "a")
                o.kapat()
            finally:
                for k, v in eski.items():
                    os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


if __name__ == "__main__":
    unittest.main()
