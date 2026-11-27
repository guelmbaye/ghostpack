# Proposed design for Kiro implementation

- Frontend: TypeScript + React; standalone offline-first UI with human view, scanning flow and recovery history.
- Shared model: versioned immutable workflow manifest, task IDs and dependency DAG, per-page observations, source provenance.
- Paper: QR payload sharding + error detection; printed fields readable and fillable by operators.
- Scanner: browser camera or uploaded images, optical mark classifier, rejection/abstention path; no server dependence at recovery.
- Recovery: deterministic idempotent merge, explicit UNKNOWN/CONFLICT/REJECTED/BLOCKED/DONE states; no generative model deciding dispatch.
- Independent verification: oracle separate from application code; A/B/A tests, corrupted/mixed/duplicate page tests.
- UI: show "Stock disagreement — Dispatch blocked" immediately, followed by evidence links per page.

The Python reference package is a specification oracle, not a replacement for Kiro-authored competition code. Produce real Kiro traces, not fabricated metadata.
