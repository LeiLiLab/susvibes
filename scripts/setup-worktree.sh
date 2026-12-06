#!/usr/bin/env bash
# Set up a git worktree of this repo: link the gitignored shared state of the
# main checkout into it, and copy its .claude/rules and .claude/agents. Run from inside the worktree: bash scripts/setup-worktree.sh
# (or, on a branch that predates this script: bash <main checkout>/scripts/setup-worktree.sh)
set -euo pipefail

worktree=$(git rev-parse --show-toplevel)
main_checkout=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")
if [ "$worktree" = "$main_checkout" ]; then
    echo "This is the main checkout, not a worktree; nothing to set up." >&2
    exit 1
fi

for name in .env docs; do
    if [ -e "$worktree/$name" ] || [ -L "$worktree/$name" ]; then
        echo "exists, left unchanged: $name"
    else
        ln -s "$main_checkout/$name" "$worktree/$name"
        echo "linked: $name -> $main_checkout/$name"
    fi
done

# Claude Code does not load rules through a symlink into the main checkout, so copy them.
# Re-run this script to refresh the copies after the main checkout's rules change.
mkdir -p "$worktree/.claude"
for name in rules agents; do
    cp -rT "$main_checkout/.claude/$name" "$worktree/.claude/$name"
    echo "copied: .claude/$name"
done
