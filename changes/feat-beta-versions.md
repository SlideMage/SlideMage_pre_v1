kind: new
reason: direct request: beta versions with a setting that decides whether a user gets them, and make_release.py able to produce v1.0.0

Beta versions. A beta is `vX.Y.Z-beta.N` (`version.BETA_SUFFIX`, `split_beta`, `base_version`, `is_beta`), ordered by `version.release_key` before its release and after the one before (`v1.1.0-beta.1 < v1.1.0-beta.2 < v1.1.0`). `updater.is_newer` and `plan_update` order with it; `parse_version`, `manifest.parse_app_version` (plugin requirements: `>=1.1` admits the betas of 1.1), compat and project files read a beta as its release. The update check (`fetch_releases`) offers GitHub pre-releases only with the new setting `updater.get_beta_updates` (file `beta_updates` in the config folder, Settings -> General, "Offer beta versions", off by default; SlideMage Presenter follows it) and only when their tag is a beta's (`updater.offered`). `release.yml` publishes a tag containing `-beta.` as a pre-release, so `releases/latest`, the installers and the website keep pointing to the last release. The CHANGELOG parser and the PR check read beta entries.

`packaging/make_release.py`: `--beta` makes `vX.Y.Z-beta.1` of the version a release would get, or the next beta after a beta; a release after betas keeps their number, and with no fragments left its entry gathers the betas' NEW: bullets (`betas_entry`). `--version v1.0.0` names the version (refused unless it comes after VERSION_NUMBER); `choose_number` decides. `release_notes.py`: a release's notes cover every entry since the previous release, betas included (`previous_tag` skips beta tags for a release; `history_since` orders with `release_key`).

The step from 0.x to exactly 1.0.0 is no longer a major step by its number (`updater.raises_major`, `FIRST_STABLE`): neither the release check nor the update check asks for a BREAKING: paragraph or a confirmation for 1.0.0 itself; a BREAKING: paragraph still marks one. Tests: tests/test_beta_versions.py.

NEW: You can now choose to get beta versions of SlideMage.
- Settings -> General has "Offer beta versions": test versions of the next release, offered only when you switch this on.
- With it off, nothing changes: SlideMage offers only releases.
