# LinuxBox engineering and Git rules

Read this file before preparing a commit, push or pull request. It applies to this repository, including examples, setup scripts and documentation. Review it whenever tooling, supported environments, release steps or recurring review issues change. Update the commands, tests and PR template together when the workflow changes.

## 1. Scope and ownership

- Check `git status --short --branch`, `git remote -v` and the current branch before starting. Keep other people's edits intact. Stage explicit paths and review every hunk.
- Use a short branch such as `feat/report-export` or `fix/timeout-status` for reviewable work. Respect the maintainer's requested workflow and repository protections.
- Split unrelated changes. A commit should be understandable, testable and reversible on its own. Keep implementation, relevant tests and user-facing documentation together.
- Respect local review requests. Keep changes local until authorized to publish. Verify the destination and visibility before pushing. Never force-push a shared branch or bypass a failed check to make a release.

## 2. Design and implementation

- Prefer the simplest implementation that meets a documented use case. Keep Windows launch, configuration validation, isolation, execution and reporting responsibilities separate. Document assumptions and explain unusual decisions near the relevant code.
- Preserve command names, exit codes, path handling and documented result fields. For a breaking change describe the old behavior, replacement, migration steps and rollback.
- Use explicit argument lists for subprocesses. Treat project configuration as untrusted input outside Bubblewrap. Validate types, bounds, paths and files before acting. Propagate errors with actionable messages and clean up on failure.
- Keep sessions unprivileged and offline. Restrict elevated operations to explicit installation actions. Keep Windows source and result directories outside writable sandbox mounts. Test new host write paths and review symlink, traversal and overwrite behavior.
- Never commit credentials, PINs, keys, personal configurations, local logs, generated reports, binaries or build caches. Use synthetic fixtures. Redact sensitive paths and data before sharing evidence.
- Use the standard library where practical. Explain dependency purpose, version constraints, licensing, maintenance and installation impact in the PR when adding dependencies.

## 3. Formatting

- Use UTF-8, a final newline and no trailing whitespace. Follow `.gitattributes` for LF and CRLF. Keep diffs focused and avoid unrelated formatting churn.
- Python follows PEP 8 with four spaces, descriptive snake_case names and focused functions. Prefer a 100-column limit. Use type hints for new public interfaces where they clarify the contract.
- Bash uses four-space blocks, quoted variable expansions, arrays for arguments and explicit failure handling. Windows batch scripts use `setlocal`, quoted paths and preserve child exit codes.
- Follow the surrounding C++ or Rust style. Use compiler warnings, clang-format or rustfmt where available. Keep sample programs runnable offline.
- Write Markdown with descriptive headings, relative links and language-tagged code blocks. Show the working directory, prerequisites, example input, expected output and recovery steps for new commands.

## 4. Verification before every commit

1. Run `.\Setup.cmd doctor` and `.\tests\run.cmd` for implementation changes. Add tests for the happy path and relevant errors. Include a reproducer for a bug fix. Exercise the changed language profile. Record skipped checks and reasons.
2. For isolation or launcher changes run `.\LinuxBox.cmd . check`. Verify a project path with spaces, a failed command, disposable writes and explicit export. Run `.\LinuxBox.cmd ..\KeyGuardian-hsm-bridge test` when the sibling project is available.
3. For documentation changes check links, commands, outputs and limitations. For setup changes record the tested Windows, WSL and Debian versions and whether a clean installation was tested.
4. Inspect `git diff` and `git status --short`. Stage intended files explicitly. Run `.\tests\precommit.cmd`, then review `git diff --cached` for correctness and private data. The script checks the index for whitespace and common unwanted files. It cannot detect every secret or replace human review.
5. Fix failures before committing. If a check is unavailable, state what remains unverified and why. Never claim a skipped test passed.

## 5. Commit messages

Use Conventional Commits. Choose `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `build`, `ci`, `chore` or `revert`. Add a focused scope when useful. Use an imperative summary of up to 72 characters without a final period. Separate the body with a blank line. Explain the reason, user impact, important tradeoffs and relevant verification. Reference real issues only. For breaking changes use `!` and a `BREAKING CHANGE:` footer with migration guidance.

```text
fix(export): reject symlinks in artifact paths

Keep exported files within the selected workspace. Check every path
component before copying a regular file into the new report directory.

Tested with a valid file, a parent traversal and a linked directory.
```

After committing verify `git show --stat -1` and `git status --short --branch`. After an authorized push verify the intended remote branch hash against the local commit.

## 6. Pull requests and review

Use the [PR template](.github/pull_request_template.md). Keep the title specific and the description self-contained. Include the problem, observable changes, important design choices, test commands and actual results, compatibility, security impact, known gaps and rollback. Include sanitized screenshots for visible UI changes. Link related issues where applicable.

Review the complete diff as a reader. Resolve review feedback, rerun affected checks and keep the description current. Follow the repository's approval and CI requirements. Prefer a revert of a published change over rewriting shared history. Document any follow-up work and owner when known.

## Protect sensitive information in public repositories

**Never commit or publish sensitive information, even temporarily.** Apply this rule to every branch, local commit, tag, commit message, pull request, issue, screenshot, CI log, release and attached artifact.

- Keep passwords, real PINs, API tokens, private keys, session cookies, connection strings and credential-bearing URLs outside the repository. Use a secret manager or private runtime configuration. Use obvious placeholders or synthetic, disposable test data in examples.
- Remove personal and customer information, private email addresses, identifying local paths, internal hostnames and confidential business data. Check the Git author and committer identities before committing. Use a verified GitHub noreply address when keeping email private.
- Before committing, inspect `git status --short`, stage explicit paths and review `git diff --cached --name-status` and `git diff --cached` in a private terminal. Inspect binary files and metadata separately. Check the proposed message too. Ignore rules and filename checks alone cannot detect embedded secrets.
- Before pushing, review every outgoing commit, including intermediate versions and messages. Run an approved local secret scanner with redacted output when available. Stop if any finding is unresolved. Never paste a suspected secret into a review or support request.
- If sensitive material is staged, unstage it and sanitize the change. If committed locally, stop the push and remove it from all affected unpublished commits. If published, privately alert the maintainer and immediately revoke or rotate exposed credentials. Coordinate cleanup of history, logs and artifacts. A later deletion leaves earlier commits accessible.
- Keep LinuxBox execution logs, exported artifacts and generated JSON and HTML reports local. Use sanitized excerpts for public examples. Review project configuration and command arguments for embedded credentials.
