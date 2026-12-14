#!/usr/bin/env python3
"""Static checks for index.html. Standard library only.

Run from anywhere: python3 scripts/check.py
Prints OK and exits 0 when every check passes.
"""

import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.html")

REQUIRED_IDS = ["linkedin", "top", "offer", "use-cases", "about", "testimonials", "contact"]
ORDERED_IDS = ["offer", "use-cases", "about", "contact"]
CAROUSEL = os.path.join(ROOT, "carousel.js")
FORBIDDEN_NAMES = ["michael fisher", "shira livne", "ibitayo abiodun"]
FORBIDDEN_TERMS = ["€", "price", "fractional", "me@adriantineo.com"]
LINKEDIN_URL = "https://www.linkedin.com/in/adriantineo/"
MAILTO = "mailto:adrian@adriantineo.com"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "source", "track", "wbr"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []            # ids in document order
        self.elements = []       # (tag, attrs dict)
        self.text = []           # all text and attribute values
        self.stack = []          # open elements: [tag, classes, text_parts or None]
        self.testimonials = []   # text of each li.testimonial

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        self.elements.append((tag, a))
        if "id" in a:
            self.ids.append(a["id"])
        for v in a.values():
            self.text.append(v)
        if tag in VOID:
            return
        classes = a.get("class", "").split()
        collector = [] if (tag == "li" and "testimonial" in classes) else None
        self.stack.append([tag, classes, collector])

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                for t, _c, collector in self.stack[i:][::-1]:
                    if collector is not None:
                        self.testimonials.append(" ".join(collector))
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.text.append(data)
        for _t, _c, collector in self.stack:
            if collector is not None:
                collector.append(data)


STYLE = os.path.join(ROOT, "style.css")
FONT_SIZES = {"xs", "sm", "base", "md", "lg", "xl"}


def check_typography(html_text, errors):
    """Enforce DESIGN.md: one font family, the type scale, two weights."""
    import re
    with open(STYLE, encoding="utf-8") as f:
        css = f.read()
    root, _, rest = css.partition("--tracking:")
    rest = rest.split(";", 1)[1] if ";" in rest else rest
    # Tokens: exactly the six sizes, defined in :root (breakpoints may redefine them).
    defined = set(re.findall(r"--fs-([a-z]+)\s*:", css))
    if defined != FONT_SIZES:
        errors.append("type scale must define exactly --fs-%s, found %s"
                      % ("/".join(sorted(FONT_SIZES)), sorted(defined)))
    for v in re.findall(r"font-size\s*:\s*([^;}]+)", rest):
        m = re.fullmatch(r"var\(--fs-([a-z]+)\)", v.strip())
        if not m or m.group(1) not in FONT_SIZES:
            errors.append("font-size must use a --fs-* token, found: %s" % v.strip())
    for v in re.findall(r"font-weight\s*:\s*([^;}]+)", rest):
        if v.strip() not in ("var(--fw-regular)", "var(--fw-bold)"):
            errors.append("font-weight must be --fw-regular or --fw-bold, found: %s" % v.strip())
    if re.search(r"font-style\s*:\s*(italic|oblique)", css):
        errors.append("no italic or oblique text")
    families = re.findall(r"font-family\s*:\s*([^;}]+)", css)
    if families != ["var(--font)"]:
        errors.append("font-family is set once, on body, as var(--font); found %s" % families)
    for v in re.findall(r"letter-spacing\s*:\s*([^;}]+)", rest):
        if v.strip() != "var(--tracking)":
            errors.append("letter-spacing must be var(--tracking), found: %s" % v.strip())
    # One uppercase style: text-transform appears once, with the base size.
    upper = re.findall(r"([^{}]+)\{([^{}]*text-transform\s*:\s*uppercase[^{}]*)\}", css)
    if len(upper) != 1:
        errors.append("all-caps text must share one rule; found %d uppercase rules" % len(upper))
    elif "var(--fs-base)" not in upper[0][1]:
        errors.append("the uppercase rule must use var(--fs-base)")

    # No type styling outside the stylesheet.
    if re.search(r'style="[^"]*font', html_text):
        errors.append("index.html sets fonts in an inline style")
    with open(CAROUSEL, encoding="utf-8") as f:
        if re.search(r"\.style\.font|fontSize|fontWeight", f.read()):
            errors.append("carousel.js sets fonts in code")
    m = re.search(r"fonts\.googleapis\.com/css2\?family=Inter:wght@([0-9;]+)", html_text)
    if m and m.group(1) != "400;700":
        errors.append("Google Fonts must load Inter 400;700 only, found %s" % m.group(1))


