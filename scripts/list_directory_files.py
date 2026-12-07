"""
This is a simple script that locates files by name or by type in the directory the script is in.
It also offers to copy all the filenames in one mumbo jumbo to your clipboard.

Note: it only works with files in the immediate directory. The current script is free from recursions
and oblivious to nested directories.

How to use:
1. Think of a directory that you'd like to know all their contents by name.
2. Paste this script as a file into that directory and go `list_directory_files.py`
3. The interactive guide-and-prompt will hopefully leave you and your clipboard happy.
"""

import os
import sys


def get_clipboard_tool():
    """Detect an available clipboard tool."""
    import shutil
    import subprocess

    # macOS
    if shutil.which("pbcopy"):
        def copy(text):
            subprocess.run(["pbcopy"], input=text.encode(), check=True)
        return "pbcopy", copy

    # wayland linux
    if shutil.which("wl-copy"):
        def copy(text):
            subprocess.run(["wl-copy"], input=text.encode(), check=True)
        return "wl-copy", copy

    # x11 linux
    if shutil.which("xclip"):
        def copy(text):
            subprocess.run(["xclip", "-selection", "clipboard"], input=text.encode(), check=True)
        return "xclip", copy

    # another x11 linux alternative
    if shutil.which("xsel"):
        def copy(text):
            subprocess.run(["xsel", "--clipboard", "--input"], input=text.encode(), check=True)
        return "xsel", copy

    # windows
    if shutil.which("clip"):
        def copy(text):
            subprocess.run(["clip"], input=text.encode(), check=True)
        return "clip", copy

    return None, None


def main() -> None:
    cwd = os.getcwd()
    print(f"Working directory: {cwd}\n")

    files = sorted(
        f for f in os.listdir(cwd)
        if os.path.isfile(os.path.join(cwd, f))
    )

    if not files:
        print("No files in this directory.")
        return

    for i, name in enumerate(files, start=1):
        print(f"{i:>4}. {name}")

    print(f"\nTotal: {len(files)} file(s)\n")

    answer = input("Copy filenames to clipboard? [y/N]: ").strip().lower()
    if answer not in ("y", "yes"):
        print("Done. Nothing copied.")
        return

    print("\nFormat:")
    print("[1] One per line")
    print("[2] Space-separated on a single line")
    print("[3] Comma-separated on a single line")
    fmt = input("Choose [1/2/3] (default 1): ").strip() or "1"

    if fmt == "2":
        text = " ".join(files)
    elif fmt == "3":
        text = ", ".join(files)
    else:
        text = "\n".join(files)

    tool_name, copy_fn = get_clipboard_tool()
    if copy_fn is None:
        print("\n✗ No clipboard tool found.")
        print("Please install one of: pbcopy (macOS), wl-copy / xclip / xsel (Linux), clip (Windows)")
        print("Now printing the text so you can copy manually instead.")
        print("Here's your file list:\n")
        print(text)
        return

    try:
        copy_fn(text)
        print(f"\n✓ Copied {len(files)} filename(s) to clipboard using '{tool_name}'.")
    except Exception as e:
        print(f"\n✗ Clipboard copy failed: {e}")
        print("Now printing the text so you can copy manually instead.")
        print("Here's your file list:\n")
        print(text)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nKeyboard interrupt detected. Exiting safely...")
        sys.exit(130)
