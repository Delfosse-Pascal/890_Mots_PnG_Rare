#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generator hors-ligne. Idempotent. Sortie deterministe."""
import os, sys, html, urllib.parse, struct, json
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
PAGE_SIZE = 50

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg"}
AUDIO_EXTS = {".mp3", ".ogg", ".wav", ".m4a", ".flac", ".aac"}
VIDEO_EXTS = {".mp4", ".webm", ".ogv", ".mov", ".mkv"}
MODEL3D_EXTS = {".obj", ".fbx", ".glb", ".gltf", ".stl", ".3ds"}
CURSOR_EXTS = {".cur", ".ani"}
TEXTURE_EXTS = {".dds", ".tga"}

ALL_MEDIA = IMAGE_EXTS | AUDIO_EXTS | VIDEO_EXTS | MODEL3D_EXTS | CURSOR_EXTS | TEXTURE_EXTS

MAIN_MENU_ITEMS = [
    ("Accueil", "Accueil"),
    ("Menu Rapide", "Menu_Rapide"),
    ("Aleatoire", "Aleatoire"),
    ("Mes Bannieres", "Mes_Bannieres"),
    ("Musique Pascal", "Musique_Pascal"),
    ("Menu Sociaux", "Menu_Sociaux"),
    ("Mon Arts", "Mon_Arts"),
    ("Video en ligne", "Video_en_ligne"),
    ("Clips Video", "Clips_Video"),
    ("Folie De Pascal", "Folie_De_Pascal"),
    ("Illution Optique", "Illution_Optique"),
]
BASE_URL = "https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h"

SOCIAL = [
    ("Pinterest", "https://fr.pinterest.com/pascal509/mes-tableaux-tous-genre/"),
    ("Flickr", "https://www.flickr.com/photos/delfossepascal"),
    ("Tumblr", "https://www.tumblr.com/lestoilesdepascal"),
    ("X", "https://x.com/PascalDelfossee"),
    ("YouTube", "https://www.youtube.com/c/DelfossePascal"),
]

TILE_SHAPES = ["circle", "hexagon", "diamond", "trapezoid", "rect", "square"]
CLIP_PATHS = {
    "circle": "circle(50% at 50% 50%)",
    "hexagon": "polygon(25% 0,75% 0,100% 50%,75% 100%,25% 100%,0 50%)",
    "diamond": "polygon(50% 0,100% 50%,50% 100%,0 50%)",
    "trapezoid": "polygon(15% 0,85% 0,100% 100%,0 100%)",
    "rect": "inset(0 0 0 0)",
    "square": "inset(0 0 0 0)",
}
GRADIENTS = [
    "linear-gradient(135deg,#1f2933 0%,#3b4a5a 50%,#4682b4 100%)",
    "linear-gradient(120deg,#0d1117 0%,#2d3748 60%,#4a6b8a 100%)",
    "linear-gradient(160deg,#2c3e50 0%,#34495e 50%,#5b7c99 100%)",
    "linear-gradient(135deg,#1c1c1c 0%,#3a3a3a 50%,#6a8caf 100%)",
    "linear-gradient(120deg,#23272e 0%,#4a5568 50%,#4682b4 100%)",
    "linear-gradient(150deg,#202124 0%,#3c4043 50%,#5e84a5 100%)",
    "linear-gradient(135deg,#181c20 0%,#2e3a48 60%,#4682b4 100%)",
]
BG_PATTERNS = [
    "radial-gradient(circle at 20% 30%, rgba(255,255,255,.04) 0 1px, transparent 1px 30px), radial-gradient(circle at 70% 70%, rgba(0,0,0,.18) 0 2px, transparent 2px 40px)",
    "radial-gradient(ellipse 120px 80px at 15% 25%, rgba(70,130,180,.08) 0 60%, transparent 60%), radial-gradient(ellipse 80px 60px at 75% 60%, rgba(120,140,160,.07) 0 60%, transparent 60%)",
    "linear-gradient(rgba(255,255,255,.03) 1px, transparent 1px) 0 0 / 40px 40px, linear-gradient(90deg, rgba(255,255,255,.03) 1px, transparent 1px) 0 0 / 40px 40px",
    "repeating-linear-gradient(45deg, rgba(255,255,255,.02) 0 10px, transparent 10px 30px)",
    "radial-gradient(circle at center, rgba(70,130,180,.06) 0 2px, transparent 2px) 0 0 / 18px 18px",
    "radial-gradient(ellipse 200px 100px at 30% 80%, rgba(100,120,140,.07) 0 50%, transparent 50%), radial-gradient(ellipse 150px 100px at 80% 20%, rgba(60,80,100,.06) 0 50%, transparent 50%)",
]
TILE_BORDERS = [
    "2px solid #4682b4",
    "2px dashed #5b7c99",
    "1px solid #6a8caf",
    "3px double #4682b4",
    "2px solid #34495e",
    "2px ridge #4a6b8a",
]

def q(s): return urllib.parse.quote(s)
def e(s): return html.escape(s, quote=True)

def human_size(n):
    if n < 1024: return f"{n} o"
    if n < 1024*1024: return f"{n/1024:.1f} Ko"
    return f"{n/1024/1024:.2f} Mo"

