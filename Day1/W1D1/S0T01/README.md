Git & GitHub Fundamentals

Today I set up my personal branch (`gokul-day-tasks`) so I can track and upload my daily progress without touching anyone else's work.

What Git and GitHub Actually Do -
- **Git** runs locally on my laptop. It acts like a save-point system for code—every time I finish a small piece of work, I can save a snapshot and go back to it later if something breaks. It works completely offline.

- **GitHub** is where we store those snapshots online. Since we are working as a pod, GitHub lets all of us upload our own branches, review each other's code, and combine everything safely.

Basic Terminal Commands -
- `pwd` – Shows the exact folder path I am currently inside.
- `ls` – Lists all files and folders inside my current directory.
- `touch <filename>` – Creates a brand-new empty file (e.g., `touch notes.md`).

Git Commands I'll Use Every Day -
- `git init` – Turns a normal local folder into a Git repository so Git starts tracking it.
- `git clone <url>` – Copies an online GitHub repository onto my laptop.
- `git status` – Quick check to see which files I created, changed, or staged.
- `git add <file>` – Picks the files I want to include in my next save point (`git add .` selects all changed files).
- `git commit -m "..."` – Saves a permanent snapshot with a short note explaining what I did.
- `git push` – Uploads my saved commits from my laptop up to GitHub.
- `git pull` – Downloads the latest updates from GitHub so my local folder stays current.
- `git merge <branch>` – Combines changes from one branch into another (like merging a feature branch into `main`).

How This Helps Our POS Project (RET-CP-08) - 
In our Point-of-Sale project, different teammates will build separate parts like billing, discounts, and receipts at the same time. Using separate branches means we won't accidentally overwrite each other's files, and we can test each feature properly before merging it into the main project.
