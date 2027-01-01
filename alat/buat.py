#!/usr/bin/env python3
"""Membuat isi folder hasil/ dari index.html dan folder logo/.

  hasil/portal-tad.html      satu file HTML yang mengambil isi terbaru sendiri
  hasil/tema-blogspot.xml    tema Blogspot, cukup dipasang sekali
  hasil/blogspot.js          isi terbaru yang dibaca tema Blogspot
  hasil/pasang.js            isi terbaru yang dibaca portal-tad.html
  hasil/terbaru.json         penanda isi terbaru, dibuat GitHub Action
  hasil/versi.json           nomor versi

GitHub menjalankan skrip ini sendiri setiap index.html atau logo berubah.
Manual:  pip install pillow  lalu  python3 alat/buat.py
"""
import base64, hashlib, io, json, re, time
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

AKAR = Path(__file__).resolve().parent.parent
HASIL = AKAR / "hasil"
REPO = "kelpln/loker-alih-daya"
html = (AKAR / "index.html").read_text(encoding="utf-8")

# ---------- versi: hanya naik kalau sumbernya berubah ----------
sidik = hashlib.sha256()
for f in [AKAR / "index.html", Path(__file__), *sorted((AKAR / "logo").glob("*"))]:
    sidik.update(f.name.encode() + f.read_bytes())
sidik = sidik.hexdigest()
HASIL.mkdir(exist_ok=True)
berkas_versi = HASIL / "versi.json"
lama = json.loads(berkas_versi.read_text()) if berkas_versi.exists() else {}
if lama.get("sidik") == sidik and (HASIL / "tema-blogspot.xml").exists():
    print("Tidak ada perubahan.")
    raise SystemExit
versi = max(int(time.time()), lama.get("versi", 0) + 1)


def tanam(m):
    """Ganti alamat logo/xxx.png dengan isi gambarnya (WebP)."""
    gambar = Image.open(AKAR / m[1]).convert("RGB").resize((128, 128), Image.LANCZOS)
    b = io.BytesIO()
    gambar.save(b, "WEBP", quality=86, method=6)
    return '"data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode() + '"'


mandiri = re.sub(r'"(logo/[\w.-]+)"', tanam, html)


def xhtml(s):
    """Rapikan HTML supaya sah sebagai XML."""
    s = re.sub(r"<(\w[^<>]*?)\s(hidden|selected|checked|disabled|open|novalidate)(?=[\s>])", r'<\1 \2="\2"', s)
    return re.sub(r"<(input|br|img|meta|link|hr)\b([^<>]*?)/?>", r"<\1\2/>", s)


def antara(s, awal, akhir):
    i = s.index(awal) + len(awal)
    return s[i:s.index(akhir, i)]


css = re.sub(r"@font-face\{.*?\}\n?", "", antara(mandiri, "<style>", "</style>"), count=1)
skrip_awal = antara(mandiri, "<script>", "</script>").strip()
badan = antara(mandiri, "<body>", "</body>")
markup, skrip = badan[:badan.index("<script>")], antara(badan, "<script>", "</script>").strip()

artikel = '<a hidden="hidden" href="/search" id="art">Artikel</a>'
beranda = xhtml(markup.strip()).replace("Tips &amp; lapor</a>", "Tips &amp; lapor</a>" + artikel, 1)
menu = beranda[beranda.index('<div class="head">'):beranda.index("</nav></div>") + 12]
menu = menu.replace('href="#', 'href="/#').replace("<b>Portal TAD Indonesia</b>", '<b><a href="/">Portal TAD Indonesia</a></b>')
kaki = beranda[beranda.index("<footer"):beranda.index("</footer>") + 9]

