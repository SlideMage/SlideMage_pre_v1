# SPDX-FileCopyrightText: 2026 Stefan Palan, Jürgen Fleiß
# SPDX-License-Identifier: GPL-3.0-or-later
import io
import json
import os
import urllib.error
import zipfile

import pytest

from slidemage import updater


def test_version_comparison():
    assert updater.parse_version("v3.29.5") == (0, 3, 29, 5)   # old scheme reads as 0.<old>
    assert updater.parse_version("v0.11.2") == (0, 11, 2)
    assert updater.is_newer("v0.11.0", "v10.19.0") and not updater.is_newer("v10.19.0", "v0.11.0")
    assert updater.is_newer("v1.0.0", "v0.12.0") and updater.is_newer("v0.12.0", "v0.11.1")
    assert updater.is_breaking(_release("v0.12.0"), "v0.11.1") and not updater.is_breaking(_release("v0.11.2"), "v0.11.1")
    assert updater.parse_version("v3.29.5-beta") is None
    assert updater.is_newer("v3.30.0", "v3.29.5")
    assert updater.is_newer("v3.29.10", "v3.29.9")
    assert not updater.is_newer("v3.29.5", "v3.29.5")
    assert not updater.is_newer("v0.0.11", "v3.29.5")
    assert not updater.is_newer("nightly", "v3.29.5")


def _zip(path, files):
    with zipfile.ZipFile(path, "w") as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    return path


def test_install_replaces_binary_and_extra_files(tmp_path):
    install_dir = tmp_path / "app"
    install_dir.mkdir()
    exe = install_dir / "MySlideMage"  # renamed by the user
    exe.write_bytes(b"old binary")
    (install_dir / "icon.svg").write_text("old icon")
    zip_path = _zip(tmp_path / "update.zip", {
        "SlideMage": b"new binary", "icon.svg": "new icon", "../escape.txt": "flat",
    })

    updater.install_zip(zip_path, exe, "SlideMage")

    assert exe.read_bytes() == b"new binary"
    assert (install_dir / "icon.svg").read_text() == "new icon"
    assert (install_dir / "escape.txt").read_text() == "flat"
    assert not (tmp_path / "escape.txt").exists()
    assert (install_dir / "MySlideMage.old").read_bytes() == b"old binary"
    assert not (install_dir / "SlideMage").exists()
    if os.name != "nt":
        assert os.access(exe, os.X_OK)
    assert sorted(p.name for p in install_dir.iterdir()) == [
        "MySlideMage", "MySlideMage.old", "escape.txt", "icon.svg",
    ]

    updater.remove_leftover_binary(exe)
    assert not (install_dir / "MySlideMage.old").exists()


def test_install_refuses_zip_without_binary(tmp_path):
    exe = tmp_path / "SlideMage"
    exe.write_bytes(b"old binary")
    zip_path = _zip(tmp_path / "update.zip", {"readme.txt": "nothing useful"})
    with pytest.raises(updater.UpdateError):
        updater.install_zip(zip_path, exe, "SlideMage")
    assert exe.read_bytes() == b"old binary"


def test_fetch_picks_platform_asset_and_explains_404(monkeypatch):
    monkeypatch.setattr(updater.sys, "platform", "linux")
    payload = {
        "tag_name": "v3.30.0", "html_url": "https://example.invalid/r",
        "assets": [
            {"name": "SlideMage-windows.zip", "url": "win", "size": 1},
            {"name": "SlideMage-linux.zip", "url": "lin", "size": 2},
        ],
    }
    monkeypatch.setattr(
        updater.urllib.request, "urlopen",
        lambda *_a, **_k: io.BytesIO(json.dumps([payload]).encode()),
    )
    release = updater.plan_update(updater.fetch_releases(), "v3.29.0", need_asset=True).latest
    assert (release.tag, release.asset_url, release.asset_size) == ("v3.30.0", "lin", 2)

    def not_found(*_a, **_k):
        raise urllib.error.HTTPError(updater.RELEASES_URL, 404, "Not Found", {}, None)

    monkeypatch.setattr(updater.urllib.request, "urlopen", not_found)
    with pytest.raises(updater.UpdateError, match="No published release found"):
        updater.plan_update(updater.fetch_releases(), "v3.29.0")


