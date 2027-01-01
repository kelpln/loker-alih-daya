#!/usr/bin/env python3
"""Membuat dua berkas di folder hasil/ dari index.html dan folder logo/.

  hasil/loker-alih-daya.html   satu file HTML, logo sudah tertanam
  hasil/tema-blogspot.xml      tema untuk Blogspot (Blogger)

Jalankan dari folder utama:  pip install pillow  lalu  python3 alat/buat.py
"""
import base64, io, re
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

AKAR = Path(__file__).resolve().parent.parent
html = (AKAR / "index.html").read_text(encoding="utf-8")


def tanam(m):
    """Ganti alamat logo/xxx.png dengan isi gambarnya (WebP)."""
    gambar = Image.open(AKAR / m[1]).convert("RGB").resize((128, 128), Image.LANCZOS)
    b = io.BytesIO()
    gambar.save(b, "WEBP", quality=86, method=6)
    return '"data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode() + '"'


mandiri = re.sub(r'"(logo/[\w.-]+)"', tanam, html)
hasil = AKAR / "hasil"
hasil.mkdir(exist_ok=True)
(hasil / "loker-alih-daya.html").write_text(mandiri, encoding="utf-8")

# ---------- tema Blogspot ----------
KOSONG = "input|br|img|meta|link|hr"


def xhtml(s):
    """Rapikan HTML supaya sah sebagai XML."""
    s = re.sub(r"<(\w[^<>]*?)\s(hidden|selected|checked|disabled)(?=[\s>])", r'<\1 \2="\2"', s)
    return re.sub(rf"<({KOSONG})\b([^<>]*?)/?>", r"<\1\2/>", s)


def antara(s, awal, akhir):
    i = s.index(awal) + len(awal)
    return s[i:s.index(akhir, i)]


css = re.sub(r"@font-face\{.*?\}\n?", "", antara(mandiri, "<style>", "</style>"), count=1)
skrip_awal = antara(mandiri, "<script>", "</script>")
badan = antara(mandiri, "<body>", "</body>")
markup, skrip = badan[:badan.index("<script>")], antara(badan, "<script>", "</script>")
kepala = xhtml(markup[:markup.index("<footer")])
kaki = xhtml(markup[markup.index("<footer"):markup.index("</footer>") + 9])
tombol_atas = xhtml(markup[markup.index("</footer>") + 9:]).strip()

artikel = '<a hidden="hidden" href="/search" id="art">Artikel</a>'
nav = antara(kepala, "<nav", "</nav>")
kepala = kepala.replace(nav, nav.replace("<button", artikel + "<button", 1))
nav_lain = nav.replace("<button", artikel + "<button", 1)
nav_lain = nav_lain.replace("<b>Loker Alih Daya</b>", "<b><a expr:href='data:blog.homepageUrl'>Loker Alih Daya</a></b>")
nav_lain = re.sub(r'href="(#\w+)"', r"expr:href='data:blog.homepageUrl + &quot;\1&quot;'", nav_lain)

css_blog = """
/* halaman artikel Blogspot */
#artikel{padding:clamp(40px,6vw,80px) max(5vw,18px) clamp(72px,9vw,120px)}#artikel .section{max-width:760px;margin:auto}
nav b a{color:inherit}
#artikel .post-title,#artikel .post-title a{color:var(--ink);text-decoration:none;font-weight:700;line-height:1.12;letter-spacing:-.02em}#artikel .post-title{font-size:clamp(28px,3.4vw,40px);margin:0 0 12px}
#artikel .post-title a:hover{text-decoration:underline}
#artikel .post-outer,#artikel .post{padding:0 0 32px}#artikel .post-outer+.post-outer,#artikel article+article{border-top:1px solid var(--line);padding-top:32px}
#artikel .post-body{font-size:18px;line-height:1.65;overflow-wrap:anywhere}#artikel .post-body>*+*{margin-top:1em}#artikel .post-body ul{list-style:disc;padding-left:1.3em}#artikel .post-body ol{padding-left:1.3em}
#artikel img{max-width:100%;height:auto}#artikel iframe{max-width:100%}#artikel .post-body table{display:block;overflow-x:auto}
#artikel .byline,#artikel .post-footer,#artikel .post-header,#artikel .blog-pager,#artikel .comments{font-size:15px;color:var(--soft)}#artikel .comments,#artikel .blog-pager{margin-top:32px;padding-top:24px;border-top:1px solid var(--line)}
#artikel svg{width:24px;height:24px;fill:currentColor}#artikel .comment-thread ol{padding:0;list-style:none}
body#layout .hero,body#layout main,body#layout footer{display:none}body#layout #artikel{display:block}
"""

skrip_mode = """
(function(){
var e=document.documentElement,b=document.getElementById('md');
function t(d){if(d)e.setAttribute('data-mode','dark');else e.removeAttribute('data-mode');b.setAttribute('aria-pressed',d);b.lastElementChild.textContent=d?'Mode terang':'Mode gelap'}
t(e.getAttribute('data-mode')==='dark');
b.onclick=function(){var d=e.getAttribute('data-mode')!=='dark';t(d);try{localStorage.setItem('lad-mode',d?'dark':'light')}catch(x){}};
})();
"""
skrip_artikel = """
// Menu Artikel muncul sendiri kalau blog sudah punya postingan.
fetch('/feeds/posts/summary?alt=json&max-results=1').then(function(r){return r.json()}).then(function(d){
if(d.feed.entry&&d.feed.entry.length)document.getElementById('art').hidden=false}).catch(function(){});
"""


def cdata(s):
    assert "]]>" not in s
    return "<script>\n//<![CDATA[\n" + s.strip() + "\n//]]>\n</script>"


assert "]]>" not in css + css_blog
tema = f"""<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE html>
<html b:css='false' b:defaultwidgetversion='2' b:layoutsVersion='3' b:responsive='true' b:templateVersion='1.0.0' expr:dir='data:blog.languageDirection' lang='id' xmlns='http://www.w3.org/1999/xhtml' xmlns:b='http://www.google.com/2005/gml/b' xmlns:data='http://www.google.com/2005/gml/data' xmlns:expr='http://www.google.com/2005/gml/expr'>
<head>
<meta content='width=device-width, initial-scale=1' name='viewport'/>
<title><data:view.title.escaped/></title>
<b:include data='blog' name='all-head-content'/>
<link href='https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400..900&amp;display=swap' rel='stylesheet'/>
<b:skin><![CDATA[
/* Loker Alih Daya: tema Blogspot */
{css.strip()}
{css_blog.strip()}
]]></b:skin>
<b:if cond='data:view.isHomepage'><style>#artikel{{display:none}}</style></b:if>
{cdata(skrip_awal)}
</head>
<body>
<b:if cond='data:view.isHomepage'>
{kepala.strip()}
<b:else/>
<header class='hero'><div class='in'>
<nav{nav_lain}</nav></div></header>
</b:if>
<div id='artikel'>
<b:section class='section' id='utama' maxwidgets='5' showaddelement='yes'>
<b:widget id='Blog1' locked='true' title='Postingan Blog' type='Blog'/>
</b:section>
</div>
{kaki}
<b:if cond='data:view.isHomepage'>
{tombol_atas}
{cdata(skrip)}
<b:else/>
{cdata(skrip_mode)}
</b:if>
{cdata(skrip_artikel)}
</body>
</html>
"""
ET.fromstring(tema)  # berhenti di sini kalau XML-nya tidak sah
(hasil / "tema-blogspot.xml").write_text(tema, encoding="utf-8")
for f in sorted(hasil.iterdir()):
    print(f.name, round(f.stat().st_size / 1024), "KB")
