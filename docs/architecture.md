# Architecture

The system answers one question. Given a notebook, a first day and a window length, which open items need attention?

## Read path

`cli.py` parses flags and chooses the local date once. `notebook.py` handles filesystem access and passes text plus a relative path to `markdown.py`. The parser returns items and diagnostics. Only a clean notebook reaches `model.make_review`. The resulting immutable review feeds the text, JSON and HTML views.

| Boundary | Decision | Consequence |
| --- | --- | --- |
| Storage | Plain UTF-8 files with a small checklist dialect | Any editor works. Unsupported Markdown needs explicit documentation. |
| Time | Pass a calendar date into the domain function | Week boundaries are reproducible without mocking the clock. |
| Validation | Collect syntax errors before rendering | A bad task blocks a report instead of silently disappearing from a deadline list. |
| Identity | Relative path plus one-based line | No tracking database. References are valid only for this snapshot. |
| Rendering | One frozen review, three adapters | A formatter cannot change task membership or ordering. |
| Writes | Only initialize a new directory | No implicit migrations, edits, or conflict resolution. |

## Limits worth keeping visible

Reading is linear in input bytes. Sorting takes O(n log n) time for n open tasks. Memory grows with the largest input file, all open tasks and diagnostics, plus the rendered output. A review sees files as they are read. It does not lock the folder or provide an atomic snapshot across concurrent edits.

The walker expects a trusted, stable local directory. It skips links it encounters, but does not isolate malicious filesystem changes, hard links, mount points, or links in parent paths. Avoid pointing it at broad directories. See [privacy and reporting](../SECURITY.md).

## Changing the design

Use a failing example at the lowest relevant boundary. Calendar changes belong in the model and need boundary tests. Changes to the dialect need parser examples and diagnostic tests. Preserve JSON v1 consumers when extending output. Breaking changes require a new version and a migration note.

Before adding an index, compare scan and rendering times with the [synthetic review benchmark](benchmark.md). Before adding automatic writes, specify recovery after interruption and conflicting edits. Neither complexity is needed to review a small folder.