def test_token_saved_privately_and_env_var_wins(tmp_path, monkeypatch):
    monkeypatch.setattr(updater, "config_dir", lambda: tmp_path / "cfg")
    monkeypatch.delenv(updater.TOKEN_ENV_VAR, raising=False)
    assert updater.active_token() == ""

    updater.save_token("  ghp_saved \n")
    token_file = tmp_path / "cfg" / updater.TOKEN_FILENAME
    assert updater.saved_token() == updater.active_token() == "ghp_saved"
    if os.name != "nt":
        assert token_file.stat().st_mode & 0o777 == 0o600
    assert updater._request("https://example.invalid", "a").get_header("Authorization") == "Bearer ghp_saved"

    monkeypatch.setenv(updater.TOKEN_ENV_VAR, "ghp_env")
    assert updater.active_token() == "ghp_env"

    updater.save_token("")
    assert not token_file.exists()


@pytest.mark.parametrize("code", [401, 403])
def test_a_refused_token_does_not_block_the_apps_own_update(tmp_path, monkeypatch, caplog, code):
    # The releases are public; the token is for private themes. An expired one blocked the update check (2026-11-24).
    monkeypatch.setattr(updater, "config_dir", lambda: tmp_path)
    monkeypatch.delenv(updater.TOKEN_ENV_VAR, raising=False)
    updater.save_token("github_pat_expired")
    payload = [{"tag_name": "v3.30.0", "html_url": "https://example.invalid/r", "assets": []}]
    sent = []

    def urlopen(request, **_k):
        sent.append(request.get_header("Authorization"))
        if request.get_header("Authorization"):
            raise urllib.error.HTTPError(updater.RELEASES_URL, code, "Refused", {}, None)
        return io.BytesIO(json.dumps(payload).encode())

    monkeypatch.setattr(updater.urllib.request, "urlopen", urlopen)
    with caplog.at_level("WARNING", logger="slidemage.update"):
        assert [r.tag for r in updater.fetch_releases()] == ["v3.30.0"]
    assert sent == ["Bearer github_pat_expired", None]
    assert "refused the saved token" in caplog.text and "Settings → General" in caplog.text

    sent.clear()
    updater.fetch_releases()
    assert sent == [None]                                   # the rest of the run asks without it

    updater.save_token("github_pat_new")                    # a new token is tried again
    sent.clear()
    updater.fetch_releases()
    assert sent == ["Bearer github_pat_new", None]
    updater.save_token("")


def test_without_a_token_a_refusal_is_reported_and_not_retried(tmp_path, monkeypatch):
    monkeypatch.setattr(updater, "config_dir", lambda: tmp_path)
    monkeypatch.delenv(updater.TOKEN_ENV_VAR, raising=False)
    calls = []

    def forbidden(*_a, **_k):
        calls.append(1)
        raise urllib.error.HTTPError(updater.RELEASES_URL, 403, "rate limit exceeded", {}, None)

    monkeypatch.setattr(updater.urllib.request, "urlopen", forbidden)
    with pytest.raises(updater.UpdateError, match="GitHub answered 403 rate limit exceeded"):
        updater.fetch_releases()
    assert len(calls) == 1


def _release(tag, body=""):
    return updater.Release(tag, f"https://example.invalid/{tag}", None, 0, body)


def test_breaking_notes_and_markers():
    marked = _release("v4.2.0", "Intro.\n\nBREAKING: projects need format 2.\nSecond line.\n\nOther.")
    assert updater.breaking_notes(marked) == ["BREAKING: projects need format 2.\nSecond line."]
    section = _release("v4.2.0", "## Breaking changes\n\n- one\n- two\n\n## Fixes\n\n- three")
    assert updater.breaking_notes(section) == ["- one\n- two"]
    assert updater.is_breaking(marked, "v4.1.0")
    assert updater.is_breaking(section, "v4.1.0")
    assert updater.is_breaking(_release("v5.0.0"), "v4.1.0")  # major bump without a marker
    assert not updater.is_breaking(_release("v4.2.0", "Mentions BREAKING: mid-line only"), "v4.1.0")


