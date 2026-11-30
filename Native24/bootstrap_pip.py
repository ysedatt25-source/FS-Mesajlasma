#!/usr/bin/env python3
"""Download one pinned universal pip wheel, verify its published SHA256, and print its local path."""
import hashlib
import json
import pathlib
import tempfile
import time
import urllib.request

VERSION = "25.3"
def fetch(url):
    if not url.startswith("https://"):
        raise ValueError("HTTPS required")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                if not response.geturl().startswith("https://"):
                    raise ValueError("HTTPS redirect required")
                return response.read()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)

meta = json.loads(fetch(f"https://pypi.org/pypi/pip/{VERSION}/json"))
wheels = [x for x in meta["urls"] if x["filename"] == f"pip-{VERSION}-py3-none-any.whl"]
if len(wheels) != 1:
    raise SystemExit("Pinned pip wheel missing or ambiguous")
wheel = wheels[0]
data = fetch(wheel["url"])
if hashlib.sha256(data).hexdigest() != wheel["digests"]["sha256"]:
    raise SystemExit("pip wheel SHA256 mismatch")
path = pathlib.Path(tempfile.mkdtemp(prefix="fs-pip-")) / wheel["filename"]
path.write_bytes(data)
print(path)
