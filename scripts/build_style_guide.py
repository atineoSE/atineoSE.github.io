#!/usr/bin/env python3
"""Build a self-contained visual style guide from style.css.

Usage: python3 scripts/build_style_guide.py [output.html]

The page inlines the site's own style.css and the few images it shows, so it opens
anywhere as a single file. Tokens (sizes, weights, colours) are read from style.css,
so the guide stays in step with the site. DESIGN.md holds the rules in words.
"""
import base64
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def data_uri(path):
    mime = {"png": "image/png", "jpg": "image/jpeg", "svg": "image/svg+xml"}[path.rsplit(".", 1)[1]]
    with open(os.path.join(ROOT, path), "rb") as f:
        return "data:%s;base64,%s" % (mime, base64.b64encode(f.read()).decode())


css = read("style.css")
root_block = css.split(":root", 1)[1].split("}", 1)[0]
tokens = dict(re.findall(r"--([a-z-]+)\s*:\s*([^;]+);", root_block))
desktop = dict(re.findall(r"--([a-z-]+)\s*:\s*([^;]+);",
                          re.search(r"@media \(min-width: 860px\)\s*\{\s*:root\s*\{([^}]*)\}", css).group(1)))

SIZES = [
    ("xl", "Page title and name", '<p style="font-size:var(--fs-xl);font-weight:700;color:var(--deep);line-height:1.15">From AI idea to working version</p>'),
    ("lg", "Contact line, carousel arrows", '<p style="font-size:var(--fs-lg);font-weight:700">Got an AI idea you\'re not sure about?</p>'),
    ("md", "Card titles, credential big line, header line", '<p style="font-size:var(--fs-md);font-weight:700;color:var(--deep)">GPU calculator for coding models</p>'),
    ("base", "Body text, quotes, every all-caps line", '<p style="font-size:var(--fs-base)">I build a working version of your idea and test it against your business.</p>'),
    ("sm", "Secondary text in cards", '<p style="font-size:var(--fs-sm)">How well it does the job, and where it fails.</p>'),
    ("xs", "Credential small line, card notes, copyright", '<p style="font-size:var(--fs-xs);color:var(--muted)">Data current to Q3 2026.</p>'),
]

COLOURS = ["accent", "dark", "deep", "ink", "muted", "tint", "line", "cred-line", "cred-bg", "soft", "white"]

size_rows = "\n".join(
    '<tr><td><code>--fs-%s</code></td><td>%s</td><td>%s</td><td>%s</td><td class="sample">%s</td></tr>'
    % (k, tokens["fs-" + k], desktop.get("fs-" + k, tokens["fs-" + k]), use, sample)
    for k, use, sample in SIZES)

swatches = "\n".join(
    '<div class="swatch"><div class="chip" style="background:var(--%s)"></div><code>--%s</code><span>%s</span></div>'
    % (c, c, tokens[c]) for c in COLOURS if c in tokens)

nvidia = data_uri("img/nvidia-gtc.png")
gareth = data_uri("img/gareth.jpg")
shot = data_uri("img/gpu-calculator.jpg")

