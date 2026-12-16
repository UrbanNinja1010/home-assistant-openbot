#!/usr/bin/env bash
# Exercise the exact proposal script against a throwaway Git remote and fake gh.
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git init -q --bare -b main "$tmp/remote"
git init -q -b main "$tmp/work"
cp -r openbot tests scripts "$tmp/work/"
cd "$tmp/work"
git add .
git -c user.name=test -c user.email=test@example.org commit -qm initial
git remote add origin "$tmp/remote"
git push -q origin main
export GITHUB_SHA=$(git rev-parse HEAD)
export VERSION=999.0.0 GITHUB_SERVER_URL=https://example.org GITHUB_REPOSITORY=test/app GITHUB_RUN_ID=1
export PATH="$tmp:$PATH"
cat > "$tmp/gh" <<'STUB'
#!/usr/bin/env bash
case "$1 $2" in
  'pr list') exit 0 ;;
  'pr create') [[ -f allow ]] || exit 47; touch proposed ;;
  *) exit 2 ;;
esac
STUB
chmod +x "$tmp/gh"
result=0
bash scripts/propose.sh || result=$?
test "$result" = 47
branch="updates/openbot-$VERSION"
original=$(git rev-parse HEAD)
git switch -q main
git branch -D "$branch"
touch allow
bash scripts/propose.sh
test -f proposed
test "$(git ls-remote origin "refs/heads/$branch" | cut -f1)" = "$original"
git switch -q main
git branch -D "$branch"
git -c user.name=test -c user.email=test@example.org commit -qm stale --allow-empty
git push -q origin main
if bash scripts/propose.sh; then echo 'Stale proposal accepted'; exit 1; fi
echo 'Branch recovery and stale checkout checks passed'
