# Blue Rock Manor Civic Association

[bluerockmanorde.com](https://bluerockmanorde.com/) is a static site. The complete public pages live at the repository root, under `pages/` and under `content/newsletters/`. No install, server-side code, hosted fonts, tracking, CMS or paid service is required. The checked-in HTML works without a build at deployment.

## Preview locally

From the repository root, run the following with Python 3.9 or later.

```sh
python3 _source/build.py --check
python3 -m http.server 8743 --bind 127.0.0.1
```

Open [the local home page](http://127.0.0.1:8743/). Directly opening `index.html` is also supported. The local preview has **live** Google Forms, Venmo and outside links. Use a browser request interceptor or offline mode for signup tests. Never submit sample resident data to the live form.

## Where to make changes

- Edit `_source/home.html` or the corresponding page fragment in `_source/`. The shared head, navigation and footer are in `layout.html`. The email form is in `signup.html`, and the reader layout is in `issue.html`.
- `_source/build.py` sets labels, routes, search descriptions, shared links, social metadata, the wordmark, structured data and archive entries. It uses the Python standard library. Change CSS in `styles/main.css` and browser behavior in `scripts/main.js` directly.
- Run `python3 _source/build.py` after any template, newsletter or metadata edit. Review the source **and** generated HTML, sitemap and robots files together. Direct edits to generated pages are overwritten.
- Run `python3 _source/build.py --check` to compare the published files with the templates without writing anything. A nonzero exit means a file is missing or stale. GitHub Pages serves the rendered files, so commit them alongside the sources.
- Keep `CNAME`, existing page paths, PDF names and the `#email-list` home anchor stable. Use relative local links in templates to support local preview and Pages. The generator expands `{{root}}` to the correct relative prefix.

## Add a newsletter

1. Confirm the final PDF and permission to publish its contents. Choose a lowercase slug in the form `season-yyyy`, using spring, summer, fall or winter. Keep every old entry, PDF and HTML address.
2. Save the unchanged PDF as `content/newsletters/<slug>-newsletter.pdf`. Export its first page as a WebP thumbnail around 560 pixels wide, preserving the full page and its proportions. Save it as `assets/images/<slug>.webp`. The generator reads the aspect ratio and PDF byte count.
3. Add `_source/issues/<slug>.html` using an existing issue as a model. Include the issue text in reading order with a section and an h2 per main topic, h3 for subheads, real lists and ordinary paragraphs. Use plain text in the h2 headings. Omit the page shell, h1 and contents list. The generator builds them. Compare the result to **every** PDF page and check numbers, names and dates manually. Mark historical terms clearly and avoid adding private data to searchable text.
4. Insert one object at the beginning of `_source/issues.json` with the keys `slug`, `summary` and `archive_note`. Use plain text. The first entry is featured on Home and labeled latest on Newsletters. The site groups issues by year in file order, newest first. The archive notice should distinguish that edition’s dates or offers from current guidance.
5. Run the two commands below. The generator updates Home, Newsletters, the reader and the sitemap. No separate edit to the home feature is needed.

```sh
python3 _source/build.py
python3 _source/build.py --check
```

6. Start from Home on desktop and a phone. Follow the latest link, open the archive, jump between sections, expand the optional preview, open and download the PDF, then reopen the previous issue. Compare the downloaded bytes with the approved original. Check keyboard focus, narrow widths and 200% zoom. Confirm old links still resolve.
7. Review the diff and include the PDF, cover, reading text, issue entry and generated files in one change. A new issue does not automatically change dues, contact details, association policy or any payment destination.

## Signup, finances and contact

- The resident list uses the original [Google Form](https://docs.google.com/forms/d/e/1FAIpQLSdWXn_9CepsCROv0bBnemOghpiqH2D5zFQHuAnVLquNj8G60Q/viewform?usp=dialog). The form action and three required entry IDs are in `_source/signup.html`. Only first name, last name and email are submitted. The baseline README called this form temporary. Confirm who controls it and can view responses before release. Any future change requires an approved form and its exact field mapping.
- The JavaScript posts directly to Google with an opaque cross-origin response. The website cannot verify enrollment. A network failure keeps entered values for retry. Without scripting, the main and Contact forms use a normal POST and other signup links lead to Contact. The browser may show Google’s response in that case.
- The current dues page remains the source for the $25 annual amount, payment methods, recipient, required house number and street name in the Venmo comment, check payee and PO box. The QR image is unchanged. Verify changes with the association before editing anything financial. Never test a payment to check the layout.
- Contact is brmca19803@gmail.com, Blue Rock Manor Civic Association, PO Box 7161, Wilmington, DE 19803. The Spring 2026 issue also prints a street line. Keep that historical wording in the reader, and use the current mailing address on the site.

## Release and rollback

The [Pages build for the original main commit](https://github.com/Barracoon/brmca-website/actions/runs/43335799147) ran from `main`. The original site and redesign share the same domain and repository paths. Treat updating remote main as a publication.

1. Keep changes on a review branch until authorized. Check the latest remote main for newer newsletters or revised instructions. Preserve any local, untracked photos.
2. Confirm form ownership, contact details, financial instructions, the map and newsletter readings with the association. Run the build check, follow internal links, and confirm the canonical URLs, social image and both PDF formats. Inspect the relevant provider pages in [SOURCES.md](SOURCES.md).
3. After approval, merge the reviewed change into the current main and publish under the existing Pages settings. Keep DNS and `CNAME` unchanged. Watch Pages finish, then check the public home URL, every navigation destination, the issue URLs, downloads, form field mapping, QR and recipient link without submitting anything.
4. If a release fails, revert the approved release commit on current main and republish through Pages. Avoid force pushes and keep unrelated work intact.

See [SOURCES.md](SOURCES.md) for the map, aerial, type licenses and content checks.