GUIDE_CSS = """
.sg { max-width: var(--max); margin: 0 auto; padding: 48px 24px 80px; }
.sg h2.sg-h { font-size: var(--fs-lg); font-weight: 700; color: var(--deep); margin: 56px 0 8px; }
.sg p.sg-note { color: var(--muted); margin-bottom: 20px; }
.sg table { width: 100%; border-collapse: collapse; }
.sg td, .sg th { text-align: left; vertical-align: middle; padding: 12px 10px; border-bottom: 1px solid var(--line); }
.sg th { font-size: var(--fs-xs); color: var(--muted); font-weight: 700; }
.sg td code, .swatch code { font-size: var(--fs-xs); }
.sg td.sample { width: 50%; }
.swatches { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 14px; }
.swatch { display: flex; flex-direction: column; gap: 4px; font-size: var(--fs-xs); color: var(--muted); }
.chip { height: 64px; border-radius: 8px; border: 1px solid var(--line); }
.pair { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.panel { border-radius: 10px; padding: 28px; border: 1px solid var(--line); }
.panel.dark { background: var(--dark); color: var(--white); border-color: var(--dark); }
.panel.dark .header-line { margin-top: 10px; }
.demo-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; align-items: start; }
@media (max-width: 760px) { .pair, .demo-grid { grid-template-columns: 1fr; } }
"""

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Style guide — adriantineo.com</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;700&display=swap" rel="stylesheet">
<style>
%(css)s
%(guide)s
</style>
</head>
<body>
<div class="sg">
  <p class="eyebrow">adriantineo.com</p>
  <h1>Style guide</h1>
  <p class="sg-note">Built from <code>style.css</code>. One font family: %(font)s. Two weights: 400 and 700. No italics.</p>

  <h2 class="sg-h">Type scale</h2>
  <p class="sg-note">The only six sizes on the site. Desktop values apply from 860px.</p>
  <table>
    <tr><th>Token</th><th>Mobile</th><th>Desktop</th><th>Use</th><th>Sample</th></tr>
    %(size_rows)s
  </table>

  <h2 class="sg-h">Weights</h2>
  <div class="pair">
    <div class="panel"><p style="font-weight:400;font-size:var(--fs-md)">Regular 400 — body text</p></div>
    <div class="panel"><p style="font-weight:700;font-size:var(--fs-md)">Bold 700 — titles, labels, names</p></div>
  </div>

  <h2 class="sg-h">The all-caps style</h2>
  <p class="sg-note">One rule for every uppercase line. Only the colour changes with the background.</p>
  <div class="pair">
    <div class="panel dark">
      <p class="role">AI consultant</p>
      <p class="header-line">AI advice you can trust, all the way to working software.</p>
    </div>
    <div class="panel">
      <p class="eyebrow">Get unstuck in your AI initiatives</p>
      <p class="label" style="margin:18px 0 0">This is for you if</p>
    </div>
  </div>

  <h2 class="sg-h">Colour</h2>
  <div class="swatches">
    %(swatches)s
  </div>

  <h2 class="sg-h">Header</h2>
  <div class="panel dark" style="text-align:center">
    <p class="name">Adrian Tineo</p>
    <p class="role">AI consultant</p>
    <p class="header-line">AI advice you can trust, all the way to working software.</p>
    <ul class="credentials" style="margin-top:24px">
      <li class="credential"><span class="cred-big">PhD</span><span class="cred-small">Computer Science</span></li>
      <li class="credential"><a href="#"><img src="%(nvidia)s" alt="NVIDIA GTC" height="48"><span class="cred-big">GTC 2024</span><span class="cred-small">NVIDIA speaker</span></a></li>
    </ul>
  </div>

  <h2 class="sg-h">Offer opening</h2>
  <div class="panel">
    <p class="eyebrow">Get unstuck in your AI initiatives</p>
    <h1>From AI idea to working version</h1>
    <h2 class="label">This is for you if</h2>
    <ul class="ticks">
      <li>Your AI initiatives keep failing.</li>
      <li>You have the idea, but no team to build it.</li>
    </ul>
    <h2 class="label">What I do</h2>
    <p class="lead">I build a working version of your idea and test it against your business. Then I give you a clear answer on whether to go ahead. It takes weeks.</p>
  </div>

  <h2 class="sg-h">Cards</h2>
  <div class="demo-grid">
    <ol class="steps" style="grid-template-columns:1fr">
      <li class="step"><span class="step-num">2</span><h3>Build</h3><p>I build a working version: real software, on your real data where we can.</p></li>
    </ol>
    <div class="use-case-grid" style="grid-template-columns:1fr">
      <article class="use-case">
        <a class="use-case-shot" href="#"><img src="%(shot)s" alt="GPU calculator screenshot"></a>
        <h3>GPU calculator for coding models</h3>
        <p>Which open-source coding model should you run, and on which GPUs?</p>
        <p class="use-case-note">Data current to Q3 2026.</p>
        <a class="use-case-link" href="#">Open the calculator</a>
      </article>
    </div>
    <ul class="testimonials-track" style="display:block">
      <li class="testimonial">
        <blockquote>"He was regularly someone I could rely on for honest advice."</blockquote>
        <div class="testimonial-person"><img src="%(gareth)s" alt="Gareth Davies" width="64" height="64"><p><strong>Gareth Davies</strong><br><span>Head of Mobile, Marcus by Goldman Sachs</span></p></div>
      </li>
    </ul>
  </div>

  <h2 class="sg-h">Contact</h2>
  <div class="panel dark" style="text-align:center">
    <p class="contact-line">Got an AI idea you're not sure about?</p>
    <p style="margin-top:18px"><a class="button" href="#">Write to me</a></p>
    <p class="copyright" style="margin-top:18px">© 2026 Adrian Tineo</p>
  </div>
</div>
</body>
</html>
""" % dict(css=css, guide=GUIDE_CSS, font=tokens["font"], size_rows=size_rows, swatches=swatches,
           nvidia=nvidia, gareth=gareth, shot=shot)

out = sys.argv[1] if len(sys.argv) > 1 else "style-guide.html"
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print("wrote " + out)