def png_dim(p):
    try:
        with open(p, "rb") as f:
            sig = f.read(8)
            if sig[:8] != b"\x89PNG\r\n\x1a\n": return None
            f.read(4)
            if f.read(4) != b"IHDR": return None
            w = struct.unpack(">I", f.read(4))[0]
            h = struct.unpack(">I", f.read(4))[0]
            return (w, h)
    except Exception:
        return None

def jpeg_dim(p):
    try:
        with open(p, "rb") as f:
            data = f.read()
        if data[:2] != b"\xff\xd8": return None
        i, n = 2, len(data)
        while i < n:
            while i < n and data[i] == 0xFF: i += 1
            if i >= n: return None
            marker = data[i]; i += 1
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                i += 3
                h = struct.unpack(">H", data[i:i+2])[0]
                w = struct.unpack(">H", data[i+2:i+4])[0]
                return (w, h)
            if marker in (0xD8, 0xD9): continue
            if i+2 > n: return None
            size = struct.unpack(">H", data[i:i+2])[0]
            i += size
        return None
    except Exception:
        return None

def get_dim(p):
    ext = p.suffix.lower()
    if ext == ".png": return png_dim(p)
    if ext in (".jpg", ".jpeg"): return jpeg_dim(p)
    return None

def rel_from(page_path, target_path):
    page_dir = page_path.parent.resolve()
    target = target_path.resolve()
    rel = os.path.relpath(target, page_dir).replace("\\", "/")
    parts = [q(seg) for seg in rel.split("/")]
    return "/".join(parts)

def render_main_menu(active_idx=0):
    lis = []
    for i, (label, slug) in enumerate(MAIN_MENU_ITEMS):
        cls = ' class="active"' if i == active_idx else ""
        url = f"{BASE_URL}/{slug}/index.html"
        lis.append(f'<li{cls}><a href="{e(url)}" target="_blank" rel="noopener">{e(label)}</a></li>')
    items = "".join(lis)
    return (
        '<nav class="main-menu" style="display:flex;justify-content:center;align-items:center;width:100%;margin:0 auto;float:none;">'
        f'<ul style="display:flex;justify-content:center;align-items:center;flex-wrap:wrap;gap:8px;margin:0;padding:8px 12px;list-style:none;width:100%;">{items}</ul>'
        '</nav>'
    )

def render_social_menu():
    lis = []
    for label, url in SOCIAL:
        lis.append(f'<li><a href="{e(url)}" target="_blank" rel="noopener">{e(label)}</a></li>')
    items = "".join(lis)
    return (
        '<nav class="social-menu" style="display:flex;justify-content:center;align-items:center;width:100%;margin:0 auto;float:none;background:transparent;box-shadow:none;backdrop-filter:none;animation:none;">'
        f'<ul style="display:flex;justify-content:center;align-items:center;flex-wrap:wrap;gap:10px;margin:0;padding:8px 12px;list-style:none;width:100%;background:transparent;">{items}</ul>'
        '</nav>'
    )

def render_toolbar(rel_root_index, rel_music_index):
    return (
        '<header class="toolbar" style="display:flex;justify-content:center;align-items:center;width:100%;margin:0 auto;float:none;gap:10px;flex-wrap:wrap;padding:10px;">'
        f'<button type="button" class="btn btn-music" data-music-url="{e(rel_music_index)}" style="background:linear-gradient(90deg,#ff4e50,#f9d423,#4682b4,#9b59b6);background-size:300% 100%;animation:gradMove 6s linear infinite;color:#fff;border:0;padding:8px 14px;border-radius:6px;cursor:pointer;font-weight:600;">Musique</button>'
        '<button type="button" class="btn btn-font" data-font-btn="1" style="background:#2d3748;color:#fff;border:0;padding:8px 14px;border-radius:6px;cursor:pointer;">Police</button>'
        f'<a class="btn btn-home" href="{e(rel_root_index)}" style="background:#4682b4;color:#fff;border:0;padding:8px 14px;border-radius:6px;cursor:pointer;text-decoration:none;display:inline-block;">Accueil</a>'
        '<button type="button" class="btn btn-theme" data-theme-btn="1" style="background:#1a1a1a;color:#fff;border:0;padding:8px 14px;border-radius:6px;cursor:pointer;">Mode clair/sombre</button>'
        '</header>'
    )

HEAD_EXTERNAL = (
    '<link rel="canonical" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/">'
    '<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.png" type="image/png">'
    '<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.ico" type="image/x-icon">'
    '<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/style.css" onerror="this.remove()">'
    '<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/basedusite.css" onerror="this.remove()">'
)

