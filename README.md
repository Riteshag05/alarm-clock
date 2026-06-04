# 🕐 CLI Alarm Clock

A Python CLI alarm clock built as a 30-minute engineering challenge.

---

## Why I Built It This Way

Before writing any code, I used AI to think through requirements, surface hidden complexity, and make explicit design decisions. This README captures that thinking.

---

## Requirements I Defined

| Requirement | Decision |
|---|---|
| Multiple alarms | Yes — more realistic than single alarm |
| Labels on alarms | Yes — adds real-world utility with minimal complexity |
| Persistence across sessions | No — JSON file is the obvious next step, excluded to keep scope tight |
| Snooze | No — out of scope for 30 mins, clear extension point |
| External libraries | No — stdlib only, zero setup friction |

---

## The Hard Problems

An alarm clock sounds simple. It isn't. Here's what I found:

### 1. Concurrency
A naive single-loop approach blocks on `input()` — the app waits for user input and never checks the time.

**Solution:** Two threads.
- Main thread handles user input
- Background daemon thread checks every second if any alarm should fire

### 2. Race Condition
Both threads read and write the same `alarms` list. Without protection, one thread can modify the list while the other iterates it — silent corruption or crash.

**Solution:** `threading.Lock()` — acquired before every read/write on the shared alarms list.

### 3. Time Drift
`time.sleep(1)` doesn't sleep exactly 1 second. Over time it drifts and could skip a second entirely, potentially missing an alarm.

**Solution:** Match alarm time against current `HH:MM` string every second. As long as the checker runs at least once per minute, the alarm fires. Drift-safe.

### 4. Simultaneous Alarms
Two alarms set for the same minute — both should fire.

**Solution:** The checker iterates all alarms every second — both fire in the same loop iteration naturally. No special handling needed.

### 5. Terminal Output Collision
User is mid-typing when alarm fires — alarm text prints in the middle of their input.

**Known limitation:** Properly fixing this requires a TUI framework like `curses` to separate input and output areas. Accepted this tradeoff given scope. Called out explicitly rather than ignored.

---

## Architecture
alarm.py (single file)
│
├── Main Thread
│   └── input() loop → parse_command() → add/delete/list
│
└── Background Daemon Thread
└── every 1 second → check current time → fire matching alarms

**Why single file:** Right-sized for the problem. Splitting into modules would be premature structure with no real benefit at this scale.

**Why daemon thread:** Dies automatically when main thread exits. Without daemon=True, Ctrl+C wouldn't fully kill the app.

**Why re-numbered IDs:** Initially used stable IDs (gaps after delete). Reconsidered — for an alarm clock, users expect clean sequential numbering. Re-numbering after delete is the right UX call.

**Why fired flag instead of deleting:** Keeps session history visible. Deletion is explicit — only the user removes alarms via delete command.

---

## How to Run

```bash
python alarm.py
```

No dependencies. No pip install. Just Python 3.

---

## Commands
add HH:MM "label"    Set an alarm (label optional)
list                 Show all alarms
delete <id>          Remove an alarm by ID
help                 Show commands
exit                 Quit

---

## Example Session
Type a command: add 07:30 "Morning standup"
✅ Alarm set for 07:30 — "Morning standup"
Type a command: add 08:00
✅ Alarm set for 08:00
Type a command: list
⏰ Active alarms:
[1] 07:30 — Morning standup
[2] 08:00 — No label
Type a command: delete 1
🗑️  Alarm 1 (07:30) removed
Type a command: list
⏰ Active alarms:
[1] 08:00 — No label
🔔 ALARM! [1] 08:00 — No label

---

## Extension Points

- **Persistence** — save/load alarms from a JSON file on start/exit
- **Snooze** — snooze <minutes> re-adds a fired alarm N minutes ahead
- **Repeat alarms** — daily flag for recurring alarms
- **Sound** — winsound (Windows) or afplay (Mac) for audio
- **TUI** — curses library to fix the output collision problem

---

## What I Deliberately Left Out

> "Scope decisions are engineering decisions."

| Feature | Why excluded |
|---|---|
| Persistence | Adds file I/O + error handling for corrupt files. Clear next step, not worth the 30-min tradeoff |
| Snooze | More parsing complexity for marginal gain |
| Sound | Platform-specific libraries break the zero-dependency goal |
| Modify alarm | Delete + re-add achieves the same result in 2 commands |

---

## Tech Stack

- Python 3 (stdlib only)
- `threading` — concurrency
- `datetime` — time parsing and comparison
- `time` — sleep interval in background thread