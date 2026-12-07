<img src="logo.svg" width="68" alt="Cursor Agent Lab logo">

# Cursor Agent Lab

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
