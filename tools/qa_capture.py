#!/usr/bin/env python3
"""Playwright QA for the CarColorPhotos pilot.

Serves the folder over a local HTTP server, then checks every page at 1280px and 390px:
console errors, failed requests, broken images, horizontal overflow, Korean characters
in rendered text, filter chips and TOC anchors. Saves the three requested preview PNGs.
"""
import http.server
import json
import socketserver
import threading
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

PAGES = [
    "/",
    "/guides/2027-kia-carnival-snow-white-pearl-real-photos-taupe-interior",
    "/guides/2028-hyundai-santa-fe-facelift-abyss-black-pearl-soil-brown",
    "/about",
    "/how-we-shoot",
    "/contact",
    "/privacy",
]

# Cloudflare Workers "clean URLs": map /about -> about.html, /guides/x -> guides/x.html
class CleanHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        path = self.path.split("?")[0]
        candidate = ROOT / path.lstrip("/")
        if path != "/" and not candidate.exists() and (candidate.with_suffix(".html")).exists():
            self.path = path + ".html"
        return super().do_GET()

    def log_message(self, *args):
        pass


def start_server():
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), CleanHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def check_page(browser, base, path, width, height, full=False):
    ctx = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
    page = ctx.new_page()
    console_errors, page_errors, failed = [], [], []
    page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: page_errors.append(str(e)))
    page.on("requestfailed", lambda r: failed.append(f"{r.url} :: {r.failure}"))
    resp = page.goto(base + path, wait_until="networkidle")
    # bring every image into view so lazy-loaded images actually load
    page.evaluate(
        """async () => {
          const imgs = [...document.images];
          for (const img of imgs) {
            img.scrollIntoView({ block: 'center' });
            await new Promise(r => setTimeout(r, 180));
          }
          window.scrollTo(0, document.documentElement.scrollHeight);
          await new Promise(r => setTimeout(r, 500));
          window.scrollTo(0, 0);
          await new Promise(r => setTimeout(r, 250));
        }"""
    )
    page.wait_for_timeout(1000)
    result = page.evaluate(
        """() => {
          const imgs = [...document.images];
          const broken = imgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src);
          const doc = document.documentElement;
          const overflow = doc.scrollWidth - window.innerWidth;
          const text = document.body.innerText;
          const hangul = (text.match(/[\\uAC00-\\uD7A3\\u1100-\\u11FF\\u3130-\\u318F]/g) || []);
          const wide = [...document.querySelectorAll('body *')].filter(el => {
            const r = el.getBoundingClientRect();
            return r.width > 0 && r.right > window.innerWidth + 1 && getComputedStyle(el).position !== 'fixed';
          }).slice(0, 6).map(el => el.tagName + '.' + el.className + ' right=' + Math.round(el.getBoundingClientRect().right));
          const eager = imgs.filter(i => i.getAttribute('loading') !== 'lazy').length;
          const bodyText = text;
          const forbidden = ['won ', ' km/L', ' PS', '1,336'].filter(w => bodyText.includes(w));
          const notice = (document.querySelector('.page-hero .korean-spec-line') || document.querySelector('.korean-spec-line') || {}).textContent || '';
          const isArticle = !!document.querySelector('.article-body');
          const firstEl = isArticle ? document.querySelector('.article-body').firstElementChild : null;
          const heroLine = document.querySelector('.page-hero .korean-spec-line');
          const noticeFirst = !isArticle || (!!heroLine && firstEl && firstEl.classList.contains('notice'));
          const independent = bodyText.includes('Independent personal site — not affiliated with Kia or Hyundai');
          return { title: document.title, imgs: imgs.length, broken, overflow, hangulCount: hangul.length,
                   hangulSample: hangul.slice(0, 10).join(''), wide, height: doc.scrollHeight,
                   eagerCount: eager, forbidden, notice: notice.trim(), noticeFirst, independent };
        }"""
    )
    result.update({
        "path": path, "width": width, "status": resp.status if resp else None,
        "console_errors": console_errors, "page_errors": page_errors, "failed_requests": failed,
    })
    shot = None
    if full:
        page.evaluate("() => window.scrollTo(0, 0)")
        page.wait_for_timeout(200)
        shot = page.screenshot(path=str(ROOT / f"preview-{full}.png"))
    ctx.close()
    return result, shot


