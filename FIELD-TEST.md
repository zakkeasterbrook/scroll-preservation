# A recovery in Tokyo after two machines went offline

**Field report 02 · 16 December 2026 · Zakk Easterbrook**

A Python publisher in Ohio sealed the original [50-page PDF](https://github.com/zakkeasterbrook/bitcoin/blob/main/papers/Scroll-Whitepaper-Renderer.pdf). We retained the receipt, ephemeral verification key and test decryption key separately from the three storage machines. Each received a single 537,041-byte fragment. We checked its digest at the destination before stopping the publisher and host A.

| VM | Region | Observation |
|---|---|---|
| Publisher | cle1 · Ohio | Stopped before the reader started |
| A | iad1 · Virginia | HTTP 410 |
| B | fra1 · Frankfurt | HTTP 200 |
| C | sfo1 · California | HTTP 200 |
| Reader | hnd1 · Tokyo | Recovered 1,074,066 bytes |

A fresh Node.js reader rebuilt A by XORing B and C. It checked all three fragment digests, authenticated the ciphertext, verified the Ed25519 signature and compared the SHA-256 digest with a fingerprint retained before the trial.

```text
2970b077ab8ac57fbc7dbe4fc36e4894070e726dac1f09828dd8b83d7d0d254b
```

Only after recovery did we retrieve the original PDF on the reader for a direct comparison. The files matched byte for byte.

We also stopped B and ran the reader in an empty output directory. B returned 502 during shutdown and 410 on a subsequent check. C remained reachable. The reader aborted at B without writing a file. The [local test](REPLICATION.md) separately exercises the one-fragment rejection. We stopped every VM at the end.

## Repeating the test

This is an operator report. The temporary endpoints have expired. The [GitHub Actions run](https://github.com/zakkeasterbrook/scroll-preservation/actions/runs/49849936123) documents a separate experiment.

1. Follow [the Python instructions](REPLICATION.md) to seal the public PDF. Pin the digest above before starting. Use disposable test keys and public data only.
2. Serve each fragment from a separate HTTPS host. Verify the three digests against the receipt. Keep the receipt and both keys off those hosts.
3. Stop the publisher and host A. On a fresh Node 24 machine, copy [the reader](reader.cjs), the receipt, verify.pub and recovery.key. Prepare hosts.json with keys A, B and C in that order and the respective HTTPS URLs as string values. Use trusted endpoints only.
4. Run the following in an empty output directory containing those files. This experimental reader expects A to be unavailable. Command arguments may be visible to other users of the machine.

```sh
node reader.cjs "$(cat receipt.json)" "$(base64 < verify.pub)" \
  "$(base64 < recovery.key)" "$(cat hosts.json)" \
  2970b077ab8ac57fbc7dbe4fc36e4894070e726dac1f09828dd8b83d7d0d254b
```

5. Compare the restored PDF with the original. Repeat with B offline in a fresh directory. Report failures as well as successes.

## Limits and invitation

All five VMs shared one Vercel account. The operator controlled key delivery and the original paper remained publicly available. This exercise demonstrates cross-region recovery after process loss. It leaves long-term durability, independent custody and signer identity untested.

For the next trial we welcome separately administered hosts and an outside reviewer. [Share your proposed setup](https://github.com/zakkeasterbrook/scroll-preservation/issues/new?title=Independent%20Scroll%20trial). Keep keys, credentials and private URLs out of public issues.
