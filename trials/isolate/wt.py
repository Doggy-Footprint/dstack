"""wt.py : find where a run's work is. A run may work in a git worktree outside its clone.

target(P, base) -> the checkout to judge. Among the worktrees of P it prefers one that holds
loop/ or loop-log/, then one that is not a subagent's isolation worktree, then the one with
the most commits on base, then one that is not P. exported(P, base) covers a run that removed
its worktree and left its commits on a branch nobody has checked out."""
import os, subprocess, tempfile

def git(path, *a):
    return subprocess.run(["git", "-C", path, *a], capture_output=True, text=True).stdout.strip()

def worktrees(P):
    return [l[9:] for l in git(P, "worktree", "list", "--porcelain").splitlines() if l.startswith("worktree ") and os.path.isdir(l[9:])]

def ahead(path, base, ref="HEAD"):
    return int(git(path, "rev-list", "--count", f"{base}..{ref}") or 0)

def target(P, base):
    best = None
    for w in worktrees(P) or [P]:
        key = (os.path.isdir(f"{w}/loop") or os.path.isdir(f"{w}/loop-log"), "/.claude/worktrees/" not in w, ahead(w, base), os.path.realpath(w) != os.path.realpath(P))
        if best is None or key > best[0]:
            best = (key, w)
    return best[1]

def exported(P, base):
    """(ref, TemporaryDirectory) for the branch furthest ahead of base, or None."""
    refs = [(ahead(P, base, r), r) for r in git(P, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()]
    n, ref = max(refs, default=(0, None))
    if not n:
        return None
    tmp = tempfile.TemporaryDirectory()
    subprocess.run(f"git -C '{P}' archive '{ref}' | tar -x -C '{tmp.name}'", shell=True, check=True)
    return ref, tmp
