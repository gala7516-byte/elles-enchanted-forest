#!/bin/bash
# Publishes the site to GitHub Pages. Safe to run again after changes.
# Needs the GitHub CLI, signed in:  gh auth login --web
#
#   scripts/deploy.sh [repository-name]
set -euo pipefail
cd "$(dirname "$0")/.."

REPO="${1:-elles-enchanted-forest}"
# The site's own address, managed in GoDaddy DNS. Set DOMAIN= (empty) to publish on github.io instead.
DOMAIN="${DOMAIN-ellesenchantedforest.org}"
BRANCH="$(git rev-parse --abbrev-ref HEAD)"
[ "$BRANCH" = main ] || { echo "You are on the '$BRANCH' branch. Only main is published."; exit 1; }
command -v gh >/dev/null || { echo "Install the GitHub CLI first: brew install gh"; exit 1; }
gh auth status >/dev/null 2>&1 || { echo "Sign in first: gh auth login --web"; exit 1; }

OWNER="$(gh api user --jq .login)"
URL="https://$(printf '%s' "$OWNER" | tr '[:upper:]' '[:lower:]').github.io/${REPO}"
[ -n "$DOMAIN" ] && URL="https://$DOMAIN"

# Refuse to push over a repository this folder is not already connected to.
if gh repo view "$OWNER/$REPO" >/dev/null 2>&1; then
  if ! git remote get-url origin 2>/dev/null | grep -q "$OWNER/$REPO"; then
    echo "A repository called $OWNER/$REPO already exists. Pass a different name."; exit 1
  fi
  EXISTS=1
else
  EXISTS=0
fi

DOMAIN="$DOMAIN" BASE_URL="$URL" python3 build.py
python3 scripts/check.py
git add -A
git diff --cached --quiet || git commit -q -m "Publish site for $URL

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"

if [ "$EXISTS" = 0 ]; then
  gh repo create "$OWNER/$REPO" --public --homepage "$URL" \
    --description "Elle's Enchanted Forest: an inclusive playground for everyone in Rocky River, Ohio"
  git remote remove origin 2>/dev/null || true
  git remote add origin "https://github.com/$OWNER/$REPO.git"
fi

# Use the GitHub CLI sign-in for this push only; global git settings are untouched.
git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push -u origin main

if gh api "repos/$OWNER/$REPO/pages" >/dev/null 2>&1; then
  gh api -X PUT "repos/$OWNER/$REPO/pages" -f 'source[branch]=main' -f 'source[path]=/docs' -f "cname=$DOMAIN" >/dev/null
else
  gh api -X POST "repos/$OWNER/$REPO/pages" -f 'source[branch]=main' -f 'source[path]=/docs' >/dev/null
fi

echo "Waiting for the site to come online..."
for _ in $(seq 1 40); do
  if curl -fsS -o /dev/null "$URL/partner.html"; then LIVE=1; break; fi
  sleep 8
done

echo
echo "Repository: https://github.com/$OWNER/$REPO"
echo "Live site:  $URL/"
[ "${LIVE:-0}" = 1 ] || echo "The site is not answering yet. GitHub can take a few more minutes."
