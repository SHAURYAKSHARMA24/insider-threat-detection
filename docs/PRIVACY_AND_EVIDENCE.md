# Publication privacy and evidence review

Current screenshots 01-03 were JPEG data with PNG filenames. They have been
re-encoded as PNG without adding metadata. Original files are retained in the
private audit workspace, outside the repository release. Images 01-05 are historical.
Images 06-08 are browser-rendered views of actual captured command/API output,
with paths replaced by placeholders; image 09 is the current isolated demo UI.

Regenerate the tests, synthetic rebuild and sanitised evidence using:

```powershell
python scripts/portfolio_evidence.py
```

The script uses `.tmp/portfolio-*`, checks repeatability and preserved demo database
hashes, and fails before replacing evidence if tests fail. To capture images too,
set `CAPTURE_PORTFOLIO=1`. Node and Playwright are optional prerequisites for capture;
`PLAYWRIGHT_MODULE` may point to an existing installation and `BROWSER_EXECUTABLE`
to an installed Chromium browser. Do not install or bundle a browser merely to run tests.

## Historical exposure remains

- `evidence/pytest_output.txt` in older commits: local user-directory path.
- Historical screenshots 07-08: local user-directory paths.
- Git author/committer metadata: personal email addresses.

Current cleanup does not remove these from existing public history. No history
rewrite, global Git-config change or remote operation was performed. Proposed
approach: accept the existing low-sensitivity exposure if acceptable; use a verified
GitHub noreply identity for future commits. If removal is essential, first inventory
remote branches/tags/forks and backups, then obtain explicit approval for a coordinated
history rewrite. Previously downloaded copies cannot be recalled. No credential
revocation was indicated by the scoped text scan, which is not a universal secret scan.
