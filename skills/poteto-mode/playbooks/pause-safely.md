### Pause safely

**You own a clean stop. Leave a checkpoint a cold-start agent can resume from.** Run it when the user asks for a pause or is about to turn the computer off, or when a usage limit is about to stop you. Nothing else pauses the work, not even the user going offline.

1. Finish the current atomic step or back out of it. Start nothing new, end the subagents and loops that you started, and take back every pending merge armed or queued by this work's agents, on any PR, and any other on its own PRs unless you know that a person set it up. The user's name is no proof, because agents use it too.
2. Take no irreversible action to pause. No PR and no push unless you already had one out, and no push to a branch with a pending merge.
3. Make the work durable. Commit uncommitted edits as one clear `wip:` commit on the current branch so nothing is lost. If the tree is broken, say so in the commit body in one line.
4. Write the resume note to `.audit/resume.md` in the worktree that holds the work, and leave it out of everything you push. Capture intent, progress and what's verified with its output, current state, each merge taken back or still pending and who set it up, next steps, key files, and gotchas. Point at a show-me-your-work trail or an Autonomous run's `loop/` folder instead of duplicating it.

**Reply:** where you are in the loop, what's on disk versus still in your head (paths, no diff dumps), the commits you made and whether the tree is clean, each merge as in the note, and the first action on resume. This is a pause, not a final report. The user decides when the work goes on, so do not schedule your own return.
