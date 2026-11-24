kind: fixed
reason: direct request: the release signing key is set up; put its public key into the app

release_signing.TRUSTED_PUBLIC_KEYS holds the real Ed25519 public key of the release signing key made with
packaging/make_signing_key.py on 2026-11-24 (its private half is the repository secret SLIDEMAGE_RELEASE_SIGNING_KEY),
in place of the placeholder that refused every update and failed the release job.

NEW: Updates are signed and checked.
- SlideMage installs an update only when its download matches the release and carries a valid SlideMage signature.
