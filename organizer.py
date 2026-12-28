"""Sort the files in a folder into subfolders by type."""

import argparse
import json
from pathlib import Path

CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".heic"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt"],
    "Spreadsheets": [".xls", ".xlsx", ".csv", ".ods"],
    "Presentations": [".ppt", ".pptx", ".odp"],
    "Audio": [".mp3", ".wav", ".flac", ".m4a", ".ogg"],
    "Video": [".mp4", ".mov", ".avi", ".mkv", ".webm"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Code": [".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c", ".json"],
}

# Remembers the last run, so it can be undone. Hidden files are never moved.
HISTORY_FILE = ".organizer-history.json"


def get_category(path):
    """Return the name of the folder a file belongs in."""
    for category, extensions in CATEGORIES.items():
        if path.suffix.lower() in extensions:
            return category
    return "Other"


def find_free_name(path, taken):
    """Add a number to the name if needed, so nothing is ever overwritten."""
    candidate = path
    number = 1
    while candidate.exists() or candidate in taken:
        candidate = path.with_name(f"{path.stem} ({number}){path.suffix}")
        number += 1
    return candidate


def plan_moves(folder):
    """Decide where each file should go, without moving anything."""
    moves = []
    taken = set()
    for path in sorted(folder.iterdir()):
        # Skip folders, shortcuts to other places, and hidden files
        if not path.is_file() or path.is_symlink() or path.name.startswith("."):
            continue
        # A file called "Images" would be in the way of the folder with that name
        if path.name in CATEGORIES or path.name == "Other":
            continue
        target = find_free_name(folder / get_category(path) / path.name, taken)
        taken.add(target)
        moves.append((path, target))
    return moves


def organize(folder):
    """Move the files and return the list of moves made."""
    moves = plan_moves(folder)
    if not moves:
        return moves  # Keeps the history of the last run that did something

    # Saved before moving, so a run that gets interrupted can still be undone
    history = [
        [str(source.relative_to(folder)), str(target.relative_to(folder))]
        for source, target in moves
    ]
    (folder / HISTORY_FILE).write_text(json.dumps(history), encoding="utf-8")

    for source, target in moves:
        target.parent.mkdir(exist_ok=True)
        source.rename(target)
    return moves


def undo(folder):
    """Put files from the last run back and return how many were restored."""
    history_path = folder / HISTORY_FILE
    if not history_path.exists():
        return 0

    restored = 0
    for source, target in json.loads(history_path.read_text(encoding="utf-8")):
        moved = folder / target
        if moved.exists():  # It may have been deleted or renamed since
            moved.rename(find_free_name(folder / source, set()))
            restored += 1
        if moved.parent.is_dir() and not any(moved.parent.iterdir()):
            moved.parent.rmdir()
    history_path.unlink()
    return restored


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="the folder to organize")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--dry-run", action="store_true", help="show what would move, then stop")
    group.add_argument("--undo", action="store_true", help="put files from the last run back")
    args = parser.parse_args()

    if not args.folder.is_dir():
        parser.error(f"{args.folder} is not a folder")

    if args.undo:
        print(f"Restored {undo(args.folder)} file(s)")
        return

    moves = plan_moves(args.folder) if args.dry_run else organize(args.folder)
    for source, target in moves:
        print(f"{source.name} -> {target.relative_to(args.folder)}")
    print(f"{'Would move' if args.dry_run else 'Moved'} {len(moves)} file(s)")


if __name__ == "__main__":
    main()
