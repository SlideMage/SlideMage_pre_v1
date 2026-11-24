# Design note: update downloads checked by hash, flat install with rollback (A7)

Status: **built** (2026-11-24, branch `claude/fix-a7-signed-updates-136ba6`), see section 7. From finding A7 of
`docs/Code_Review_2026-11-24-v1.0.md`. Decisions: section 5 (U1 refuse, U2 signed releases now).

## 1. What the code does today (checked)

| Build (`updater.install_flavour`) | Asset | Install |
|---|---|---|
| `FOLDER` (onedir, `_internal/`) | `SlideMage-<os>-folder.zip` | `stage_folder_update` unpacks to `<dir>.update`; the detached helper (`swap_script`) swaps folders after the app quits and puts the old one back if the swap fails. **Already all-or-nothing.** |
| `PRESENTER` | `SlideMagePresenter-<os>.zip` | same folder swap (`presentation/presenter_update.py`) |
| `SINGLE` (one file) | `SlideMage-windows.zip`: the `.exe` only; `SlideMage-linux.zip`: binary, `icon.svg`, `slidemage.desktop.template` (`release.yml`, `zip -j`) | `install_zip`: every member is staged, then the files are replaced one by one; only the executable gets a `.old` copy |

So the review's "mixed old and new files" risk is real only for the **Linux single-file** build: three files, a failure
after the binary leaves an old icon or desktop template. It is small. On Windows the single zip holds one file.

**What is not checked:**

- the downloaded zip's content beyond TLS and the zip CRC (`download`, `updater.py:355-377`);
- its length: a stream that ends early is caught only when the zip cannot be opened.

GitHub reports a SHA-256 for every release asset. Checked on v0.17.42, for example
`SlideMage-windows.zip  sha256:e4243516…`. Plugins (`expected_sha256` from the catalogue) and themes (`.sha256` files)
are already checked by hash.

## 2. Hash check of every app and Presenter download

- `Release` gains `asset_digest: str | None`. `_release_from` reads `asset["digest"]` and keeps it only when it has the
  form `sha256:<64 hex>`.
- `download()` hashes while it streams (no second read of a 300–500 MB file) and counts bytes. At the end:
  - fewer bytes than `Content-Length` or `asset.size` → `UpdateError("The download ended early …")`;
  - a digest that does not match → `UpdateError("The download does not match the release (SHA-256). Nothing was
    installed; try again, or download it from <release page>.")`. The file is deleted.
- **A missing digest:** decision U1.
- The Presenter's update path calls the same `updater.download`, so it gets the check for free.
- The diagnostics log records the expected and actual hash.

**What this protects against:**

- truncated or corrupted downloads;
- a proxy or cache that alters the body;
- a TLS-inspecting company proxy. SlideMage trusts the operating system's certificates (truststore, v0.14.42), so such
  a proxy is trusted. The digest comes from `api.github.com` through the same proxy, so this case is covered only
  against accidents, not against a hostile proxy.

**What it does not protect against:** a compromised GitHub account or release. The hash comes from the same place as
the file. Only a signature checked against a key built into the app covers that (decision U2).

## 3. Flat install (`install_zip`) with rollback

- Stage all members (as today). Refuse two members with the same file name, since flattening would let one overwrite the
  other.
- Swap **every** target that exists: `target → target.old`, then `staged → target`. Use
  `fileio.replace_with_retry`, which is the Windows virus-scanner case once more, and record each swap.
- On any failure, undo the recorded swaps in reverse: `target.old → target`, delete the new file where there was no old
  one. Then raise `UpdateError` saying whether the old version is intact.
- After success, remove the `.old` files except the executable's. On Windows the running `.exe` cannot be deleted;
  `remove_leftover_binary` removes it at the next start, as today.

## 4. Tests (`tests/test_updater.py`)

- Digest:
  - a matching digest installs;
  - a mismatch raises, and neither the install folder nor the staging folder changes;
  - a truncated stream raises;
  - a missing digest follows U1;
  - a release-list entry with a malformed digest counts as missing.
- `install_zip`: a forced `PermissionError` on the 2nd of 3 files → all three are back to the old bytes; duplicate
  member names are refused.
- `test_presenter_update.py`: the Presenter download is checked too, with a fake release.

