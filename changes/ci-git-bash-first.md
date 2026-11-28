kind: fixed
reason: v0.18.6 went out without its Windows downloads: the signing runner's first step failed

The Release workflow's Windows jobs on the signing runner (the laptop, docs/CODE_SIGNING.md) now put Git Bash in front as their first step ("Git Bash first (signing runner)"), before the tag-only checks "Signing key present", "Tag matches VERSION_NUMBER" and "Nothing left unreleased", which use `shell: bash`. On v0.18.6 they ran as WSL's bash (System32\bash.exe, the first bash on that computer's PATH) and failed, so v0.18.6 has its Linux and macOS files but no Windows ones; the manual trial runs had not run those tag-only steps. No change to the app itself: v0.18.7 is v0.18.6 for Windows, built and signed.

NEW: The Windows downloads of this release are signed with SlideMage's certificate.
- Windows: SlideMage-Setup.exe, SlideMage.exe and SlideMage Presenter now show "Open Source Developer Stefan Palan" as their publisher.
- Everything new in v0.18.6 (installers, beta versions, signed updates) now reaches Windows too.
