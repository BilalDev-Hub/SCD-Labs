import threading
import time


def thread_a():
    for i in range(10):
        print("Thread A: ", i)
        time.sleep(0.1)


def thread_b():
    for i in range(10):
        print("Thread B: ", i)
        time.sleep(0.3)


if __name__ == "__main__":
    t1 = threading.Thread(target=thread_a)
    t2 = threading.Thread(target=thread_b)

    t1.start()
    t2.start()

    t1.join()
    t2.join()