def test_plan_update_counts_every_release_in_between():
    releases = [
        _release("v5.0.0", "BREAKING: new layout."),
        _release("v4.3.0"),
        _release("v4.2.0"),
        _release("v4.0.0"),
    ]
    plan = updater.plan_update(releases, "v4.1.0")
    assert plan.latest.tag == "v5.0.0"
    assert [r.tag for r in plan.breaking] == ["v5.0.0"]
    assert plan.safe.tag == "v4.3.0"

    # A later unmarked release doesn't hide an earlier breaking one.
    releases = [_release("v4.3.0"), _release("v4.2.0", "BREAKING: x")]
    plan = updater.plan_update(releases, "v4.1.0")
    assert plan.latest.tag == "v4.3.0" and [r.tag for r in plan.breaking] == ["v4.2.0"]
    assert plan.safe is None

    plan = updater.plan_update([_release("v4.1.0")], "v4.1.0")
    assert plan.latest is None and plan.breaking == [] and plan.safe is None


def test_fetch_releases_skips_drafts_and_prereleases(monkeypatch):
    payload = [
        {"tag_name": "v4.2.0", "draft": True},
        {"tag_name": "v4.1.1", "prerelease": True},
        {"tag_name": "v4.1.0", "body": "BREAKING: x", "html_url": "u"},
    ]
    requested = []

    def fake_urlopen(request, **_k):
        requested.append(request.full_url)
        return io.BytesIO(json.dumps(payload).encode())

    monkeypatch.setattr(updater.urllib.request, "urlopen", fake_urlopen)
    [release] = updater.fetch_releases(limit=5)
    assert (release.tag, release.body) == ("v4.1.0", "BREAKING: x")
    assert requested == [f"{updater.RELEASES_URL}?per_page=5"]


def test_a_release_without_this_installations_file_is_not_offered_yet():
    def ready(tag, body=""):
        return updater.Release(tag, f"https://example.invalid/{tag}", f"https://api.example.invalid/{tag}", 1, body)

    # v4.3.0 is listed, but this platform's build is still running: v4.2.0 is the update for now.
    releases = [_release("v4.3.0"), ready("v4.2.0")]
    plan = updater.plan_update(releases, "v4.1.0", need_asset=True)
    assert plan.latest.tag == "v4.2.0" and plan.safe.tag == "v4.2.0"
    assert updater.plan_update([_release("v4.2.0")], "v4.1.0", need_asset=True).latest is None
    assert updater.plan_update(releases, "v4.1.0").latest.tag == "v4.3.0"      # a copy run from source: every release
    # An older release without the file (built before this kind existed) still counts as one passed over.
    plan = updater.plan_update([ready("v4.3.0"), _release("v4.2.0", "BREAKING: x")], "v4.1.0", need_asset=True)
    assert plan.latest.tag == "v4.3.0" and [r.tag for r in plan.breaking] == ["v4.2.0"]


# -- download: length, SHA-256 and signature (A7) -------------------------------------------------------------

import sys  # noqa: E402

from signed_release import (  # noqa: E402
    OTHER_PUBLIC_HEX, OTHER_SEED, PUBLIC_HEX, make_release, serve, sign, zip_bytes,
)
from slidemage import release_signing  # noqa: E402


def _progress(_done, _total):
    return True


def test_a_signed_download_with_a_matching_digest_is_kept(tmp_path, monkeypatch):
    data = zip_bytes({"SlideMage.exe": b"new"})
    serve(monkeypatch, data, sign(data, "SlideMage-windows.zip"))
    dest = tmp_path / "update.zip"
    updater.download(make_release(data), dest, _progress)
    assert dest.read_bytes() == data


def test_a_digest_mismatch_is_refused_and_the_file_deleted(tmp_path, monkeypatch):
    data = zip_bytes({"SlideMage.exe": b"new"})
    other = zip_bytes({"SlideMage.exe": b"NEW"})                        # same length, other content
    serve(monkeypatch, other, sign(data, "SlideMage-windows.zip"))
    dest = tmp_path / "update.zip"
    with pytest.raises(updater.UpdateError, match="SHA-256") as error:
        updater.download(make_release(data), dest, _progress)
    assert "https://example.invalid/releases/v99.0.0" in str(error.value)
    assert not dest.exists()


def test_a_short_download_is_refused(tmp_path, monkeypatch):
    data = zip_bytes({"SlideMage.exe": b"new" * 100})
    serve(monkeypatch, data[:-10], sign(data, "SlideMage-windows.zip"), content_length=len(data))
    dest = tmp_path / "update.zip"
    with pytest.raises(updater.UpdateError, match="ended early"):
        updater.download(make_release(data), dest, _progress)
    assert not dest.exists()