css += """
/* halaman artikel Blogspot */
#artikel{padding:clamp(32px,4vw,56px) max(5vw,18px) clamp(48px,6vw,80px)}#artikel .section{max-width:720px;margin:auto}
nav b a,nav b a:hover{color:inherit;font-size:inherit;padding:0;text-decoration:none}
#artikel .post-title,#artikel .post-title a{color:var(--ink);text-decoration:none;font-weight:700;line-height:1.18;letter-spacing:-.02em}#artikel .post-title{font-size:clamp(25px,2.4vw,32px);margin:0 0 10px}
#artikel .post-title a:hover{text-decoration:underline}
#artikel .post-outer,#artikel .post{padding:0 0 28px}#artikel .post-outer+.post-outer,#artikel article+article{border-top:1px solid var(--line);padding-top:28px}
#artikel .post-body{font-size:16.5px;line-height:1.65;overflow-wrap:anywhere}#artikel .post-body>*+*{margin-top:1em}#artikel .post-body ul{list-style:disc;padding-left:1.3em}#artikel .post-body ol{list-style:decimal;padding-left:1.3em}
#artikel img{max-width:100%;height:auto}#artikel iframe{max-width:100%}#artikel .post-body table{display:block;overflow-x:auto}
#artikel .byline,#artikel .post-footer,#artikel .post-header,#artikel .blog-pager,#artikel .comments{font-size:14px;color:var(--soft)}#artikel .comments,#artikel .blog-pager{margin-top:28px;padding-top:20px;border-top:1px solid var(--line)}
#artikel svg{width:22px;height:22px;fill:currentColor}#artikel .comment-thread ol{padding:0;list-style:none}
body#layout #lad,body#layout #ladf{display:none}body#layout #artikel{display:block!important}
"""
skrip_menu = antara(skrip, "/*menu*/", "/*akhir menu*/").strip()

for usang in ("loker-alih-daya.html", "versi.js", "tempel-di-blogspot.html"):
    (HASIL / usang).unlink(missing_ok=True)
paket = {"v": versi, "css": css.strip(), "beranda": beranda, "menu": menu, "kaki": kaki, "skrip": skrip, "skripMenu": skrip_menu}
(HASIL / "blogspot.js").write_text("window.LAD=" + json.dumps(paket, ensure_ascii=False).replace("</", "<\\/") + ";\n", encoding="utf-8")

# ---------- sinkron ----------
# hasil/terbaru.json (dibuat GitHub Action) berisi nomor versi dan kode commit isi terbaru.
# Setiap halaman dibuka, penanda itu dibaca langsung dari GitHub. Kalau lebih baru daripada isi
# yang tertanam, isinya diunduh dari alamat khusus commit itu, jadi salinan lama tidak terpakai.
CARI = """function LADcari(v,jadi){
var t={v:v},n=2,sudah=0,K='lad-terbaru',R='%s',P='/hasil/terbaru.json?t='+Math.floor(Date.now()/6e4);
function baik(d){if(d&&d.v>t.v&&/^[0-9a-f]{40}$/.test(d.sha))t=d}
function selesai(){if(sudah)return;sudah=1;try{if(t.sha)localStorage.setItem(K,JSON.stringify(t))}catch(e){}jadi(t)}
function ambil(u,utama){fetch(u,{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){baik(d);if(utama)selesai()}).catch(function(){}).then(function(){if(!--n)selesai()})}
try{baik(JSON.parse(localStorage.getItem(K)))}catch(e){}
ambil('https://raw.githubusercontent.com/'+R+'/main'+P,1);ambil('https://cdn.jsdelivr.net/gh/'+R+'@main'+P);
setTimeout(selesai,3500)}
function LADunduh(v,berkas,ada,tidak){LADcari(v,function(t){if(!t.sha)return tidak();
var s=document.createElement('script');s.onload=ada;s.onerror=tidak;s.src='https://cdn.jsdelivr.net/gh/%s@'+t.sha+'/hasil/'+berkas;document.head.appendChild(s)})}""" % (REPO, REPO)

SINKRON = """<script>
// Mengambil isi terbaru dari GitHub. Tanpa internet, isi di file ini yang dipakai.
%s
(function(e){function buka(){e.style.visibility=''}
e.style.visibility='hidden';setTimeout(buka,9000);LADunduh(%d,'pasang.js',function(){},buka)})(document.documentElement);
</script>
</head>""" % (CARI, versi)
(HASIL / "portal-tad.html").write_text(mandiri.replace("</head>", SINKRON, 1), encoding="utf-8")
(HASIL / "pasang.js").write_text(f"""// Portal TAD Indonesia, versi {versi}
(function(){{
var H={json.dumps(mandiri, ensure_ascii=False).replace("</", "<" + chr(92) + "/").replace("<!--", "<" + chr(92) + "u0021--")};
function tampil(){{document.open();document.write(H);document.close();document.documentElement.setAttribute('data-versi','{versi}')}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){{setTimeout(tampil,0)}});else tampil();
}})();
""", encoding="utf-8")

