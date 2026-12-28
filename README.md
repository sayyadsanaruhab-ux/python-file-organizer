# File Organizer

This is the second project for my Python internship. It sorts the files in a
folder into smaller folders like Images, Documents, Videos, Audio and Archives.
Anything it does not know goes into Others.

## What it does

- Shows a preview first and asks before it moves anything
- Keeps both files if two have the same name (the second becomes `photo_1.jpg`)
- Can undo the last run
- Does not touch folders or hidden files

## Run it

You only need Python 3.8 or above. Try it on the demo folder first:

```
python create_demo_files.py
python organizer.py
```

When it asks for the folder path, type `demo_folder`.

To put the files back, run this and give the same folder:

```
python organizer.py --undo
```

## How it works

The program checks the end of each file name, like `.jpg` or `.pdf`, and looks
for it in a dictionary called `CATEGORIES`. That tells it which folder to use.
It also saves the moves in a small log file, and undo reads that file.

## Web page

`index.html` lets you try it in the browser. A web page cannot move files on
your computer, so it works on copies and gives you a ZIP file. It uses Pyodide
to run `organizer.py`.
