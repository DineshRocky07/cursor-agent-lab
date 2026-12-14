<img src="logo.svg" width="68" alt="Cursor Agent Lab logo">

# Cursor Agent Lab

## Two projects to explore

| Project | What you can try | Start here |
| --- | --- | --- |
| Cursor and email demo | Watch a pointer fill a sample form, save a draft and clear it on reload. Everything stays in the demo tab. | [Demo source](index.html) and [learning guide](LEARNING.md) |
| Job Application Agent | Track job applications locally and guide a browser-enabled Codex session through research, drafting, submission and receipt checks. | [Setup and usage guide](job-application-agent/README.md) and [browser instructions](job-application-agent/AGENTS.md) |

For a quick review, run the email demo, then try the [offline application walkthrough](job-application-agent/README.md#offline-walkthrough). Neither exercise contacts an employer.

## Cursor and email demo

Read the [concept-by-concept build guide](LEARNING.md) for the master agent, local Ollama setup, Gmail, and Windows exercises.

Open **index.html** in your browser and choose **Run email demo**. The pointing-hand emoji travels to a message field, the script fills it, and the hand moves to the save button. The draft lives in this tab until reload. No installation or account is required.

## How the demo works

`demo.js` measures each control, positions the emoji in browser coordinates and invokes the control. Change the emoji in `index.html` or edit the message in `demo.js`. The demo operates only its own page. The following diagrams describe future modules.

## High-level design

```mermaid
flowchart LR
 User --> UI[Task window and stop button] --> Coordinator
 Coordinator --> Planner --> Coordinator
 Coordinator --> Gate[Permissions and action budget]
 Gate --> Browser
 Gate --> Desktop
 Gate --> Gmail
 Browser --> Events
 Desktop --> Events
 Gmail --> Events
 Events --> UI
 Events --> Verifier --> Coordinator
```

## Build one feature at a time

### How local and hosted models work together

An agent is a role with instructions, input, and allowed tools. A model supplies reasoning for that role. You can run all roles on one local model and later assign different providers to individual roles. To use OpenAI models in your own app, integrate the OpenAI API. ChatGPT is the user-facing application.

```mermaid
flowchart TD
 Request[Draft an email from my notes] --> Manager[Python coordinator on laptop]
 Manager --> Local[Local model via Ollama summarizes notes]
 Local --> Preview[Select summary allowed to leave laptop]
 Preview --> Writer[OpenAI API writes email]
 Writer --> Review[Gemini API reviews wording]
 Review --> Manager
 Manager --> Validate[Check recipient and required fields]
 Validate --> Draft[Gmail worker creates draft]
 Draft --> Confirm[User reviews exact draft]
 Confirm --> Send[Gmail worker sends and records receipt]
```

For a local-only task, assign writer and reviewer to Ollama as well. Keep raw notes and screen captures on the laptop unless the task permits sending them to a hosted model. Put provider keys in the local backend. Give each provider adapter the same inputs (role, allowed facts, expected output) and validate its response before handing it to the next role.

**First end-to-end exercise.** Give the coordinator a short note and your own email address. Use fake provider responses first. Check that the draft preserves the note, that a reviewer timeout leaves the task paused, and that repeating the last step cannot send a second email. Then replace one fake at a time. For desktop tasks, use a single executor that checks the active window before each click and observes the result afterward. Every additional app needs its own tested workflow and permissions.

Provider references: [Ollama chat API](https://docs.ollama.com/api/chat), [OpenAI function calling](https://developers.openai.com/api/docs/guides/function-calling), [Gemini function calling](https://ai.google.dev/gemini-api/docs/function-calling).

| Stage | Architecture | First working milestone |
|---|---|---|
| Emoji cursor | Action target → viewport coordinates → pointer overlay | Run the included demo. Scroll the page and repeat. |
| Browser control | Task → Python Playwright worker → visible Chromium → page check | Open this local demo with Playwright, click Run email demo, and assert that the saved status appears. |
| Email | Form → Gmail OAuth → draft → review → send → message ID | Enable the Gmail API, authorize gmail.compose, create a draft addressed to yourself, and inspect it. Add sending as a separate command using the draft ID. |
| Desktop control | Window capture → model → proposed click or key → local driver → fresh capture | Start with a blank editor in a test desktop. Type one sentence and verify it. Map screenshot pixels to the captured window and account for display scaling. |
| Multi-agent tasks | Coordinator → planner → specialized worker → verifier | Let a writer prepare an email and a reviewer check it. Give one executor exclusive control of the active window. |
| Task history and recovery | Worker events → SQLite → timeline | Store task ID, status, action and provider receipt. On a send timeout, reconcile provider state before retrying. |
| Scheduling | Timer → task queue → coordinator | Queue a daily draft. Track pending, running, complete and failed tasks. |

### Browser and desktop control loop

```mermaid
flowchart LR
 Observe[Read page or capture window] --> Decide[Choose one action] --> Check[Check allowed window and task limits] --> Act[Click or type] --> Observe
 Decide --> Finish[Verify result and stop]
 Check --> Pause[Pause for user]
```

Use Playwright for named controls in a browser. For screenshot-driven tasks, the model receives the current view and proposes an action. Your local driver executes it and returns the next view. Give the user a stop button, limit steps and keep account sign-in under user control. Render the emoji on a preview layer so it cannot intercept clicks.

### Email delivery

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

### Multiple agents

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

Use ordinary functions for these roles first. Pass a task ID, input, expected result and status between them. Cap review rounds. A worker doing research or writing can run alongside another worker. Queue actions that share the same browser tab.

## Official walkthroughs

- [OpenAI computer use and local drivers](https://developers.openai.com/api/docs/guides/tools-computer-use)
- [Playwright for Python](https://playwright.dev/python/docs/library)
- [Gmail Python quickstart](https://developers.google.com/workspace/gmail/api/quickstart/python)
- [Create and send Gmail drafts](https://developers.google.com/workspace/gmail/api/guides/drafts)

Keep credentials outside Git. Use fake mail and desktop drivers while learning. Live integrations are roadmap items.

## First hands-on checkpoint

1. Open index.html and run the email demo. Write down which control receives text and which action saves the draft.
2. Open demo.js and find the text inserted into the field. Change one sentence, reload, and run the demo again.
3. Verify the saved draft contains your sentence. Reload once more and check whether the draft persists. Explain which part of the demo owns that state.
4. Follow [the learning guide](LEARNING.md) to design the next worker. Sketch its inputs, allowed action, and success check before connecting a service.
