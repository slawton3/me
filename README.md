# Me

[![CI](https://github.com/slawton3/me/actions/workflows/ci.yml/badge.svg)](https://github.com/slawton3/me/actions/workflows/ci.yml)

See what needs attention this week across a folder of Markdown notes. Me gathers open checkboxes, marks overdue work, and points you back to the exact file and line to edit.

A follow-up can be both blocked and due today. Give it a date and `@waiting`, and it stays on the calendar until you check it off.

```markdown
- [ ] Confirm the pavilion booking @waiting @due(2030-04-15)
```

## Try it in a minute

Use Python 3.11 or newer. The CLI runs offline with the standard library.

```sh
git clone https://github.com/slawton3/me.git
cd me
python3 -m me review examples/household --as-of 2030-04-15
```

The [sample notebook](examples/household) is fictional. The same command works with your own folder. Omit `--as-of` to start today.

```text
Review · 2030-04-15 through 2030-04-21

Overdue (1)
  2030-04-13  Return the borrowed folding chairs  (tasks.md:3)

Due in window (4)
  2030-04-15  [waiting] Confirm the pavilion booking  (tasks.md:5)
  2030-04-17  Pick up the library holds  (tasks.md:6)
  2030-04-19  Reconcile the fund with the receipt book  (finances.md:11)
  2030-04-21  Take the seedlings to the swap  (projects/garden.md:5)

Waiting (1)
  Ask the neighbors which dates work for the block party  (tasks.md:7)

Undated (1)
  Sort the tool drawer  (tasks.md:8)
```

## Start a private notebook

From the checkout, choose a new directory **outside Git and any shared folders**. These commands use a POSIX shell. Substitute a suitable local path on Windows.

```sh
python3 -m me init "$HOME/my-notes"
python3 -m me check "$HOME/my-notes"
python3 -m me review "$HOME/my-notes" --days 14
```

Open `tasks.md` in your editor. Put project checklists in subfolders. Use `[x]` to close a task. Run the review again whenever a date or status changes.

For a printable dashboard, write the output inside the private notebook and open it in your browser. The HTML contains task text and relative paths. Treat it like the original notes.

```sh
python3 -m me review "$HOME/my-notes" --format html > "$HOME/my-notes/week.html"
```

For scripts, use `--format json`. To install a standalone `me` command, run `python3 -m pip install .` in an activated virtual environment. Installation may download build tools.

Redirected HTML uses UTF-8 even when the terminal uses a different encoding. On Windows, use PowerShell 7.4 or later for byte-preserving redirection. Older PowerShell versions can re-encode the page.

```powershell
py -3 -m me review "$HOME\my-notes" --format html > "$HOME\my-notes\week.html"
```

## How it works

- **Read-only review.** The CLI walks the directory you specify. It skips hidden entries and symbolic links. Only `init` creates a notebook.
- **One calendar.** Text, JSON and HTML use the same inclusive date window. Invalid dates produce file and line diagnostics and stop the report.
- **Local by default.** No account, database, tracking, background process or model connection. The dashboard is a snapshot. Me does not send reminders.

[Task syntax and JSON](docs/format.md) · [Notebook recipes](docs/recipes.md) · [Architecture](docs/architecture.md) · [Roadmap](docs/roadmap.md) · [Contributing](CONTRIBUTING.md) · [Privacy](SECURITY.md) · [MIT license](LICENSE)
