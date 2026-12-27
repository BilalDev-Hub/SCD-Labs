"""recovery.py - Checkpoint backup and recovery."""
import json
import os
import shutil

CHECKPOINT_FILE = "checkpoint.json"
BACKUP_FILE = "checkpoint.bak"


def new_state():
    return {"next_index": 0, "results": [], "total_processed": 0,
            "passed": 0, "failed": 0, "percentage_sum": 0.0}


def save_checkpoint(state, path=CHECKPOINT_FILE):
    """Atomic save (write temp file, then replace) + keep a backup copy."""
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f, indent=2)
        f.flush()
        os.fsync(f.fileno())
    if os.path.exists(path):
        shutil.copyfile(path, BACKUP_FILE)
    os.replace(tmp, path)


def _load(path):
    with open(path) as f:
        state = json.load(f)
    if state["total_processed"] != len(state["results"]) or \
       state["next_index"] != len(state["results"]):
        raise ValueError("Checkpoint inconsistent")
    return state


def restore_checkpoint(path=CHECKPOINT_FILE):
    """Return last saved state; fall back to backup, then to a fresh state."""
    for candidate in (path, BACKUP_FILE):
        try:
            state = _load(candidate)
            print(f"  [RECOVERY] Restored checkpoint from '{candidate}' "
                  f"(resuming at record #{state['next_index'] + 1})")
            return state
        except (FileNotFoundError, json.JSONDecodeError, ValueError, KeyError):
            continue
    print("  [RECOVERY] No valid checkpoint found. Starting fresh.")
    return new_state()


def clear_checkpoints():
    for p in (CHECKPOINT_FILE, BACKUP_FILE, CHECKPOINT_FILE + ".tmp"):
        if os.path.exists(p):
            os.remove(p)
