kind: new
reason: direct request: finding A7 of the pre-1.0 code review, with decisions U1 and U2 of 2026-11-24

An update download is now checked before anything is installed. updater.Release has asset_name, asset_digest (the
"sha256:..." GitHub reports for the asset; a malformed one counts as missing) and signature_url (the "<zip>.sig"
asset). updater.download hashes the stream as it arrives, counts the bytes and refuses, deleting the file, a download
shorter than announced, one whose SHA-256 differs from the release's digest, a release without a valid digest or without
a signature asset (U1), and one whose signature does not verify against release_signing.TRUSTED_PUBLIC_KEYS. The
Presenter's update path (presentation/presenter_update.py) calls the same download, so it is checked too. The message
names the release page.

Signed releases (U2): release.yml signs every zip it attaches (app single file, app folder, Presenter) with
packaging/sign_release.py and attaches "<zip>.sig"; the signed message is the asset name and the zip's SHA-256
(release_signing.signed_message). The job fails early when the repository secret SLIDEMAGE_RELEASE_SIGNING_KEY is
missing, and sign_release.py fails when the key's public half is not in the app's trusted list. slidemage/ed25519.py is
a pure-Python RFC 8032 implementation (no new dependency), tested against the RFC's vectors. packaging/make_signing_key.py
makes the key pair locally and prints the steps. TRUSTED_PUBLIC_KEYS holds a placeholder until the maintainer fills in
the real public key; until then no update installs. README: signing and key rotation.

install_zip (the single-file build on Linux and Windows) now backs up every file it replaces as "<name>.old" through
fileio.replace_with_retry, undoes all swaps when one fails and says whether the old version is intact, and refuses a zip
with two members of the same file name. Tests: test_updater.py, test_updater_folder.py, test_presenter_update.py,
test_ed25519.py, test_signing_scripts.py.

NEW: Updates are checked before they are installed.
- A downloaded update is compared with the checksum and the signature of its release and refused, with a pointer to the release page, if either does not match.
- An update that fails halfway no longer leaves a mix of old and new files; the previous version is put back.
