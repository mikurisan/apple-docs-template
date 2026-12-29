"""Serve the built site and stable test content at non-root URLs on loopback only."""

import shutil
import tempfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from builder import build
from tests.test_build import fixture


class StaticFiles(SimpleHTTPRequestHandler):
    def log_request(self, code="-", size="-"):
        if int(code) >= 400:
            super().log_request(code, size)


with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    docs = root / "docs"
    fixture(docs)
    public = root / "public"
    build(docs, public / "example")
    shutil.copytree("dist", public / "project")
    handler = partial(StaticFiles, directory=public)
    ThreadingHTTPServer(("127.0.0.1", 4173), handler).serve_forever()
