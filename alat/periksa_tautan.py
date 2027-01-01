"""Memeriksa semua tautan di index.html.

Jalankan: python3 alat/periksa_tautan.py
Hasilnya empat kelompok: RUSAK (halaman tidak ada atau situs mati), DITUTUP
(lowongannya sudah ditutup), CEK MANUAL
(situs menolak pemeriksa otomatis, biasanya tetap terbuka di browser), dan BAIK.
"""
import concurrent.futures as cf
import html
import pathlib
import re
import ssl
import urllib.error
import urllib.request

s = (pathlib.Path(__file__).resolve().parent.parent / "index.html").read_text(encoding="utf-8")
daftar = {html.unescape(u) for u in re.findall(r"https?://[^\s\"'<>`\\)]+", s)}
daftar = sorted(u for u in daftar if "${" not in u and "w3.org" not in u and "schema.org" not in u and not u.endswith("search?q="))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36", "Accept": "text/html,*/*", "Accept-Language": "id,en;q=0.8"}


def periksa(u):
    akhir = ""
    for _ in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25) as r:
                isi = r.read(200000).decode("utf-8", "replace")
                t = re.search(r"<title[^>]*>(.*?)</title>", isi, re.S | re.I)
                judul = html.unescape(t[1]).strip() if t else ""
                return ("DITUTUP" if "(Closed)" in judul else "BAIK"), u, r.status, r.geturl(), judul[:70]
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                return "RUSAK", u, e.code, "", ""
            akhir = str(e.code)
        except ssl.SSLError as e:
            akhir = "sertifikat: " + str(e)[:60]
        except Exception as e:
            akhir = str(getattr(e, "reason", e))[:80]
    mati = "Name or service" in akhir or "No address" in akhir
    return ("RUSAK" if mati else "CEK MANUAL"), u, akhir, "", ""


with cf.ThreadPoolExecutor(12) as p:
    hasil = sorted(p.map(periksa, daftar))
for k in ("RUSAK", "DITUTUP", "CEK MANUAL", "BAIK"):
    x = [h for h in hasil if h[0] == k]
    print(f"\n{k}: {len(x)}")
    for h in x:
        print("  " + " | ".join(str(i) for i in h[1:] if i))
if any(h[0] in ("RUSAK", "DITUTUP") for h in hasil):
    raise SystemExit(1)
