# Privacy and security

Use a private, trusted working directory for personal data. Keep it separate from the source checkout. The example files are fictional. Never include personal notes, account records, secrets, raw reports or private paths in issues, pull requests or test cases.

- The command reads eligible Markdown recursively. Inspect the folder before running it. Only use directories you control.
- Output includes task text and relative paths. File errors may include local paths. Terminal logs, redirects, backups and sync tools can make additional copies.
- HTML snapshots escape titles and paths. They contain inline styles and no scripts or remote resources. They are plaintext and can become stale.
- The CLI provides no encryption, access control, backup or synchronization. Choose storage appropriate for the sensitivity of the material.
- The public index check enforces a path allowlist and catches selected content patterns. It cannot identify every secret, real name or sensitive detail. CI runs after a push. Review locally first.

## Report a problem

For a vulnerability, use [private vulnerability reporting](https://github.com/slawton3/me/security/advisories/new). Include the affected version, a minimal synthetic reproduction, expected behavior and observed impact. Never send live credentials or real household data.
