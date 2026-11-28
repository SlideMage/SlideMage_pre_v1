kind: new
reason: direct request: installers for Windows and Linux that install SlideMage with its dependencies, handover task installers

Installers. `packaging/install-slidemage.sh` (Linux, apt and dnf; x86_64, glibc 2.39 or newer) installs the missing system libraries and TeX packages with sudo, downloads `SlideMage-linux-folder.zip` of the latest release and checks its Ed25519 signature with openssl against the keys of `release_signing.TRUSTED_PUBLIC_KEYS`, unpacks it to `~/.local/share/SlideMage`, links `~/.local/bin/slidemage`, writes the menu entry and the icon outside the app folder (the folder updater replaces that folder as a whole), and runs the self-tests; `--uninstall`, `--from-zip` (`--unsigned`), `--no-packages`, `--no-self-test`. An upstream TeX Live (tlmgr) is never mixed with the distribution's TeX: the missing tlmgr packages are printed. `packaging/slidemage.iss` (Inno Setup, `SlideMage-Setup.exe`): per user to `%LOCALAPPDATA%\Programs\SlideMage`, the uninstaller in `SlideMage-setup` beside it; MiKTeX through winget when no TeX is found (automatic package installation on), `miktex packages require` for SlideMage's packages, portable Strawberry Perl (SHA-256 checked) when no Perl is found, then the compile self-test. `release.yml` builds and smoke-tests the setup on Windows and attaches it and the script under fixed names; the Linux builds run on `ubuntu-24.04` instead of `ubuntu-latest`, so the minimum glibc does not move by itself: v0.18.5, built on `ubuntu-latest`, needs glibc 2.43 (its bundled glib) and does not start on Ubuntu 24.04 (found by `tests/installer/run.py --release`).

One list of SlideMage's TeX needs, `packaging/tex-requirements.toml` (a file per package, found with kpsewhich, and its CTAN, Debian and Fedora names); `packaging/tex_requirements.py` writes it and the release keys into both installers, `tests/test_tex_requirements.py` fails while they differ.

`slidemage --self-test --compile` (`compile_selftest.py`): a temporary project from the bundled example, one deck per bundled layout profile and template plus one with the bundled Fira, each with a citation, compiled through `compiler.run_job` against the framework the app brings ($SLIDEMAGE_LATEX is set aside); fails when a citation is unresolved or the PDF lacks the layout's font. Exit 2 without latexmk.

`tex_paths.extend_path()` (called first in `cli.main`): on Windows the folders of the registry's PATH this process lacks and the usual MiKTeX, TeX Live and Strawberry Perl folders (perl\bin only); on Linux an upstream TeX Live when no lualatex is on PATH. Appended only. SlideMage started by the setup, or by an Explorer that has not seen the new PATH, then finds TeX and Perl.

The "fira" layout profile falls back to the framework's own copy of the seven Fira files (`latex/fonts/fira/`, OFL-1.1) through fontspec's `Path=` when the TeX distribution has no Fira Sans (`\SMBundledFiraOverride` forces it, for the self-test), so Debian's and Ubuntu's TeX Live need no texlive-fonts-extra. The manual's copy deck loads fontawesome5 only when it exists. `updater.sync_setup_version()` keeps the setup's "Installed apps" entry at the running version after a self-update.

Fixed on the way (found by the installer test in an Ubuntu 24.04 container): the frame footer tested an empty `\SMFooterRightEdge` with `\ifx ... \empty`, which is never true for a `\newcommand` macro (`\long`), so an empty value reached `\setlength`: "Missing number" on every frame with TeX Live 2023. It now tests an `\edef` copy (`\SMFooterRightEdgeNow`). pifont's Zapf Dingbats (`pzdr.tfm`, texlive-fonts-recommended) is in the TeX list; the script installs libxfixes3 and libgssapi-krb5-2 (libXfixes, krb5-libs), which QtWebEngine needs. release.yml fails a Linux build without Qt's xcb plugin, which PyInstaller leaves out when PySide6 cannot start on the build machine.

NEW: SlideMage now has installers: SlideMage-Setup.exe for Windows and a one-line install script for Linux, which also install the TeX it needs.
- Windows: SlideMage-Setup.exe installs SlideMage for you, and MiKTeX and Perl when they are missing.
- Linux: one command installs SlideMage, its system libraries and the TeX packages (Ubuntu 24.04, Debian 13, Fedora 40 and later).
- Both check the installation at the end by compiling a test deck per layout.
- `slidemage --self-test --compile` runs that check any time.
- SlideMage finds a freshly installed MiKTeX or Perl without signing out and in again.
- The Fira layout typesets in Fira even where the TeX installation has no Fira fonts.
- The Linux build starts on Ubuntu 24.04 again (v0.18.5 needed a newer system).
- Decks compile again with TeX Live 2023 (Ubuntu 24.04), which stopped at every slide's footer.
