"""Offline cross-language check. Run with Python 3.11+, cryptography and Node 24."""
from base64 import b64encode
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from hashlib import sha256

HERE = Path(__file__).resolve().parent


def check(root, sample):
    source = root / "sample"
    source.write_bytes(sample)
    bundle = root / "bundle"
    subprocess.run([sys.executable, HERE / "recovery.py", "seal", source, bundle], check=True)
    source.unlink()
    receipt = (bundle / "receipt.json").read_text()
    pub, key = [b64encode((bundle / name).read_bytes()).decode()
                for name in ("verify.pub", "recovery.key")]
    public = root / "public"
    public.mkdir()
    for name in "BC":
        (bundle / name / "fragment").rename(public / name)
    handler = partial(SimpleHTTPRequestHandler, directory=str(public))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            urls = {n: f"http://127.0.0.1:{server.server_port}/{n}" for n in "ABC"}
            cmd = ["node", HERE / "reader.cjs", receipt, pub, key, json.dumps(urls),
                   sha256(sample).hexdigest()]
            output = root / "restored.pdf"
            subprocess.run(cmd, cwd=root, check=True)
            if output.read_bytes() != sample:
                raise ValueError("byte comparison failed")
            output.unlink()
            (public / "B").unlink()
            reject = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
            if not reject.returncode or output.exists() or "B 404" not in reject.stdout:
                raise ValueError("missing second fragment did not fail as expected")
        finally:
            server.shutdown()


if __name__ == "__main__":
    for payload in (b"Scroll", b"Scroll!", bytes(range(256)) * 4096):
        with TemporaryDirectory() as folder:
            check(Path(folder), payload)
    print("Three exact recoveries and three missing-fragment rejections passed.")
