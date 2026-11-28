kind: new
reason: user decision 2026-11-28, v1.0 plan: drop the Windows single file, it took about 4.5 minutes of every release

Releases no longer carry SlideMage-windows.zip: release.yml builds, self-tests, signs and attaches the single file
on Linux only (SlideMage-linux.zip stays). Windows has SlideMage-Setup.exe and SlideMage-windows-folder.zip. A copy
that runs as the Windows single file is offered no further updates (updater.plan_update skips releases without its
asset); it stays on its version until the user installs the setup. The manual's installing slide (1nk, German
qft) and the README's release steps name the current downloads.

NEW: Windows comes as an installer or a folder.
- The single-file Windows download (SlideMage-windows.zip) is gone. If you use it, install SlideMage-Setup.exe from
  the newest release once; it updates itself from then on. Linux keeps its single file.
