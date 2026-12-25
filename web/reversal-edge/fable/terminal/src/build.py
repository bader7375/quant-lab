"""Put the terminal's parts together into the one page that is published.
Usage: python3 build.py            (writes ../reversal-edge-fable.html)
Parts: shell.html, app.css, js/*.js in name order. The page has no other files and loads only its typeface from outside.
When node is installed the script is parsed first, by the strict rules that also refuse one name used for two functions: a page that would not open is never written."""
import glob, os, shutil, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); R = lambda p: open(os.path.join(H, p), encoding="utf-8").read()
js = "\n".join(R(p) for p in sorted(glob.glob(os.path.join(H, "js", "*.js"))))
if "</script" in js.lower(): raise SystemExit("a script part contains a closing script tag")
js = "{\n\"use strict\";\n" + js.strip() + "\n}"
if shutil.which("node"):
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "page.js"); open(f, "w", encoding="utf-8").write('"use strict";\n' + js); r = subprocess.run(["node", "--check", f], capture_output=True, text=True)
    if r.returncode: raise SystemExit("NOT WRITTEN: the script does not parse\n" + "\n".join(r.stderr.strip().split("\n")[:6]))
page = R("shell.html").replace("/*__CSS__*/", R("app.css").strip()).replace("/*__JS__*/", js)
out = os.path.join(H, "..", "reversal-edge-fable.html"); open(out, "w", encoding="utf-8").write(page)
print(os.path.normpath(out), len(page.encode()), "bytes,", page.count("\n") + 1, "lines")