def build_css(variation_idx, tile_shape):
    grad = GRADIENTS[variation_idx % len(GRADIENTS)]
    pat = BG_PATTERNS[variation_idx % len(BG_PATTERNS)]
    border = TILE_BORDERS[variation_idx % len(TILE_BORDERS)]
    shape_clip = CLIP_PATHS[tile_shape]
    return f"""
:root{{--bg:#1a1d21;--fg:#e6e9ee;--accent:#4682b4;--card:#252a31;--muted:#8a96a3;--border:#3a4148;--thumb-bg:#f5f5f5;}}
html[data-theme="light"]{{--bg:#f3f4f6;--fg:#1a1d21;--card:#ffffff;--muted:#5b6573;--border:#cbd5e0;--thumb-bg:#ffffff;}}
*{{box-sizing:border-box;}}
html,body{{margin:0;padding:0;background:var(--bg);color:var(--fg);font-family:'Special Elite',Georgia,serif;}}
body{{background:var(--bg);background-image:{pat};min-height:100vh;}}
/* Override style.css distant qui injecte ::before et fond bleu sur .social-menu */
.social-menu::before, .social-menu::after, .social-menu ul::before, .social-menu ul::after{{display:none !important;content:none !important;background:none !important;width:0 !important;height:0 !important;}}
.social-menu{{background:transparent !important;box-shadow:none !important;backdrop-filter:none !important;animation:none !important;border-radius:0 !important;padding:0 !important;border:0 !important;}}
.social-menu ul{{background:transparent !important;}}
.social-menu ul li{{background:transparent !important;}}
.social-menu ul li a{{background:rgba(70,130,180,.25) !important;animation:none !important;box-shadow:none !important;backdrop-filter:none !important;color:#fff !important;padding:6px 14px !important;border-radius:4px !important;border:1px solid rgba(255,255,255,.12) !important;text-decoration:none !important;font-size:14px !important;text-transform:none !important;letter-spacing:normal !important;transform:none !important;}}
.social-menu ul li a:hover{{background:rgba(70,130,180,.55) !important;}}
.social-menu ul li a .social-label, .social-menu ul li a svg{{display:inline !important;}}
body > nav.main-menu, body > nav.social-menu, body > header.toolbar{{display:flex !important;justify-content:center !important;align-items:center !important;width:100% !important;margin:0 auto !important;float:none !important;}}
body > nav.main-menu ul{{display:flex !important;justify-content:center !important;align-items:center !important;flex-wrap:wrap !important;margin:0 !important;padding:8px 12px !important;list-style:none !important;width:100% !important;gap:8px !important;}}
body > nav.social-menu ul{{display:flex !important;justify-content:center !important;align-items:center !important;flex-wrap:wrap !important;margin:0 !important;padding:8px 12px !important;list-style:none !important;width:100% !important;gap:10px !important;}}
nav.main-menu a{{color:#fff;text-decoration:none;padding:6px 10px;border-radius:4px;background:rgba(70,130,180,.25);border:1px solid rgba(255,255,255,.08);font-size:14px;}}
nav.main-menu a:hover{{background:rgba(70,130,180,.55);}}
nav.main-menu li.active a{{background:#4682b4;color:#fff;border-color:#4682b4;}}
header.toolbar{{background:rgba(0,0,0,.25);border-bottom:1px solid var(--border);}}
header.toolbar .btn{{font-family:inherit;font-size:14px;}}
@keyframes gradMove{{0%{{background-position:0% 50%;}}100%{{background-position:300% 50%;}}}}
.page-hero{{background:{grad};color:#fff;padding:38px 20px;text-align:center;margin:0;border-bottom:2px solid var(--border);}}
.page-hero h1{{margin:0 0 10px;font-size:32px;letter-spacing:1px;text-shadow:0 2px 4px rgba(0,0,0,.4);}}
.page-hero p{{margin:0;opacity:.95;font-size:15px;}}
.breadcrumb{{padding:10px 16px;font-size:13px;color:var(--muted);background:var(--card);border-bottom:1px solid var(--border);}}
.breadcrumb a{{color:var(--accent);text-decoration:none;}}
.context-block{{padding:18px 22px;max-width:1100px;margin:0 auto;color:var(--fg);line-height:1.65;font-size:15px;}}
.context-block p{{margin:0 0 10px;}}
.context-block .tip{{background:var(--card);border-left:3px solid var(--accent);padding:10px 14px;margin:10px 0;border-radius:4px;font-size:14px;color:var(--muted);}}
.context-block strong{{color:var(--accent);}}
main{{padding:18px;}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:18px;max-width:1600px;margin:0 auto;}}
.tile{{background:var(--card);border:{border};border-radius:10px;overflow:hidden;display:flex;flex-direction:column;transition:transform .25s ease,box-shadow .25s ease;}}
.tile:hover{{transform:translateY(-4px);box-shadow:0 8px 22px rgba(0,0,0,.4);}}
.tile .thumb{{aspect-ratio:1/1;background:var(--thumb-bg);display:flex;align-items:center;justify-content:center;overflow:hidden;}}
.tile .thumb img{{max-width:100%;max-height:100%;width:auto;height:auto;object-fit:contain;cursor:pointer;display:block;}}
.tile .meta{{padding:10px;font-size:12px;color:var(--muted);word-break:break-all;background:var(--card);}}
.tile .meta .name{{color:var(--fg);display:block;margin-bottom:4px;font-size:13px;}}
.hub-tile{{background:var(--card);border:1px solid var(--border);overflow:hidden;text-decoration:none;color:var(--fg);display:flex;flex-direction:column;transition:transform .25s ease;border-radius:10px;}}
.hub-tile:hover{{transform:translateY(-5px);box-shadow:0 8px 22px rgba(0,0,0,.4);}}
.hub-tile .hub-thumb{{aspect-ratio:16/10;background:{grad};clip-path:{shape_clip};display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;font-size:22px;text-align:center;padding:18px;text-shadow:0 2px 6px rgba(0,0,0,.5);}}
.hub-tile .hub-meta{{padding:14px;font-size:13px;}}
.hub-tile .hub-meta .hub-name{{display:block;font-weight:700;margin-bottom:6px;color:var(--fg);font-size:16px;}}
.hub-tile .hub-meta .hub-sub{{color:var(--muted);font-size:13px;}}
.pagination{{display:flex;justify-content:center;align-items:center;gap:6px;padding:22px 10px;flex-wrap:wrap;}}
.pagination a, .pagination span{{padding:8px 14px;border-radius:4px;border:1px solid var(--border);text-decoration:none;color:var(--fg);background:var(--card);font-size:14px;}}
.pagination a:hover{{background:var(--accent);color:#fff;}}
.pagination .current{{background:var(--accent);color:#fff;border-color:var(--accent);cursor:default;font-weight:700;}}
.pagination .disabled{{opacity:.4;cursor:not-allowed;}}
audio,video{{width:100%;display:block;}}
.audio-list{{max-width:900px;margin:0 auto;}}
.audio-row{{display:flex;flex-direction:column;gap:8px;padding:14px;background:var(--card);border:1px solid var(--border);border-radius:8px;margin-bottom:12px;}}
.audio-row .name{{font-weight:600;word-break:break-all;font-size:15px;}}
.cursor-row{{display:flex;align-items:center;gap:10px;padding:10px;background:var(--card);border:1px solid var(--border);border-radius:6px;margin-bottom:8px;flex-wrap:wrap;}}
.cursor-row a{{color:var(--accent);text-decoration:none;}}
.lightbox{{position:fixed;inset:0;background:rgba(0,0,0,.95);display:none;align-items:center;justify-content:center;z-index:9999;}}
.lightbox.open{{display:flex;}}
.lightbox img{{max-width:96vw;max-height:90vh;object-fit:contain;background:#fff;}}
.lightbox .lb-close,.lightbox .lb-prev,.lightbox .lb-next{{position:absolute;top:50%;transform:translateY(-50%);background:rgba(255,255,255,.12);color:#fff;border:1px solid rgba(255,255,255,.3);padding:12px 16px;cursor:pointer;border-radius:6px;font-size:18px;font-family:inherit;}}
.lightbox .lb-prev{{left:18px;}}
.lightbox .lb-next{{right:18px;}}
.lightbox .lb-close{{top:18px;right:18px;transform:none;}}
.lightbox .lb-caption{{position:absolute;bottom:18px;left:50%;transform:translateX(-50%);color:#fff;background:rgba(0,0,0,.65);padding:8px 14px;border-radius:4px;font-size:14px;max-width:80vw;word-break:break-all;}}
footer.site-footer{{padding:22px;text-align:center;color:var(--muted);font-size:12px;border-top:1px solid var(--border);margin-top:40px;background:var(--card);}}
@media (max-width:600px){{.grid{{grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px;}}}}
"""

