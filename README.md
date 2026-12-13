# flashcards
## Flashcard viewer

All flashcard sets live in `Flashcards_Sets/`, with one folder per class. Each set is a `.md` file
with its images sitting right beside it. A set can also be its own subfolder inside the class folder:

    Flashcards_Sets/
        HENVPaus/
            HENVPaus FlashCards.md
            p02_001.png
        Another Class/
            Lecture 1/
                cards.md
                diagram.png

**To add a set, drag it into its class folder** (or a new class folder) and push. The build finds it
on its own. Every class folder that contains a `.md` file becomes a tab at the top of the site.
Folders whose names start with `.` or `_` are ignored.
Each `**Question:**` line starts a card, and the lines under it are the answer.
Images on their own line (`![](p02_001.png)`) appear on the answer side of the card above them.
Put an image in the same folder as the `.md` file and reference it by its file name.
The site remembers the last class you opened on this device.

Build locally:

    python3 build.py      # writes _site/index.html; open it in a browser

Publishing with GitHub Pages: a workflow in `.github/workflows/pages.yml` builds and
deploys the site on every push to `main`. One-time setup: in the repo go to
Settings → Pages → Build and deployment → Source, and choose **GitHub Actions**.

To change cards, edit the `.md` file and push. The Pages workflow rebuilds the site, usually within a minute or two.

The **Answer first** checkbox (next to Shuffle) swaps the sides: the answer shows first and flipping reveals the question. It works with lectures, shuffle and marked-only.

Marks are stored per browser. The ☾ Dark / ☀ Light button switches the theme and remembers the choice; until you pick one, it follows your device setting.
