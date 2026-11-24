kind: fixed
reason: direct request: an expired or invalid saved GitHub token made the app update fail even though the program's repository is public

The updater always sent the saved or environment GitHub token to GitHub. A token that GitHub refused (expired,
invalid, not approved) made GitHub answer 401 or 403 even for the public SlideMage repository, so the update check
and the download failed while the token was set. updater._open now repeats a request that GitHub refused with 401 or
403 once without the Authorization header and logs that the saved token is ignored. The token is still sent first
(higher rate limit) and is unchanged for the private theme repositories. tests/test_updater.py covers the retry in
the download and a refusal without a token that is not retried.

NEW: A saved GitHub token that has expired or is invalid no longer stops the app update.
- The update check and download now work even when the saved GitHub token is no longer accepted by GitHub.
