kind: fixed
reason: direct request: a smaller test suite that keeps its coverage

Internal: the test suite is 17.8% shorter (73,430 -> 60,351 lines, 5,367 -> 3,764 tests): tests whose asserts
another test makes were removed, tests sharing a setup merged, full-product parametrize matrices reduced,
cosmetic label and tooltip asserts dropped, copied helpers moved to tests/conftest.py. Line coverage stays at
91% (branches unchanged); regression tests for races, data loss, rendering and CRLF, real local HTTP servers,
real LaTeX runs and subprocesses stay. The unused src/slidemage/compat_util.py and compat_setup.py (left over
from the removed pre-v0.17 migrations) are deleted. No change in behaviour.

NEW:
- Nothing changes for you; SlideMage's own tests are smaller and run faster.
