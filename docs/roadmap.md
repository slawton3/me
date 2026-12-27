# First 90 days

The goal is a weekly review someone can rely on for a full quarter. Work in order of user impact. A reproducible defect can displace any feature. Revisit the sequence after each milestone and keep the next decision explicit.

## Days 1–30 · Make missed work easier to spot

- **Diagnose near-miss checkboxes.** Add an opt-in strict check for forms such as `- [ ]Call` and `- [ ] Call @du(2030-05-03)`. Include file, line and correction. Preserve ordinary prose, email addresses, code samples and the default dialect.
- **Explain missing tasks.** Let a user see how many items are beyond the window and the next date with work. Keep private titles out of summary-only output. Preserve the v1 JSON contract.
- **Verify review boundaries.** Exercise a small synthetic calendar across year changes, leap days and a one-day horizon. Assert that each eligible item occurs exactly once across the four groups.
- **Improve setup for Windows.** Test a clean installation and paths with spaces and Unicode. Document a working PowerShell flow that preserves UTF-8 HTML.

Exit test — a new user can tell whether an empty week means a clear calendar, a date outside the window, or an invalid task.

## Days 31–60 · Reduce weekly maintenance

- **Preview recurring tasks.** Write down how month-end, leap day, missed dates and completed tasks behave before adding syntax. Prototype a read-only forecast on fictional fixtures. Stop if occurrences cannot be explained from a source line.
- **Filter by project.** Compare a folder-scoped filter with simply reviewing the subfolder. Ship only if the filter solves a cross-folder workflow. Cover path traversal and overlapping names.
- **Preserve a good snapshot.** Offer an explicit export destination with failure-safe replacement. Verify that source files, symlink targets and an existing good review survive invalid input and simulated write failures.
- **Audit the HTML view.** Check keyboard order, zoom, long unbroken titles, print pagination, and screen-reader labels. Add focused tests for any regression found.

Exit test — repeat a Friday review twice on the same inputs, with identical results and unchanged source bytes.

## Days 61–90 · Make the interface dependable for other tools

- **Publish contract fixtures.** Document a minimal JSON consumer that rejects unknown versions and accepts extra fields. Test it on an empty notebook and a busy week.
- **Measure before optimizing.** Generate fictional notebooks in a temporary folder, record environment and input sizes, and compare scan time with rendering time. Optimize only a demonstrated bottleneck.
- **Test private handoffs.** Evaluate a count-only summary for sharing a plan without titles or paths. Add leakage tests before calling it safe for any defined use.
- **Rehearse a release.** Install the built wheel in a clean environment, inspect its contents, document any migration and verify the quick start. Package publication is a separate maintainer decision.

Exit test — a third party can install from a tagged source snapshot, use the documented JSON contract and reproduce the example without a network connection at runtime.
