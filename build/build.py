#!/usr/bin/env python3
"""Generates the static HTML pages for the Verhoven Next Gen site.
Run: CONTACT_EMAIL=... python3 build.py <site_dir>
Output is plain HTML that can be edited directly afterwards."""
import sys, os, html
from urllib.parse import quote

SITE = sys.argv[1]
EMAIL = os.environ.get("CONTACT_EMAIL", "CONTACT_EMAIL_HERE")
IG = "https://www.instagram.com/verhovenextgen/"
# The site's web address lives in site.json next to this script ("domain"),
# or can be overridden with the SITE_DOMAIN environment variable.
import json
_cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site.json")
_cfg = json.load(open(_cfg_path)) if os.path.exists(_cfg_path) else {}
DOMAIN = os.environ.get("SITE_DOMAIN", _cfg.get("domain", "https://verhovenextgen.ca")).rstrip("/")

# The winter program is off the website but saved here. To bring it back, set
# "winter_program" to true in site.json, update the dates and price below, and rebuild.
WINTER = bool(_cfg.get("winter_program", False))
_winter_nav = [("Winter Program", "/programs/winter/")] if WINTER else []

# The home page menu links to its own sections; the other pages have a shorter menu.
NAV_HOME = [("About", "/#about"), ("Training", "/training/")] + _winter_nav + [("Shop", "/shop/"),
            ("Who's Next", "/#whos-next"), ("FAQ", "/#faq"), ("Contact", "/#contact")]
NAV_INNER = [("Home", "/"), ("Training", "/training/")] + _winter_nav + [("Shop", "/shop/"),
             ("About", "/#about"), ("Contact", "/#contact")]

def esc(s): return html.escape(s, quote=True)

def head(title, desc, path, image="/assets/img/hero-huddle.jpg"):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{DOMAIN}{path}">
<meta property="og:site_name" content="Verhoven Next Gen">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{DOMAIN}{path}">
<meta property="og:image" content="{DOMAIN}{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0c0d10">
<link rel="icon" type="image/png" href="/assets/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap">
<link rel="stylesheet" href="/assets/css/site.css">
<script src="/assets/js/site.js" defer></script>
</head>
<body>
"""

def header(cta_href="/#contact", home=False):
    links = "".join(f'<a href="{h}">{esc(t)}</a>' for t, h in (NAV_HOME if home else NAV_INNER))
    return f"""<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Verhoven Next Gen home">
      <img src="/assets/img/logo-mark.webp" alt="Verhoven Next Gen logo" width="40" height="40">
      <span class="brand-text">Verhoven <span>Next Gen</span></span>
    </a>
    <nav class="nav" aria-label="Main">{links}</nav>
    <a class="btn header-cta" href="{cta_href}">Book a Session <span class="arrow">→</span></a>
    <button class="menu-btn" aria-label="Open menu" aria-expanded="false"><span></span></button>
  </div>
</header>
<div class="mobile-menu">{links}<a class="btn" href="{cta_href}">Book a Session <span class="arrow">→</span></a></div>
{f'<div class="mobile-cta"><a class="btn" href="{cta_href}">Book a Session <span class="arrow">→</span></a></div>' if home else ''}
"""

def footer(home=False):
    items = [("Home", "/")] + NAV_HOME if home else NAV_INNER[:-1] + [("FAQ", "/#faq"), NAV_INNER[-1]]
    nav = "".join(f'<li><a href="{h}">{esc(t)}</a></li>' for t, h in items)
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <div class="foot-brand">Verhoven <span>Next Gen</span></div>
        <div class="foot-tag">Who's Next?{"" if home else " · More Than Football"}</div>
        <p>Cloverdale, British Columbia · Private football development, mentorship and elite mindset training.</p>
      </div>
      <div><h4>Navigate</h4><ul>{nav}</ul></div>
      <div><h4>Connect</h4><ul>
        <li><a href="{IG}" target="_blank" rel="noopener">Instagram ↗</a></li>
        <li><a href="mailto:{EMAIL}">Email</a></li>
        <li><a href="/#contact">Contact</a></li>
        <li><a href="/privacy/">Privacy Policy</a></li>
        <li><a href="/terms/">Terms &amp; Conditions</a></li>
      </ul></div>
    </div>
    <div class="foot-bottom"><span>© <span data-year>2026</span> Verhoven Next Gen. All rights reserved.</span><span>Cloverdale · British Columbia · Canada</span></div>
  </div>
</footer>
</body>
</html>
"""

def eyebrow(num, label):
    return f'<div class="eyebrow"><span class="num">{num}</span> — {esc(label)}</div>'

def field(label, name, typ="text", req=False, full=False, textarea=False):
    star = ' <i>*</i>' if req else ''
    r = ' required' if req else ''
    cls = 'field full' if full else 'field'
    if textarea:
        inp = f'<textarea name="{name}"{r}></textarea>'
    else:
        extra = ' min="4" max="60"' if typ == "number" else ''
        auto = {'email': ' autocomplete="email"', 'tel': ' autocomplete="tel"'}.get(typ, '')
        inp = f'<input type="{typ}" name="{name}"{r}{extra}{auto}>'
    return f'<label class="{cls}"><span>{esc(label)}{star}</span>{inp}</label>'

SUBJECTS = {"apply": "New training application", "winter-registration": "New winter program registration",
            "book-3-month": "New 3-month sign-up", "book-6-month": "New 6-month sign-up", "book-free-trial": "New free trial booking"}

def form_open(name, extra_attr=""):
    subject = SUBJECTS.get(name, "New website enquiry") + " — Verhoven Next Gen"
    return (f'<form name="{name}" method="POST" data-netlify="true" netlify-honeypot="company_website"{extra_attr}>'
            f'<input type="hidden" name="form-name" value="{name}">'
            f'<input type="hidden" name="subject" data-remove-prefix value="{esc(subject)}">'
            f'<p class="hp"><label>Leave empty <input name="company_website" tabindex="-1" autocomplete="off"></label></p>')

# Required tick box on every form, so each submission records that the terms were accepted.
AGREE = ('<label class="agree"><input type="checkbox" name="agreed_to_terms" value="Yes" required>'
         '<span>I have read and agree to the <a href="/terms/" target="_blank" rel="noopener">Terms &amp; Conditions</a>. '
         'If the player is under 19, I am their parent or legal guardian.</span></label>')

