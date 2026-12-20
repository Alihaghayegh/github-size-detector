'''
this python file scans all files in directory and subdirectory of it self and detects all files above 50mb and 100mb
for avoiding adding to git and adds its name to .gitignore
the file runs before every stage and commit and does detection and staging and commit
user gives commit message and does the things
'''

import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

KB = 1024
MB = 1024 ** 2
LIMIT_BYTES = 50 * MB

script_dir = Path(__file__).resolve().parent
gitignore_path = script_dir / ".gitignore"

if gitignore_path.exists():
    existing = gitignore_path.read_text(encoding="utf-8").splitlines()
else:
    existing = []

added_entries = []

for file_path in script_dir.rglob("*"):
    rel_path = file_path.relative_to(script_dir)

    if ".git" in rel_path.parts:
        continue
    if not file_path.is_file():
        continue

    bytes_size = file_path.stat().st_size

    if bytes_size > MB:
        print(f"file: {rel_path.as_posix()}, size: {bytes_size / MB:.2f} MB")
    elif bytes_size > KB:
        print(f"file: {rel_path.as_posix()}, size: {bytes_size / KB:.2f} KB")

    if bytes_size > LIMIT_BYTES:
        entry = rel_path.as_posix()
        if entry not in existing and entry not in added_entries:
            added_entries.append(entry)

if added_entries:
    needs_newline = gitignore_path.exists() and not gitignore_path.read_text(encoding="utf-8").endswith("\n")
    with gitignore_path.open("a", encoding="utf-8") as f:
        if needs_newline and existing:
            f.write("\n")
        for entry in added_entries:
            f.write(f"{entry}\n")
            print(f"Added to .gitignore: {entry}")

commit_msg = input("Commit message: ").strip()
if not commit_msg:
    print("No commit message given. Stopping.")
    sys.exit(0)

subprocess.run(["git", "add", "."], cwd=script_dir, check=True)
subprocess.run(["git", "commit", "-m", commit_msg], cwd=script_dir, check=True)

