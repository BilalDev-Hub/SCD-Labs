import multiprocessing


def Process_1():
    for i in range(1, 11):
        print("Process 1:", i)


def Process_2():
    a = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for i in a:
        print("Process 2:", i)


if __name__ == "__main__":
    p1 = multiprocessing.Process(target=Process_1)
    p2 = multiprocessing.Process(target=Process_2)

    p1.start()
    p2.start()

    p1.join()
    p2.join()