JS_INLINE = r"""
(function(){
  function setStyle(el, styles){
    if(!el) return;
    for(var k in styles) el.style.setProperty(k, styles[k], 'important');
  }
  function lsGet(k){ try{return localStorage.getItem(k);}catch(e){return null;} }
  function lsSet(k,v){ try{localStorage.setItem(k,v);}catch(e){} }

  var FONTS = [
    "'Special Elite',Georgia,serif",
    "'Courier New',Courier,monospace",
    "Georgia,'Times New Roman',serif",
    "'Trebuchet MS',Arial,sans-serif",
    "Verdana,Geneva,sans-serif"
  ];
  var FONT_NAMES = ["Calligraphique","Courier","Georgia","Trebuchet","Verdana"];

  function applyFont(idx){
    document.documentElement.style.setProperty('font-family', FONTS[idx], 'important');
    document.body.style.setProperty('font-family', FONTS[idx], 'important');
    var btn = document.querySelector('[data-font-btn]');
    if(btn) btn.textContent = 'Police: ' + FONT_NAMES[idx];
  }
  function applyTheme(t){
    document.documentElement.setAttribute('data-theme', t);
    var btn = document.querySelector('[data-theme-btn]');
    if(btn) btn.textContent = (t === 'light' ? 'Sombre' : 'Clair');
  }

  function centerMenus(){
    var sel = ['body > nav.main-menu','body > nav.social-menu','body > header.toolbar'];
    for(var i=0;i<sel.length;i++){
      var el = document.querySelector(sel[i]);
      setStyle(el, {
        'display':'flex','justify-content':'center','align-items':'center',
        'width':'100%','margin':'0 auto','float':'none'
      });
      if(el){
        var ul = el.querySelector('ul');
        setStyle(ul, {
          'display':'flex','justify-content':'center','align-items':'center',
          'flex-wrap':'wrap','margin':'0','padding':'8px 12px','list-style':'none','width':'100%','gap':'8px'
        });
      }
    }
  }

  function getMusicUrl(){
    var b = document.querySelector('[data-music-url]');
    return b ? b.getAttribute('data-music-url') : null;
  }

  function getImages(){
    return Array.prototype.slice.call(document.querySelectorAll('[data-lb-img]'));
  }
  var lbIdx = -1;
  function lbOpen(idx){
    var imgs = getImages();
    if(!imgs.length) return;
    lbIdx = (idx + imgs.length) % imgs.length;
    var lb = document.getElementById('lightbox');
    if(!lb) return;
    var src = imgs[lbIdx].getAttribute('data-lb-src');
    var name = imgs[lbIdx].getAttribute('data-lb-name') || '';
    lb.querySelector('img').src = src;
    var cap = lb.querySelector('.lb-caption');
    if(cap) cap.textContent = name;
    lb.classList.add('open');
  }
  function lbClose(){
    var lb = document.getElementById('lightbox');
    if(lb){ lb.classList.remove('open'); lb.querySelector('img').src=''; }
  }

  document.addEventListener('click', function(e){
    var t = e.target;
    while(t && t !== document){
      if(t.classList && t.classList.contains('btn-music')){
        var u = t.getAttribute('data-music-url') || getMusicUrl();
        if(u) window.open(u, 'lecteurMusique', 'width=480,height=380,scrollbars=yes,resizable=yes');
        return;
      }
      if(t.hasAttribute && t.hasAttribute('data-font-btn')){
        var idx = parseInt(lsGet('font-idx')||'0',10);
        idx = (idx+1) % FONTS.length;
        lsSet('font-idx', String(idx));
        applyFont(idx);
        return;
      }
      if(t.hasAttribute && t.hasAttribute('data-theme-btn')){
        var cur = document.documentElement.getAttribute('data-theme') || 'dark';
        var nx = cur === 'light' ? 'dark' : 'light';
        lsSet('theme', nx);
        applyTheme(nx);
        return;
      }
      if(t.hasAttribute && t.hasAttribute('data-lb-img')){
        var imgs = getImages();
        var i = imgs.indexOf(t);
        if(i >= 0) lbOpen(i);
        return;
      }
      if(t.classList && (t.classList.contains('lb-close'))){ lbClose(); return; }
      if(t.classList && (t.classList.contains('lb-prev'))){ lbOpen(lbIdx - 1); return; }
      if(t.classList && (t.classList.contains('lb-next'))){ lbOpen(lbIdx + 1); return; }
      t = t.parentNode;
    }
  }, false);

  document.addEventListener('keydown', function(e){
    var lb = document.getElementById('lightbox');
    if(!lb || !lb.classList.contains('open')) return;
    if(e.key === 'Escape') lbClose();
    else if(e.key === 'ArrowLeft') lbOpen(lbIdx - 1);
    else if(e.key === 'ArrowRight') lbOpen(lbIdx + 1);
  }, false);

  function init(){
    var idx = parseInt(lsGet('font-idx')||'0',10);
    if(isNaN(idx) || idx<0 || idx>=FONTS.length) idx = 0;
    applyFont(idx);
    var th = lsGet('theme') || 'dark';
    applyTheme(th);
    centerMenus();
  }
  if(document.readyState === 'loading'){
    document.addEventListener('DOMContentLoaded', init, false);
  } else {
    init();
  }
})();
"""