@pytest.mark.parametrize("digest", [None, "", "sha256:abc", "md5:" + "0" * 32, "sha256:" + "z" * 64])
def test_a_release_without_a_valid_digest_is_refused_before_downloading(tmp_path, monkeypatch, digest):
    data = zip_bytes({"SlideMage.exe": b"new"})
    requested = serve(monkeypatch, data, sign(data, "SlideMage-windows.zip"))
    with pytest.raises(updater.UpdateError, match="no checksum"):
        updater.download(make_release(data, asset_digest=digest), tmp_path / "update.zip", _progress)
    assert requested == [] and not (tmp_path / "update.zip").exists()


def test_the_release_list_keeps_only_a_well_formed_digest_and_finds_the_signature(monkeypatch):
    monkeypatch.setattr(sys, "platform", "win32")
    good = "sha256:" + "A" * 64

    def asset(digest):
        return {"name": "SlideMage-windows.zip", "url": "u", "size": 3, "digest": digest}

    sig = {"name": "SlideMage-windows.zip.sig", "url": "sig-url"}
    release = updater._release_from({"tag_name": "v1", "assets": [asset(good), sig]}, updater.SINGLE)
    assert release.asset_digest == good.lower() and release.signature_url == "sig-url"
    assert release.asset_name == "SlideMage-windows.zip"
    for bad in (None, "sha256:12", 5):
        release = updater._release_from({"tag_name": "v1", "assets": [asset(bad)]}, updater.SINGLE)
        assert release.asset_digest is None and release.signature_url is None


def test_a_missing_signature_asset_is_refused(tmp_path, monkeypatch):
    data = zip_bytes({"SlideMage.exe": b"new"})
    requested = serve(monkeypatch, data, None)
    with pytest.raises(updater.UpdateError, match="no signature"):
        updater.download(make_release(data, signature_url=None), tmp_path / "update.zip", _progress)
    assert requested == []


def test_a_tampered_zip_with_a_recomputed_digest_fails_the_signature(tmp_path, monkeypatch):
    data = zip_bytes({"SlideMage.exe": b"new"})
    evil = zip_bytes({"SlideMage.exe": b"evil"})
    serve(monkeypatch, evil, sign(data, "SlideMage-windows.zip"))        # the original's signature
    dest = tmp_path / "update.zip"
    with pytest.raises(updater.UpdateError, match="signature is not valid"):
        updater.download(make_release(evil), dest, _progress)           # GitHub's digest is that of the evil zip
    assert not dest.exists()


def test_a_signature_of_another_asset_does_not_fit(tmp_path, monkeypatch):
    data = zip_bytes({"SlideMage.exe": b"new"})
    serve(monkeypatch, data, sign(data, "SlideMage-windows-folder.zip"))
    with pytest.raises(updater.UpdateError, match="signature is not valid"):
        updater.download(make_release(data), tmp_path / "update.zip", _progress)


def test_a_signature_by_an_untrusted_key_is_refused(tmp_path, monkeypatch):
    data = zip_bytes({"SlideMage.exe": b"new"})
    serve(monkeypatch, data, sign(data, "SlideMage-windows.zip", OTHER_SEED))
    with pytest.raises(updater.UpdateError, match="signature is not valid"):
        updater.download(make_release(data), tmp_path / "update.zip", _progress)


def test_any_of_several_trusted_keys_will_do(tmp_path, monkeypatch):
    data = zip_bytes({"SlideMage.exe": b"new"})
    serve(monkeypatch, data, sign(data, "SlideMage-windows.zip", OTHER_SEED))
    monkeypatch.setattr(release_signing, "TRUSTED_PUBLIC_KEYS", (PUBLIC_HEX, OTHER_PUBLIC_HEX))
    updater.download(make_release(data), tmp_path / "update.zip", _progress)
    assert (tmp_path / "update.zip").read_bytes() == data


def test_a_garbled_signature_file_is_refused(tmp_path, monkeypatch):
    data = zip_bytes({"SlideMage.exe": b"new"})
    serve(monkeypatch, data, "not base64 at all!!")
    with pytest.raises(updater.UpdateError, match="signature is not valid"):
        updater.download(make_release(data), tmp_path / "update.zip", _progress)


