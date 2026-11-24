kind: fixed
reason: release blocker: the first slide-summary save wrote an image store without images, and reading it then failed

alt_images writes a complete versioned image store when saving slide summaries, treats existing summary-only
versioned stores as having no images, and preserves legacy image-path maps. Regression tests in
tests/test_alt_store_version.py cover the first summary followed by an image description, summary-only files,
and a legacy map followed by a summary save.

NEW: Slide summaries and image descriptions can be saved together in a fresh project.
- Saving the first transcript summary no longer breaks image-description reads or transcript generation.