def main():
    errors = []
    if not os.path.isfile(INDEX):
        print("FAIL: index.html not found at " + INDEX)
        return 1
    with open(INDEX, encoding="utf-8") as f:
        source = f.read()

    page = Page()
    page.feed(source)
    page.close()

    # Section ids exist and are in order.
    for i in REQUIRED_IDS:
        if i not in page.ids:
            errors.append('missing element with id="%s"' % i)
    dupes = sorted({i for i in page.ids if page.ids.count(i) > 1})
    if dupes:
        errors.append("duplicate ids: " + ", ".join(dupes))
    present = [i for i in page.ids if i in ORDERED_IDS]
    if all(i in page.ids for i in ORDERED_IDS):
        positions = [page.ids.index(i) for i in ORDERED_IDS]
        if positions != sorted(positions):
            errors.append("sections out of order: expected %s, found %s"
                          % (" > ".join(ORDERED_IDS), " > ".join(present)))

    # Exactly one h1.
    h1s = sum(1 for t, _ in page.elements if t == "h1")
    if h1s != 1:
        errors.append("expected exactly one <h1>, found %d" % h1s)

    # Testimonials.
    if len(page.testimonials) != 5:
        errors.append("expected 5 li.testimonial elements, found %d" % len(page.testimonials))
    for n, t in enumerate(page.testimonials, 1):
        for name in FORBIDDEN_NAMES:
            if name in t.lower():
                errors.append("testimonial %d mentions a removed person: %s" % (n, name.title()))

    # Use cases.
    use_cases = sum(1 for t, a in page.elements
                    if t == "article" and "use-case" in a.get("class", "").split())
    if use_cases < 2:
        errors.append("expected at least 2 article.use-case elements, found %d" % use_cases)

    # Local links and sources point to files that exist.
    for t, a in page.elements:
        for attr in ("src", "href"):
            url = a.get(attr)
            if url is None:
                continue
            url = url.strip()
            low = url.lower()
            if not url or low.startswith(("http", "mailto:", "#", "//", "data:", "tel:")):
                continue
            path = unquote(urlsplit(url).path)
            target = os.path.join(ROOT, path.lstrip("/"))
            if path.endswith("/"):
                target = os.path.join(target, "index.html")
            if not os.path.exists(target):
                errors.append('<%s %s="%s"> points to a missing file' % (t, attr, url))

    # Every img has non-empty alt.
    for t, a in page.elements:
        if t == "img" and not a.get("alt", "").strip():
            errors.append('<img src="%s"> has no alt text' % a.get("src", "?"))

    # Forbidden terms in text and attributes.
    blob = "\n".join(page.text).lower()
    for term in FORBIDDEN_TERMS:
        if term == "me@adriantineo.com":
            found = re.search(r"(?<![\w.+-])me@adriantineo\.com", blob)
        else:
            found = term in blob
        if found:
            errors.append('page contains forbidden text: "%s"' % term)

    # Contact and LinkedIn links.
    hrefs = [(a.get("id"), a.get("href", "")) for t, a in page.elements if t == "a"]
    if not any(h.strip().lower() == MAILTO for _i, h in hrefs):
        errors.append('no link to "%s"' % MAILTO)
    linkedin = [h for i, h in hrefs if i == "linkedin"]
    if not linkedin:
        errors.append('no <a id="linkedin"> link')
    elif linkedin[0] != LINKEDIN_URL:
        errors.append('LinkedIn link points to "%s", expected "%s"' % (linkedin[0], LINKEDIN_URL))

    # Carousel script exists and never auto-advances.
    if not os.path.isfile(CAROUSEL):
        errors.append("carousel.js not found")
    else:
        with open(CAROUSEL, encoding="utf-8") as f:
            if "setInterval" in f.read():
                errors.append("carousel.js must not use setInterval (no auto-advance)")

    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
        check_typography(f.read(), errors)

    if errors:
        for e in errors:
            print("FAIL: " + e)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
