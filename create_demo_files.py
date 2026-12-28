"""Create a demo_folder with empty sample files for testing the organizer."""

from pathlib import Path

NAMES = ["photo.jpg", "logo.png", "resume.pdf", "notes.txt", "movie.mp4",
         "song.mp3", "backup.zip", "unknown.xyz"]

folder = Path(__file__).parent / "demo_folder"
folder.mkdir(exist_ok=True)
for name in NAMES:
    (folder / name).touch()
print(f"Created {len(NAMES)} files in: {folder}")
