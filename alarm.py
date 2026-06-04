import threading
import time
from datetime import datetime

# ─── Shared State ────────────────────────────────────────────────────────────
alarms = []
lock = threading.Lock()
alarm_id_counter = 1

# ─── Alarm Operations ─────────────────────────────────────────────────────────

def add_alarm(time_str, label=""):
    global alarm_id_counter

    # Validate time format
    try:
        datetime.strptime(time_str, "%H:%M")
    except ValueError:
        print(f"❌ Invalid time format '{time_str}'. Use HH:MM (e.g. 07:30)")
        return

    with lock:
        # Check for duplicate time
        for a in alarms:
            if a["time"] == time_str and not a["fired"]:
                print(f"❌ Alarm already exists for {time_str}")
                return

        alarm = {
            "id": alarm_id_counter,
            "time": time_str,
            "label": label if label else "No label",
            "fired": False
        }
        alarms.append(alarm)
        alarm_id_counter += 1

    print(f"✅ Alarm set for {time_str}" + (f' — "{label}"' if label else ""))


def delete_alarm(alarm_id):
    global alarms
    with lock:
        for a in alarms:
            if a["id"] == alarm_id:
                alarms.remove(a)
                print(f"🗑️  Alarm {alarm_id} ({a['time']}) removed")
                # Re-number remaining alarms
                for i, alarm in enumerate(alarms):
                    alarm["id"] = i + 1
                return
    print(f"❌ No alarm found with id {alarm_id}")


def list_alarms():
    with lock:
        active = [a for a in alarms if not a["fired"]]
        fired  = [a for a in alarms if a["fired"]]

    if not alarms:
        print("📭 No alarms set")
        return

    if active:
        print("\n⏰ Active alarms:")
        for a in active:
            print(f"  [{a['id']}] {a['time']} — {a['label']}")

    if fired:
        print("\n✅ Fired alarms:")
        for a in fired:
            print(f"  [{a['id']}] {a['time']} — {a['label']}")

    print()


# ─── Background Checker ───────────────────────────────────────────────────────

def alarm_checker():
    """
    Runs in a daemon thread.
    Checks every second if any alarm matches current HH:MM.
    Uses a minute-window approach — triggers if current time matches
    alarm time within the same minute (avoids sleep drift missing an alarm).
    """
    while True:
        now = datetime.now().strftime("%H:%M")

        with lock:
            for a in alarms:
                if a["time"] == now and not a["fired"]:
                    a["fired"] = True
                    # Print on a new line so it doesn't collide mid-input
                    print(f"\n\a🔔 ALARM! [{a['id']}] {a['time']} — {a['label']}")
                    print("Type a command: ", end="", flush=True)

        time.sleep(1)


# ─── Command Parser ───────────────────────────────────────────────────────────

def parse_command(raw):
    raw = raw.strip()
    if not raw:
        return

    # Extract quoted label if present
    label = ""
    if '"' in raw:
        try:
            label = raw.split('"')[1]
            raw = raw.split('"')[0].strip()
        except IndexError:
            pass

    parts = raw.split()
    cmd = parts[0].lower()

    if cmd == "add":
        if len(parts) < 2:
            print("❌ Usage: add HH:MM \"optional label\"")
            return
        add_alarm(parts[1], label)

    elif cmd == "delete":
        if len(parts) < 2:
            print("❌ Usage: delete <id>")
            return
        try:
            add_id = int(parts[1])
            delete_alarm(add_id)
        except ValueError:
            print("❌ ID must be a number")

    elif cmd == "list":
        list_alarms()

    elif cmd == "help":
        print_help()

    elif cmd == "exit":
        print("👋 Bye!")
        raise SystemExit

    else:
        print(f"❌ Unknown command '{cmd}'. Type 'help' to see commands.")


# ─── Help ─────────────────────────────────────────────────────────────────────

def print_help():
    print("""
┌─────────────────────────────────────────────────────┐
│               🕐  CLI Alarm Clock                   │
├─────────────────────────────────────────────────────┤
│  add HH:MM "label"   Set an alarm (label optional)  │
│  list                Show all alarms                │
│  delete <id>         Remove an alarm by ID          │
│  help                Show this menu                 │
│  exit                Quit                           │
└─────────────────────────────────────────────────────┘
""")


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    print_help()

    # Start background checker as daemon thread
    # Daemon = dies automatically when main thread exits
    checker = threading.Thread(target=alarm_checker, daemon=True)
    checker.start()

    while True:
        try:
            raw = input("Type a command: ")
            parse_command(raw)
        except SystemExit:
            break
        except KeyboardInterrupt:
            print("\n👋 Bye!")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {e}")


if __name__ == "__main__":
    main()