def html_page(title, body_html, variation_idx, tile_shape, rel_root_index, rel_music_index, active_idx=0):
    css = build_css(variation_idx, tile_shape)
    main_menu = render_main_menu(active_idx)
    social_menu = render_social_menu()
    toolbar = render_toolbar(rel_root_index, rel_music_index)
    return f"""<!DOCTYPE html>
<html lang="fr" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
{HEAD_EXTERNAL}
<style>{css}</style>
</head>
<body>
{main_menu}
{social_menu}
{toolbar}
{body_html}
<div id="lightbox" class="lightbox" aria-hidden="true">
<button type="button" class="lb-close" aria-label="Fermer">Fermer</button>
<button type="button" class="lb-prev" aria-label="Precedent">&laquo;</button>
<img alt="" src="">
<button type="button" class="lb-next" aria-label="Suivant">&raquo;</button>
<div class="lb-caption"></div>
</div>
<footer class="site-footer">Site genere hors-ligne &middot; Pascal Delfosse &middot; Collection 890 Mots PnG Rare</footer>
<script>{JS_INLINE}</script>
</body>
</html>
"""

def scan_media(dir_path):
    files = []
    for entry in sorted(dir_path.iterdir(), key=lambda x: x.name.lower()):
        if entry.is_file() and entry.suffix.lower() in ALL_MEDIA:
            files.append(entry)
    return files

def classify(ext):
    if ext in IMAGE_EXTS: return "image"
    if ext in AUDIO_EXTS: return "audio"
    if ext in VIDEO_EXTS: return "video"
    if ext in MODEL3D_EXTS: return "model3d"
    if ext in CURSOR_EXTS: return "cursor"
    if ext in TEXTURE_EXTS: return "texture"
    return "other"

def dominant_kind(files):
    counts = {}
    for f in files:
        k = classify(f.suffix.lower())
        counts[k] = counts.get(k, 0) + 1
    if not counts: return None
    return max(counts.items(), key=lambda x: x[1])[0]

