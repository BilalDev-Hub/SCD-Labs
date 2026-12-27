import threading
import multiprocessing
import time


# Function to perform CPU-intensive work
def calculate():
    total = 0
    for i in range(1, 5_000_001):
        total += i


if __name__ == "__main__":
    # Run using 2 threads
    start = time.time()

    t1 = threading.Thread(target=calculate)
    t2 = threading.Thread(target=calculate)

    t1.start()
    t2.start()

    t1.join()
    t2.join()

    thread_time = time.time() - start

    # Run using 2 processes
    start = time.time()

    p1 = multiprocessing.Process(target=calculate)
    p2 = multiprocessing.Process(target=calculate)

    p1.start()
    p2.start()

    p1.join()
    p2.join()

    process_time = time.time() - start

    print("Time with 2 Threads:", thread_time)
    print("Time with 2 Processes:", process_time)
