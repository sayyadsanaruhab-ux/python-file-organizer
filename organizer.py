"""File Organizer Automation Tool.

Run:   python organizer.py
Undo:  python organizer.py --undo
"""

import json
import shutil
import sys
from pathlib import Path

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx",
                  ".ppt", ".pptx", ".csv", ".md"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".webm"},
    "Audio": {".mp3", ".wav", ".aac", ".flac", ".m4a"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
}
LOG_NAME = ".organizer_log.json"


def get_category(file_path):
    """Return the folder name for a file, based on its extension."""
    extension = file_path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category
    return "Others"


def get_free_path(target, taken=()):
    """Return a name that is not used: photo.jpg -> photo_1.jpg."""
    candidate = target
    number = 1
    while candidate.exists() or candidate in taken:
        candidate = target.with_name(f"{target.stem}_{number}{target.suffix}")
        number += 1
    return candidate


def plan_moves(folder):
    """Return a list of (old path, new path). Nothing is moved here."""
    moves = []
    taken = set()
    for item in sorted(folder.iterdir()):
        # Skip folders, shortcuts, hidden files and this program itself.
        if (not item.is_file() or item.is_symlink()
                or item.name.startswith(".")
                or item.resolve() == Path(__file__).resolve()):
            continue
        target = get_free_path(folder / get_category(item) / item.name, taken)
        taken.add(target)
        moves.append((item, target))
    return moves


def organize(folder, moves):
    """Move the files and save a log so that the moves can be undone."""
    done = []
    for source, target in moves:
        try:
            target.parent.mkdir(exist_ok=True)
            shutil.move(str(source), str(target))
            done.append([source.name, str(target.relative_to(folder))])
        except OSError as error:
            print(f"  Skipped {source.name}: {error}")
    if done:
        (folder / LOG_NAME).write_text(json.dumps(done, indent=2),
                                       encoding="utf-8")
    return len(done)


def undo(folder):
    """Move the files from the last run back to where they were."""
    log_file = folder / LOG_NAME
    if not log_file.exists():
        print("Nothing to undo in this folder.")
        return 0

    restored = 0
    failed = []
    for old_name, new_name in json.loads(log_file.read_text(encoding="utf-8")):
        current = folder / new_name
        if not current.exists():
            print(f"  Not found, skipped: {new_name}")
            continue
        try:
            shutil.move(str(current), str(get_free_path(folder / old_name)))
            restored += 1
        except OSError as error:
            print(f"  Could not restore {new_name}: {error}")
            failed.append([old_name, new_name])

    if failed:
        log_file.write_text(json.dumps(failed, indent=2), encoding="utf-8")
    else:
        log_file.unlink()
    for category in [*CATEGORIES, "Others"]:
        category_folder = folder / category
        if category_folder.is_dir() and not any(category_folder.iterdir()):
            category_folder.rmdir()
    return restored


def main():
    print("=== File Organizer ===")
    text = input("Enter the folder path: ").strip().strip("\"'")
    folder = Path(text).expanduser()
    if not text or not folder.is_dir():
        print("Error: that folder does not exist.")
        return

    if "--undo" in sys.argv:
        print(f"Restored {undo(folder)} file(s).")
        return

    moves = plan_moves(folder)
    if not moves:
        print("No files to organize.")
        return

    print("\nPreview:")
    for source, target in moves:
        print(f"  {source.name}  ->  {target.relative_to(folder)}")

    if input(f"\nMove {len(moves)} file(s)? (yes/no): ").strip().lower() \
            not in ("y", "yes"):
        print("Cancelled. No files were moved.")
        return

    print(f"\nDone. Organized {organize(folder, moves)} file(s).")
    print("To reverse this, run: python organizer.py --undo")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.")
    except OSError as error:
        print(f"Error: {error}")
