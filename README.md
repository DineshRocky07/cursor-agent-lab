<p align="center">
  <img src="logo.svg" width="76" alt="Cursor Agent Lab logo">
</p>

<h1 align="center">Cursor Agent Lab</h1>

<p align="center">Explore browser automation with a practice email form and a local job application tracker.</p>

<p align="center">
  <a href="LEARNING.md">Learning guide</a> &nbsp; &middot; &nbsp;
  <a href="job-application-agent/README.md">Job agent setup</a> &nbsp; &middot; &nbsp;
  <a href="job-application-agent/AGENTS.md">Browser instructions</a>
</p>

## Choose a project

| Project | What you can do | Requirements |
| :--- | :--- | :--- |
| [Cursor demo](#cursor-demo) | Watch a pointer fill a practice email and save a draft. | Web browser |
| [Job Application Agent](#job-application-agent) | Record jobs, detect duplicates and track submission results. | Python 3.10+ |

Both exercises run locally. Neither sends an email or applies for a job.

## Cursor demo

1. Download or clone this repository and open [index.html](index.html) locally in a browser.
2. Select **Run email demo**. The pointer moves to **Message**, fills the field and clicks **Save practice draft**.
3. Look for **Practice draft saved in this tab.** Reload the page to clear the draft.

**Try a change.** Edit the message assigned to `body.value` in [demo.js](demo.js), reload the page and run the demo again. The script reads each control's position and moves the pointer overlay there. It only controls elements on the demo page.

## Job Application Agent

The [Python tracker](job-application-agent/tracker.py) stores application status in SQLite. Try the [offline walkthrough](job-application-agent/README.md#offline-walkthrough) with a fictional vacancy before using personal data.

For live applications, open the [job agent folder](job-application-agent/) in Codex with browser control enabled. Follow the [setup guide](job-application-agent/README.md) to prepare a profile, review a shortlist and authorize specific submissions. The tracker has no background scheduler.

> **Privacy** — Keep your résumé, profile and application history in the ignored `job-application-agent/private/` folder. Never commit credentials or personal documents.

## Design exercises

The following sketches describe possible extensions. Expand a topic to explore the design, then use the [learning guide](LEARNING.md) to build one piece at a time.

<details>
<summary><strong>Task coordination and permissions</strong></summary>

A coordinator checks each proposed action against the task's permissions and step limit. A verifier reads the result before another action starts.

```mermaid
flowchart TD
    Task[User request] --> Coordinator
    Coordinator --> Planner
    Planner --> Check{Action allowed?}
    Check -->|No| Pause[Ask the user]
    Check -->|Yes| Worker[Browser, desktop or mail worker]
    Worker --> Verify{Result verified?}
    Verify -->|Yes| Done[Record receipt]
    Verify -->|No| Pause
```

</details>

<details>
<summary><strong>Local and hosted models</strong></summary>

Start with one local model and separate instructions for each role. In a hosted workflow, review what data may leave the device. Keep provider keys in the local backend and validate each response.

```mermaid
flowchart TD
    Notes[Local notes] --> Local[Summarize with Ollama]
    Local --> Preview[Review the summary before sharing]
    Preview --> Write[Draft with the OpenAI API]
    Write --> Review[Review with Gemini]
    Review --> Validate[Check recipient and required fields]
    Validate --> Draft[Create a Gmail draft]
    Draft --> Confirm[User reviews the draft]
    Confirm -->|Approved| Send[Send and record the message ID]
```

[Ollama chat API](https://docs.ollama.com/api/chat), [OpenAI function calling](https://developers.openai.com/api/docs/guides/function-calling), [Gemini function calling](https://ai.google.dev/gemini-api/docs/function-calling).

</details>

<details>
<summary><strong>Browser and desktop control</strong></summary>

Use named browser controls with Playwright. For desktop actions, check the active window and display scaling before each click. Keep a stop button available and put sign-in under user control.

```mermaid
flowchart TD
    Observe[Read the current view] --> Decide{Task complete?}
    Decide -->|Yes| Finish[Verify and stop]
    Decide -->|No| Check{Action within scope?}
    Check -->|Yes| Act[Click or type once]
    Check -->|No| Pause[Ask the user]
    Act --> Observe
```

</details>

<details>
<summary><strong>Email drafts and delivery</strong></summary>

Use a fake mail service first. Test that a timeout pauses the task and that a repeated action cannot send the same draft twice.

```mermaid
sequenceDiagram
 participant U as User
 participant W as Mail worker
 participant G as Gmail
 U->>W: Recipient and message
 W->>G: Create draft with authorized account
 G-->>W: Draft ID
 W-->>U: Preview recipient and text
 U->>W: Send this draft
 W->>G: Send draft ID
 G-->>W: Sent message ID
```

</details>

<details>
<summary><strong>Planning, writing and review</strong></summary>

Start with functions for each role. Pass a task ID, input, expected result and status between them. Limit revisions and let only one worker control a browser tab at a time.

```mermaid
flowchart TD
 Request --> Planner
 Planner --> Writer
 Writer --> Reviewer
 Reviewer -->|Revise| Writer
 Reviewer -->|Ready| Coordinator
 Coordinator -->|Authorized action| Executor
 Executor --> Receipt
```

</details>

## Suggested milestones

| Area | First check |
| :--- | :--- |
| Browser | Run the demo with Playwright and verify the saved status. |
| Email | Create a draft addressed to yourself and inspect it before enabling delivery. |
| Desktop | Type a sentence into a blank test editor and verify the result. |
| Recovery | Simulate a timeout and check the previous outcome before retrying. |
| Scheduling | Queue a daily draft and record whether it finished or failed. |

## Further reading

- [OpenAI computer use and local drivers](https://developers.openai.com/api/docs/guides/tools-computer-use)
- [Playwright for Python](https://playwright.dev/python/docs/library)
- [Gmail Python quickstart](https://developers.google.com/workspace/gmail/api/quickstart/python)
- [Create and send Gmail drafts](https://developers.google.com/workspace/gmail/api/guides/drafts)
