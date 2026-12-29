# Publishing a reviewed change

This repository supports draft pull requests from a worker that has access to
the GitHub connector but no local Git credentials. Manual contributors can use
the ordinary [pull request process](../CONTRIBUTING.md).

## Prepare the proposal

1. Start at the current tip of `main`. Stage one focused change. Follow the
   [local checks](../CONTRIBUTING.md), inspect the complete staged diff, and
   run `python tools/check_public.py` **before** uploading any bytes. Treat
   unreferenced Git objects as public.
2. Record the base commit with `git rev-parse HEAD`, the base tree with
   `git rev-parse 'HEAD^{tree}'` and the proposed tree with `git write-tree`.
   Use `git diff --cached --raw --no-abbrev` to identify the changed blobs.
3. Use the GitHub connector to create those blobs from the staged bytes. Check
   each returned ID. Create a tree on the base tree with exactly those paths,
   mode `100644` and type `blob`. Stop if its ID differs from the proposed tree.
4. Create one branch at the **base commit** named
   `propose/<40-character-proposed-tree-id>/<descriptive-slug>`. Use a
   6–72 character slug of lowercase words or digits separated by single
   hyphens. It becomes the commit subject. Never include private identifiers.

## Verify and request review

The [publisher](../.github/workflows/publish.yml) handles branch creation by
the repository owner. It checks out protected main, builds the proposed Git
index without checking out or executing the proposal, and runs the trusted
public index guard. Only this job gets repository content write permission.
It sets GitHub's no-reply address for both author and committer, checks the
result, then advances only that request branch without force.

The publisher accepts 1–12 additions or edits to ordinary files up to 1 MiB
each. Supported paths are README.md, Python files directly under me/ and
tests/ except the guard and publisher tests, Markdown directly under docs/,
and Markdown under examples/household/. Use manual review for deletions,
policy, workflows, scripts, dependencies and other paths.

Wait for the request branch to advance. Fetch the new commit and confirm its
only parent is the base and its tree exactly matches the tested tree. Then
open a draft PR from that branch to main as the signed-in owner. The normal
read-only CI checks run on the PR. Only a maintainer decides whether to merge.

If a response is lost, first check the branch and search for its PR. Reuse
existing work. If the branch is still at the base, inspect the Actions run.
Retry a transient failure only while main and the request branch still match
the original base. If main has moved, reapply and test against the new base.
Never force an update or publish an unverified commit.
