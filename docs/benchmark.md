# Where review time goes

Does splitting the same checklist across more files slow down a review? In two
runs, loading 1,000 files took more than twice as long as loading 10. With
10 files, rendering JSON cost more than loading the entire notebook. For a
slow JSON export, time the renderer before considering a notebook index.

## Baseline

Each layout holds the same 312,000 bytes and 10,000 open tasks. There are
2,000 tasks per group and another 2,000 due after the window. The table shows
the range of two runs, rounded to whole milliseconds. Each run reports the
median of nine calls after one warm-up per stage.

| Files | Load and parse | Sort and group | Text | HTML | JSON |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 43–45 | 3–4 | 4–5 | 9–10 | 68–80 |
| 1,000 | 104–126 | 4 | 4–5 | 8–9 | 69–83 |

Measured on Linux x86-64 with CPython 3.12.16 and a memory-backed temporary
directory (tmpfs) at commit `2dc13d4`. Each renderer receives the same review.
Only one renderer runs in a normal invocation. Timings exclude interpreter
startup, fixture creation and writing the report to a terminal or file.
Cold storage, longer titles and different date distributions can change the
result. Use these numbers for comparison on the same machine, not as CI limits.

## Reproduce

Run from the repository root with Python 3.11 or newer in a POSIX shell.
The example creates and removes its own temporary notebooks. It checks
the task counts, a dated follow-up and the exclusion of future work so a
missing group cannot silently make a run look faster.

```sh
python3 - <<'PY'
from datetime import date
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from me.html import render_html
from me.model import make_review
from me.notebook import load
from me.render import render_json, render_text

rows = (
    "- [ ] Return book @due(2030-04-14)\n",
    "- [ ] Call shop @waiting @due(2030-04-15)\n",
    "- [ ] Await reply @waiting\n",
    "- [ ] Sort tools\n",
    "- [ ] Plant beans @due(2030-05-01)\n",
)
block = "".join(rows).encode()


def measure(action):
    result = action()  # Warm up and retain one result for the next stage.
    samples = []
    for _ in range(9):
        start = perf_counter()
        action()
        samples.append((perf_counter() - start) * 1000)
    print(f"{median(samples):8.2f}", end="")
    return result


def benchmark(files):
    with TemporaryDirectory() as folder:
        root = Path(folder)
        data = block * (2000 // files)
        for index in range(files):
            (root / f"list-{index:04}.md").write_bytes(data)
        print(f"{files:5} {files * len(data):7}", end="")
        notes = measure(lambda: load(root))
        assert not notes.problems and notes.files == files and len(notes.items) == 10000
        review = measure(lambda: make_review(notes.items, date(2030, 4, 15), 7))
        groups = (review.overdue, review.upcoming, review.waiting, review.undated)
        assert all(len(group) == 2000 for group in groups)
        for render in (render_text, render_html, render_json):
            output = measure(lambda render=render: render(review))
            assert output.count("Call shop") == 2000 and "Plant beans" not in output
        print()


print("files   bytes    load   group    text    HTML    JSON")
for count in (10, 1000):
    benchmark(count)
PY
```
