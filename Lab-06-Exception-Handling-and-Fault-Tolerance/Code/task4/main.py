"""main.py - Main controller: runs primary, detects failures, calls recovery."""
import primary
import recovery

MAX_RECOVERIES = 100


def display_final(state):
    n = state["total_processed"]
    avg = state["percentage_sum"] / n if n else 0.0
    print("\n" + "=" * 52)
    print(f"{'ID':<8}{'Marks':>7}{'Percent':>10}{'Status':>9}")
    print("-" * 52)
    for r in state["results"]:
        print(f"{r['student_id']:<8}{r['marks']:>7}{r['percentage']:>9}%{r['status']:>9}")
    print("=" * 52)
    print(f"Total students processed : {n}")
    print(f"Passed students          : {state['passed']}")
    print(f"Failed students          : {state['failed']}")
    print(f"Class average            : {avg:.2f}%")


def main():
    recovery.clear_checkpoints()
    records = primary.generate_records(20, seed=42)
    state = recovery.new_state()
    recovery.save_checkpoint(state)
    failures = 0

    print("Starting processing of", len(records), "records...\n")
    while state["next_index"] < len(records):
        try:
            primary.run_primary(records, state, recovery.save_checkpoint)
        except primary.SimulatedFailure as e:
            failures += 1
            print(f"  [MAIN] FAILURE #{failures} detected: {e}")
            if failures > MAX_RECOVERIES:
                print("Too many failures. Aborting.")
                break
            state = recovery.restore_checkpoint()  # hand over to recovery
            print("  [MAIN] Control returned to primary module.")
        except Exception as e:  # any other unexpected fault
            failures += 1
            print(f"  [MAIN] Unexpected error: {e}")
            state = recovery.restore_checkpoint()

    print(f"\nProcessing complete. Failures recovered from: {failures}")
    display_final(state)


if __name__ == "__main__":
    main()