def write(path, content):
    full = os.path.join(SITE, path)
    os.makedirs(os.path.dirname(full) or SITE, exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

def faq_list(items, open_first=True):
    out = '<div class="faq">'
    for i, (q, a) in enumerate(items):
        o = ' open' if (i == 0 and open_first) else ''
        out += f'<details{o}><summary><span class="n">0{i+1}</span><span class="q">{esc(q)}</span><span class="pm">+</span></summary><p>{esc(a)}</p></details>'
    return out + '</div>'

# ------------------------------------------------------------------ HOME
marquee_items = ["Private Sessions", "Player Development", "Mentorship", "Cloverdale, BC", "1-on-1 Coaching", "Small Group", "BCSPL Ready", "University Level"]
marquee = "".join(f"<span>{esc(m)}</span>" for m in marquee_items * 2)

programs_home = [
    ("01", "Most Popular", "3 months · Sign up to get started", "3-Month Commitment",
     "A full development block of private 1-on-1 sessions with Zach. Lock in 1 or 2 training days a week and build habits that hold up in games.",
     "Sign up to get started", "/training/3-month/", "program-3-month.jpg", True),
    ("02", "Program", "6 months · Sign up to get started", "6-Month Commitment",
     "The long game. Sustained private training, game footage reviews and ongoing mentorship across a full season.",
     "Sign up to get started", "/training/6-month/", "program-6-month.jpg", False),
    ("03", "Program", "One session · Free", "Free Trial Session",
     "Includes one free trial session with Zach. Technical assessment, honest feedback, no payment and no obligation.",
     "Book a Free Trial", "/training/free-trial/", "program-free-trial.jpg", False),
]
cards = ""
for n, badge, meta, title, text, go, href, img, feat in programs_home:
    cards += f"""<a class="pcard{' featured' if feat else ''} reveal" href="{href}">
        <div class="idx"><b>{n}</b><span>{badge}</span></div>
        <div class="body"><div class="mono">{esc(meta)}</div><h3>{esc(title)}</h3><p>{esc(text)}</p><span class="go">{esc(go)} →</span></div>
        <div class="pic"><img src="/assets/img/{img}" alt="{esc(title)}" loading="lazy"></div>
      </a>"""

who = ["Academy and BCSPL players", "University-level players", "Players preparing for trials or showcases",
       "Young athletes serious about long-term development", "Players who want confidence and direction in their game"]
who_html = "".join(f'<li><span class="n">0{i+1}</span><span class="t">{esc(w)}</span><span class="tick">✓</span></li>' for i, w in enumerate(who))

faqs = [
    ("Who are sessions for?", "Academy, BCSPL, university-level and serious young athletes who want to improve technically, physically and mentally."),
    ("Where are sessions held?", "Sessions are held at training facilities across Cloverdale, British Columbia. Exact location is shared after booking."),
    ("How do I book a private session?", "Fill out the application form above or reach out directly. We'll confirm availability and lock in your session."),
    ("Can beginners apply?", "Yes — as long as the player is committed to working and improving. Mindset matters more than starting point."),
    ("Are parents welcome to attend?", "Absolutely. Parents are welcome to observe sessions and stay involved in their player's development."),
    ("What should players bring?", "Boots, runners, water, full training kit and a focused mindset. Shin pads recommended for game-based work."),
    ("How often should I train?", "Consistency wins. Most players see real progress training 1–3 sessions per week alongside their club commitments."),
]

ig = "".join(f'<a href="{IG}" target="_blank" rel="noopener"><img src="/assets/img/{f}.jpg" alt="Verhoven Next Gen reel {i}" loading="lazy"{' style="object-position:center top"' if i in (3, 5) else ''}><span class="cap"><span>Reel 0{i}</span><b>↗</b></span></a>' for i, f in enumerate(["ig-1", "ig-purple-2", "ig-purple-3", "ig-purple-4", "ig-5", "ig-purple-6"], 1))

apply_form = form_open("apply") + '<div class="fields">' + \
    field("Full Name", "full_name", req=True) + field("Player Age", "player_age", "number", req=True) + \
    field("Parent / Guardian Name", "guardian_name") + field("Email", "email", "email", req=True) + \
    field("Phone Number", "phone", "tel", req=True) + field("Current Club", "current_club") + \
    field("Playing Position", "position") + \
    '<label class="field"><span>Preferred Training Type</span><select name="training_type"><option>Private 1-on-1</option><option>Small Group</option><option>Mentorship</option><option>Not sure yet</option></select></label>' + \
    field("What are you working toward?", "goals", full=True, textarea=True) + \
    '</div>' + AGREE + '<button class="btn" type="submit">Apply Now <span class="arrow">→</span></button><p class="form-status" role="status"></p></form>'

home = head("Verhoven Next Gen — More Than a Footballer · Private Football Development, Cloverdale BC",
            "Private football development in Cloverdale, BC led by pro footballer Zach Verhoven. 1-on-1 and small-group training, 3 & 6-month programs. Book a free trial session.", "/") + header(home=True) + f"""
<main>
<section class="hero" id="home">
  <div class="hero-bg"><img src="/assets/img/hero-huddle.jpg" alt="Verhoven Next Gen players in purple huddle on the training pitch" fetchpriority="high"></div>
  <div class="hero-mark"><img src="/assets/img/logo-hero.webp" alt="Verhoven Next Gen monogram"></div>
  <div class="wrap">
    <div class="eyebrow">Cloverdale, British Columbia</div>
    <h1>More than<br><span class="accent italic">football</span>.</h1>
    <div class="sub"><span>More Than Football</span></div>
    <p class="tagline">Talent alone isn't enough. Everything is earned.</p>
    <div class="btn-row">
      <a class="btn" href="#contact">Book Private Training <span class="arrow">→</span></a>
      <a class="btn btn-ghost" href="#training">Explore the Program <span class="arrow">→</span></a>
    </div>
  </div>
</section>

<div class="marquee" aria-hidden="true"><div class="marquee-track">{marquee}</div></div>

<section class="section bg-ink mission" id="about">
  <div class="wrap split">
    <div class="reveal">
      {eyebrow("01", "The Mission")}
      <h2>The next level<br>is <span class="accent">earned</span>.</h2>
      <p>The local talent is here. The problem is that too many players are training the wrong way and ultimately hindering their own development process. At Next Gen, we provide the mentorship, structure, and attention to detail needed to maximize athlete development.</p>
      <p>Stop training aimlessly. Stop copying social media drills from people who have never competed at the professional level. High-level standards create high-level players. For athletes serious about reaching the next level, every session must have purpose, intensity, and accountability.</p>
      <p>Your child will be mentored to become a disciplined, respectful, and hardworking individual both on and off the field. True character is revealed through everyday choices — how athletes treat others, respond to adversity, and carry themselves when nobody is watching. We take pride in developing mental toughness and resilience.</p>
      <p>You are more than your sport. You are a friend, a son, a daughter, a brother, a sister. People need you beyond what you do on the field. Effort, attitude, preparation, and discipline build confidence that lasts beyond competition.</p>
      <p class="closer">Everything is earned. Talent alone is no longer enough. Enjoy the process.</p>
      <div class="stats">
        <div><strong>100+</strong><span>Pro matches played</span></div>
        <div><strong>7</strong><span>CPL seasons</span></div>
        <div><strong>1:1</strong><span>Player focus</span></div>
      </div>
    </div>
    <figure class="framed reveal" style="margin:0">
      <img src="/assets/img/player-purple-dribble.jpg" alt="Next Gen player in purple kit working on close control" loading="lazy">
      <figcaption><span>Frame 014 / Field session</span><b>✕</b></figcaption>
    </figure>
  </div>
</section>

<section class="section bg-bone" id="training">
  <div class="wrap">
    <div class="training-head reveal">
      {eyebrow("02", "Training")}<h2>Pick your<br><span class="italic">pathway</span>.</h2>
      <p class="lead">Three ways to train with Zach: a 3-month block, a 6-month block, or a free trial session to see the standard first. Every option is coached directly by Zach.</p>
    </div>
    <div class="cards">{cards}</div>
    <div class="training-links">
      <a class="btn btn-dark" href="/training/">See all programs <span class="arrow">→</span></a>
      {'<a class="btn btn-ghost" href="/programs/winter/">Winter Program <span class="arrow">→</span></a>' if WINTER else ''}
      <a class="btn btn-ghost" href="/shop/">Shop kit &amp; merch <span class="arrow">→</span></a>
    </div>
  </div>
</section>

<section class="section bg-ink grid-lines">
  <div class="wrap reveal">
    {eyebrow("03", "Who It's For")}
    <h2>Built for players<br>who want <span class="accent">more</span>.</h2>
    <ul class="checklist">{who_html}</ul>
    <a class="btn" href="#contact">I'm Ready to Level Up <span class="arrow">→</span></a>
  </div>
</section>

<section class="section bg-bone">
  <div class="wrap about-grid">
    <div class="about-photos reveal">
      <div class="main"><img src="/assets/img/about-2.jpg" alt="Verhoven Next Gen coaching moment" loading="lazy"><span>Zach Verhoven · Coach &amp; Pro</span></div>
      <img src="/assets/img/about-1.jpg" alt="Next Gen players in kit" loading="lazy">
      <img src="/assets/img/about-3.jpg" alt="Academy player portrait" loading="lazy">
    </div>
    <div class="about-copy reveal">
      {eyebrow("04", "About Zach")}
      <h2>Built by a player<br>who's <span class="italic">been there</span>.</h2>
      <p>Founder and Head Trainer Zach Verhoven brings firsthand experience from over 100 professional matches and seven seasons in the Canadian Premier League.</p>
      <p>Born in Surrey, BC, his development pathway mirrors the journey many young local players aspire to follow. He progressed through the Vancouver Whitecaps FC academy system and Surrey United BCSPL before earning a full ride athletic scholarship to the University of British Columbia, where he competed for the varsity soccer program.</p>
      <p>Drafted into the Canadian Premier League in 2019, Zach went on to play for Pacific FC, Atlético Ottawa, and Vancouver FC. His career also gave him the opportunity to compete internationally in Spain, China, Australia, Fiji, and the United States, facing top academies and clubs abroad.</p>
      <blockquote class="quote">
        <p>"I had no direction as a youth player. I made countless mistakes and only began to understand the habits required once I entered a professional environment. My goal is to ensure every athlete I work with understands the importance of enjoying the process, maintaining a positive mindset, and building consistent habits on and off the field. We're here to develop winners but more importantly, to develop good people."</p>
        <cite>— Zach Verhoven</cite>
      </blockquote>
    </div>
  </div>
</section>

<section class="section bg-ink whos-next" id="whos-next">
  <span id="contact" style="position:absolute;top:0"></span>
  <div class="wrap split">
    <div class="reveal">
      {eyebrow("05", "Who's Next?")}
      <h2>Who's <span class="accent italic">next?</span></h2>
      <div class="lines">
        <p>The next player to build confidence.</p>
        <p>The next player to earn their spot.</p>
        <p>The next player prepared for opportunity.</p>
      </div>
    </div>
    <div class="form-card reveal">
      <header><h3>Apply for Training</h3><span class="mono">Form 01</span></header>
      {apply_form}
    </div>
  </div>
</section>

<!-- RESULTS: hidden until real testimonials are ready. Delete the word "hidden" in the next line to show it. -->
<section class="section bg-ink" id="results" hidden>
  <div class="wrap">
    {eyebrow("06", "Results")}
    <h2>The work <span class="accent italic">speaks</span>.</h2>
    <div class="results-grid">
      <article class="result"><span class="mono">Athlete 01</span><p>"Short result or quote goes here."</p><footer><b>Player Name</b><span>Club / Level</span></footer></article>
      <article class="result"><span class="mono">Athlete 02</span><p>"Short result or quote goes here."</p><footer><b>Player Name</b><span>Club / Level</span></footer></article>
      <article class="result"><span class="mono">Athlete 03</span><p>"Short result or quote goes here."</p><footer><b>Player Name</b><span>Club / Level</span></footer></article>
    </div>
  </div>
</section>

<section class="section bg-ink">
  <div class="wrap">
    <div class="ig-head reveal">
      <div>{eyebrow("06", "Instagram")}<h2>Follow the <span class="accent italic">journey</span></h2></div>
      <a class="btn btn-ghost" href="{IG}" target="_blank" rel="noopener">Follow @verhovenextgen <span class="arrow">↗</span></a>
    </div>
    <div class="ig-grid reveal">{ig}</div>
  </div>
</section>

<section class="section bg-bone" id="faq">
  <div class="wrap faq-grid">
    <div class="reveal">
      {eyebrow("07", "FAQ")}
      <h2>Questions,<br><span class="italic">answered</span>.</h2>
      <p class="lead">Still wondering if it's the right fit? Reach out — we'll talk it through.</p>
    </div>
    <div class="reveal">{faq_list(faqs)}</div>
  </div>
</section>

<section class="section final">
  <div class="bg"><img src="/assets/img/player-purple-dribble-2.jpg" alt="" loading="lazy"></div>
  <div class="wrap reveal">
    {eyebrow("08", "Final Whistle")}
    <h2>Your next level<br>starts <span class="accent italic">now</span>.</h2>
    <p class="lead">Stop waiting to feel ready. Build the confidence, skill and mentality to become the player you know you can be.</p>
    <div class="btn-row">
      <a class="btn" href="#contact">Book a Session <span class="arrow">→</span></a>
      <a class="btn btn-ghost" href="#contact">Apply for Training <span class="arrow">→</span></a>
    </div>
  </div>
</section>
</main>
""" + footer(home=True)
write("index.html", home)

# ------------------------------------------------------------------ TRAINING OVERVIEW
progs = [
    ("01", "Most Popular", "3-Month Commitment", "A full development block. Long enough to build habits that hold up in games.",
     [("Length", "3 months"), ("Format", "Private 1-on-1"), ("Get started", "Sign up to get started")], "/training/3-month/", "Sign up to get started"),
    ("02", None, "6-Month Commitment", "The long game. Real training volume, real feedback, real mentorship.",
     [("Length", "6 months"), ("Format", "Private 1-on-1 + mentorship"), ("Get started", "Sign up to get started")], "/training/6-month/", "Sign up to get started"),
    ("03", None, "Free Trial Session", "One free session with Zach. See the standard before you commit.",
     [("Length", "One session"), ("Format", "Private 1-on-1"), ("Price", "Free")], "/training/free-trial/", "Book a Free Trial"),
]
winter_card = """<a class="prog-wide reveal" href="/programs/winter/">
  <div><span class="mono k">New · Oct / Nov / Dec</span><h2>12-Week Winter Program</h2>
  <p>12 coached sessions across the winter block — $575 including Verhoven Next Gen training shirt and shorts. Sibling discount available.</p></div>
  <span class="btn">Learn More <span class="arrow">→</span></span></a>""" if WINTER else ""
plist = ""
for n, badge, title, text, facts, href, go in progs:
    b = f'<span class="badge">{badge}</span>' if badge else ''
    dl = "".join(f"<div><dt>{k}</dt><dd>{esc(v)}</dd></div>" for k, v in facts)
    plist += f"""<a class="prog{' featured' if badge else ''} reveal" href="{href}">{b}
  <span class="mono k">Program {n}</span><h2>{esc(title)}</h2><p>{esc(text)}</p><dl>{dl}</dl>
  <span class="go"><span>{esc(go)}</span><span>→</span></span></a>"""

training = head("Private Football Training Programs in Cloverdale, BC — Verhoven Next Gen",
                "3-month and 6-month private 1-on-1 football training blocks" + (", a 12-week winter program" if WINTER else "") + " and a free trial session — all coached directly by former pro Zach Verhoven.",
                "/training/", "/assets/img/zach-coaching.jpg") + header("/training/free-trial/") + f"""
<main>
<section class="page-hero">
  <div class="bg"><img src="/assets/img/zach-coaching.jpg" alt=""></div>
  <div class="wrap">
    {eyebrow("01", "Training")}
    <h1><span class="sr-only">Private football training programs in Cloverdale, BC — </span>Pick your <span class="accent italic">pathway</span>.</h1>
    <p class="lead" style="max-width:640px">Whether you're starting with a free trial session or committing to a full six-month development block, there's a program built to move your game forward. Every option is coached directly by Zach.</p>
  </div>
</section>
<section class="section bg-ink" style="padding-top:0">
  <div class="wrap">
    {winter_card}
    <div class="program-list">{plist}</div>
    <div class="notsure reveal">
      <div><span class="mono" style="color:var(--purple)">Not sure which fits?</span><h3>Start with a free trial.</h3>
      <p>Includes one free trial session with Zach — no payment, no obligation. Move into a 3- or 6-month block whenever you're ready.</p></div>
      <a class="btn" href="/training/free-trial/">Book a Free Trial <span class="arrow">→</span></a>
    </div>
  </div>
</section>
</main>
""" + footer()
write("training/index.html", training)

# ------------------------------------------------------------------ PROGRAM DETAIL PAGES
def program_page(slug, title, img, kicker, tag, facts, overview, includes, fmt, who_for, pfaq, days, cta, desc):
    fhtml = "".join(f'<div><span class="mono">{k}</span><strong>{esc(v)}</strong>{f"<small>{esc(s)}</small>" if s else ""}</div>' for k, v, s in facts)
    inc = "".join(f'<li><span class="n">0{i+1}</span><span>{esc(x)}</span><span class="tick">✓</span></li>' for i, x in enumerate(includes))
    steps = "".join(f'<li><span>0{i+1}</span>{esc(x)}</li>' for i, x in enumerate(fmt))
    ticks = "".join(f'<li><span class="tick">✓</span>{esc(x)}</li>' for x in who_for)
    day_block = ""
    if days:
        day_block = """<div class="fields" style="margin-top:8px">
<div class="field full inline"><span>Days per week</span><div class="choices">
<label><input type="radio" name="days_per_week" value="1" checked><span>1× / week</span></label>
<label><input type="radio" name="days_per_week" value="2"><span>2× / week</span></label></div></div>
<div class="field full"><span>Preferred day <em data-day-count style="font-style:normal">(0/1)</em></span><div class="choices">""" + \
            "".join(f'<label><input type="checkbox" name="preferred_days" value="{d}"><span>{d}</span></label>' for d in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]) + \
            "</div></div></div>"
    fname = "book-" + slug
    form = form_open(fname, ' data-days' if days else '') + f'<input type="hidden" name="program" value="{esc(title)}"><div class="fields">' + \
        field("Player Name", "player_name", req=True) + field("Player Age", "player_age", "number", req=True) + \
        field("Parent / Guardian Name", "guardian_name", req=True) + field("Email", "email", "email", req=True) + \
        field("Phone Number", "phone", "tel", req=True) + field("Current Club", "current_club") + '</div>' + day_block + \
        '<div class="fields">' + field("Anything Zach should know?", "notes", full=True, textarea=True) + '</div>' + \
        AGREE + f'<button class="btn" type="submit">{esc(cta)} <span class="arrow">→</span></button>' + \
        '<p class="form-note">No payment required now — Zach will confirm details and payment options directly.</p><p class="form-status" role="status"></p></form>'
    page = head(f"{title} — Verhoven Next Gen", desc, f"/training/{slug}/", f"/assets/img/{img}") + header("#book") + f"""
<main class="detail">
<section class="page-hero">
  <div class="bg"><img src="/assets/img/{img}" alt=""></div>
  <div class="wrap">
    <div class="crumbs"><a href="/training/">← Training</a> / <b>{esc(title)}</b></div>
    {eyebrow("01", kicker)}
    <h1>{esc(title)}</h1>
    <p class="tag">{esc(tag)}</p>
    <div class="facts">{fhtml}</div>
    <div class="btn-row"><a class="btn" href="#book">{esc(cta)} <span class="arrow">→</span></a><a class="btn btn-ghost" href="#book">Ask a question</a></div>
  </div>
</section>
<section class="section bg-ink">
  <div class="wrap split">
    <div class="reveal">{eyebrow("02", "Overview")}<h2>What this program <span class="accent italic">is</span>.</h2>
      {''.join(f'<p class="lead" style="margin:24px 0 0">{esc(p)}</p>' for p in overview)}</div>
    <div class="reveal"><div class="mono" style="color:var(--purple);margin-bottom:16px">What's included</div><ul class="inc-list">{inc}</ul></div>
  </div>
</section>
<section class="section bg-bone">
  <div class="wrap split">
    <div class="reveal">{eyebrow("03", "Format")}<h2>How the sessions <span class="italic">run</span>.</h2><ol class="steps">{steps}</ol></div>
    <div class="reveal">{eyebrow("04", "Who it's for")}<h2>Built for these <span class="italic">players</span>.</h2><ul class="ticks">{ticks}</ul></div>
  </div>
</section>
<section class="section bg-ink">
  <div class="wrap faq-grid">
    <div class="reveal">{eyebrow("05", "FAQ")}<h2>Common <span class="accent italic">questions</span>.</h2></div>
    <div class="reveal">{faq_list(pfaq)}</div>
  </div>
</section>
<section class="section bg-ink" id="book" style="padding-top:0">
  <div class="wrap split">
    <div class="reveal">{eyebrow("06", "Book Now")}<h2>Reserve <span class="accent italic">{esc(title)}</span>.</h2>
      <p class="lead" style="margin-top:24px">Send in your details. Zach follows up personally to confirm availability, scheduling, pricing and next steps.</p></div>
    <div class="form-card reveal"><header><div><span class="mono" style="color:var(--ash);font-size:10px">Booking · {esc(title)}</span><h3 style="margin-top:8px">Sign up to get started</h3></div><span class="mono">Step 01</span></header>{form}</div>
  </div>
</section>
</main>
""" + footer()
    write(f"training/{slug}/index.html", page)

