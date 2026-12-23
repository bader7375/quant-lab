"""Put the terminal's parts together into the one page that is published.
Usage: python3 build.py            (writes ../reversal-edge-fable.html)
Parts: shell.html, app.css, js/*.js in name order. The page has no other files and loads only its typeface from outside."""
import glob, os, re
H = os.path.dirname(os.path.abspath(__file__)); R = lambda p: open(os.path.join(H, p), encoding="utf-8").read()
js = "\n".join(R(p) for p in sorted(glob.glob(os.path.join(H, "js", "*.js"))))
if "</script" in js.lower(): raise SystemExit("a script part contains a closing script tag")
page = R("shell.html").replace("/*__CSS__*/", R("app.css").strip()).replace("/*__JS__*/", "{\n\"use strict\";\n" + js.strip() + "\n}")
out = os.path.join(H, "..", "reversal-edge-fable.html"); open(out, "w", encoding="utf-8").write(page)
print(os.path.normpath(out), len(page.encode()), "bytes,", page.count("\n") + 1, "lines")
