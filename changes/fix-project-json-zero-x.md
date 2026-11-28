kind: fixed
reason: v1.0 plan step 3, user decision 2026-11-28: migrate old-scheme versions in project.json during 1.x

Opening a project now rewrites the versions project.json still holds under the numbering before v0.11.0 to their
0.x form ("v10.19.0" -> "v0.10.19.0"): last_app_version, highest_app_version and compat's checked_version and
ignore_newer (project.record_project_open, new version.zero_x_string). They already read that way through
version.to_zero_x; once every project in use has been opened with a 1.x app, to_zero_x can be retired before 2.0,
where v2.0.0 would otherwise read as v0.2.0.0. Snapshots and projects from a newer format are not touched.
Tests: tests/test_zero_x_string.py, tests/test_project_format.py.

NEW:
- Projects last used with a version from before v0.11.0 have their stored version numbers converted to the
  current numbering when opened; nothing else changes.
