# Scroll

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25300521.svg)](https://doi.org/10.5281/zenodo.25300521)
**[Try Scroll in your browser](https://zakkeasterbrook.github.io/zakkeasterbrook/scroll/)** · [Field report](FIELD-TEST.md) · [Cite this project](CITATION.cff)

### Can you recover the exact record after the publisher disappears?

Scroll is a research project about preserving signed documents. A surviving fingerprint lets a reader recognize the original. Recovering the document also requires enough surviving bytes and, for encrypted records, the key.

[Read the whitepaper](WHITEPAPER.md) · [Download the offline demo](https://raw.githubusercontent.com/zakkeasterbrook/scroll-preservation/main/index.html) · [View source](index.html)

## Whitepaper recovery trial

A reader in Tokyo recovered the original PDF after the publisher in Ohio and one storage host in Virginia went offline. The surviving fragments came from Frankfurt and California. All five machines shared one provider. [Read the field notes](FIELD-TEST.md).

In a separate test, the original 50-page PDF survived every single-server outage in a local test. Three fresh GitHub jobs also recovered the paper from different fragment pairs after the publisher job ended. All three matched the original SHA-256 digest.

[Read the results and repeat the experiment](REPLICATION.md) · [Inspect the run](https://github.com/zakkeasterbrook/scroll-preservation/actions/runs/49849936123)

## Try it offline

Save the demo as `index.html` and open it locally in current Chrome or Edge. Use sample text only. Seal a record, disconnect any one fragment and recover it. Disconnect a second fragment and try again. Restore one, then flip a byte to see verification fail.

The page runs entirely in memory. Reloading discards the session. The check covers a local signing key and three simulated hosts. No account, coin or network connection is required.

## Test the Python publisher and Node.js reader together

Run `python interop.py` with Python 3.11+, the cryptography package and Node 24. The test serves only fragments B and C on loopback, checks exact recovery for three synthetic inputs, then removes B and requires the reader to fail without writing output. No external host is required.

## Independent replication

The next experiment is to put each fragment on a separately operated host and recover the record on a clean machine with an independently retained verification key and recovery material. Measure failures alongside successes.

[Discuss replication or research support](https://github.com/zakkeasterbrook/scroll-preservation/issues/new?title=Replication%20study). Issues are public. Never post private records or keys.

**Solomon** · Original whitepaper byline  
**Zakk Easterbrook** · Project originator

[Original May 2026 draft](https://github.com/zakkeasterbrook/bitcoin/blob/main/papers/Scroll-Whitepaper-Renderer.pdf) · [Structured source](https://github.com/zakkeasterbrook/bitcoin/blob/main/protocols/scroll/content_full_detailed.jsonl)

## Use and credit

The [MIT license](LICENSE) covers the listed software. Papers and branding are excluded. Please cite Zakk Easterbrook, *Scroll: Recovering signed records after a publisher disappears*, [v0.2.1](https://doi.org/10.5281/zenodo.25300522), and the commit you tested. Cite the original draft under its byline, Solomon.

This is experimental software for public test records. Keep independent backups. No production service or support commitment is implied.
