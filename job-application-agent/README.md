<p align="center">
  <img src="../logo.svg" width="76" alt="Cursor Agent Lab logo">
</p>

<h1 align="center">Job Application Agent</h1>

<p align="center">Track applications locally and use Codex to apply for selected jobs.</p>

<p align="center">
  <a href="../README.md">Cursor Agent Lab</a> &nbsp; &middot; &nbsp;
  <a href="#offline-walkthrough">Offline walkthrough</a> &nbsp; &middot; &nbsp;
  <a href="#set-up-your-personal-copy">Setup</a> &nbsp; &middot; &nbsp;
  <a href="#run-with-codex">Run with Codex</a>
</p>

## What it supports

| Step | Who handles it | What to check |
| :--- | :--- | :--- |
| Find jobs | Codex opens employer listings. | Location, degree, experience and closing date |
| Detect duplicates | Python compares titles, employers and URLs in SQLite. | Requisition IDs for similar openings |
| Draft answers | Codex uses your profile and reviewed PDF. | Work dates, salary and notice period |
| Submit | Codex fills approved forms in a connected browser. | Employer domain, answers and attached file |
| Confirm | You or Codex record the result. | An explicit receipt from the employer |

The tracker works offline. Browser tasks require an active Codex session and [browser instructions](AGENTS.md). The tracker cannot verify receipts on its own, monitor email or schedule unattended applications.

## Offline walkthrough

Use Python 3.10 or newer. No pip packages or API keys are needed. In PowerShell, start from the repository root.

```powershell
Set-Location job-application-agent
py -3 -m unittest discover -v
.\jobs.cmd list
.\jobs.cmd reserve "Example Labs" "AI Engineer" "https://example.org/jobs/123"
```

On other platforms replace `.\jobs.cmd` with `python3 tracker.py` and `py -3` with `python3`. Windows users can set `JOB_PYTHON` to the full path of a trusted Python executable. The launcher also checks the Windows Python launcher, Python on PATH and the installed Codex runtime.

Replace `1` with the ID printed by `reserve`. This example closes the fictional job without sending anything.

```powershell
.\jobs.cmd set 1 ready "Reviewed example only"
.\jobs.cmd set 1 skipped "Offline practice"
.\jobs.cmd list
```

Run the same `reserve` command again. It should report a duplicate and leave the existing record unchanged. The test suite uses an in-memory database, so running the tests never changes your history.

## Set up your personal copy

1. Run `.\jobs.cmd list` once to create the local private folder. Copy [profile.example.json](profile.example.json) to `private/profile.json` if you have no existing profile.
2. Fill in only facts you can verify. Use annual compensation in lakhs of INR for the LPA fields, an ISO date such as `2027-01-01` for salary review and a pair of day counts for a notice range. Leave unknown values as `null`.
3. Save your reviewed PDF as `private/resume.pdf`. In PowerShell, run `(Get-FileHash .\private\resume.pdf -Algorithm SHA256).Hash.ToLower()` and paste the result into the profile's `resume_sha256` field.
4. Run `.\jobs.cmd check`. This verifies that the PDF matches the stored fingerprint. Review the contents yourself each time you replace it. The check cannot verify your claims or tell whether the profile is complete.
5. Keep one working copy of `private/jobs.sqlite` for all real sessions. If moving from another copy, transfer the private folder securely with both trackers closed. A fresh clone starts with no application history.

The ignored private folder contains personal information in plain files. Git ignore rules do not encrypt files. Use a protected device, avoid shared folders and never paste credentials, private application links or sensitive answers into tracker notes.

## Run with Codex

Start with a shortlist.

> Follow AGENTS.md. Find five current AI or FDE jobs in India, verify them on employer pages and compare them with my profile. Record new matches and show me the IDs, direct links, gaps and draft answers. Do not submit.

After you review the results, use the actual IDs you selected.

> Apply only to jobs 2 and 4. Use the reviewed résumé and verified profile. Stop for missing answers. Record the employer's receipt or explain what remains unresolved.

## How to recover from a timeout

The tracker stores the latest state, note and UTC update time for each job. Use `.\jobs.cmd list` to inspect it before resuming.

| Status | Next step |
| :--- | :--- |
| `sending` or `unknown` | Check the employer's page or confirmation email. Do not resubmit. |
| `confirmed` or `prior` | Keep the receipt. Use `prior` for verified applications made before tracking began. |
| `failed` | Return to `ready` only after confirming the submission failed. |

<details>
<summary><strong>All application states and transitions</strong></summary>

```mermaid
stateDiagram-v2
    [*] --> reserved
    reserved --> prior
    reserved --> ready
    reserved --> skipped
    reserved --> blocked
    blocked --> ready
    blocked --> skipped
    ready --> blocked
    ready --> skipped
    ready --> sending
    sending --> confirmed
    sending --> unknown
    sending --> failed
    unknown --> confirmed
    unknown --> failed
    failed --> ready
```

</details>

## Review the implementation

- [tracker.py](tracker.py) implements URL cleanup, duplicate detection, state changes and the local PDF check.
- [test_tracker.py](test_tracker.py) covers duplicate titles and links, unsafe URLs, valid retries and uncertain submissions.
- [jobs.cmd](jobs.cmd) starts the tracker on Windows.
- [AGENTS.md](AGENTS.md) describes browser decisions and stop conditions.

[Back to Cursor Agent Lab](../README.md)
