#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مولّد مدونة ماجد٢ — نظام بنتو بروح ثمانية.

  python3 build.py        → يولّد الموقع كاملاً في مجلد docs/

المحتوى من سانيتي (content/sanity.json) أو ملفات content/posts/*.md.
"""
import json, re, shutil
from pathlib import Path
from string import Template

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
OUT = ROOT / "docs"


# ————— قراءة المحتوى —————

def parse_post(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError(f"ترويسة مفقودة في {path.name}")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    meta["slug"] = path.stem
    meta["body"] = m.group(2).strip()
    meta["featured"] = meta.get("featured", "no") == "yes"
    rt = meta.get("reading_time", "")
    if rt:
        meta["reading_time"] = str(int(float(rt)))
    return meta


def load():
    site = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
    posts = None
    try:
        import sanity_source
        posts = sanity_source.fetch_posts()
        if posts is not None:
            print(f"المصدر: Sanity ({len(posts)} مقالة)")
    except Exception as e:
        print(f"تعذّر الجلب من Sanity ({e}) — سأستخدم الملفات المحلية")
        posts = None
    if posts is None:
        posts = [parse_post(p) for p in sorted((CONTENT / "posts").glob("*.md"))]
    posts.sort(key=lambda p: p["date"], reverse=True)
    return site, posts


def fmt_date(iso: str) -> str:
    return iso[:10].replace("-", "/")


# ————— الأيقونات —————

ICON_MENU = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="17" x2="20" y2="17"/></svg>'
ICON_X = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="6" y1="6" x2="18" y2="18"/><line x1="18" y1="6" x2="6" y2="18"/></svg>'
ICON_MOON = '<svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'
ICON_SUN = '<svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><line x1="12" y1="2" x2="12" y2="4"/><line x1="12" y1="20" x2="12" y2="22"/><line x1="4.2" y1="4.2" x2="5.6" y2="5.6"/><line x1="18.4" y1="18.4" x2="19.8" y2="19.8"/><line x1="2" y1="12" x2="4" y2="12"/><line x1="20" y1="12" x2="22" y2="12"/><line x1="4.2" y1="19.8" x2="5.6" y2="18.4"/><line x1="18.4" y1="5.6" x2="19.8" y2="4.2"/></svg>'

PAGE = Template("""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>$title</title>
<meta name="description" content="$description">
<meta property="og:title" content="$title">
<meta property="og:description" content="$description">
<meta property="og:type" content="$og_type">
<link rel="icon" href="${rel}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="${rel}assets/css/style.css">
<script>
(function () {
  var t = localStorage.getItem('theme');
  if (t === 'dark' || (!t && matchMedia('(prefers-color-scheme: dark)').matches)) {
    document.documentElement.dataset.theme = 'dark';
  } else if (t === 'light') {
    document.documentElement.dataset.theme = 'light';
  }
})();
</script>
</head>
<body>
<nav class="navbar">
  <div class="container nav-inner">
    <a href="${rel}index.html" class="nav-brand">$brand_html</a>
    <div class="nav-links">
$nav_links
    </div>
    <div class="nav-side">
      <button class="theme-btn" id="themeToggle" aria-label="تبديل الوضع الليلي">$icon_moon$icon_sun</button>
      <button class="menu-btn" id="menuOpen" aria-label="فتح القائمة">$icon_menu</button>
      <a class="btn-pill" href="$newsletter_href"><span class="spark">✺</span>النشرة</a>
    </div>
  </div>
</nav>

<div class="menu-overlay" id="menuOverlay">
  <div class="menu-head">
    <span class="brand">$brand</span>
    <button class="menu-close" id="menuClose" aria-label="إغلاق القائمة">$icon_x</button>
  </div>
  <div class="menu-links">
$menu_links
  </div>
  <div class="menu-foot"><p>$tagline</p></div>
</div>

$main

<footer class="footer">
  <div class="container inner">
    <span class="brand">$brand_html</span>
    <nav>
$footer_links
    </nav>
    <p class="copy">© $year · $footer_note</p>
  </div>
</footer>

<script>
(function () {
  var overlay = document.getElementById('menuOverlay');
  document.getElementById('menuOpen').addEventListener('click', function () {
    overlay.classList.add('open'); document.body.style.overflow = 'hidden';
  });
  document.getElementById('menuClose').addEventListener('click', function () {
    overlay.classList.remove('open'); document.body.style.overflow = '';
  });

  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('visible'); io.unobserve(e.target); } });
    }, { rootMargin: '-40px' });
    document.querySelectorAll('.fade-in').forEach(function (el) { io.observe(el); });
  } else {
    document.querySelectorAll('.fade-in').forEach(function (el) { el.classList.add('visible'); });
  }

  document.getElementById('themeToggle').addEventListener('click', function () {
    var root = document.documentElement;
    var dark = root.dataset.theme === 'dark' ||
      (!root.dataset.theme && matchMedia('(prefers-color-scheme: dark)').matches);
    var next = dark ? 'light' : 'dark';
    root.dataset.theme = next;
    localStorage.setItem('theme', next);
  });

  var nl = document.getElementById('newsletterForm');
  if (nl && !nl.getAttribute('action')) {
    nl.addEventListener('submit', function (e) {
      e.preventDefault();
      var email = nl.querySelector('input[type=email]').value;
      location.href = 'mailto:' + nl.dataset.fallback +
        '?subject=' + encodeURIComponent('اشتراك في النشرة البريدية') +
        '&body=' + encodeURIComponent('أرغب بالاشتراك: ' + email);
    });
  }
})();
</script>
$extra_js
</body>
</html>
""")


def brand_html(site):
    # الرقم الأخير بالبرتقالي — «مدونة ماجد٢»
    b = site["brand"]
    return f'{b[:-1]}<span>{b[-1]}</span>' if b.endswith("٢") else b


def render_page(site, *, rel, title, description, main, og_type="website", extra_js="", active=""):
    import datetime
    nav_links = "\n".join(
        '      <a href="{r}{u}"{c}>{l}</a>'.format(
            r=rel, u=item["url"],
            c=' class="active"' if item["label"] == active else '',
            l=item["label"])
        for item in site["nav"]
    )
    menu_links = "\n".join(
        f'    <a href="{rel}{item["url"]}">{item["label"]}</a>' for item in site["nav"]
    )
    footer_links = "\n".join(
        f'      <a href="{rel}{item["url"]}">{item["label"]}</a>' for item in site["nav"]
    )
    return PAGE.substitute(
        rel=rel, title=title, description=description, og_type=og_type,
        brand=site["brand"], brand_html=brand_html(site), tagline=site["tagline"],
        nav_links=nav_links, menu_links=menu_links, footer_links=footer_links,
        footer_note=site["footer_note"], year=datetime.date.today().year,
        newsletter_href=f"{rel}index.html#newsletter",
        icon_menu=ICON_MENU, icon_x=ICON_X, icon_moon=ICON_MOON, icon_sun=ICON_SUN,
        main=main, extra_js=extra_js,
    )


def meta_line(p):
    parts = [f'<span>{fmt_date(p["date"])}</span>']
    if p.get("subcategory"):
        parts.append(f'<span>·</span><span>{p["subcategory"]}</span>')
    if p.get("reading_time"):
        parts.append(f'<span>·</span><span>{p["reading_time"]} دقائق</span>')
    return "".join(parts)


# ————— الصفحة الرئيسية (بنتو) —————

def build_home(site, posts):
    rel = ""
    featured = next((p for p in posts if p["featured"]), posts[0])
    rest = [p for p in posts if p is not featured]

    def post_tile(p):
        return f"""
    <a href="post/{p['slug']}/index.html" class="tile tile-post fade-in">
      <div class="cover"><img src="{p['image']}" alt="{p['title']}" loading="lazy"></div>
      <div class="content">
        <h3>{p['title']}</h3>
        <div class="meta"><span class="chip">{p['category']}</span>{meta_line(p)}</div>
      </div>
    </a>"""

    a = site["about"]
    tiles = []

    # المقالة المميزة 2×2
    tiles.append(f"""
    <a href="post/{featured['slug']}/index.html" class="tile tile-feature t-2x2 fade-in">
      <img src="{featured['image']}" alt="{featured['title']}">
      <div class="veil"></div>
      <div class="content">
        <span class="chip">{featured['category']}</span>
        <h2>{featured['title']}</h2>
        <p class="excerpt">{featured['excerpt']}</p>
        <div class="meta">{meta_line(featured)}</div>
      </div>
    </a>""")

    # مقالة + بلاطة «عني»
    if rest:
        tiles.append(post_tile(rest[0]))
    tiles.append(f"""
    <a href="about/index.html" class="tile tile-about fade-in">
      <span class="label">{a['label']}</span>
      <h3>{a['title']}</h3>
      <span class="go">اقرأ عني ←</span>
    </a>""")

    # مقالة + بلاطة اقتباس
    if len(rest) > 1:
        tiles.append(post_tile(rest[1]))
    if featured.get("pull_quote"):
        tiles.append(f"""
    <div class="tile tile-quote fade-in">
      <span class="mark">■</span>
      <p>{featured['pull_quote']}</p>
    </div>""")

    # بقية المقالات ثم الأرشيف والشعار
    for p in rest[2:]:
        tiles.append(post_tile(p))
    tiles.append(f"""
    <a href="archive/index.html" class="tile tile-archive fade-in">
      <span class="num">{len(posts)}</span>
      <div><h3>الأرشيف</h3><p>كل ما كُتب، مرتّباً بحسب الزمن</p></div>
      <span class="go">تصفّح ←</span>
    </a>""")
    tiles.append(f"""
    <div class="tile tile-tagline fade-in">
      <span class="mark">■ ■ ■</span>
      <p>{site['tagline']}<br><span class="sub">{site['description']}</span></p>
    </div>""")

    main = f"""
<main>
  <header class="home-head">
    <div class="container">
      <h1>مساحة للتأمل <em>والكتابة</em>.</h1>
      <p>{site['description']}</p>
    </div>
  </header>

  <div class="container">
    <div class="bento">{''.join(tiles)}
    </div>
  </div>

{newsletter_section(site)}
</main>"""

    return render_page(
        site, rel=rel,
        title=f"{site['brand']} | {site['tagline']}",
        description=site["description"],
        main=main, active="الرئيسية",
    )


def newsletter_section(site):
    n = site.get("newsletter")
    if not n:
        return ""
    action = n.get("action", "")
    return f"""
  <section class="newsletter" id="newsletter">
    <div class="container"><div class="panel">
      <span class="label">✺ {n['label']}</span>
      <h2>{n['heading']}</h2>
      <p>{n['text']}</p>
      <form id="newsletterForm" action="{action}" method="post" data-fallback="{n.get('fallback_email','')}">
        <input type="email" name="email" required placeholder="{n['placeholder']}" aria-label="{n['placeholder']}">
        <button type="submit">{n['button']}</button>
      </form>
      <p class="note">{n.get('note','')}</p>
    </div></div>
  </section>"""


# ————— الأرشيف —————

def build_archive(site, posts):
    rel = "../"
    years = {}
    for p in posts:
        years.setdefault(p["date"][:4], []).append(p)

    cat_buttons = '<button class="filter-btn active" data-filter-cat="">الكل</button>\n' + "\n".join(
        f'        <button class="filter-btn" data-filter-cat="{c}">{c}</button>' for c in site["categories"]
    )
    sense_buttons = "\n".join(
        f'        <button class="filter-btn sense" data-filter-sub="{s}">{s}</button>' for s in site["senses"]
    )

    groups = []
    for year, yposts in sorted(years.items(), reverse=True):
        cards = "\n".join(f"""
      <a href="{rel}post/{p['slug']}/index.html" class="archive-card fade-in"
         data-cat="{p['category']}" data-sub="{p.get('subcategory','')}">
        <div class="cover"><img src="{rel}{p['image']}" alt="{p['title']}" loading="lazy"></div>
        <div class="content">
          <h3>{p['title']}</h3>
          <div class="meta"><span class="chip">{p['category']}</span>{meta_line(p)}</div>
        </div>
      </a>""" for p in yposts)
        groups.append(f"""
    <div class="year-group" data-year="{year}">
      <div class="year-head"><span class="year">{year}</span><div class="rule"></div></div>
      <div class="archive-grid">{cards}
      </div>
    </div>""")

    main = f"""
<main>
  <header class="page-head">
    <div class="container">
      <h1>الأرشيف</h1>
      <p>كل ما كُتب، مرتّباً بحسب الزمن.</p>
    </div>
  </header>
  <div class="container">
    <div class="filter-row">
        {cat_buttons}
    </div>
    <div class="filter-row senses">
      <span class="senses-label">الحواس:</span>
{sense_buttons}
    </div>
    <div id="archiveList">{''.join(groups)}
    </div>
    <p class="archive-empty" id="archiveEmpty" hidden>لا توجد مقالات بعد.</p>
    <div style="height:2rem"></div>
  </div>
</main>"""

    extra_js = """<script>
(function () {
  var cat = '', sub = '';
  function apply() {
    var any = false;
    document.querySelectorAll('.archive-card').forEach(function (card) {
      var show = (!cat || card.dataset.cat === cat) && (!sub || card.dataset.sub === sub);
      card.style.display = show ? '' : 'none';
      if (show) any = true;
    });
    document.querySelectorAll('.year-group').forEach(function (g) {
      var visible = [].some.call(g.querySelectorAll('.archive-card'), function (c) { return c.style.display !== 'none'; });
      g.style.display = visible ? '' : 'none';
    });
    document.getElementById('archiveEmpty').hidden = any;
  }
  document.querySelectorAll('[data-filter-cat]').forEach(function (b) {
    b.addEventListener('click', function () {
      cat = b.dataset.filterCat;
      document.querySelectorAll('[data-filter-cat]').forEach(function (x) { x.classList.toggle('active', x === b); });
      apply();
    });
  });
  document.querySelectorAll('[data-filter-sub]').forEach(function (b) {
    b.addEventListener('click', function () {
      sub = (sub === b.dataset.filterSub) ? '' : b.dataset.filterSub;
      document.querySelectorAll('[data-filter-sub]').forEach(function (x) { x.classList.toggle('active', x.dataset.filterSub === sub); });
      apply();
    });
  });
})();
</script>"""

    return render_page(
        site, rel=rel,
        title=f"الأرشيف | {site['brand']}",
        description="كل ما كُتب، مرتّباً بحسب الزمن.",
        main=main, extra_js=extra_js, active="الأرشيف",
    )


# ————— عني —————

def build_about(site):
    rel = "../"
    a = site["about"]
    paragraphs = "\n".join(f"        <p>{p}</p>" for p in a["paragraphs"])
    stats = "\n".join(f"""
      <div class="stat-tile fade-in">
        <span class="value">{s['value']}</span>
        <span class="label">{s['label']}</span>
      </div>""" for s in a["stats"])

    main = f"""
<main>
  <div class="container" style="padding-top:3rem">
    <div class="about-bento">
      <div class="about-main fade-in">
        <span class="label">{a['label']}</span>
        <h1>{a['title']}</h1>
{paragraphs}
      </div>
      <div class="about-photo fade-in">
        <img src="{rel}{a['image']}" alt="صورة الكاتب">
      </div>
    </div>
    <div class="stats-row">{stats}
    </div>
    <div class="about-quote-tile fade-in">
      <span class="mark">■</span>
      <p>{a['quote']}</p>
    </div>
  </div>
</main>"""

    return render_page(
        site, rel=rel,
        title=f"عني | {site['brand']}",
        description=a["paragraphs"][0][:150],
        main=main, active="عني",
    )


# ————— صفحة المقالة —————

def build_post(site, p):
    rel = "../../"
    pull = ""
    if p.get("pull_quote"):
        pull = f"""
    <div class="post-pull">{p['pull_quote']}</div>"""

    main = f"""
<div class="progress-track" aria-hidden="true"><div class="bar" id="progressBar"></div></div>
<main>
  <div class="post-wrap">
    <header class="post-header">
      <a href="{rel}index.html" class="back-link">← العودة</a>
      <div class="meta">
        <span class="chip">{p['category']}</span>
        {f'<span>{p["subcategory"]}</span><span>·</span>' if p.get('subcategory') else ''}
        <span>{fmt_date(p['date'])}</span>
        {f'<span>·</span><span>{p["reading_time"]} دقائق قراءة</span>' if p.get('reading_time') else ''}
      </div>
      <h1>{p['title']}</h1>
    </header>

    <figure class="post-cover">
      <img src="{rel}{p['image']}" alt="{p['title']}">
    </figure>
{pull}
    <article class="post-body">
      <div class="prose-arabic">
{p['body']}
      </div>
    </article>
    <div class="end-marker">■</div>
  </div>
</main>"""

    extra_js = """<script>
(function () {
  var bar = document.getElementById('progressBar');
  function update() {
    var h = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.height = (h > 0 ? (window.scrollY / h) * 100 : 0) + '%';
  }
  window.addEventListener('scroll', update); update();
})();
</script>"""

    return render_page(
        site, rel=rel,
        title=f"{p['title']} | {site['brand']}",
        description=p["excerpt"],
        og_type="article",
        main=main, extra_js=extra_js,
    )


# ————— RSS —————

def build_feed(site, posts):
    url = site.get("site_url", "").rstrip("/")
    if not url:
        return None
    items = "\n".join(f"""  <item>
    <title>{p['title']}</title>
    <link>{url}/post/{p['slug']}/</link>
    <guid>{url}/post/{p['slug']}/</guid>
    <pubDate>{p['date']}</pubDate>
    <description>{p['excerpt']}</description>
  </item>""" for p in posts)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>{site['brand']}</title>
  <link>{url}</link>
  <description>{site['description']}</description>
  <language>ar</language>
{items}
</channel></rss>
"""


# ————— التنفيذ —————

def main():
    site, posts = load()

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / ".nojekyll").write_text("")

    (OUT / "index.html").write_text(build_home(site, posts), encoding="utf-8")

    (OUT / "archive").mkdir()
    (OUT / "archive" / "index.html").write_text(build_archive(site, posts), encoding="utf-8")

    (OUT / "about").mkdir()
    (OUT / "about" / "index.html").write_text(build_about(site), encoding="utf-8")

    for p in posts:
        d = OUT / "post" / p["slug"]
        d.mkdir(parents=True)
        (d / "index.html").write_text(build_post(site, p), encoding="utf-8")

    feed = build_feed(site, posts)
    if feed:
        (OUT / "feed.xml").write_text(feed, encoding="utf-8")

    url = site.get("site_url", "")
    if url:
        host = url.split("//")[-1].strip("/")
        if not host.endswith("github.io"):
            (OUT / "CNAME").write_text(host + "\n")

    print(f"تم البناء ✓  {3 + len(posts)} صفحات في docs/  ({len(posts)} مقالة)")


if __name__ == "__main__":
    main()
