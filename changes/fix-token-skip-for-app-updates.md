kind: fixed
reason: direct request: an expired GitHub token blocked SlideMage's own update, although its releases are public

updater._open_own() asks for SlideMage's own releases (the list, the ".sig" and the zip) with the saved token and,
when GitHub refuses it (401, 403), again without it; the rest of the run goes without it until a token is saved
(save_token clears the flag), and the log says the token was refused. Themes from private repositories
(package_sources.py) still use the token and still report a refusal. Settings → General labels the field "GitHub token
for private themes" and says SlideMage's own updates need none; README and docs/SlideMage.md follow. Tests in
test_updater.py.

NEW: An expired GitHub token no longer stops SlideMage from updating.
- SlideMage's own updates need no token; the token in Settings → General is for themes from private repositories.
