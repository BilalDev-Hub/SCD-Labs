"""primary.py - Normal processing. Randomly simulates failures."""
import random
import time

PASS_PERCENTAGE = 40.0
TOTAL_MARKS = 100


class SimulatedFailure(Exception):
    """Random crash raised by the primary module."""


def generate_records(n=20, seed=None):
    rng = random.Random(seed)
    return [{"student_id": f"S{1000 + i}", "marks": rng.randint(15, 100)}
            for i in range(1, n + 1)]


def process_record(record, fail_probability=0.2):
    """Process ONE record: percentage + pass/fail. May raise SimulatedFailure."""
    if random.random() < fail_probability:
        raise SimulatedFailure(f"Primary module crashed on {record['student_id']}")
    percentage = (record["marks"] / TOTAL_MARKS) * 100
    return {"student_id": record["student_id"], "marks": record["marks"],
            "percentage": round(percentage, 2),
            "status": "PASS" if percentage >= PASS_PERCENTAGE else "FAIL"}


def run_primary(records, state, save_checkpoint, fail_probability=0.2, delay=0.05):
    """Process records starting at state['next_index'].
    After each record is fully processed, the state is updated and checkpointed.
    A crash happens BEFORE the record is committed, so nothing is duplicated."""
    while state["next_index"] < len(records):
        record = records[state["next_index"]]
        result = process_record(record, fail_probability)

        state["results"].append(result)
        state["total_processed"] += 1
        state["passed"] += result["status"] == "PASS"
        state["failed"] += result["status"] == "FAIL"
        state["percentage_sum"] += result["percentage"]
        state["next_index"] += 1
        save_checkpoint(state)
        print(f"  [PRIMARY] processed {result['student_id']} -> "
              f"{result['percentage']}% {result['status']}")
        time.sleep(delay)
    return state