fmt_std = ["Speed & agility", "Technical work", "1v1 / 2v2 / 3v3", "Small sided games / crossing & finishing", "Feedback"]
program_page("3-month", "3-Month Commitment", "program-3-month.jpg", "Private 1-on-1",
    "A full development block. Long enough to build habits that hold up in games.",
    [("Length", "3 months", ""), ("Format", "Private 1-on-1", ""), ("Get started", "Sign up to get started", "Sign up and discuss pricing directly with Zach")],
    ["The 3-month commitment is a full development block coached directly by Zach. You lock in your training days, and every session builds on the last — receiving under pressure, first touch, 1v1s, finishing.",
     "Three months is long enough for the work to actually show up in games rather than just in training."],
    ["Private 1-on-1 sessions coached directly by Zach", "Choose 1 or 2 training days per week", "Personalised technical focus each week",
     "Direct WhatsApp access to Zach between sessions", "Priority booking on your locked-in days"],
    fmt_std,
    ["Club players adding a private edge to their week", "Players building consistent technical habits", "Athletes preparing for a season or tryout window"],
    [("Can I choose my session days?", "Yes — you lock in your preferred day(s) at booking. Zach confirms weekly availability."),
     ("What if I miss a session?", "With at least 24 hours' notice, missed sessions can be rescheduled within the same month where availability allows."),
     ("What does it cost?", "Sign up to get started. Zach will contact you to discuss pricing and the right options for your player.")],
    True, "Sign up to get started",
    "A 3-month block of private 1-on-1 football training with former pro Zach Verhoven in Cloverdale, BC. Train 1 or 2 days a week.")

