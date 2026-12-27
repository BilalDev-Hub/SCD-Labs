import multiprocessing


def change(count):
    for _ in range(100000):
        with count.get_lock():
            count.value += 1


if __name__ == "__main__":
    shared_count = multiprocessing.Value("i", 0)

    p1 = multiprocessing.Process(target=change, args=(shared_count,))
    p2 = multiprocessing.Process(target=change, args=(shared_count,))

    p1.start()
    p2.start()

    p1.join()
    p2.join()

    print("Process counter:", shared_count.value)
