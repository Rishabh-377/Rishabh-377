# Phantom Protocol v2 | setup

This repository contains original, faceted Punisher-inspired vector illustrations, rendered GIFs and a live data generator. No Codex credits or external paid service are necessary.

## First deployment on macOS

Extract the ZIP. Open Terminal in its `phantom-v2` folder and run `bash deploy.sh`. It uses GitHub CLI, checks the authenticated login and creates a **new public** repository named `Rishabh-377/Rishabh-377`. If `gh` is missing, run `brew install gh` first. If authentication is required, GitHub CLI opens the official browser login. If GitHub refuses workflow-file upload, run `gh auth refresh -h github.com -s workflow`, then use `git push -u origin main` if the remote exists. Inspect `git remote -v` first.

The script refuses to overwrite an existing repository. If the profile repository already exists, clone it in a different folder, copy the package contents (not `.git`), review `git diff` / `git status`, then commit and push only after resolving any conflicting files. Do not force-push.

## First refresh

The initial package contains blank statistics and a pending calendar, never demo data. The push should trigger **Refresh Phantom Protocol**. If needed, visit the repository's Actions tab and select the workflow, then click Run workflow. Check the run logs and the updated profile-assets commit. If Actions cannot push, verify repository Settings > Actions > General and branch rules; the workflow explicitly requests contents:write. The scheduled runs occur at minute 17 every six hours (UTC); GitHub may delay or disable schedules for inactivity. GitHub's contribution calendar itself can lag.

The automatic GitHub token is used, not a hardcoded PAT. The GraphQL API returns the visible contribution calendar. A GitHub API or rendering error fails the run before replacing assets or committing anything. If token access is denied, inspect logs and follow GitHub's authentication documentation; do not put tokens in repository files.

## Local checks

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/generate.py --demo --out /tmp/phantom-demo
```

Demo data is synthetic and explicitly labeled. The generator refuses to write demo data to the production asset directory. To generate live graphics locally, authenticate GitHub CLI and run `GITHUB_TOKEN="$(gh auth token)" python scripts/generate.py --live`. Never print or commit that token.

## Visual design and data

- City: Sunday-first calendar, one plot per returned date, monotone logarithmic height (capped), bright roofs for high relative activity, animated rain and scan beam.
- Hunt: serpentine traversal with a skull-shaped head, glowing tail and persistent activation of actual cells; loops automatically.
- Radar: latest 12 calendar-week totals (including partial weeks), lengths scaled against the maximum. Animated sweep.
- Streak: consecutive nonzero calendar dates, allowing the current day to remain incomplete. Longest streak covers the retrieved rolling year.
- Reduced-motion stills are provided using picture sources. GitHub controls image rendering; these assets are pre-rendered 3D-style graphics, not interactive WebGL.
- Public repository statistics exclude forks; contribution data reflects what the API exposes. No private repo metadata is stored.

The refresh job checks data every six hours. Identical data and unchanged generator source are detected via a content hash so the job skips redundant asset commits. The displayed timestamp identifies the last generated data snapshot, not every successful polling run.