def chunks(lst, n):
    return [lst[i:i+n] for i in range(0, len(lst), n)] or [[]]

def pagination_html(page_idx, total_pages, page_files_pattern):
    if total_pages <= 1: return ""
    items = []
    if page_idx > 0:
        items.append(f'<a href="{e(page_files_pattern(page_idx-1))}">&laquo; Precedent</a>')
    else:
        items.append('<span class="disabled">&laquo; Precedent</span>')
    for i in range(total_pages):
        if i == page_idx:
            items.append(f'<span class="current">{i+1}</span>')
        else:
            items.append(f'<a href="{e(page_files_pattern(i))}">{i+1}</a>')
    if page_idx < total_pages - 1:
        items.append(f'<a href="{e(page_files_pattern(page_idx+1))}">Suivant &raquo;</a>')
    else:
        items.append('<span class="disabled">Suivant &raquo;</span>')
    return '<nav class="pagination" aria-label="pagination">' + "".join(items) + '</nav>'

def render_image_tile(page_path, f):
    href = rel_from(page_path, f)
    name = f.name
    size = human_size(f.stat().st_size)
    dim = get_dim(f)
    dim_str = f"{dim[0]}×{dim[1]} px &middot; " if dim else ""
    return (
        f'<div class="tile">'
        f'<div class="thumb"><img loading="lazy" src="{e(href)}" alt="{e(name)}" data-lb-img="1" data-lb-src="{e(href)}" data-lb-name="{e(name)}"></div>'
        f'<div class="meta"><span class="name">{e(name)}</span>{dim_str}{size}</div>'
        f'</div>'
    )

def render_audio_row(page_path, f):
    href = rel_from(page_path, f)
    name = f.name
    size = human_size(f.stat().st_size)
    return (
        f'<div class="audio-row">'
        f'<span class="name">{e(name)} <small style="opacity:.7;">({size})</small></span>'
        f'<audio controls preload="none" src="{e(href)}"></audio>'
        f'</div>'
    )

def render_breadcrumb(page_path, segments):
    parts = []
    for label, tgt in segments:
        if tgt is None:
            parts.append(f'<span>{e(label)}</span>')
        else:
            parts.append(f'<a href="{e(rel_from(page_path, tgt))}">{e(label)}</a>')
    return '<nav class="breadcrumb">' + ' / '.join(parts) + '</nav>'

CONTEXT_IMAGE_LONG = (
    "<p>Cette galerie regroupe <strong>{n} visuels PNG/JPG</strong> issus de la collection <strong>{name}</strong>. "
    "Les fichiers sont triés alphabétiquement et présentés en miniatures de taille uniforme, fond clair afin de mettre en valeur les transparences. "
    "Chaque vignette indique son nom de fichier, ses dimensions natives et son poids.</p>"
    "<p>La collection 890 Mots PnG Rare rassemble des visuels typographiques, des lettrages, des fonds techniques et des compositions graphiques rares, archivés pour usage hors-ligne. "
    "Cette page fait partie d'un index local construit pour fonctionner sans connexion Internet ; toutes les ressources nécessaires à l'affichage sont embarquées.</p>"
    "<div class=\"tip\">Astuce : cliquer une vignette pour ouvrir la visionneuse plein écran. Flèches <strong>gauche</strong> / <strong>droite</strong> pour naviguer, <strong>Échap</strong> pour fermer. Les vignettes affichent l'image entière sans rognage.</div>"
)
CONTEXT_AUDIO_LONG = (
    "<p>Cette page liste <strong>{n} pistes audio</strong> du dossier <strong>{name}</strong>, lues nativement par le navigateur via le lecteur HTML5. "
    "Le préchargement est désactivé pour économiser la bande passante : aucune piste ne se télécharge tant que le bouton lecture n'a pas été pressé.</p>"
    "<p>Pour ouvrir un lecteur flottant qui survit aux changements de page, utiliser le bouton <strong>Musique</strong> de la barre d'outils en haut.</p>"
)
CONTEXT_CURSOR_LONG = (
    "<p><strong>{n} curseurs Windows</strong> téléchargeables du dossier <strong>{name}</strong>.</p>"
    "<div class=\"tip\">Installation : <strong>Paramètres &rarr; Périphériques &rarr; Souris &rarr; Options de souris supplémentaires &rarr; Pointeurs &rarr; Parcourir</strong>. "
    "Pour télécharger un fichier : clic droit &rarr; Enregistrer sous.</div>"
)