program_page("6-month", "6-Month Commitment", "program-6-month.jpg", "Private 1-on-1 + mentorship",
    "The long game. Real training volume, real feedback, real mentorship.",
    [("Length", "6 months", ""), ("Format", "Private 1-on-1 + mentorship", ""), ("Get started", "Sign up to get started", "Sign up and discuss pricing directly with Zach")],
    ["The 6-month commitment is the most complete way to work with Zach: sustained training volume, feedback on your actual games, and mentorship around the parts of the game that don't happen on the pitch.",
     "Built for players who've decided football is a priority and want a plan that runs across a full season."],
    ["Private 1-on-1 sessions across a full six-month block", "Choose 1 or 2 training days per week", "Game footage reviews — moments broken down with Zach",
     "Ongoing mentorship: goals, mindset, off-field habits", "Priority scheduling throughout the block"],
    fmt_std,
    ["Players chasing BCSPL, USL, MLS Next or NCAA pathways", "Athletes committed to long-term development", "Players who want a coach in their corner year-round"],
    [("Is six months too much for a youth player?", "Not if the player is committed. The volume is periodised around club training and games — it complements, not competes."),
     ("Can I start with a shorter block?", "Yes — many players start with a free trial session or the 3-month block and extend from there."),
     ("What does it cost?", "Sign up to get started. Zach will contact you to discuss pricing and the right options for your player.")],
    True, "Sign up to get started",
    "Six months of private 1-on-1 football training, game footage reviews and mentorship with former pro Zach Verhoven in Cloverdale, BC.")

