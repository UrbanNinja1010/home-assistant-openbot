#!/usr/bin/env bash
# Runs only on the default branch after both native tests succeed.
set -euo pipefail
bash tests/bump.sh "$VERSION"
branch="updates/openbot-$VERSION"
git switch -c "$branch"
git add openbot/config.yaml openbot/Dockerfile openbot/CHANGELOG.md
git -c user.name='github-actions[bot]' -c user.email=41898282+github-actions[bot]@users.noreply.github.com commit -m "Update OpenBot to $VERSION"
head=$(git ls-remote origin refs/heads/main | cut -f1)
[[ $head == "$GITHUB_SHA" ]] || { echo "main changed during tests. Retry on the new commit."; exit 1; }
if git ls-remote --exit-code origin "refs/heads/$branch" >/dev/null; then
  git fetch --no-tags origin "refs/heads/$branch"
  git diff --exit-code HEAD FETCH_HEAD -- || { echo "Existing branch differs. Review manually."; exit 1; }
else
  git push origin "$branch"
fi
existing=$(gh pr list --state all --head "$branch" --base main --json number --jq '.[0].number // empty')
if [[ -n $existing ]]; then echo "Already proposed in #$existing"; exit 0; fi
gh pr create --head "$branch" --base main --title "Update OpenBot to $VERSION" --body "Both native smoke tests passed on $GITHUB_SHA. [Test run]($GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID).

- [ ] Review https://github.com/openbot-hub/openbot/releases/tag/v$VERSION and migration notes.
- [ ] Check the branch is current and confirm the HA OS test plan.
- [ ] Confirm backup and recovery instructions still apply.

Merging publishes the app update to Home Assistant."