# ---------- tema Blogspot ----------
# Isi lengkap tetap ada di dalam tema sebagai cadangan. Kalau isi di GitHub lebih baru, isi itu yang dipakai.
ganti = CARI + """
var BARU=null,LADq=[],LADok=0;
function LADisi(i,h){LADq.push(function(){if(BARU)document.getElementById(i).innerHTML=BARU[h]})}
function LADjalan(h,f){LADq.push(function(){if(!BARU)return f();var s=document.createElement('script');s.textContent=BARU[h];document.body.appendChild(s)})}
function LADmulai(){if(LADok)return;LADok=1;
if(window.LAD&&LAD.v>%d){BARU=LAD;var s=document.getElementById('page-skin-1');if(s){if(s.sheet)s.sheet.disabled=true;s.disabled=true}
var c=document.createElement('style');c.textContent=BARU.css;document.head.appendChild(c)}
function jalan(){try{LADq.forEach(function(f){f()})}finally{document.documentElement.style.visibility='';var h=location.hash.length>1&&document.getElementById(location.hash.slice(1));if(h)h.scrollIntoView()}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',jalan);else jalan()}
document.documentElement.style.visibility='hidden';setTimeout(LADmulai,9000);
LADunduh(%d,'blogspot.js',LADmulai,LADmulai);""" % (versi, versi)
skrip_artikel = """// Menu Artikel muncul sendiri kalau blog sudah punya postingan.
LADq.push(function(){fetch('/feeds/posts/summary?alt=json&max-results=1').then(function(r){return r.json()}).then(function(d){
if(d.feed.entry&&d.feed.entry.length)document.getElementById('art').hidden=false}).catch(function(){})});"""


def cdata(s):
    assert "]]>" not in s
    return "<script>\n//<![CDATA[\n" + s + "\n//]]>\n</script>"


assert "]]>" not in css
tema = f"""<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE html>
<html b:css='false' b:defaultwidgetversion='2' b:layoutsVersion='3' b:responsive='true' b:templateVersion='2.0.0' expr:dir='data:blog.languageDirection' lang='id' xmlns='http://www.w3.org/1999/xhtml' xmlns:b='http://www.google.com/2005/gml/b' xmlns:data='http://www.google.com/2005/gml/data' xmlns:expr='http://www.google.com/2005/gml/expr'>
<head>
<meta content='width=device-width, initial-scale=1' name='viewport'/>
<title><data:view.title.escaped/></title>
<b:include data='blog' name='all-head-content'/>
<link href='https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400..900&amp;display=swap' rel='stylesheet'/>
<b:skin><![CDATA[
/* Portal TAD Indonesia: tema Blogspot */
{css.strip()}
]]></b:skin>
<b:if cond='data:view.isHomepage'><meta content='https://cdn.jsdelivr.net/gh/kelpln/loker-alih-daya@main/gambar/og.png' property='og:image'/><meta content='summary_large_image' name='twitter:card'/><style>#artikel{{display:none}}</style></b:if>
{cdata(skrip_awal)}
{cdata(ganti)}
</head>
<body>
<b:if cond='data:view.isHomepage'>
<div id='lad'>
{beranda}
</div>
{cdata("LADisi('lad','beranda')")}
<b:else/>
<div id='lad'>{menu}</div>
{cdata("LADisi('lad','menu')")}
</b:if>
<div id='artikel'>
<b:section class='section' id='utama' maxwidgets='5' showaddelement='yes'>
<b:widget id='Blog1' locked='true' title='Postingan Blog' type='Blog'/>
</b:section>
</div>
<b:if cond='data:view.isHomepage'>
{cdata("LADjalan('skrip',function(){" + chr(10) + skrip + chr(10) + "})")}
<b:else/>
<div id='ladf'>{kaki}</div>
{cdata("LADisi('ladf','kaki');LADjalan('skripMenu',function(){" + skrip_menu + "})")}
</b:if>
{cdata(skrip_artikel)}
</body>
</html>
"""
ET.fromstring(tema)  # berhenti di sini kalau XML-nya tidak sah
(HASIL / "tema-blogspot.xml").write_text(tema, encoding="utf-8")
berkas_versi.write_text(json.dumps({"versi": versi, "sidik": sidik}) + "\n")
for f in sorted(HASIL.iterdir()):
    print(f.name, round(f.stat().st_size / 1024), "KB")
