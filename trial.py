"""Run with python trial.py path/to/public.pdf. Temporary files only."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run, Popen, PIPE, DEVNULL
import sys
import os
import shutil
import socket

python = sys.executable
script = str(Path(__file__).with_name("recovery.py").resolve())
source = Path(sys.argv[1]).resolve()
server = """from http.server import HTTPServer,SimpleHTTPRequestHandler
s=HTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler)
print(s.server_port,flush=True)
s.serve_forever()
"""

with TemporaryDirectory() as tmp:
    root = Path(tmp)
    servers = {}
    ports = {}
    def start(n):
        proc = Popen([python, "-c", server], cwd=root/n, stdout=PIPE, stderr=DEVNULL)
        servers[n] = proc
        ports[n] = int(proc.stdout.readline())

    def stop(n):
        proc = servers.pop(n)
        proc.terminate()
        proc.wait()

    def attempt(names, failure=None):
        with TemporaryDirectory() as room:
            dest = Path(room) / "restored.pdf"
            urls = [f"{n}=http://127.0.0.1:{ports[n]}/fragment" for n in names]
            cmd = [python, script, "recover", root/"receipt.json", root/"verify.pub", root/"recovery.key", dest, *urls]
            result = run(cmd, cwd=room, capture_output=True, text=True)
            if failure:
                if result.returncode == 0 or dest.exists() or failure not in result.stderr:
                    raise RuntimeError(result.stderr or "unexpected acceptance")
                print("Rejected", failure)
            else:
                result.check_returncode()
                if dest.read_bytes() != source.read_bytes():
                    raise ValueError("byte comparison failed")
                print(result.stdout.strip(), "byte match")

    def damage(path, expected):
        raw = path.read_bytes()
        try:
            path.write_bytes(bytes([raw[0]^1])+raw[1:])
            attempt("AB", expected)
        finally:
            path.write_bytes(raw)

    try:
        pub = root/"publisher"
        pub.mkdir()
        shutil.copyfile(source, pub/"sample.pdf")
        run([python,script,"seal","sample.pdf",root/"bundle"],cwd=pub,check=True)
        shutil.rmtree(pub)
        for child in (root/"bundle").iterdir():
            child.rename(root/child.name)
        for n in "ABC":
            start(n)
        for absent in "ABC":
            stop(absent)
            with socket.socket() as check:
                if check.connect_ex(("127.0.0.1",ports[absent])) == 0:
                    raise RuntimeError("server still online")
            attempt("ABC".replace(absent,""))
            start(absent)
        attempt("A","insufficient fragments")
        damage(root/"A"/"fragment","fragment mismatch")
        damage(root/"recovery.key","InvalidTag")
        damage(root/"verify.pub","InvalidSignature")
        attempt("AB")
    finally:
        for n in list(servers):
            stop(n)
