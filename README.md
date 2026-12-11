# commit-confessional

> Your git history, but it judges you.

Point it at any git repo and it reads your commit log, then tells you what it found about your habits: lazy messages, 3am commits, Friday-afternoon bravery, and more. Zero dependencies, just Python and `git`.

## Demo

```text
====================================================
  COMMIT CONFESSIONAL
====================================================
  10 commits examined. Avg message length: 10 chars.

  1. Your most common commit message is "fix" (3 times). Poetry.
  2. 5 commits (50%) have messages like "fix" or "wip". Future-you has questions.
  3. 2 commits landed between midnight and 5am. Nothing good happens at 3am. Your diffs prove it.
  4. 40% of your commits are on weekends. Touch grass. Please.
  5. 1 commit after 4pm on a Friday. Bold of you to assume nothing breaks over the weekend.
  6. 1 revert. Ctrl+Z, but make it public.
  7. 1 commit showing signs of desperation, like "ugh why is this broken". We heard you.
  8. 1 commit message written IN ALL CAPS.

  Go in peace, and write better commit messages.
```

## Quick start (beginner friendly)

You need two things installed first: [Python](https://www.python.org/downloads/) (tick "Add Python to PATH" during setup) and [Git](https://git-scm.com/downloads).

**Option 1: one command (easiest)**

```bash
pip install git+https://github.com/sydlegend10-max/commit-confessional.git
```

Then open any git project folder and run:

```bash
confess
```

**Option 2: no install, just download**

1. Click the green **Code** button at the top of this page, then **Download ZIP**.
2. Unzip it.
3. Open a terminal inside any git project and run:

```bash
python path/to/commit-confessional/confess.py .
```

(On Windows, use `py` instead of `python` if `python` isn't recognized.)

**Option 3: clone it**

```bash
git clone https://github.com/sydlegend10-max/commit-confessional.git
cd commit-confessional
pip install .
```

If `confess` says "not recognized" after installing, close and reopen your terminal.

## Usage

```bash
confess                         # judge the repo in the current directory
confess ~/code/my-project       # judge another repo
confess --author "Jane"         # judge one person (be careful)
confess --since "6 months ago"  # only recent sins
confess --nice                  # gentle mode, no roasting
```

## What it checks

- Most repeated commit message
- Lazy messages (`fix`, `wip`, `update`, `asdf`...)
- Midnight-to-5am commits
- Weekend commits
- Friday after 4pm commits
- Reverts
- Desperation (`ugh`, `wtf`, `please work`...)
- ALL CAPS commit messages

Times use the author's own timezone as recorded by git.

## Development

```bash
pip install pytest
pytest
```

## Ideas for contributions

- More confessions (add yours in `confessions()`)
- `--json` output
- Team leaderboard mode
- Shareable image output

## License

MIT
