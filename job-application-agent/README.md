# Job Application Agent

This project pairs a local Python tracker with a set of [browser instructions for Codex](AGENTS.md). You can try the tracker offline with a fictional job. To research openings and fill applications, open this subfolder as a Codex project with browser control available.

## What it supports

| Step | How it works | What to verify |
| --- | --- | --- |
| Find openings | Codex checks employer pages for applied AI and forward deployed engineering jobs and compares requirements with your profile. | Check the location, degree, experience and closing date. Edit the role list and search instructions for other fields. |
| Avoid repeats | Python compares normalized company and title pairs, removes common tracking parameters from links and reserves each vacancy in SQLite. | A second posting with the same title may be a new requisition. Review the employer's job ID before proceeding. |
| Prepare answers | Codex uses your local profile and reviewed PDF to draft a short project example. | Check employment dates, the difference between internships and full-time work, and any required salary or notice period fields. |
| Submit | With your authorization, Codex uses the connected browser to fill the form, attach the PDF and submit once. | Check the employer domain and file name. Handle account sign-in and missing commitments when prompted. |
| Confirm | The operator records the form result in the tracker. A timeout stays unresolved until a receipt or explicit failure appears. | A spinning button or a completed upload does not prove receipt. |

The Python program works without network access. It cannot operate a browser, inspect a receipt or enforce what someone clicks. The browser procedure depends on Codex following the instructions during a session. There is no unattended scheduler, mailbox monitor or guaranteed job match.

## Offline walkthrough

Use Python 3.10 or newer. No pip packages or API keys are needed. In PowerShell, start from the repository root.

```powershell
Set-Location job-application-agent
py -3 -m unittest discover -v
.\jobs.cmd list
.\jobs.cmd reserve "Example Labs" "AI Engineer" "https://example.org/jobs/123"
```

On other platforms replace `.\jobs.cmd` with `python3 tracker.py` and `py -3` with `python3`. Windows users can set `JOB_PYTHON` to the full path of a trusted Python executable. The launcher also checks the Windows Python launcher, Python on PATH and the installed Codex runtime.

Use the ID printed by reserve in place of 1. This example closes the fictional job without sending anything.

```powershell
.\jobs.cmd set 1 ready "Reviewed example only"
.\jobs.cmd set 1 skipped "Offline practice"
.\jobs.cmd list
```

Try the reserve command again. It should report a duplicate and leave the existing record unchanged. The test suite uses an in-memory database, so running the tests never changes your history.

## Set up your personal copy

1. Run `.\jobs.cmd list` once to create the local private folder. Copy [profile.example.json](profile.example.json) to `private/profile.json` if you have no existing profile.
2. Fill in only facts you can verify. Use annual compensation in lakhs of INR for the LPA fields, an ISO date such as `2027-01-01` for salary review and a pair of day counts for a notice range. Leave unknown fields null.
3. Save your reviewed PDF as `private/resume.pdf`. In PowerShell, run `(Get-FileHash .\private\resume.pdf -Algorithm SHA256).Hash.ToLower()` and paste the result into the profile's `resume_sha256` field.
4. Run `.\jobs.cmd check`. This verifies that the PDF matches the stored fingerprint. Review the contents yourself each time you replace it. The check cannot verify your claims or tell whether the profile is complete.
5. Keep one working copy of `private/jobs.sqlite` for all real sessions. If moving from another copy, transfer the private folder securely with both trackers closed. A fresh clone starts with no application history.

The ignored private folder contains personal information in plain files. Git ignore rules do not encrypt files. Use a protected device, avoid shared folders and never paste credentials, private application links or sensitive answers into tracker notes.

## Run with Codex

Start with a shortlist.

> Follow AGENTS.md. Find five current AI or FDE jobs in India, verify them on employer pages and compare them with my profile. Record new matches and show me the IDs, direct links, gaps and draft answers. Do not submit.

After you review the results, use the actual IDs you selected.

> Apply only to jobs 2 and 4. Use the reviewed resume and verified profile. Stop for missing answers. Record the employer's receipt or explain what remains unresolved.

## How to recover from a timeout

The tracker stores the latest state, note and UTC update time for each job. Use `.\jobs.cmd list` to inspect it before resuming.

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

Use `prior` for a historical application with a verified receipt. If a browser closes after clicking Submit, leave the row in `sending` or mark it `unknown`. Check the original form or a confirmation email before changing it. Only a definite failure can return to review. The tracker intentionally blocks another submission from an unresolved state.

## Review the implementation

- [tracker.py](tracker.py) implements URL cleanup, duplicate detection, state changes and the local PDF check.
- [test_tracker.py](test_tracker.py) covers duplicate titles and links, unsafe URLs, valid retries and uncertain submissions.
- [jobs.cmd](jobs.cmd) starts the tracker on Windows.
- [AGENTS.md](AGENTS.md) describes browser decisions and stop conditions.

[Back to Cursor Agent Lab](../README.md)
