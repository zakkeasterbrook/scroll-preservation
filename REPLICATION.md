# Recovering the Scroll whitepaper after the publisher exits

16 December 2026 · Public replication experiment 01

The [original PDF](https://github.com/zakkeasterbrook/bitcoin/blob/main/papers/Scroll-Whitepaper-Renderer.pdf) is 1,074,066 bytes. Its independently retained SHA-256 fingerprint is

```
2970b077ab8ac57fbc7dbe4fc36e4894070e726dac1f09828dd8b83d7d0d254b
```

## Results

| Surviving pair | Stopped local HTTP server | Local byte comparison | Fresh GitHub job |
|---|---|---|---|
| B + C | A | Exact match | [Digest matched](https://github.com/zakkeasterbrook/scroll-preservation/actions/runs/49849936123/job/153606365108) |
| A + C | B | Exact match | [Digest matched](https://github.com/zakkeasterbrook/scroll-preservation/actions/runs/49849936123/job/153606364752) |
| A + B | C | Exact match | [Digest matched](https://github.com/zakkeasterbrook/scroll-preservation/actions/runs/49849936123/job/153606364843) |

**Local outage test.** The publisher process exited and the test removed its temporary input directory. Three HTTP processes each served one 537,041-byte fragment on loopback. The harness stopped one process, checked that its port was closed and launched a fresh reader in an empty directory. It restarted the server between trials. The harness retained the reference PDF for direct comparison. The processes shared a machine and filesystem.

**Fresh-worker test.** In [GitHub Actions run 49849936123](https://github.com/zakkeasterbrook/scroll-preservation/actions/runs/49849936123), the publishing job finished before the three recovery jobs began. Each downloaded only its named pair plus the receipt, public verification key and test decryption key. Each checked the restored PDF against the pinned digest. The third fragment remained on GitHub. This tested selective retrieval across job lifetimes. It did not simulate a provider outage.

**Negative controls.** One fragment, a flipped fragment bit, a flipped decryption-key bit and a flipped verification-key bit each resulted in rejection with no output file. After restoration, A + B recovered the exact PDF again.

## Repeat the local test

Use Python 3.11 or later in an isolated environment with the cryptography package. From this repository, run

```sh
python -m pip install cryptography
python trial.py /path/to/Scroll-Whitepaper-Renderer.pdf
```

The harness removes its temporary files. For a persistent public test, use a new output directory and keep the receipt and keys separate from the three fragment folders.

```sh
python recovery.py seal sample.pdf bundle
python recovery.py recover bundle/receipt.json bundle/verify.pub bundle/recovery.key restored.pdf A=file://$PWD/bundle/A/fragment C=file://$PWD/bundle/C/fragment
```

The example assumes a POSIX shell and a path without spaces. The reader also accepts trusted HTTP or HTTPS fragment URLs. Use only public samples. The workflow deliberately shares the temporary decryption key for this public PDF as a one-day artifact. Never substitute confidential documents. The private signing key is discarded. The test signature authenticates the experiment's bytes under a newly generated key and makes no claim about the historical author.

## Remaining test

Use three separately administered storage hosts, deliver verification material through an independent trusted channel, shut down the publisher machine and disconnect a host. Have an outside reviewer recover the file on a clean machine. Record outages, elapsed time and cost. The current results establish recovery after process exit and across hosted jobs. They leave independent custody and long-term availability open.