def write_media_page(dir_path, files, kind, variation_seed):
    total = len(files)
    pages = chunks(files, PAGE_SIZE) if total > PAGE_SIZE else [files]
    total_pages = len(pages)

    def page_name(i):
        return "index.html" if i == 0 else f"page-{i+1}.html"

    for i, chunk in enumerate(pages):
        page_path = dir_path / page_name(i)
        tile_shape = TILE_SHAPES[(variation_seed + i) % len(TILE_SHAPES)]
        var_idx = (variation_seed + i)
        rel_root_index = rel_from(page_path, ROOT / "index.html")
        rel_music_index = rel_from(page_path, ROOT / "musique" / "index.html")

        bc_segs = [("Accueil", ROOT / "index.html")]
        rel_to_root_parts = dir_path.relative_to(ROOT).parts
        accum = ROOT
        for part in rel_to_root_parts[:-1]:
            accum = accum / part
            bc_segs.append((part, accum / "index.html"))
        bc_segs.append((dir_path.name, None))
        breadcrumb_html = render_breadcrumb(page_path, bc_segs)

        title = f"{dir_path.name}" + (f" - page {i+1}/{total_pages}" if total_pages > 1 else "")

        if kind == "image":
            ctx = CONTEXT_IMAGE_LONG.format(n=total, name=e(dir_path.name))
            inner = "".join(render_image_tile(page_path, f) for f in chunk)
            grid_class = "grid"
        elif kind == "audio":
            ctx = CONTEXT_AUDIO_LONG.format(n=total, name=e(dir_path.name))
            inner = "".join(render_audio_row(page_path, f) for f in chunk)
            grid_class = "audio-list"
        elif kind == "cursor":
            ctx = CONTEXT_CURSOR_LONG.format(n=total, name=e(dir_path.name))
            inner = "".join(f'<div class="cursor-row"><a href="{e(rel_from(page_path, f))}" download>{e(f.name)}</a><small style="opacity:.7;">{human_size(f.stat().st_size)}</small></div>' for f in chunk)
            grid_class = "cursor-list"
        else:
            ctx = f"<p>Collection de {total} fichiers du dossier <strong>{e(dir_path.name)}</strong>.</p>"
            inner = "".join(f'<div class="tile"><div class="thumb" style="background:#222;color:#888;font-size:11px;padding:8px;text-align:center;">{e(f.suffix.upper().lstrip("."))}</div><div class="meta"><span class="name"><a href="{e(rel_from(page_path, f))}" style="color:var(--accent);">{e(f.name)}</a></span>{human_size(f.stat().st_size)}</div></div>' for f in chunk)
            grid_class = "grid"

        pag = pagination_html(i, total_pages, page_name)

        body = f"""
<section class="page-hero">
  <h1>{e(dir_path.name)}</h1>
  <p>{total} fichier(s){' &middot; page ' + str(i+1) + '/' + str(total_pages) if total_pages>1 else ''}</p>
</section>
{breadcrumb_html}
<div class="context-block">{ctx}</div>
<main><div class="{grid_class}">{inner}</div>{pag}</main>
"""
        html_doc = html_page(title, body, var_idx, tile_shape, rel_root_index, rel_music_index)
        page_path.write_text(html_doc, encoding="utf-8", newline="\n")

def write_hub_page(dir_path, children, variation_seed, page_title, page_desc, intro_html):
    page_path = dir_path / "index.html"
    rel_root_index = rel_from(page_path, ROOT / "index.html")
    rel_music_index = rel_from(page_path, ROOT / "musique" / "index.html")

    bc_segs = [("Accueil", ROOT / "index.html")]
    rel_parts = dir_path.relative_to(ROOT).parts
    accum = ROOT
    for part in rel_parts[:-1]:
        accum = accum / part
        bc_segs.append((part, accum / "index.html"))
    if dir_path != ROOT:
        bc_segs.append((dir_path.name, None))
    breadcrumb_html = render_breadcrumb(page_path, bc_segs) if dir_path != ROOT else ""

    tiles_html = []
    for i, child in enumerate(children):
        sub_idx = child["dir"] / "index.html"
        shape = TILE_SHAPES[(variation_seed + i) % len(TILE_SHAPES)]
        clip = CLIP_PATHS[shape]
        first_img = None
        for f in child["files"][:10]:
            if f.suffix.lower() in IMAGE_EXTS:
                first_img = f
                break
        href = rel_from(page_path, sub_idx)
        if first_img:
            img_href = rel_from(page_path, first_img)
            thumb_html = (
                f'<div class="hub-thumb" style="clip-path:{clip};padding:0;overflow:hidden;background:#f5f5f5;position:relative;">'
                f'<img src="{e(img_href)}" alt="{e(child["dir"].name)}" style="width:100%;height:100%;object-fit:contain;display:block;background:#f5f5f5;">'
                f'<span style="position:absolute;bottom:8px;left:50%;transform:translateX(-50%);background:rgba(0,0,0,.7);color:#fff;padding:3px 10px;border-radius:4px;font-size:13px;font-weight:600;">{e(child["dir"].name)}</span>'
                f'</div>'
            )
        else:
            grad = GRADIENTS[(variation_seed + i) % len(GRADIENTS)]
            thumb_html = f'<div class="hub-thumb" style="background:{grad};clip-path:{clip};">{e(child["dir"].name)}</div>'
        n = len(child["files"])
        kind = child.get("kind", "fichiers")
        tiles_html.append(
            f'<a class="hub-tile" href="{e(href)}">'
            f'{thumb_html}'
            f'<div class="hub-meta"><span class="hub-name">{e(child["dir"].name)}</span>'
            f'<span class="hub-sub">{n} {kind}</span></div>'
            f'</a>'
        )

    tile_shape = TILE_SHAPES[variation_seed % len(TILE_SHAPES)]
    body = f"""
<section class="page-hero">
  <h1>{e(page_title)}</h1>
  <p>{e(page_desc)}</p>
</section>
{breadcrumb_html}
<div class="context-block">{intro_html}</div>
<main><div class="grid">{''.join(tiles_html)}</div></main>
"""
    html_doc = html_page(page_title, body, variation_seed, tile_shape, rel_root_index, rel_music_index)
    page_path.write_text(html_doc, encoding="utf-8", newline="\n")

