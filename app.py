#!/usr/bin/env python3
"""
Git Large File Guard — prototype

Scans a repository for large files, reports files already tracked by Git,
updates .gitignore for eligible untracked files, and optionally stages/commits.

Usage:
    python app.py             # Dry run (safe preview)
    python app.py --apply     # Apply ignore rules and commit
    python app.py --apply --limit-mb 100
"""

import argparse
import subprocess
import sys
from pathlib import Path

MB = 1024 * 1024


def run_git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    """Run Git and return its result, with readable error handling."""
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
    )
    if check and result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(f"Git command failed: git {' '.join(args)}\n{message}")
    return result


def find_repo(script_dir: Path) -> Path:
    """Find the Git root containing this script."""
    result = run_git(script_dir, "rev-parse", "--show-toplevel", check=False)
    if result.returncode != 0:
        raise RuntimeError("This script must run inside an initialized Git repository.")
    return Path(result.stdout.strip()).resolve()


def get_tracked_files(repo: Path) -> set[str]:
    """Read tracked paths safely, including paths containing spaces."""
    result = run_git(repo, "ls-files", "-z")
    return {
        item.replace("\\", "/")
        for item in result.stdout.split("\0")
        if item
    }


def scan_large_files(repo: Path, limit_bytes: int) -> list[tuple[str, int]]:
    """Return repository-relative files above the size threshold."""
    found = []
    for path in repo.rglob("*"):
        relative = path.relative_to(repo)
        if ".git" in relative.parts or not path.is_file():
            continue
        try:
            size = path.stat().st_size
        except OSError as exc:
            print(f"Warning: can't inspect {relative}: {exc}")
            continue
        if size > limit_bytes:
            found.append((relative.as_posix(), size))
    return sorted(found, key=lambda item: item[0].lower())


def update_gitignore(repo: Path, entries: list[str]) -> list[str]:
    """Append missing entries to .gitignore and return the entries added."""
    ignore_file = repo / ".gitignore"
    existing = (
        ignore_file.read_text(encoding="utf-8").splitlines()
        if ignore_file.exists()
        else []
    )
    existing_set = set(existing)
    to_add = [entry for entry in entries if entry not in existing_set]

    if not to_add:
        return []

    with ignore_file.open("a", encoding="utf-8", newline="\n") as handle:
        if existing and not ignore_file.read_text(encoding="utf-8").endswith("\n"):
            handle.write("\n")
        for entry in to_add:
            handle.write(f"{entry}\n")
    return to_add


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Find large files, update .gitignore, and optionally commit."
    )
    parser.add_argument(
        "--limit-mb",
        type=float,
        default=50,
        help="File size threshold in MB (default: 50)",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write .gitignore, stage changes, and create a commit (default is preview only)",
    )
    parser.add_argument(
        "--no-commit",
        action="store_true",
        help="With --apply, update .gitignore and stage files but don't commit",
    )
    args = parser.parse_args()

    if args.limit_mb <= 0:
        parser.error("--limit-mb must be greater than zero")

    try:
        repo = find_repo(Path(__file__).resolve().parent)
        threshold = int(args.limit_mb * MB)
        tracked = get_tracked_files(repo)
        large_files = scan_large_files(repo, threshold)

        print(f"Repository: {repo}")
        print(f"Threshold:  {args.limit_mb:g} MB")
        print(f"Large files found: {len(large_files)}\n")

        tracked_large = []
        ignore_candidates = []

        for relative, size in large_files:
            display_size = size / MB
            if relative in tracked:
                tracked_large.append(relative)
                status = "ALREADY TRACKED — .gitignore won't untrack it"
            else:
                ignore_candidates.append(relative)
                status = "candidate for .gitignore"
            print(f"[{display_size:8.2f} MB] {relative} — {status}")

        if tracked_large:
            print("\nWarning: tracked files remain tracked even if added to .gitignore.")
            print("Remove them from Git's index separately if that's intended:")
            for relative in tracked_large:
                print(f"  git rm --cached -- {relative}")

        if not args.apply:
            print("\nDry run only; no files changed and no Git commit created.")
            print("Use --apply to update .gitignore and stage changes.")
            return 0

        added = update_gitignore(repo, ignore_candidates)
        if added:
            print("\nAdded to .gitignore:")
            for entry in added:
                print(f"  {entry}")
        else:
            print("\nNo new .gitignore entries needed.")

        status = run_git(repo, "status", "--short")
        print("\nGit status before staging:")
        print(status.stdout.strip() or "(clean)")

        confirmation = input("\nStage all eligible repository changes? [y/N]: ").strip().lower()
        if confirmation != "y":
            print("Cancelled before staging.")
            return 0

        run_git(repo, "add", ".")
        print("Changes staged.")

        if args.no_commit:
            print("Stopped after staging (--no-commit).")
            return 0

        commit_message = input("Commit message: ").strip()
        if not commit_message:
            print("Empty commit message; staged changes were kept, no commit created.")
            return 0

        run_git(repo, "commit", "-m", commit_message)
        print("Commit created successfully.")
        return 0

    except (RuntimeError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
