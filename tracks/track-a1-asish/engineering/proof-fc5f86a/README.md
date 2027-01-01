# Track A1 candidate 1.0.0-rc.1

From the repository root with Git history, Python and OpenSSH installed, run

    python tracks/track-a1-asish/engineering/proof-fc5f86a/verify_snapshot.py /path/to/trusted.pub

Obtain the signer's Ed25519 public key separately or confirm its fingerprint via an authenticated channel. The bundled key alone cannot establish identity.

The detached SSH signature covers SHA256SUMS. Its 26 entries bind candidate.json and the 25 changed Git files at fc5f86a, including the pilot PDF manifest and benchmark CSVs. Verification reads historical Git blobs, so working-tree line endings do not affect it. The signature excludes later commits, the verifier and this note.

The unsigned status in candidate.json records assembly before detached signing. The engineering VERSION identifies this candidate. The parser docstring retains its historical v2.0-local label to preserve measured bytes. The strict 50 ms target remains unmet. This evidence does not certify a final release.