program_page("free-trial", "Free Trial Session", "program-free-trial.jpg", "Private 1-on-1",
    "One free session with Zach. See the standard before you commit.",
    [("Length", "One session", ""), ("Format", "Private 1-on-1", ""), ("Investment", "Free", "Includes one free trial session")],
    ["The free trial is exactly what it sounds like: one free session with Zach, no payment and no obligation. You train, you get honest feedback, and you decide from there.",
     "It's the easiest way to see whether the Verhoven Next Gen approach is the right fit for your player."],
    ["One free trial session coached by Zach", "Technical assessment of your current level", "Honest feedback on strengths and gaps", "No payment and no obligation to continue"],
    ["Warm-up & activation (10 min)", "Technical assessment — touch, receiving, passing (20 min)", "1v1 / pressure work (20 min)", "Finishing block (10 min)", "Feedback & pathway conversation (10 min)"],
    ["Players new to private training", "Families wanting to see the coaching first-hand", "Athletes deciding between the 3- and 6-month blocks"],
    [("Is the trial really free?", "Yes — the trial includes one free session. There's no payment and no obligation to continue."),
     ("Can parents watch?", "Absolutely. Parents are welcome to watch and to talk through the pathway afterwards."),
     ("What should I bring?", "Boots, shin pads, a ball if you have one, and water. Zach brings everything else.")],
    False, "Book a Free Trial",
    "Book one free private football session with former pro Zach Verhoven in Cloverdale, BC. Technical assessment and honest feedback — no payment, no obligation.")

