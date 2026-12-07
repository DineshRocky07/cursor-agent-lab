# Build your own laptop agent

Start with a complete task you can verify. Ask your assistant to draft an email to yourself from a short note. Once that works, add a Windows exercise that opens Notepad and types a test sentence. Both exercises reuse the same coordinator and action log.

## 1. Learn the pieces in build order

| Concept | What to build | How you know it works |
|---|---|---|
| Model inference | Send one prompt to an Ollama model on your laptop | You receive the answer from the local API |
| Structured output | Ask for a draft with subject and body. Validate the response with a schema | Invalid output never reaches the mail tool |
| Tool calling | Define named actions such as `create_draft` and `read_editor_text`, each with typed arguments | The coordinator rejects an unknown action or missing argument |
| Coordinator | Route a task to a worker, track status, and decide what happens next | A failed worker produces a visible status and the task can resume |
| Browser controls | Use Playwright to click the practice demo's buttons by accessible name | The page displays the expected saved status |
| Windows controls | Use Windows UI Automation in a test window | Your code reads back the text it entered |
| Multi-agent roles | Add a writer and a reviewer behind one coordinator | A reviewer can request a revision within a fixed limit |
| Storage and recovery | Store task state and tool receipts in SQLite | Restart the app and recover a saved draft by ID |
| Scheduling and cancellation | Add a daily draft job and a stop button | One scheduled run creates one draft and stopping prevents the next action |

## 2. Run a local model

Install Ollama for Windows and pull a model that fits your laptop, such as `gemma3:4b`. Then try a call from PowerShell while Ollama is running.

```powershell
ollama pull gemma3:4b
$request = @{
  model = 'gemma3:4b'
  stream = $false
  messages = @(@{ role = 'user'; content = 'Write a short subject for a test email.' })
} | ConvertTo-Json -Depth 5
$response = Invoke-RestMethod -Uri 'http://localhost:11434/api/chat' -Method Post -ContentType 'application/json' -Body $request
$response.message.content
```

Once you get a response, have your backend request structured JSON and validate it before passing it onward. Check the selected model's capabilities before using native tool calls or supplying images. You can start with a typed plan describing a single action. [Ollama chat API](https://docs.ollama.com/api/chat)

## 3. Build one master agent

```mermaid
flowchart TD
 User[Task window and stop button] --> Master[Master agent in your Python app]
 Master --> Planner[Planner chooses a short task plan]
 Planner --> Master
 Master --> Workers[Writer and reviewer]
 Workers --> Models[Ollama locally or OpenAI and Gemini APIs]
 Workers --> Master
 Master --> Validate[Validate tool arguments and user intent]
 Validate --> Desktop[Windows or browser worker]
 Validate --> Mail[Gmail worker]
 Desktop --> Verify[Check the result]
 Mail --> Verify
 Verify --> Store[SQLite task history]
 Store --> Master
```

Implement the master as a Python coordinator. A model can suggest a plan, and Python owns the task state and decides whether each step may run. Start with fixed routing for email and editor tasks. Add model-based routing when you can test which route it picks. Agents are roles, so the same local model can plan, write, and review. Swap in a hosted provider per role when the task allows sharing its input.

Give each task an ID, a goal, a current step, and a status. Record tool receipts separately from model messages. Use one executor for a shared browser tab or desktop window. Independent work such as summarizing two notes can run in parallel. Cap retries and review rounds, and check for cancellation before each new action.

## 4. Send mail using a local LLM

1. Give Ollama a note and ask for a subject and body. Take the destination from the recipient you entered in your app.
2. Test with a fake mail worker that saves the draft locally and returns a draft ID.
3. Enable the Gmail API and complete Google's OAuth flow for your account. Use the Gmail worker to call `users.drafts.create` and save the returned ID.
4. Show the final recipient, subject, and body. When you click **Send**, bind that approval to the reviewed draft. If the draft changed, show the updated version first.
5. Call `users.drafts.send` with the approved draft ID and record the message ID. If a network timeout leaves the result unknown, reconcile it with Gmail before attempting another send.

**Practice task:** create a draft to yourself with the subject “Agent Lab test.” Verify that the Gmail drafts folder contains it, then test sending from the approval screen. [Gmail Python quickstart](https://developers.google.com/workspace/gmail/api/quickstart/python), [Gmail draft and send guide](https://developers.google.com/workspace/gmail/api/guides/drafts)

## 5. Let the local model operate a laptop window

Your backend observes the selected window and gives the model a list of controls. The model can propose a named action and target. Your Windows worker checks the target against a fresh observation, performs the action, then reports what changed. Use Windows UI Automation for accessible desktop controls and Playwright for browser tabs.

1. Open an empty Notepad window and identify its editor with Windows UI Automation.
2. Add typed actions such as `write_editor_text` and `read_editor_text`, scoped to that window. Start by calling them directly from Python.
3. Ask the model to propose a call to write “Hello from my local agent.” Validate the input and make sure the selected window still matches before executing.
4. Read the editor text back and compare it with the expected sentence. Close the test window mid-task and confirm the agent pauses when the target disappears.
5. For apps whose controls need visual inspection, try a vision-capable model with a screenshot of the selected window. Treat coordinates as relative to the captured region, check display scaling, and capture again after each action. Keep page and window contents as task data.

To show the emoji cursor, display it in your preview at the action location. The worker sends the actual click or text input. Reuse the included demo to learn how the overlay moves. [Windows UI Automation](https://learn.microsoft.com/en-us/windows/win32/winauto/entry-uiauto-win32), [Playwright Python](https://playwright.dev/python/docs/library), [OpenAI computer-use guide](https://developers.openai.com/api/docs/guides/tools-computer-use)

## 6. Add the next capability when one task works

- **Files and documents.** Read a note from a test folder, generate a report, and verify the saved file.
- **Git and coding.** Use a sample repo to inspect a diff, propose a small edit, and verify it with tests.
- **Research.** Fetch approved public sources and attach links to claims in the resulting summary.
- **Connected apps.** Start with one narrow action per service, such as listing calendar events or creating a Gmail draft.
- **Progress and recovery.** Show the current step, support stop and resume, and store the operation's actual result.

These exercises describe future integrations. The included browser demo is the starting point.