def main():
    media_dirs = []
    def walk(d):
        files = scan_media(d)
        if files:
            media_dirs.append({"dir": d, "files": files, "kind": dominant_kind(files)})
        for entry in sorted(d.iterdir(), key=lambda x: x.name.lower()):
            if entry.is_dir():
                walk(entry)
    for entry in sorted(ROOT.iterdir(), key=lambda x: x.name.lower()):
        if entry.is_dir():
            walk(entry)

    all_media_dirs_set = {m["dir"] for m in media_dirs}
    intermediate = set()
    for m in media_dirs:
        cur = m["dir"].parent
        while cur != ROOT and cur != cur.parent:
            if cur not in all_media_dirs_set:
                intermediate.add(cur)
            cur = cur.parent

    for i, m in enumerate(media_dirs):
        write_media_page(m["dir"], m["files"], m["kind"], variation_seed=i+1)

    sorted_intermediate = sorted(intermediate, key=lambda x: str(x).lower())
    for i, hub in enumerate(sorted_intermediate):
        children = []
        for m in media_dirs:
            if m["dir"].parent == hub:
                kind_label = "images" if m["kind"] == "image" else ("pistes audio" if m["kind"] == "audio" else m["kind"] + "s")
                children.append({"dir": m["dir"], "files": m["files"], "kind": kind_label})
        for sh in sorted_intermediate:
            if sh.parent == hub:
                total = 0
                for m in media_dirs:
                    try:
                        m["dir"].relative_to(sh); total += len(m["files"])
                    except ValueError: pass
                children.append({"dir": sh, "files": [], "kind": f"fichiers ({total})"})
        children.sort(key=lambda c: c["dir"].name.lower())
        total_in_hub = sum(len(c["files"]) for c in children if c["files"])
        intro = (
            f"<p>Le dossier <strong>{e(hub.name)}</strong> regroupe <strong>{len(children)}</strong> sous-collections "
            f"pour un total de <strong>{total_in_hub}</strong> fichiers indexés. "
            f"Chaque tuile ci-dessous mène à la galerie correspondante, paginée si nécessaire.</p>"
            "<p>Les vignettes affichent la première image de chaque sous-collection, sur fond clair pour préserver lisibilité des transparences PNG.</p>"
        )
        write_hub_page(hub, children, variation_seed=200+i, page_title=hub.name, page_desc=f"Sous-collections de {hub.name}", intro_html=intro)

    root_children = []
    for m in media_dirs:
        if m["dir"].parent == ROOT:
            kind_label = "images" if m["kind"] == "image" else ("pistes audio" if m["kind"] == "audio" else m["kind"] + "s")
            root_children.append({"dir": m["dir"], "files": m["files"], "kind": kind_label})
    for hub in sorted_intermediate:
        if hub.parent == ROOT:
            total = 0
            for m in media_dirs:
                try:
                    m["dir"].relative_to(hub); total += len(m["files"])
                except ValueError: pass
            root_children.append({"dir": hub, "files": [], "kind": f"sous-collections ({total} fichiers)"})
    root_children.sort(key=lambda c: c["dir"].name.lower())
    total_root = sum(len(m["files"]) for m in media_dirs)
    root_intro = (
        f"<p>Bienvenue dans la collection <strong>890 Mots PnG Rare</strong> de Pascal Delfosse. "
        f"Cet index recense <strong>{total_root}</strong> fichiers répartis sur <strong>{len(media_dirs)}</strong> collections : "
        "visuels typographiques (lettrages, mots isolés, compositions graphiques) et pistes audio originales.</p>"
        "<p>Le site est <strong>entièrement hors-ligne</strong> : aucune connexion Internet n'est requise. Naviguer via les tuiles ci-dessous, "
        "ou via le menu principal en haut. La barre d'outils centrale permet de basculer entre mode clair et sombre, de cycler entre 5 polices, "
        "ou d'ouvrir le lecteur musique dans une fenêtre flottante.</p>"
        "<div class=\"tip\">Les feuilles de style distantes (filedn.eu) sont chargées comme enrichissement optionnel. "
        "En cas d'absence de réseau, elles sont silencieusement ignorées et le site reste pleinement fonctionnel.</div>"
    )
    write_hub_page(ROOT, root_children, variation_seed=0,
                   page_title="890 Mots PnG Rare",
                   page_desc="Collection de visuels rares et media de Pascal Delfosse",
                   intro_html=root_intro)

    total_media = sum(len(m["files"]) for m in media_dirs)
    total_pages = 1 + len(sorted_intermediate) + sum(max(1, (len(m["files"]) + PAGE_SIZE - 1) // PAGE_SIZE) for m in media_dirs)
    print(f"OK pages={total_pages} medias={total_media} collections={len(media_dirs)} hubs={len(sorted_intermediate)}")

if __name__ == "__main__":
    main()