# ------------------------------------------------------------------ WINTER PROGRAM
winter_form = form_open("winter-registration") + '<div class="fields">' + \
    field("Player Name", "player_name", req=True) + field("Player Age", "player_age", "number", req=True) + \
    field("Parent / Guardian Name", "guardian_name", req=True) + field("Email", "email", "email", req=True) + \
    field("Phone Number", "phone", "tel", req=True) + field("Current Club", "current_club") + \
    '<label class="field full"><span>Registering a sibling too?</span><select name="sibling"><option>No — one player</option><option>Yes — two players (50% off second)</option></select></label>' + \
    field("Anything Zach should know?", "notes", full=True, textarea=True) + \
    '</div>' + AGREE + '<button class="btn" type="submit">Submit Registration <span class="arrow">→</span></button><p class="form-status" role="status"></p></form>'
w_inc = ["12 coached sessions across the winter block", "Verhoven Next Gen training shirt + shorts included", "Small-group, high-repetition technical training",
         "Indoor/turf field access booked and covered by us", "Ongoing feedback and mentorship from Zach", "Progress check-in at the halfway point"]
w_qa = [("When and where does it run?", "October through December on Surrey United field access. Exact days and times are confirmed by email once you register."),
        ("What's included in the $575?", "All 12 sessions, coaching, field access and a Verhoven Next Gen training shirt and shorts."),
        ("Do you offer a sibling discount?", "Yes — 50% off for the second player when both are registered together in one payment ($862.50 total)."),
        ("What if we miss a session?", "Let Zach know in advance and we'll do our best to slot the session into another week where space allows."),
        ("What should my player bring?", "Boots or turf shoes, shin pads, water and a ball if they have one. Training kit is provided.")]
w_inc_html = "".join(f'<li><span class="n">0{i+1}</span><span>{esc(x)}</span><span class="tick">✓</span></li>' for i, x in enumerate(w_inc))
winter = head("12-Week Winter Program — Verhoven Next Gen",
              "A 12-week winter football development program in Surrey, BC — 12 coached sessions with former pro Zach Verhoven for $575, training kit included. Sibling discount available.",
              "/programs/winter/") + header("#register") + f"""
<main>
<section class="page-hero">
  <div class="bg"><img src="/assets/img/hero-huddle.jpg" alt=""></div>
  <div class="wrap">
    {eyebrow("01", "Winter 2026 · Surrey United Fields")}
    <h1>12-Week Winter <span class="accent italic">Program</span></h1>
    <p class="tag">October · November · December</p>
    <p class="lead" style="max-width:560px">Twelve weeks of high-quality technical training through the winter block — kit included.</p>
    <div style="display:flex;flex-wrap:wrap;align-items:end;gap:28px;margin:30px 0 36px">
      <div><div class="price">$575</div><span class="mono" style="color:var(--ash)">for 12 sessions</span></div>
      <p style="margin:0;max-width:300px;color:rgba(250,250,250,.75)">That works out to roughly $190 per month — training kit included.</p>
    </div>
    <a class="btn" href="#register">Register Now <span class="arrow">→</span></a>
  </div>
</section>
<section class="section bg-ink" style="padding-top:40px">
  <div class="wrap split">
    <div class="reveal">
      {eyebrow("02", "The Program")}
      <p class="lead">The Verhoven Next Gen winter program is a 12-week development block running across October, November and December on covered/turf field access in Surrey.</p>
      <p class="lead">Sessions are small, high-repetition and coached directly by Zach — technical work, 1v1s, finishing and decision-making, with mentorship woven through every week.</p>
      <h3 style="margin:48px 0 8px">12-week breakdown</h3>
      <div class="breakdown">
        <div><b>Weeks 1–4</b>Baseline assessment, ball mastery, first touch under pressure</div>
        <div><b>Weeks 5–8</b>1v1s, speed of play, decision-making in tight areas</div>
        <div><b>Weeks 9–12</b>Position-specific work, finishing, game transfer + review</div>
      </div>
    </div>
    <div class="reveal">
      <h3 style="margin-bottom:16px">What's included</h3>
      <ul class="inc-list">{w_inc_html}</ul>
      <h3 style="margin:44px 0 16px">Who it's for</h3>
      <ul class="inc-list">
        <li><span class="n" style="color:var(--purple)">→</span><span>Club players who want a structured winter block instead of an off-season</span><span></span></li>
        <li><span class="n" style="color:var(--purple)">→</span><span>Players preparing for spring tryouts and BCSPL / academy pathways</span><span></span></li>
        <li><span class="n" style="color:var(--purple)">→</span><span>Families who want a fixed price with no hidden extras</span><span></span></li>
      </ul>
      <div class="callout"><span class="mono">Sibling Discount</span>
        <p>Have a second player in the family? The second player trains at 50% off when both are registered in one payment.</p>
        <p style="font-family:var(--font-display);text-transform:uppercase;font-size:22px">$862.50 total for 2 players (12 weeks each)</p></div>
    </div>
  </div>
</section>
<section class="section bg-ink" style="padding-top:0">
  <div class="wrap faq-grid">
    <div class="reveal"><h3>FAQ</h3><p style="margin-top:20px"><a class="btn btn-ghost" href="/training/">See all training options <span class="arrow">→</span></a></p></div>
    <div class="reveal">{faq_list(w_qa, False)}</div>
  </div>
</section>
<section class="section bg-ink" id="register" style="border-top:1px solid var(--line)">
  <div class="wrap split">
    <div class="reveal">{eyebrow("03", "Register")}<h2>Register for the winter <span class="accent">program</span>.</h2>
      <p class="lead" style="margin-top:24px">Spots are limited — send your details and Zach will confirm by email.</p></div>
    <div class="form-card reveal"><header><h3>Registration</h3><span class="mono">Winter 2026</span></header>{winter_form}</div>
  </div>
</section>
</main>
""" + footer()
if WINTER:
    write("programs/winter/index.html", winter)

