# Notebook format

Point Me at one trusted local directory. It reads UTF-8 Markdown files recursively, including `.MD` and files with a UTF-8 byte order mark. Paths in a review are relative to that directory and line numbers start at one. Dot-prefixed entries and symbolic links are skipped. A linked root or a directory without Markdown produces an error.

## Checklists

Use one line per task. Indentation is optional. Start with a dash, asterisk or plus, whitespace and a checkbox. A space inside the box means open. A lowercase or uppercase x means closed. Completed items are ignored, including their old metadata.

```markdown
- [ ] Drop off the library books @due(2030-07-16)
- [ ] Confirm the replacement is available @waiting @due(2030-07-17)
  * [ ] Pick a time
+ [x] Return the key
```

The two tags can appear in either order as separate words. Use each at most once. The prefixes `@due` and `@waiting` are reserved, including case variants. Dates are calendar days, with four digits for the year and two each for month and day. There are no time zones or times of day in a task.

This is a line reader for checklists. It skips fenced blocks opened with at least three backticks or tildes and closed with the same character at least as many times. It reports unclosed fences. It does not interpret inline Markdown, HTML comments, task dependencies, or arbitrary Markdown extensions. Lines outside the supported checkbox syntax are ignored. A typo such as `@du(…)` is ordinary text. Review the undated section for mistakes.

## Calendar

The default window runs from the local date through six days later. Pass `--as-of YYYY-MM-DD` to choose the first day and `--days N` for a positive number of calendar days. A one-day window includes only that day and any earlier overdue work, plus the two undated groups.

| Open task | Group |
| --- | --- |
| Due before the window | `overdue` |
| Due on either boundary or between them | `upcoming` |
| Due after the window | Omitted from this review |
| No date, tagged `@waiting` | `waiting` |
| No date, no tag | `undated` |

A dated task keeps its waiting flag and appears only in its calendar group. Within a group, order is by date, relative path and then line. Identical titles remain distinct. The `check` count includes future tasks outside the window.

## Summary

If `check` finds eight open tasks and the weekly review shows only seven, run the same review with `--format summary`.

```sh
python3 -m me review examples/household --as-of 2030-04-15 --format summary
```

```text
Review · 2030-04-15 through 2030-04-21
Overdue: 1
Due in window: 4
Waiting: 1
Undated: 1
After window: 1 (next due 2030-04-22)
```

The five counts add up to the open tasks in the notebook. The last row counts every task due after the final day, including dated follow-ups. With no later tasks it reads `After window: 0`.

Successful summary output omits titles and paths. It still reveals counts and dates. If validation fails, stdout is empty and stderr can include local paths.

## JSON v1

```sh
python3 -m me review examples/household --as-of 2030-04-15 --format json
```

The top-level object carries integer `version`, ISO date strings `as_of` and `through`, and four arrays named for the groups above. Empty groups are empty arrays. Every array member has the following shape. An undated task uses JSON `null` for `due`.

```json
{
  "title": "Confirm the pavilion booking",
  "source": "tasks.md",
  "line": 5,
  "due": "2030-04-15",
  "waiting": true
}
```

Ignore unknown keys. Reject unsupported versions. File and line locate a task in this snapshot and can change after an edit.

## Exit status

| Code | Meaning |
| --- | --- |
| 0 | Command succeeded, even if work is overdue |
| 1 | Invalid notebook content. Correct the reported lines and retry |
| 2 | Bad arguments, missing notebook, initialization conflict or I/O failure |

Diagnostics go to stderr. A validation failure suppresses the entire report. Shell redirection still truncates an existing destination before the command starts. To preserve a prior snapshot, redirect to a temporary file and replace the old file only on success.
