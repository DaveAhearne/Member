# Member

An interactive flashcard app for the console, with decks, scheduled reviews,
CSV import and readable LaTeX mathematics.

## Requirements

- Python 3.11 or later

## Installation

From the project root:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

On Windows, activate the environment with `.venv\Scripts\activate`.

### Global installation

This puts the `member` command on your `PATH`, so you don't need to activate
anything. It needs `make` and runs from the project root:

```sh
make install
```

The app is installed into its own virtual environment in `~/.local/opt/member`,
with a link to it at `~/.local/bin/member`. Run `make install` again to update
after changing or pulling the code.

If you're warned that `~/.local/bin` is not on your `PATH`, add it (for Zsh, use
`~/.zshrc` instead):

```sh
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

To remove the app:

```sh
make uninstall
```

Your cards and review history are kept.

#### Using pipx instead

If you prefer [pipx](https://pipx.pypa.io), use it in place of `make`, not as
well as it, because both create `~/.local/bin/member`:

```sh
pipx ensurepath
pipx install .            # install
pipx install --force .    # update
pipx uninstall member     # remove
```

## Running

```sh
member
```

Cards and review history are stored in `~/.local/share/member/cards.db`
(`~` is your home directory), so you see the same cards wherever you run the
command from. To back them up, close the app and copy that file.

If you used an earlier version, which stored cards in `data/cards.db` inside the
project, copy them across before starting the app. Run this from the project
root; `-i` asks before replacing an existing database:

```sh
mkdir -p ~/.local/share/member
cp -i data/cards.db ~/.local/share/member/cards.db
```

## Usage

Choose from the main menu by pressing the option's number. Press Esc to cancel.
Below the menu, a reminder shows how many cards are due for review and which
decks they're in, including cards you haven't studied yet.

| Option        | Description                               |
| ------------- | ----------------------------------------- |
| Study a deck  | Review the cards that are due in a deck   |
| Add flashcard | Add a single card to a deck               |
| Import CSV    | Add many cards to a deck from a CSV file  |
| Browse a deck | Show every card in a deck                 |
| Create deck   | Create a new, empty deck                  |
| Exit          | Close the app                             |

A deck named `Default` is created for you.

### Studying

Due cards are shuffled each time you start studying. Each one shows its front. Press Enter to reveal the answer, then rate how
well you remembered it. The rating sets when the card is next due:

| Rating | Next review                                                |
| ------ | ---------------------------------------------------------- |
| Again  | 10 minutes                                                 |
| Hard   | 1 day, or 1.2 times the previous interval if that's longer |
| Good   | 3 days, or 2.5 times the previous interval if that's longer |
| Easy   | 7 days, or 3 times the previous interval if that's longer  |

## Importing from CSV

Create the deck first, then choose **Import CSV**, select the deck and enter the
path to the file.

### Format

Each row is one card, with exactly two columns: the front, then the back.

```csv
front,back
What is the capital of France?,Paris
"Name the primary colours of light.","Red, green and blue"
"What does ""HTTP"" stand for?",HyperText Transfer Protocol
"State Pythagoras' theorem.","For a right-angled triangle: $$a^2+b^2=c^2$$"
```

- Save the file as UTF-8.
- The `front,back` header row is optional.
- Put a field in double quotes if it contains a comma, a double quote or a line
  break. Write a double quote inside a quoted field as two (`""`).
- Both the front and the back must have some text.
- Blank rows are ignored.

If any row is invalid, nothing is imported and the app reports the line number.

Cards whose front and back both match a card already in the deck are skipped, so
you can safely import the same file again. A card with changed wording is added
as a new card, and the old one is kept.

## Mathematics

Card text can include LaTeX, which is converted to Unicode when displayed.

- `$...$` shows a formula within the text.
- `$$...$$` on a line of its own shows a centred formula. Within a sentence, it
  stays in the text.

For example, `$\frac{a+b}{2}$` is shown as `(a+b)/2`, and `$\sqrt{x^{n+1}}$` as
`√(x^(n+1))`. Formulas are written on one line, so fractions are not stacked.

## TODO

- [ ] **The app crashes with more than 9 decks.** Studying, adding, importing and
      browsing list the decks using `select_option` (`src/member/ui/menu.py`),
      which raises `ValueError` for more than 9 options. The deck list needs
      paging or another way to choose.
