"""
This is a simple script that locates files in the directory the script is in by name and "deletes" the rest of them.
"Them" can be filtered out their common contained text or you can paste a list of filenames.

IMPORTANT: "Delete permanently" means PERMANENTLY. They do NOT turn up in the Recylcle Bin and there is NO Trash. Full stop.
Hence using the safety feature - `_deleted/` - is the preferred option. It's mean but it means it. 

How to use:
1. Think of a directory that you'd like to filter out a bunch of files in them.
2. Paste this script as a file into that directory and go `filter_and_delete_files.py`
3. There is a a safety feature that allows you to move to a mock _deleted/ folder in case
you'd like to do a review before actually deleting them.
4. And finally, the interactive guide-and-prompt will hopefully leave you and your directory happy.

And in case you are wondering, yes, filter_and_delete_files.py is always protected from deletion, regardless.
"""

import os
import shutil
import sys

PROTECTED = {os.path.basename(__file__)}
TRASH_DIR = "_deleted"

def get_action() -> str:
    """Ask whether to keep matches or delete matches."""
    print("What should happen to files that match your filter?")
    print("[1] Keep matches > delete everything else")
    print("[2] Delete matches > keep everything else")
    while True:
        choice = input("Choose action [1/2] (or type 'keep'/'delete'): ").strip().lower()
        if choice in ("1", "keep"):
            return "keep"
        if choice in ("2", "delete"):
            return "delete"
        print("✗ Invalid. Enter 1, 2, keep, or delete.")


def get_mode() -> str:
    valid = {"beginning", "contain", "end", "list"}
    while True:
        mode = input("Match mode (beginning / contain / end / list): ").strip().lower()
        if mode in valid:
            return mode
        print(f"✗ Invalid. Choose one of: {', '.join(sorted(valid))}")


def get_filter_string() -> str:
    """Single-line character sequence (for beginning/contain/end)."""
    while True:
        x = input("Plese input your filter string: ")
        if x:
            return x
        print("✗ Filter string cannot be empty.")


def get_name_list() -> set:
    """Read filenames until a blank line is entered."""
    print("\nPaste filenames (one per line, or all on one line).")
    print("Press Enter once (or twice), i.e. send a blank line when you're done.\n")

    names = set()
    while True:
        try:
            line = input()
        except EOFError:
            break

        if line.strip() == "":
            break

        for token in line.replace(",", " ").split():
            token = token.strip()
            if token:
                names.add(token)

    return names


def matches(filename: str, mode: str, x) -> bool:
    """
    True if filename matches the rule.
      beginning / contain / end → character-sequence matching against x (a string)
      list                      → exact membership in x (a set of names)
    """
    if mode == "beginning":
        return filename.startswith(x)
    if mode == "contain":
        return x in filename
    if mode == "end":
        return filename.endswith(x)
    if mode == "list":
        return filename in x
    return False


def confirm(prompt: str) -> bool:
    while True:
        ans = input(f"{prompt} [y/N]: ").strip().lower()
        if ans in ("y", "yes"):
            return True
        if ans in ("", "n", "no"):
            return False
        print("✗ Please answer y or n.")


def choose_safety() -> str:
    """Ask how to handle the files slated for deletion."""
    print("\nHow should deletion be handled?")
    print(f"[1] Move to {TRASH_DIR}/ (reversible)")
    print("[2] Delete permanently (CRITICAL: This script doesn't support Recyle Bin and Trash. There is NO return. Full stop.)")
    while True:
        choice = input("Choose [1/2]: ").strip().lower()
        if choice in ("1", "move", "trash"):
            return "move"
        if choice in ("2", "delete", "permanent"):
            return "delete"
        print("✗ Invalid. Please enter 1 or 2.")


def main() -> None:
    cwd = os.getcwd()
    print(f"Working directory: {cwd}")

    action = get_action()
    mode = get_mode()

    if mode == "list":
        names = get_name_list()
        if not names:
            print("No filenames provided. Nothing to do.")
            return
        x = names
    else:
        x = get_filter_string()

    entries = [e for e in os.listdir(cwd) if os.path.isfile(os.path.join(cwd, e))]

    if not entries:
        print("No files in this directory. Nothing to do.")
        return

    to_keep = []
    to_delete = []

    for f in entries:
        if f in PROTECTED:
            to_keep.append((f, "protected"))
            continue

        is_match = matches(f, mode, x)

        if action == "keep":
            if is_match:
                to_keep.append((f, "match"))
            else:
                to_delete.append((f, "no match"))
        else:
            if is_match:
                to_delete.append((f, "match"))
            else:
                to_keep.append((f, "no match"))

    print()
    print("=" * 60)
    print(f"Action: {action.upper()} matching files")
    if mode == "list":
        print(f"Mode: list ({len(x)} name(s))")
    else:
        print(f"Mode: {mode}")
        print(f"Filter: {x!r}")
    print("=" * 60)

    print(f"\n✓ KEEP ({len(to_keep)}):")
    for f, reason in to_keep:
        print(f"{f} [{reason}]")

    print(f"\n✗ DELETE ({len(to_delete)}):")
    for f, reason in to_delete:
        print(f"{f} [{reason}]")

    if not to_delete:
        print("\nNothing to delete. Exiting.")
        return

    print()
    if not confirm(f"Proceed with the {len(to_delete)} file(s) listed above?"):
        print("Aborted. No files were deleted.")
        return

    safety = choose_safety()

    if safety == "move":
        os.makedirs(TRASH_DIR, exist_ok=True)

    moved = deleted = failed = 0
    for f, _ in to_delete:
        src = os.path.join(cwd, f)
        try:
            if safety == "move":
                shutil.move(src, os.path.join(TRASH_DIR, f))
                moved += 1
            else:
                os.remove(src)
                deleted += 1
        except OSError as e:
            print(f"✗ Failed on {f}: {e}")
            failed += 1

    print()
    if safety == "move":
        print(f"Done. Moved {moved} file(s) to {TRASH_DIR}/.")
    else:
        print(f"Done. Permanently deleted {deleted} file(s).")
    if failed:
        print(f"Failed: {failed}.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nKeyboard interrupt detected. Exiting safely...")
        sys.exit(130)
