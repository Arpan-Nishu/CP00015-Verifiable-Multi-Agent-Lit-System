# RC2 detached signature

From the repository root run the following with a separately trusted public key and the signed commit available locally.

    python tracks/track-a1-asish/engineering/proof-2379974/verify_snapshot.py PATH_TO_TRUSTED_PUBLIC_KEY

The signature covers candidate.json and the listed Git blobs at the pinned commit. The verifier checks historical content independently of the current working tree. The proof folder itself and raw PDFs are outside the signed file list. This is a release candidate. The latency target remains open.