# ------------------------------------------------------------------ SHOP
products = [
    ("Next Gen Training Shirt & Shorts", "$55", None, ["kit-1", "kit-2", "kit-3", "kit-4"]),
    ("Quarter Zip Jacket", "$80", None, ["jacket-1", "jacket-2", "jacket-3"]),
    ("NextGen Training Ball", "$60", "Size 4 & size 5 available", ["ball"]),
]
pgrid = ""
for name, price, note, imgs in products:
    thumbs = ""
    if len(imgs) > 1:
        thumbs = "".join(f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}" aria-label="View {esc(name)} photo {i+1}"><img src="/assets/img/{im}.jpg" alt="" loading="lazy"></button>' for i, im in enumerate(imgs))
    mail = "mailto:" + EMAIL + "?subject=" + quote("Order enquiry: " + name) + "&body=" + quote("Hi Zach, I'd like to order the " + name + ". Size: ")
    note_html = f'<p>{esc(note)}</p>' if note else ''
    pgrid += f"""<article class="product reveal">
  <div class="main-img"><img src="/assets/img/{imgs[0]}.jpg" alt="{esc(name)}" loading="lazy"></div>
  <div class="thumbs">{thumbs}</div>
  <div class="row"><h2>{esc(name)}</h2><span class="amt">{price}</span></div>
  {note_html}
  <a class="enquire" href="{esc(mail)}">Enquire to order <span>✉</span></a>
</article>"""
shop = head("Training Kit & Shop — Verhoven Next Gen", "Official Verhoven Next Gen training kit: shirt & shorts, quarter zip jacket and training ball. Prices in CAD.", "/shop/", "/assets/img/kit-1.jpg") + header("/training/") + f"""
<main>
<section class="section bg-ink" style="padding-top:clamp(150px,16vw,180px);padding-bottom:48px">
  <div class="wrap">
    {eyebrow("01", "Official kit")}
    <h1 style="font-size:clamp(52px,8vw,96px)">Verhoven Next Gen <span class="accent">Shop.</span></h1>
    <p class="lead" style="margin:22px 0 8px">Training kit. Match-day standards. More than football.</p>
    <span class="mono" style="color:var(--ash)">All prices in CAD</span>
  </div>
</section>
<section class="section bg-ink" style="padding-top:0">
  <div class="wrap"><div class="shop-grid">{pgrid}</div></div>
</section>
</main>
""" + footer()
write("shop/index.html", shop)

# ------------------------------------------------------------------ PRIVACY
privacy = head("Privacy Policy — Verhoven Next Gen", "How Verhoven Next Gen handles the information you send through this website.", "/privacy/") + header() + f"""
<main>
<section class="section bg-ink" style="padding-top:clamp(150px,16vw,180px)">
  <div class="wrap legal">
    {eyebrow("—", "Legal")}
    <h1 style="font-size:clamp(48px,7vw,84px)">Privacy <span class="accent">Policy</span></h1>
    <p class="lead" style="margin-top:20px">Last updated: December 2026</p>
    <h2>What we collect</h2>
    <p>When you fill out a form on this site (an application, a booking request or a program registration), we receive the details you type in: names, the player's age, email address, phone number, club, position and any notes you add.</p>
    <h2>How we use it</h2>
    <p>We use these details only to reply to you, arrange training, and manage your player's sessions. We don't sell or share your information with anyone for marketing.</p>
    <h2>Where it's stored</h2>
    <p>Form submissions are delivered to Verhoven Next Gen by our website host and kept in our email. We keep them only as long as we need them to coach your player or as the law requires.</p>
    <h2>Cookies</h2>
    <p>This site does not use tracking or advertising cookies.</p>
    <h2>Your choices</h2>
    <p>You can ask us at any time to see, correct or delete the information we hold about you by emailing <a class="accent" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  </div>
</section>
</main>
""" + footer()
write("privacy/index.html", privacy)

