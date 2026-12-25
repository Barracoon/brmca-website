"""Render the complete static site with the Python standard library."""
import json
import re
import sys
from html import escape
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
SITE = SOURCE.parent
DOMAIN = "https://bluerockmanorde.com/"
CHECK = "--check" in sys.argv
LABELS = dict(home="Home", about="About", resources="Resident resources",
              newsletters="Newsletters", dues="Dues", contact="Contact")
DESCRIPTIONS = {
    "home": "Blue Rock Manor Civic Association in North Wilmington, Delaware. Find resident services, annual dues, neighborhood newsletters and email updates.",
    "about": "Explore Blue Rock Manor in Brandywine Hundred, Delaware. View the neighborhood map and aerial photo, learn about the association and volunteer.",
    "resources": "Phone numbers and links for Blue Rock Manor residents. Report outages and potholes, pay water and sewer bills, or find county services.",
    "newsletters": "Read the Blue Rock Manor Civic Association newsletters online by season and year, or open and download the original PDFs.",
    "dues": "Annual dues are $25 by cash or check. The Blue Rock Manor Civic Association lists a Venmo total of $25.58. Find the required note and mailing address.",
    "contact": "Contact the Blue Rock Manor Civic Association by email or mail, find the community Facebook group and sign up for neighborhood updates."
}
ROUTES = {k: ("index.html" if k == "home" else "pages/" + k + ".html") for k in LABELS}
TITLES = dict(LABELS, home="Blue Rock Manor Civic Association | North Wilmington, DE", dues="Annual dues")
LINKS = {"facebook": "https://www.facebook.com/share/g/1CXZdKDyFz/"}
SCHEMA = {
    "@context": "https://schema.org", "@type": "Organization",
    "name": "Blue Rock Manor Civic Association", "url": DOMAIN,
    "email": "brmca19803@gmail.com",
    "address": {"@type": "PostalAddress", "postOfficeBoxNumber": "7161",
                "addressLocality": "Wilmington", "addressRegion": "DE",
                "postalCode": "19803", "addressCountry": "US"}
}
ICONS = {name: f'<svg class="icon" aria-hidden="true"><use href="#{name}"/></svg>'
         for name in "mail arrow external download phone down plus pin close".split()}
MAP = '''<img src="{{root}}assets/images/manor-map-800.webp" width="1220" height="888"
    srcset="{{root}}assets/images/manor-map-800.webp 800w, {{root}}assets/images/manor-map-1440.webp 1440w"
    sizes="(max-width: 800px) 96vw, (max-width: 1440px) 55vw, 780px"
    fetchpriority="high" alt="Illustrated map of Blue Rock Manor, east of Concord Pike, with the park along Alders Drive">'''
PHOTO = '''<img src="{{root}}assets/images/blue-rock-760.webp" width="2400" height="1725"
    srcset="{{root}}assets/images/blue-rock-760.webp 760w, {{root}}assets/images/blue-rock-1320.webp 1320w"
    sizes="(max-width: 800px) 92vw, (max-width: 1440px) 46vw, 640px"
    alt="The streets and tree canopy of Blue Rock Manor, with Concord Pike to the west" {{loading}}>'''
BRAND = '''<a class="brand" href="{{root}}index.html">
  <img src="{{root}}assets/images/houses.svg" width="112" height="76" alt="">
  <span>Blue Rock Manor <small>Civic Association</small></span>
</a>'''


def source(name):
    return (SOURCE / name).read_text(encoding="utf-8").strip()


def save(name, body):
    output = SITE / name
    text = "\n".join(line.rstrip() for line in body.splitlines()).rstrip() + "\n"
    if CHECK:
        if not output.exists() or output.read_text(encoding="utf-8") != text:
            sys.exit(f"Out of date: {name}. Run python3 _source/build.py.")
    else:
        output.write_text(text, encoding="utf-8")


def render(template, **values):
    """Expand our trusted HTML fragments. Plain text from issues.json is escaped separately."""
    for _ in range(6):
        if "{{" not in template:
            return template
        template = re.sub(r"{{(\w+)}}", lambda m: values[m[1]], template)
    raise ValueError("Unresolved or recursive placeholder")


def load_issue(item):
    slug = item["slug"]
    if not re.fullmatch(r"(spring|summer|fall|winter)-\d{4}", slug):
        raise ValueError(f"Expected season-yyyy, received {slug}")
    season, year = slug.split("-")
    name = season.title() + " " + year
    pdf = slug + "-newsletter.pdf"
    path = SITE / "content/newsletters" / pdf
    if not (SITE / "assets/images" / (slug + ".webp")).is_file():
        raise ValueError("Missing issue thumbnail for " + name)
    length = path.stat().st_size
    size = f"{length/1000000:.1f} MB" if length >= 1000000 else f"{length/1000:.0f} KB"
    cover = f'<img class="cover" src="{{{{root}}}}assets/images/{slug}.webp" alt="" loading="lazy" width="560" height="{{{{height}}}}">'
    # Read WebP dimensions for portrait and landscape covers without a graphics dependency.
    data = (SITE / "assets/images" / (slug + ".webp")).read_bytes()[:32]
    if data[12:16] == b"VP8 ":
        w, h = [int.from_bytes(data[i:i+2], "little") & 16383 for i in (26, 28)]
    elif data[12:16] == b"VP8X":
        w, h = [1+int.from_bytes(data[i:i+3], "little") for i in (24, 27)]
    elif data[12:16] == b"VP8L":
        wh = int.from_bytes(data[21:25], "little")
        w, h = (wh & 16383)+1, ((wh >> 14) & 16383)+1
    else:
        raise ValueError("Invalid WebP cover for " + name)
    return dict(slug=slug, name=name, year=year, pdf=pdf, size=size,
                summary=escape(item["summary"]), note=escape(item["archive_note"]),
                cover=cover.replace("{{height}}", str(round(560*h/w))))


