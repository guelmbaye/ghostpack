# Paste into Kiro IDE chat — GHOSTPACK Gate 1

We are building GHOSTPACK for Kiroween 2026 in the **Frankenstein** category. Please read `.kiro/specs/ghostpack-competition-build/{requirements,design,tasks}.md` and all `.kiro/steering/` files, then **implement the unchecked spec tasks yourself**. This must be genuine Kiro development, not a retrospective insertion of `.kiro/` metadata.

Context: the existing verified independent Python Gate 0 core is `gp.py`, `human_gate.py`, and regression tests. On the user's Windows machine it already recovered real photographed paper: conflicting `ORD-1042-CONFLICT` => `DISPATCH_BLOCKED`, and all-YES `ORD-1043-CLEAN` => `DISPATCH_ALLOWED` in a training simulation. The original tests (30 plus 7 comparisons) pass on Windows. This does not prove competitive time savings.

Your FIRST implementation task: build a narrow, beautiful **local-first demo application** with FastAPI adapter + bundled local HTML/CSS/JS and no third-party CDN. Use the existing real core; do not reimplement computer vision. The first screen and demo endpoints must show conflicting stock decisions and clearly protect the shipment. Implement safe 2–3 image uploads. Include accessible human explanations, ghost-assisted but subtle Halloween theme, and a persistent demo-only warning.

Implement API exactly as in the design and `qa/test_http_contract.py`. Use `competition_demo/clean/{A,B}.png` for the clean demo and `shipment/B/filled_synthetic/{A,B}.png` for conflict. All sample endpoints must call actual `human_gate.recover_images()`, not hardcoded statuses. Reject mixed kits, one-page inputs, and unreadable photos. The UI should work fully offline once the local environment is installed.

Follow spec-driven development (requirements -> design -> tasks), record real Kiro implementation edits and tests, and do not claim Kiro features that were not used. At the end print the exact Windows commands to install the API dependencies, run the app, and run the full legacy tests plus the HTTP contract. Save a small evidence summary; do not commit personal photographs, secrets, generated logs containing paths, or invent speed advantage figures.

STOP after the one-shipment winning moment works, the tests pass and the first screen is presentation-ready. Do not add accounts, chatbot, additional workflows, SaaS or production dispatch integrations.
