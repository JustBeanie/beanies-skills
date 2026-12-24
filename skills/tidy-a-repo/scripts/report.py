# SPDX-License-Identifier: MIT
"""Say what each local branch, worktree and stash of a repository holds. Reads only; never contacts the remote.

    python report.py [REPO] [--base BRANCH]
"""

import argparse
import subprocess
import sys


def git(repo, *args, ok=(0,)):
    done = subprocess.run(["git", "--no-optional-locks", "-C", repo, *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    if done.returncode not in ok:
        raise SystemExit(f"git {' '.join(args)}: {done.stderr.strip()}")
    return done.stdout if done.returncode == 0 else None


def find_base(repo):
    """The remote's default branch when Git knows it, else a local master or main."""
    head = git(repo, "symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD", ok=(0, 1, 128))
    for name in ((head or "").strip(), "origin/master", "origin/main", "master", "main"):
        if name and git(repo, "rev-parse", "-q", "--verify", f"{name}^{{commit}}", ok=(0, 1, 128)):
            return name
    raise SystemExit("no base branch found; name one with --base")


def verdict(repo, ref, base):
    """What `ref` has that the base does not."""
    if git(repo, "merge-base", "--is-ancestor", ref, base, ok=(0, 1)) is not None:
        return "merged"
    # Merging it would change nothing: its changes are already in the base, as after a squash or a rebase.
    tree = git(repo, "merge-tree", "--write-tree", base, ref, ok=(0, 1, 128, 129))
    if tree and tree.split()[0] == git(repo, "rev-parse", f"{base}^{{tree}}").strip():
        return "same changes as the base"
    count = git(repo, "rev-list", "--count", ref, "--not", base).strip()
    alone = git(repo, "rev-list", "--count", ref, "--not", base, "--remotes").strip()
    if alone == "0":
        return f"{count} own commits, on a remote"
    return f"{count} own commits, {alone} of them only here"


def worktrees(repo):
    rows = []
    for block in git(repo, "worktree", "list", "--porcelain").strip().split("\n\n"):
        row = dict((line.split(" ", 1) + [""])[:2] for line in block.splitlines() if line)
        rows.append(row)
    return rows


def dirty(path):
    done = subprocess.run(["git", "--no-optional-locks", "-C", path, "status", "--porcelain"], capture_output=True,
                          text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        return "folder missing or unreadable"
    lines = done.stdout.splitlines()
    return f"{len(lines)} uncommitted changes" if lines else "clean"


def report(repo, base=None):
    base = base or find_base(repo)
    trees = worktrees(repo)
    where = {row.get("branch", "").removeprefix("refs/heads/"): row["worktree"] for row in trees}
    lines = [f"base: {base}", "", "branches:"]
    for line in git(repo, "for-each-ref", "refs/heads", "--sort=-committerdate",
                    "--format=%(refname:short)%09%(objectname:short)%09%(committerdate:short)").splitlines():
        name, commit, date = line.split("\t")
        used = f"; in use by {where[name]}" if name in where else ""
        lines.append(f"  {name}  {commit}  {date}  {verdict(repo, 'refs/heads/' + name, base)}{used}")
    lines += ["", "worktrees:"]
    for row in trees:
        head = row.get("branch", "").removeprefix("refs/heads/")
        if "bare" in row:
            lines.append(f"  {row['worktree']}  bare")
            continue
        if not head:
            head = f"no branch, at {row['HEAD'][:9]}: {verdict(repo, row['HEAD'], base)}"
        extra = "; locked" if "locked" in row else ""
        lines.append(f"  {row['worktree']}  {head}  {dirty(row['worktree'])}{extra}")
    stashes = git(repo, "stash", "list", "--format=%gd  %h  %cs  %gs").splitlines()
    lines += ["", "stashes:"] + ([f"  {line}" for line in stashes] or ["  none"])
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo", nargs="?", default=".")
    parser.add_argument("--base", help="compare with this branch")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(report(args.repo, args.base))


if __name__ == "__main__":
    main()
