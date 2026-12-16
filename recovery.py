"""Scroll research experiment. Only use public test files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from urllib.request import urlopen
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat


def digest(data):
    return hashlib.sha256(data).hexdigest()


def xor(a, b):
    if len(a) != len(b):
        raise ValueError("invalid fragment size")
    return bytes(x ^ y for x, y in zip(a, b))


def seal(source, root):
    data = Path(source).read_bytes()
    signing = Ed25519PrivateKey.generate()
    key = AESGCM.generate_key(bit_length=256)
    iv = os.urandom(12)
    payload = AESGCM(key).encrypt(iv, data, None)
    half = (len(payload) + 1) // 2
    a = payload[:half]
    b = payload[half:].ljust(half, b'\0')
    parts = dict(A=a, B=b, C=xor(a, b))
    root = Path(root)
    root.mkdir(mode=0o700)
    for name, part in parts.items():
        (root / name).mkdir()
        (root / name / "fragment").write_bytes(part)
    receipt = dict(version=1, sha256=digest(data), length=len(payload),
                   nonce=iv.hex(), signature=signing.sign(data).hex(),
                   fragments={n: digest(v) for n, v in parts.items()})
    (root / "receipt.json").write_text(json.dumps(receipt, sort_keys=True))
    (root / "verify.pub").write_bytes(signing.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw))
    (root / "recovery.key").write_bytes(key)
    print("Sealed", len(data), digest(data))


def recover(receipt, public, key, output, hosts):
    meta = json.loads(Path(receipt).read_text())
    if meta["version"] != 1:
        raise ValueError("unknown format")
    length = meta["length"]
    size = (length + 1) // 2
    parts = {}
    for spec in hosts:
        name, url = spec.split("=", 1)
        if name not in ("A", "B", "C") or name in parts:
            raise ValueError("invalid or duplicate fragment")
        with urlopen(url, timeout=10) as response:
            piece = response.read(size + 1)
        if len(piece) != size or digest(piece) != meta["fragments"][name]:
            raise ValueError("fragment mismatch: " + name)
        parts[name] = piece
    if len(parts) < 2:
        raise ValueError("insufficient fragments")
    a = parts["A"] if "A" in parts else xor(parts["B"], parts["C"])
    b = parts["B"] if "B" in parts else xor(parts["A"], parts["C"])
    payload = (a + b)[:length]
    data = AESGCM(Path(key).read_bytes()).decrypt(bytes.fromhex(meta["nonce"]), payload, None)
    if digest(data) != meta["sha256"]:
        raise ValueError("record mismatch")
    Ed25519PublicKey.from_public_bytes(Path(public).read_bytes()).verify(bytes.fromhex(meta["signature"]), data)
    with open(output, "xb") as f:
        f.write(data)
    print("Verified", "".join(parts), len(data), digest(data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="mode", required=True)
    publisher = commands.add_parser("seal")
    publisher.add_argument("source")
    publisher.add_argument("root")
    reader = commands.add_parser("recover")
    for arg in ("receipt", "public", "key", "output"):
        reader.add_argument(arg)
    reader.add_argument("hosts", nargs="+", help="A=http://host/fragment or B=file:///path")
    args = vars(parser.parse_args())
    action = args.pop("mode")
    (seal if action == "seal" else recover)(**args)
