# GHOSTPACK — Devpost draft (verify all claims before publishing)

**Category:** Frankenstein

**Tagline:** When systems go down, paper remembers.

## Inspiration
When business software is unavailable, teams often keep working on paper. Restoring the application does not automatically restore the decisions taken during the outage. Missing records and conflicting approvals can lead to the wrong action when operations resume.

## What it does
GHOSTPACK reconstructs a small operational workflow from photographed recovery sheets. It recovers recorded decisions, explains disagreements, and blocks dependent actions until evidence is sufficient. In the shipping training scenario, one sheet reports stock available while another reports stock unavailable. GHOSTPACK preserves both observations and displays **DISPATCH BLOCKED**. With a separate consistent paper kit, the training simulator displays **DISPATCH ALLOWED**.

## How it works
The printed recovery kit combines redundant machine-readable QR fragments and human-readable checkboxes. A local optical scanner reads photographs; a deterministic recovery engine reconstructs the workflow and evaluates its dependencies. Missing handwritten decisions stay explicitly unknown. The project joins paper records, computer vision, error-resilient data representation, and workflow validation.

## Built with
Python, FastAPI, HTML/CSS/JavaScript [verify against actual source], OpenCV [verify library], QR tooling [specify actual library], Kiro IDE [verify actual usage], GitHub.

## Technical evidence
On the creator's Windows environment, **45 automated tests passed**, including **8 HTTP contract tests**. Real printed pages photographed with a camera were used to validate both a conflicting and a consistent case. A comparison against an independent manual transcription produced the same decisions. **No measured speed improvement or competitive superiority is claimed.** This is a training simulation, not a system authorized to release real shipments.

## How Kiro was used — COMPLETE WITH ACTUAL WORK
[Describe what Kiro actually implemented in competition_app/, refer to real spec and steering filenames, and explain a specific iteration. Only mention a hook if it really ran. Show Kiro on video. Do not represent prepared configuration files as proof of execution.]

## Challenges and learnings
The first optical-mark threshold misread fine pen checkmarks on real photographs. Refining the mark-detection strategy allowed the physical tests to pass without changing the decision engine. Recovery also must distinguish the recoverability of the printed workflow model from handwritten actions missing on a lost page.

## What's next
Evaluate varied paper/camera conditions, compare manual and automated recovery times on the same tasks, improve auditability, and test whether the workflow fits a specific team's recovery needs.

## Judge instructions — REPLACE PLACEHOLDERS
Public demo: [PUBLIC HTTPS URL]
Code: [GITHUB REPO URL]
Video: [PUBLIC YOUTUBE URL]
Open the demo and inspect the conflicting order. Click Recover verified for the consistent example, then Recover conflict. Optionally upload the provided synthetic demo-sheet images. No account required [verify].
