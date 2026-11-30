# Gate 2 — public deployment and security release criteria

Kiroween requires a URL to a functional app and a public GitHub repo. An open local-only server such as 127.0.0.1:8766 does not meet the public URL requirement. The demo should remain reachable through the judging period (through Jan 29, 2027 per the rules) or until the organizer confirms otherwise.

## Supported route
1. In Kiro, inspect the actual FastAPI/optical dependencies and generate a host-specific deployment setup from the real application. Prefer a managed Python/container host or an existing VPS with HTTPS reverse proxy and a process manager. Do not assume Plesk's static Node/Next workflow will run Python as is.
2. Ensure any native `opencv-python` dependency is replaced by or compatible with a headless build in Linux server environments, after tests.
3. Do not expose the development reloader or debug endpoints. Use HTTPS, a limited worker count, request-size bounds, and bounded image decoding.
4. Public demo: synthetic fixtures only. Do not keep uploaded photographs, do not commit photographed paper to the public repository. Ensure only a simulator can return `DISPATCH_ALLOWED`; real operations must never trust this output.
5. Test on a separate clean browser and from a device not sharing your local network. Run `python scripts/smoke_public.py https://PUBLIC_URL`, then the existing 8 `qa.test_http_contract` checks against the public URL if fixture sizes and upload policy permit.
6. Watch server errors for a short test session, remove accidental personal data and check repo history for secrets. For security concerns, do not rely solely on `.gitignore` — previously tracked files can remain in Git history.
7. Confirm the public demo stays available during the judging window, not just until submission closes.

## Never claim without evidence
- That the public server works offline when disconnected from the internet (local backend and public hosting are distinct operating modes).
- That QR hashes authenticate the author of handwritten decisions; they detect certain corruption only.
- That GHOSTPACK reduces recovery time: the manual comparison did not collect timings.
- That `.kiro/` files alone prove actual Kiro use.
