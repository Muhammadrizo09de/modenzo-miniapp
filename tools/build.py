#!/usr/bin/env python3
"""Run after every change to app.js: puts the file's fingerprint into index.html (app.js?v=...), so phones load the new code."""
import hashlib, re, pathlib, subprocess, sys
root = pathlib.Path(__file__).resolve().parent.parent
code = (root / "app.js").read_bytes()
v = hashlib.sha256(code).hexdigest()[:10]
idx = root / "index.html"
s = idx.read_text()
s2 = re.sub(r'<script src="app\.js\?v=[0-9a-f]+"></script>', '<script src="app.js?v=%s"></script>' % v, s)
assert '<script src="app.js?v=%s">' % v in s2, "app.js tag not found in index.html"
assert "<script>" not in s2, "inline <script> found: the content policy blocks it, move it to app.js"
idx.write_text(s2)
r = subprocess.run(["node", "--check", str(root / "app.js")], capture_output=True, text=True)
if r.returncode:
    sys.exit("app.js has a syntax error:\n" + r.stderr)
print("ok", v)
