# Scroll
## Recovering and verifying signed records after a publisher disappears

Solomon · Project originator Zakk Easterbrook  
Research whitepaper · Draft 0.2 · December 16, 2026

### Abstract

Suppose a research archive goes offline. A reader retains the fingerprint of a paper, a public key and access to a few surviving storage providers. Under what conditions can the reader recover the exact paper and verify its signature?

Scroll separates that question into three tests. Can the reader collect enough intact fragments? Can the reader decrypt the assembled bytes? Does the record match the expected digest and signing key? This draft defines a small experiment that anyone can repeat and a larger trial that could disprove claims about independent storage. It makes no guarantee of permanent availability.

### 1. What a reader must retain

A reader needs a trusted reference to the record. A proposed recovery receipt contains a format version, document digest, signing public key, signature, ciphertext length, encryption parameters, coding scheme and ordered fragment digests. A private reader also needs a separately protected decryption key. A recovery receipt alone cannot unlock the document.

A publisher should distribute the receipt through an independent channel before an outage. If an attacker can replace the receipt and key together, a counterfeit document can pass every local check. A signature binds bytes to a key. Establishing the author's identity requires a separate trust decision.

The [local experiment](index.html) holds these values in one browser session. Closing the page destroys the route to recovery. That deliberate limitation makes it possible to examine the reconstruction algorithm without asking a reader to manage keys.

### 2. A reproducible record

The experiment uses one paragraph. For input A, the bytes are the UTF-8 encoding of the following line with one final LF.

```json
{"t":"p","id":"p1","v":"A"}
```

The encoder uses JavaScript JSON.stringify with the fields in the order shown and the text value supplied by the textarea. It preserves Unicode without normalization. The hash covers those bytes, including the final LF. It describes the serialized field value, so it cannot establish the original line endings of pasted text.

The browser computes SHA-256 over the record and signs the same bytes with an ephemeral Ed25519 key. It encrypts the record with a fresh AES-256-GCM key, a random 96-bit IV and a 128-bit authentication tag. The signature stays in the session receipt. Hosts in the proposed experiment receive only their assigned fragments.

A full .scroll package would extend this model to ordered semantic blocks, verified assets and a signed manifest. To avoid circular hashes the manifest would commit to the data files, the author would sign the manifest, and a separate receipt would commit to the finished package. Packaging, canonicalization across languages and migration remain open specification work.

### 3. Recovery with one missing host

Let L be the length in bytes of the ciphertext including its tag. Split it into halves A and B of length ceil(L/2), padding B on the right with a single zero if needed. Compute C = A XOR B. Retain the SHA-256 digest of each fragment in order.

| Available fragments | Recovery operation |
|---|---|
| A and B | Concatenate directly |
| A and C | Compute B = A XOR C |
| B and C | Compute A = B XOR C |
| Fewer than two | Report insufficient fragments |

Check every selected fragment against its expected digest before use. The demo stops on a mismatch so the reader can exclude the bad host and retry. Concatenate A and B, trim to L bytes and authenticate during decryption. Release text only after checking the record digest and signature.

Storage costs 3 × ceil(L/2) bytes before receipt overhead. The redundancy protects against one missing fragment. Encryption provides confidentiality. The fragment split itself provides no secrecy guarantee.

### 4. Interpreting a recovery

A successful recovery establishes that the selected fragments and retained session material produced the expected signed bytes at the time of the test. It says nothing about future availability. If two hosts share a disk, a single disk failure can defeat the scheme.

For three independent hosts each available with probability p, the probability of at least two responding is 3p²(1−p) + p³. At p = 0.8 this gives 89.6%. If all three fail together and are collectively online 80% of the time, recovery falls to 80%. Both examples assume intact receipts and keys. Neither number is an observed network statistic.

**Lost but remembered.** When too few fragments remain, retain the receipt and record the failed attempt. If a missing copy returns, verify it against the original commitment and run recovery again. If the key is gone, intact ciphertext may still be unreadable. A public archive needs a key distribution plan that survives its publisher.

### 5. Evidence and limits

Run `node test.mjs` with Node 24 from the project root. The harness executes the page script with a minimal substitute for browser controls. It tries all eight host subsets, with and without a simulated bit flip, for three inputs. The 48 cases cover even and odd lengths, Unicode and insufficient-fragment paths. With fewer than two hosts the test stops before corruption checks. These checks do not measure independent host uptime or prove that a remote operator retained data.

The published prototype has no network requests, consensus protocol, persistent key store, payment mechanism or Bitcoin transaction. A local digest can expose a changed fragment. It cannot establish the truth of a record, legal ownership, or the independence of a host.

### 6. Proposed replication study

The next milestone is recovery on a clean machine after shutting down the publisher. Publish test vectors and a signed receipt format first. Give three independent operators one fragment each. Give a separate reviewer the receipt and a protected key through different channels. Use public test records only.

1. Recover every two-host combination with the publisher offline. Compare the exact output bytes with an independently retained reference.
2. Repeat with a damaged fragment, wrong key, substituted signing key, missing receipt and simultaneous host outage. Record which check rejects each attempt.
3. Restore a missing fragment and repeat. Report failures, elapsed time, bytes transferred, storage overhead and operating cost. Publish the raw observations and a second implementation.

A false acceptance or a failed intact pair under controlled conditions blocks advancement. Report common infrastructure dependencies and all failed trials. Support for this study would cover independent hosting, implementation review and replication.

### 7. Longer-term design

The [May 2026 genesis draft](https://github.com/zakkeasterbrook/bitcoin/blob/main/papers/Scroll-Whitepaper-Renderer.pdf) describes a broader archive chain, naming, ownership transfers, escrow, rewards and Bitcoin checkpoints. These remain proposals. A checkpoint could timestamp a commitment while leaving availability untested. A human-readable name could change targets, so citations should pin an exact digest.

Proof-of-Preservation would need to distinguish a fresh retrieval from a replay, colluding verifiers from independent reviewers and a single service from many genuinely separate hosts. A challenge response alone cannot make those distinctions. Until the experiment measures those risks, this draft assigns no monetary value to receipts and offers no token.

### Design references

- [Original structured draft](https://github.com/zakkeasterbrook/bitcoin/blob/main/protocols/scroll/content_full_detailed.jsonl)
- [RFC 8032 — EdDSA signatures](https://www.rfc-editor.org/rfc/rfc8032)
- [NIST SP 800-38D — Galois/Counter Mode](https://csrc.nist.gov/pubs/sp/800/38/d/final)
- [RFC 8785 — JSON canonicalization](https://www.rfc-editor.org/rfc/rfc8785), a candidate for future interoperability tests
