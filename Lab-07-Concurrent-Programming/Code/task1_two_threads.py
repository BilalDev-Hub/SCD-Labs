import threading
import time

data = {'count': 0}


def A():
    print("hello A")


def B():
    print("hello B")


threads = [threading.Thread(target=A) for _ in range(5)]
for t in threads:
    t.start()
for t in threads:
    t.join()

threads = [threading.Thread(target=B) for _ in range(5)]
for t in threads:
    t.start()
for t in threads:
    t.join()
