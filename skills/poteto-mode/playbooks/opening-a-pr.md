### Opening a PR

Run this when work that changes code is done in a repo of the user or their team. It needs no request.

**One PR serves one purpose.** Each feature, each restructuring and each fix of an older bug gets its own PR, also when one request or one run produced them, and when one builds on another. A change to what an open PR of the user builds goes into that PR's branch.

A PR that needs the code of another open PR takes that PR's branch as its base. One that needs several takes a branch that merges theirs, names them in its body, and moves to trunk once they have landed. Every other PR starts from trunk. When one branch holds several purposes, split it. Merged together, the PRs differ from the branch that was checked only in what you leave out on purpose, and each passes its tests on its own base. Check both. PRs that land together, such as the parts of one migration, say so in their bodies, and only the top one has to pass. Rebase each PR into small, landable commits. Run `/deslop` from `cursor-team-kit` over the diff before commit.

Title and body take the format that the repo sets, for example in its agent instruction file, its contributing guide or its PR template. The rest of this paragraph fills what it leaves open. Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`.

A decision log and its evidence files stay on the user's computer. No PR carries them, so the body says what a reviewer needs from them. A long table or output that the reviewer needs goes in a PR comment that the body links to.

Open PRs ready, through the run's PR tool with `draft: false`. Without one, use `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository. Opening a PR does not start a babysit.
