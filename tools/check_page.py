#!/usr/bin/env python3
"""Does the web page run the game? A check in headless Chrome.

    python3 tools/check_page.py [--out build/page.png] [--wait 6]

After Dot & Dash's tools/check_page.py, which is after the lab kit's. It serves site/ on 127.0.0.1 only,
for as long as the check takes, opens index.html?on (which switches the
player on), waits, and saves a screenshot to look at.

A headless browser takes its screenshot when the page has loaded. So the
page is opened inside a frame, beside an image this server holds back for
the wanted number of seconds.

Needs Google Chrome, looked for in $CHROME and then in the usual place on
macOS. It is a check a person runs, not part of `make`.
"""
import argparse
import functools
import http.server
import os
import subprocess
import threading
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8766
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
OUTER = """<!DOCTYPE html><html><body style="margin:0;background:#000">
<iframe src="/index.html?on{frag}" style="width:{w}px;height:{h}px;border:0;display:block"></iframe>
<img src="/__slow?{wait}" width="1" height="1"></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(REPO, "game", "build", "page.png"))
    ap.add_argument("--wait", type=float, default=6)
    ap.add_argument("--frag", default="#play", help="where on the page to look")
    ap.add_argument("--size", default="1100x900")
    a = ap.parse_args()
    w, h = a.size.split("x")

    class H(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path.startswith("/__outer"):
                body = OUTER.format(frag=a.frag, w=w, h=h, wait=a.wait).encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(body)
            elif self.path.startswith("/__slow"):
                time.sleep(a.wait)
                self.send_response(204)
                self.end_headers()
            else:
                super().do_GET()

        def log_message(self, *args):
            pass

    handler = functools.partial(H, directory=os.path.join(REPO, "site"))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        os.makedirs(os.path.dirname(a.out), exist_ok=True)
        subprocess.run([CHROME, "--headless=new", "--hide-scrollbars",
                        "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required",
                        f"--window-size={w},{h}", f"--screenshot={a.out}",
                        f"http://127.0.0.1:{PORT}/__outer"],
                       check=True, timeout=90, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        srv.shutdown()
    print("saved", a.out)


if __name__ == "__main__":
    main()