def archive(issues):
    sections = []
    for year in dict.fromkeys(i["year"] for i in issues):
        rows = []
        for i in (entry for entry in issues if entry["year"] == year):
            issue_url = "../content/newsletters/" + i["slug"] + ".html"
            pdf = "../content/newsletters/" + i["pdf"]
            label = '<p class="eyebrow">Latest issue</p>' if i is issues[0] else ""
            rows.append(f'''<article class="archive-row">
              <div class="cover-holder">{i["cover"]}</div>
              <div>{label}<h3><a href="{issue_url}">{i["name"]}</a></h3>
              <p>{i["summary"]}</p>
              <a class="text-link" href="{issue_url}" aria-label="Read online, {i["name"]}">Read online {ICONS["arrow"]}</a></div>
              <div class="pdf-links">
                <a href="{pdf}" aria-label="Open PDF ({i["size"]}), {i["name"]}">Open PDF ({i["size"]}) {ICONS["external"]}</a>
                <a href="{pdf}" download aria-label="Download PDF, {i["name"]}">Download PDF {ICONS["download"]}</a>
              </div>
            </article>''')
        sections.append(f'<section class="year"><h2>{year}</h2><div>{"".join(rows)}</div></section>')
    return "\n".join(sections)


def reader(issue):
    contents = []

    def bookmark(match):
        part = f"part-{len(contents)+1}"
        contents.append(f'<a href="#{part}">{match[1]}</a>')
        return f'<h2 id="{part}">{match[1]}</h2>'

    body = source("issues/" + issue["slug"] + ".html")
    reading = re.sub(r"<h2>(.*?)</h2>", bookmark, body)
    if not contents:
        raise ValueError("Each issue needs at least one h2")
    return render(source("issue.html"), **issue, **ICONS, contents="\n".join(contents), reading=reading)


def page(key, route, title, description, body, **extra):
    root = "../" * route.count("/")
    canonical = DOMAIN + (route if key != "home" else "")
    urls.append(canonical)
    nav, foot = [], []
    for k, label in LABELS.items():
        url = root + ROUTES[k]
        active = ' aria-current="page"' if k == key else ""
        if key == "issue" and k == "newsletters":
            active = ' aria-current="location"'
        nav.append(f'<a href="{url}"{active}>{label}</a>')
        foot.append(f'<a href="{url}">{label}</a>')
    inline = key in ("home", "contact")
    dialog = "" if inline else '''<dialog class="join" aria-labelledby="signup-title">
        <button type="button" data-close aria-label="Close email signup">{{close}}</button>{{signup}}</dialog>'''
    if key in ("home", "about"):
        dialog += '''<dialog class="viewer" aria-labelledby="view-title">
          <div><h2 id="view-title">Neighborhood map</h2>
          <button data-close type="button" aria-label="Close image">{{close}}</button></div>
          <p class="view-note" aria-live="polite"></p>
          <div class="canvas" tabindex="0" role="region" aria-label="Image"><img alt=""></div>
          <div><a href="assets/images/manor-map-2300.webp" class="text-link" data-original>Full size {{external}}</a>
          <button class="text-link" data-switch type="button">Aerial photo</button>
          <button class="text-link" data-zoom type="button">Zoom in</button></div>
        </dialog>'''.replace('href="assets/', 'href="{{root}}assets/')
    save(route, render(source("layout.html"), root=root, canonical=canonical, title=escape(title),
         description=escape(description), type="article" if key == "issue" else "website",
         schema='<script type="application/ld+json">'+json.dumps(SCHEMA)+'</script>' if key == "home" else "",
         navigation="\n        ".join(nav), footlinks="\n".join(foot), content=body,
         signup_url="#email-list" if inline else root+"pages/contact.html#email-list",
         symbols=source("symbols.html"), brand=BRAND, signup=source("signup.html"), dialog=dialog,
         map=MAP, photo=PHOTO, loading='loading="lazy"' if key == "home" else 'fetchpriority="high"',
         **LINKS, **ICONS, **extra))


issues = [load_issue(i) for i in json.loads(source("issues.json"))]
if len({i["slug"] for i in issues}) != len(issues):
    sys.exit("Newsletter slugs must be unique")
latest = issues[0]
urls = []
for key, route in ROUTES.items():
    title = TITLES[key] + (" | Blue Rock Manor" if key != "home" else "")
    page(key, route, title, DESCRIPTIONS[key], source(key + ".html"),
         years=archive(issues), latest_cover=latest["cover"], latest_slug=latest["slug"],
         latest_name=latest["name"], latest_summary=latest["summary"])
for item in issues:
    page("issue", "content/newsletters/" + item["slug"] + ".html",
         item["name"] + " newsletter | Blue Rock Manor",
         "Blue Rock Manor’s " + item["name"] + " newsletter. " + item["summary"], reader(item))
save("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
     + "".join(f"  <url><loc>{url}</loc></url>\n" for url in urls) + "</urlset>")
save("robots.txt", "User-agent: *\nAllow: /\nSitemap: " + DOMAIN + "sitemap.xml")
print("Checked" if CHECK else "Rendered", len(urls), "pages")