# ------------------------------------------------------------------ TERMS
# Each section is (heading, [paragraphs]). A list inside the paragraphs becomes bullet points.
terms_sections = [
    ("Who these terms are for", [
        'These terms are an agreement between you and Verhoven Next Gen ("we", "us"), based in Cloverdale, British Columbia. They apply when you use this website, apply for or book training, take part in a session, or order from our shop.',
        "If the player is under 19, a parent or legal guardian must read and accept these terms and make the booking for them. In these terms, \"you\" means the player and, for a player under 19, the parent or guardian too.",
        "If we give you a separate written agreement for a program, that agreement comes first wherever the two say different things."]),
    ("Applying and booking", [
        "Sending a form is a request, not a confirmed booking. Your place is confirmed when we tell you so directly.",
        "Please give us accurate information. We may turn down a request, for example because of scheduling, player safety or program fit."]),
    ("Free trial sessions", [
        "The free trial is one session, with no payment and no obligation to continue. A trial does not guarantee a place in a paid program."]),
    ("Prices and payment", [
        "Prices are in Canadian dollars. We will confirm the total price, any taxes and when payment is due before you commit to a paid program.",
        "If a payment is overdue, we may pause sessions until it is paid, after giving you reasonable notice."]),
    ("Missed and rescheduled sessions", [
        "If you can't make a session, please give us at least 24 hours' notice. With that notice, we will reschedule it within the same month where availability allows. With less than 24 hours' notice, we may not be able to offer a make-up session, but we will be fair about genuine emergencies and sudden illness.",
        "We may need to move or cancel a session because of weather, air quality, unsafe or closed fields, illness or an emergency. If we cancel, we will offer a make-up session or another fair solution, such as a credit or refund for that session."]),
    ("Cancelling a program and refunds", [
        "Many ongoing training programs are covered by British Columbia's consumer protection laws. Where they apply to your program:",
        ["You can cancel for any reason within 10 days after you receive a copy of your contract.",
         "You may also be able to cancel later if there is a material change in your circumstances or in the services we provide.",
         "Any refund is worked out the way the law requires."],
        "To cancel, write to us at the email address at the bottom of this page. Nothing in these terms takes away a cancellation or refund right the law gives you."]),
    ("The risks of training", [
        "Football is a physical sport and injuries can happen even when everyone is careful. The risks include slips and falls, sprains, strains, fractures, concussion and other head injuries, contact with other players, balls, goals or equipment, uneven or wet surfaces, overexertion, and heat, cold or other weather conditions. In rare cases an injury can be serious or permanent.",
        "By taking part, you confirm that you understand these risks and that the player is choosing to take part with them in mind. A parent or guardian confirms this for a player under 19."]),
    ("Health and safety", [
        "You are responsible for deciding whether the player is fit to train. If you are not sure, ask a doctor first. Our coaching is not medical advice.",
        ["Tell us before training about any injury, medical condition, allergy or medication that could affect safe participation.",
         "Stop and tell the coach right away if the player feels pain, dizziness or is unwell.",
         "A player with a suspected concussion must stop training and should return only when a medical professional says it is safe.",
         "Bring water, suitable footwear and shin pads, and follow the coach's safety instructions."],
        "In an emergency, we may call emergency services and arrange medical help for the player. We will contact the parent or guardian as soon as we can. You are responsible for any medical or ambulance costs."]),
    ("Behaviour", [
        "We expect players, parents and guests to treat everyone with respect and to follow the rules of the field or facility. We may stop a session, or end someone's participation, for dangerous, abusive or seriously disruptive behaviour. Any refund in that case will follow your agreement and the law.",
        "Parents are welcome to watch where the facility allows it. Unless we agree otherwise, we are responsible for supervising players only during the scheduled session, so please be on time for drop-off and pick-up."]),
    ("No guaranteed results", [
        "We work hard to help every player improve, but progress depends on many things we don't control. We don't promise team selection, academy places, scholarships, playing time or professional contracts."]),
    ("Photos and video", [
        "We may film or photograph sessions to give coaching feedback. We will ask for permission before using a recognizable image of a player for promotion, and will ask the parent or guardian if the player is under 19. Saying no does not affect the player's training.",
        "If you send us game footage, please make sure you are allowed to share it. It stays yours, and we use it only for coaching."]),
    ("Shop orders", [
        "Shop items are ordered by email. An order is confirmed only when we reply with the final price, availability and how you will receive it. If an item arrives faulty or isn't what you ordered, contact us and we will put it right."]),
    ("Website and content", [
        "The Verhoven Next Gen name, logo, photos, videos and training materials belong to us or are used with permission. Please don't copy, sell or republish them without asking. Don't misuse this website, for example by sending false information or trying to break into it.",
        "We try to keep the website accurate, but schedules, prices and programs can change. Links to other websites, such as Instagram, are covered by those websites' own terms."]),
    ("Our responsibility to you", [
        "We provide our coaching with reasonable care. To the fullest extent the law allows, we are not responsible for:",
        ["injuries or losses that come from the ordinary risks of football and physical training described above;",
         "injuries or losses caused by information you didn't give us, or by not following safety instructions;",
         "lost, stolen or damaged personal belongings;",
         "indirect losses, such as lost income or missed opportunities; and",
         "delays or cancellations caused by events outside our reasonable control."],
        "These limits do not apply where the law does not allow them. Nothing here removes the legal rights of a player under 19, or your rights under consumer protection law."]),
    ("Privacy", [
        'Our <a class="accent" href="/privacy/">Privacy Policy</a> explains how we handle the information you send us.']),
    ("Problems and disputes", [
        "If something goes wrong, please contact us first so we can try to fix it. These terms are governed by the laws of British Columbia and the laws of Canada that apply there. You can still use any complaint process, tribunal or court the law gives you."]),
    ("Changes to these terms", [
        "We may update these terms. The date at the top shows the latest version. Changes won't reduce your rights under a program you have already booked. If one part of these terms can't be enforced, the rest still applies."]),
    ("Contact", [
        'Questions about these terms, or want to cancel? Email <a class="accent" href="mailto:' + EMAIL + '">' + EMAIL + '</a>.']),
]
terms_html = ""
for i, (heading, parts) in enumerate(terms_sections, 1):
    terms_html += f"<h2>{i}. {esc(heading)}</h2>"
    for part in parts:
        terms_html += ("<ul>" + "".join(f"<li>{x}</li>" for x in part) + "</ul>") if isinstance(part, list) else f"<p>{part}</p>"
terms = head("Terms & Conditions — Verhoven Next Gen", "The terms for training, bookings and shop orders with Verhoven Next Gen in Cloverdale, BC.", "/terms/") + header() + f"""
<main>
<section class="section bg-ink" style="padding-top:clamp(150px,16vw,180px)">
  <div class="wrap legal">
    {eyebrow("—", "Legal")}
    <h1 style="font-size:clamp(48px,7vw,84px)">Terms &amp; <span class="accent">Conditions</span></h1>
    <p class="lead" style="margin-top:20px">Last updated: December 27, 2026</p>
    <p>Please read these before booking. Sections 7, 8 and 14 cover the risks of training and the limits of our responsibility.</p>
    {terms_html}
  </div>
</section>
</main>
""" + footer()
write("terms/index.html", terms)

# ------------------------------------------------------------------ 404
nf = head("Page not found — Verhoven Next Gen", "This page doesn't exist.", "/404.html") + header() + """
<main><section class="section final" style="min-height:80vh;display:flex;align-items:center">
  <div class="wrap"><div class="eyebrow">Error 404</div><h2>Out of <span class="accent">bounds</span>.</h2>
  <p class="lead">That page doesn't exist. Let's get you back in play.</p>
  <div class="btn-row"><a class="btn" href="/">Back to home <span class="arrow">→</span></a></div></div>
</section></main>
""" + footer()
write("404.html", nf)

# ------------------------------------------------------------------ extras
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
urls = ["/", "/training/", "/training/3-month/", "/training/6-month/", "/training/free-trial/"] + (["/programs/winter/"] if WINTER else []) + ["/shop/", "/privacy/", "/terms/"]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      "".join(f"  <url><loc>{DOMAIN}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
write("_redirects", "/cookies  /privacy/  301\n" +
      ("" if WINTER else "/programs/winter    /training/  302\n/programs/winter/*  /training/  302\n"))
print("built", SITE)