## 5. Decisions for the user

- **U1, release without a digest.** (a) Refuse to install and point to the release page. (b) Install, with a warning in
  the log. Every release since GitHub added digests (mid-2025) has them, which means every SlideMage release so far.
  Recommended: **(a)**, so a missing digest is itself a signal.
- **U2, signed releases** (protects against a compromised account). Options:
  - (a) not for 1.0;
  - (b) a minisign or ed25519 signature asset per zip, made in `release.yml` with a key kept in the repository secrets,
    and the public key built into the app;
  - (c) GitHub artifact attestations (`actions/attest-build-provenance`). Checking these needs `gh` or a Sigstore
    library at run time, too heavy for the app.

  Recommended: **(a) now, (b) as the first 1.x item**, with the key-rotation question answered before release 1.1.

## 6. Steps and size

1. `Release.asset_digest`, a streaming hash and length check in `download`, U1, tests. About 60 lines.
2. `install_zip` swap with rollback and the duplicate check, tests. About 50 lines.
3. Fragment (`kind: fixed`). No compat entry: the change concerns downloads only.

About half a session at Sonnet/high. Nothing changes in `release.yml` unless U2 (b) is chosen.

## 7. What was built (2026-11-24)

Decisions taken: **U1 (a)**, a release without a valid digest is refused; **U2 (b)**, signed releases now.

- **Hash and length** (`updater.py`): `Release` gained `asset_name`, `asset_digest` (`sha256:<64 hex>` only, else `None`)
  and `signature_url`. `download()` refuses before any request when the digest or the signature asset is missing, or no
  usable key is built in. It streams into the file while hashing, then refuses a short stream (below `Content-Length` or
  `asset.size`) and a digest mismatch, and deletes the file. The messages say "Nothing was installed" and name the
  release page. The Presenter path (`presenter_update.install`) and the folder build use the same `download()`.
- **Flat install** (`install_zip`): refuses duplicate file names; every replaced file goes to `<name>.old` and back
  through `fileio.replace_with_retry`; any failure undoes all swaps (newest first, new files deleted) and the error says
  whether the previous version is intact. After success only the executable's `.old` stays.
- **Signatures** (`release_signing.py`, `ed25519.py`, `packaging/sign_release.py`, `packaging/make_signing_key.py`):
  - Signed message: `"SlideMage release v1\n<asset name>\n<sha256 hex>\n"`. Signing the hash, not the file, keeps the
    check cheap and the asset name in the message stops a signature of one asset being used for another.
  - `<zip>.sig` holds the 64-byte Ed25519 signature as one line of base64. The secret
    `SLIDEMAGE_RELEASE_SIGNING_KEY` is the 32-byte private key as base64.
  - `release.yml`: "Signing key present" fails a tag run early when the secret is empty (build and Presenter jobs); a
    "Sign" step before each attach step signs the zip, and `.zip.sig` is uploaded with it. `sign_release.py` fails
    without the secret, and when the key's public half is not in `TRUSTED_PUBLIC_KEYS`.
  - Verification is pure Python (`ed25519.py`, after the RFC 8032 reference code, no new dependency), tested with the
    RFC's vectors 1 and 2 and with throwaway keys. It is not constant-time, which does not matter for verifying.
  - `TRUSTED_PUBLIC_KEYS` is a tuple; any key may verify. The shipped entry is a placeholder, so **no update installs
    until the maintainer puts the real public key in** (README, "Releases and updates", has the steps and the rotation
    procedure).
- **Not covered:** a rollback to an older, validly signed release (no version or time in the signed message); the
  signature file and the zip come from the same GitHub release, so a stolen signing key still wins. Rotation after a
  leak needs a reinstall for installations that have not updated yet.
- **First release with the check:** older installations have no check and update to it as before; that release carries
  the real public key, and every later one is verified. It needs the secret set and the key entered first (the
  workflow and `sign_release.py` fail otherwise). The first release cannot be verified by any installation that
  predates it.
- Tests: `tests/test_updater.py`, `test_updater_folder.py`, `test_presenter_update.py`, `test_ed25519.py`,
  `test_signing_scripts.py`; the shared fake release is `tests/signed_release.py`.
