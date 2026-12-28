### Opening a PR

Run this when work that changes code is done. It needs no request.

**One PR serves one purpose.** Each feature, each restructuring and each fix of an older bug gets its own PR, also when one request or one run produced them, and when one builds on another. A change to what an open PR builds goes into that PR's branch.

Work from a git worktree off trunk. A PR that needs the code of another open PR takes that PR's branch as its base, and every other PR starts from trunk. When one branch holds several purposes, split it. Merged together, the PRs differ from the branch that was checked only in what you leave out on purpose, and each passes its tests on its own base. Check both. Rebase each PR into small, landable commits. Run `/deslop` from `cursor-team-kit` over the diff before commit.

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`. A decision log and its evidence files stay on the user's computer. No PR carries them, so the body says what a reviewer needs from them. A long table or output that the reviewer needs goes in a PR comment that the body links to.

Open PRs ready, through the run's PR tool with `draft: false`. Without one, use `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository. Opening a PR does not start a babysit.