def main():
    httpd, port = start_server()
    base = f"http://127.0.0.1:{port}"
    report = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for path in PAGES:
            for width, height in ((1280, 900), (390, 844)):
                res, _ = check_page(browser, base, path, width, height)
                report.append(res)

        # requested preview screenshots
        check_page(browser, base, "/", 1280, 900, full="home-desktop")
        check_page(browser, base, "/", 390, 844, full="home-mobile")
        check_page(browser, base, "/guides/2027-kia-carnival-snow-white-pearl-real-photos-taupe-interior",
                   1280, 900, full="post-carnival")

        # interaction checks on the home page (filter chips + mobile nav)
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        page.goto(base + "/", wait_until="networkidle")
        filters = {}
        for brand in ("kia", "hyundai", "all"):
            page.click(f".chip[data-filter='{brand}']")
            page.wait_for_timeout(100)
            filters[brand] = page.evaluate(
                "() => ({visible: [...document.querySelectorAll('.guide-card[data-brand]')].filter(c => !c.hidden).length,"
                " status: document.querySelector('[data-filter-status]').textContent,"
                " pressed: document.querySelector('.chip[aria-pressed=\"true\"]').dataset.filter})"
            )
        # TOC anchors resolve
        page.goto(base + PAGES[1], wait_until="networkidle")
        toc = page.evaluate(
            "() => [...document.querySelectorAll('.toc a')].map(a => ({href: a.getAttribute('href'), ok: !!document.getElementById(a.getAttribute('href').slice(1))}))"
        )
        # mobile nav toggle
        mctx = browser.new_context(viewport={"width": 390, "height": 844})
        mpage = mctx.new_page()
        mpage.goto(base + "/", wait_until="networkidle")
        mpage.click(".nav-toggle")
        nav_open = mpage.evaluate("() => document.getElementById('primary-nav').classList.contains('is-open')")
        # internal links on every page resolve
        link_issues = []
        for path in PAGES:
            page.goto(base + path, wait_until="domcontentloaded")
            hrefs = page.evaluate("() => [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href'))")
            for h in hrefs:
                if not h.startswith("/") or h.startswith("//"):
                    continue
                target = h.split("#")[0].split("?")[0]
                if target in ("", "/"):
                    continue
                cand = ROOT / target.lstrip("/")
                if not cand.exists() and not cand.with_suffix(".html").exists():
                    link_issues.append((path, h))
        mctx.close()
        ctx.close()
        browser.close()
    httpd.shutdown()

    print(json.dumps({"pages": report, "filters": filters, "toc": toc,
                      "mobile_nav_open": nav_open, "link_issues": link_issues}, ensure_ascii=False, indent=1))

    problems = []
    for r in report:
        if r["status"] != 200: problems.append(f"{r['path']} [{r['width']}] status {r['status']}")
        if r["broken"]: problems.append(f"{r['path']} [{r['width']}] broken imgs {r['broken']}")
        if r["overflow"] > 0: problems.append(f"{r['path']} [{r['width']}] overflow {r['overflow']}px {r['wide']}")
        if r["console_errors"]: problems.append(f"{r['path']} [{r['width']}] console {r['console_errors']}")
        if r["page_errors"]: problems.append(f"{r['path']} [{r['width']}] pageerr {r['page_errors']}")
        if r["failed_requests"]: problems.append(f"{r['path']} [{r['width']}] failed {r['failed_requests']}")
        if r["hangulCount"]: problems.append(f"{r['path']} [{r['width']}] hangul {r['hangulSample']}")
        if r["forbidden"]: problems.append(f"{r['path']} [{r['width']}] forbidden units {r['forbidden']}")
        if r["eagerCount"] > 1: problems.append(f"{r['path']} [{r['width']}] eager imgs {r['eagerCount']}")
        if not r["independent"]: problems.append(f"{r['path']} [{r['width']}] independence line missing")
        if r["path"].startswith("/guides/"):
            if not r["noticeFirst"]: problems.append(f"{r['path']} [{r['width']}] korean-spec line not first in article body")
            if r["notice"] != "Korean-spec showroom photo — U.S. colors and trims may differ.":
                problems.append(f"{r['path']} [{r['width']}] notice mismatch: {r['notice']!r}")
    if any(not t["ok"] for t in toc): problems.append("TOC anchor missing")
    if not nav_open: problems.append("mobile nav did not open")
    if link_issues: problems.append(f"broken internal links: {link_issues}")
    print("\nPROBLEMS:" if problems else "\nALL CHECKS PASSED (0 problems)")
    for pr in problems:
        print(" -", pr)


if __name__ == "__main__":
    main()
