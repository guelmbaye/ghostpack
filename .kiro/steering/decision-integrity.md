---
inclusion: always
---
# Safety and integrity invariants

1. Never infer handwritten decisions on a missing page from recovered QR parity.
2. Never count two copies of the same page as two distinct recovery fragments.
3. Never authorize dispatch when T01, T02 or T03 is unresolved, missing, contradictory or rejected.
4. Never silently resolve YES/NO conflict in favor of YES.
5. Never report `HASH_MATCH_NOT_AUTHENTICATED` as an authenticated signature.
6. Reject mixed kits and malformed images, and explain the uncertainty plainly.
7. Recover the original paper model from photographed payloads, not hidden generator database state.
8. Keep independent oracle and regressions intact; do not refactor away failed tests.
9. "AUTHORIZED" is a status inside an explicit training simulation, not a real-world approval.
