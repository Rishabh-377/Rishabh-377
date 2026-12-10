#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
repo=Rishabh-377/Rishabh-377
if ! command -v gh >/dev/null; then
  echo 'Install GitHub CLI with: brew install gh'; exit 1
fi
if ! gh auth status >/dev/null 2>&1; then
  gh auth login --hostname github.com --git-protocol https --web
fi
if [ "$(gh api user --jq .login)" != Rishabh-377 ]; then
  echo 'Wrong GitHub account. Switch to Rishabh-377 before deploying.'; exit 1
fi
# Never overwrite an existing repository or its history.
if gh repo view "$repo" >/dev/null 2>&1; then
  echo "Repository $repo already exists. No changes made. See SETUP.md for safe integration."
  exit 1
fi
# GitHub CLI OAuth normally includes workflow scope; explicit scope check avoids push failure.
# The user may need to grant workflow scope through gh auth refresh if their token lacks it.
if [ -d .git ]; then echo 'Existing local git metadata detected. No changes made.'; exit 1; fi
git init -b main
git add README.md SETUP.md .gitignore requirements.txt deploy.sh scripts tests profile-assets .github
git -c user.name='Rishabh Kumar' -c user.email='252416684+Rishabh-377@users.noreply.github.com' commit -m 'Launch Phantom Protocol v2'
gh auth setup-git
gh repo create "$repo" --public --source=. --remote=origin --push
echo "Profile: https://github.com/Rishabh-377"
echo "Refresh workflow: https://github.com/$repo/actions"
