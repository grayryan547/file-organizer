# file-organizer

A command-line tool that sorts a messy folder into subfolders by file type. Written in Python with no extra packages.

```
$ python organizer.py ~/Downloads
beach.jpg -> Images/beach.jpg
budget.xlsx -> Spreadsheets/budget.xlsx
resume.pdf -> Documents/resume.pdf
song.mp3 -> Audio/song.mp3
Moved 4 file(s)
```

## Use it

You need Python 3.

| Command | What it does |
| --- | --- |
| `python organizer.py FOLDER --dry-run` | Shows what would move, without moving anything |
| `python organizer.py FOLDER` | Sorts the files |
| `python organizer.py FOLDER --undo` | Puts the files from the last run back |

## Safety

- Files are never overwritten. If `cat.png` already exists, the new one becomes `cat (1).png`.
- Folders, hidden files and shortcuts are left alone.
- The list of moves is saved before anything moves, so a run that gets interrupted can still be undone.

To change which types go where, edit `CATEGORIES` at the top of `organizer.py`.

## Tests

```
python -m unittest
```

## Ideas for later

- Sort by date as well as by type
- Read the categories from a settings file