def test_the_placeholder_key_refuses_every_download(tmp_path, monkeypatch):
    data = zip_bytes({"SlideMage.exe": b"new"})
    requested = serve(monkeypatch, data, sign(data, "SlideMage-windows.zip"))
    monkeypatch.setattr(release_signing, "TRUSTED_PUBLIC_KEYS", (release_signing.PLACEHOLDER,))
    with pytest.raises(updater.UpdateError, match="no release signing key"):
        updater.download(make_release(data), tmp_path / "update.zip", _progress)
    assert requested == []


def test_the_shipped_key_list_holds_a_placeholder_or_real_keys_only():
    for key in release_signing.TRUSTED_PUBLIC_KEYS:
        assert key == release_signing.PLACEHOLDER or len(bytes.fromhex(key)) == 32


def test_cancel_removes_the_partial_file(tmp_path, monkeypatch):
    data = zip_bytes({"SlideMage.exe": b"new"})
    serve(monkeypatch, data, sign(data, "SlideMage-windows.zip"))
    dest = tmp_path / "update.zip"
    with pytest.raises(updater.UpdateError, match="canceled"):
        updater.download(make_release(data), dest, lambda *_a: False)
    assert not dest.exists()


# -- install_zip: all or nothing (A7) -------------------------------------------------------------------------

def _three_files(tmp_path):
    install_dir = tmp_path / "app"
    install_dir.mkdir()
    exe = install_dir / "SlideMage"
    exe.write_bytes(b"old binary")
    (install_dir / "icon.svg").write_bytes(b"old icon")
    (install_dir / "slidemage.desktop.template").write_bytes(b"old template")
    zip_path = _zip(tmp_path / "update.zip", {
        "SlideMage": b"new binary", "icon.svg": b"new icon", "slidemage.desktop.template": b"new template",
    })
    return install_dir, exe, zip_path


def _state(install_dir):
    return {p.name: p.read_bytes() for p in sorted(install_dir.iterdir())}


@pytest.mark.parametrize("failing_call", [1, 2, 3, 4, 5, 6])
def test_a_failed_swap_puts_every_file_back(tmp_path, monkeypatch, failing_call):
    install_dir, exe, zip_path = _three_files(tmp_path)
    before = _state(install_dir)
    real = updater.fileio.replace_with_retry
    calls = []

    def flaky(source, target, *args, **kwargs):
        calls.append(target.name)
        if len(calls) == failing_call:
            raise PermissionError("locked by a virus scanner")
        return real(source, target, *args, **kwargs)

    monkeypatch.setattr(updater.fileio, "replace_with_retry", flaky)
    with pytest.raises(updater.UpdateError, match="previous version is intact"):
        updater.install_zip(zip_path, exe, "SlideMage")
    assert _state(install_dir) == before                                 # old bytes back, no leftovers, no staging


def test_a_new_file_that_failed_to_install_leaves_no_trace(tmp_path, monkeypatch):
    install_dir, exe, zip_path = _three_files(tmp_path)
    (install_dir / "icon.svg").unlink()
    before = _state(install_dir)
    real = updater.fileio.replace_with_retry
    calls = []

    def flaky(source, target, *args, **kwargs):
        calls.append(target.name)
        if len(calls) == 4:                                              # 2 for the binary, 1 for the new icon, then the template
            raise PermissionError("locked")
        return real(source, target, *args, **kwargs)

    monkeypatch.setattr(updater.fileio, "replace_with_retry", flaky)
    with pytest.raises(updater.UpdateError):
        updater.install_zip(zip_path, exe, "SlideMage")
    assert _state(install_dir) == before


def test_a_successful_install_keeps_only_the_executables_old_copy(tmp_path):
    install_dir, exe, zip_path = _three_files(tmp_path)
    updater.install_zip(zip_path, exe, "SlideMage")
    assert exe.read_bytes() == b"new binary"
    assert (install_dir / "icon.svg").read_bytes() == b"new icon"
    assert sorted(p.name for p in install_dir.iterdir()) == [
        "SlideMage", "SlideMage.old", "icon.svg", "slidemage.desktop.template",
    ]


def test_two_members_with_the_same_file_name_are_refused(tmp_path):
    install_dir, exe, _ = _three_files(tmp_path)
    before = _state(install_dir)
    zip_path = _zip(tmp_path / "dup.zip", {"SlideMage": b"x", "a/icon.svg": b"1", "b/icon.svg": b"2"})
    with pytest.raises(updater.UpdateError, match="icon.svg"):
        updater.install_zip(zip_path, exe, "SlideMage")
    assert _state(install_dir) == before
