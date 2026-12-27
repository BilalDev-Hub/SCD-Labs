import threading

# Event to control execution order
reader_finished = threading.Event()


# Thread 1: Read the file
def reader():
    try:
        with open("sample.txt", "r") as file:
            content = file.readlines()
            for i, line in enumerate(content, start=1):
                print("Reader - Line:", i, line.strip())
    except FileNotFoundError:
        print("Reader: File not found!")
    finally:
        reader_finished.set()


# Thread 2: Write to the file
def writer():
    reader_finished.wait()
    with open("sample.txt", "a") as file:
        file.write("\nThis line was added by the Writer thread.")
    print("Writer - Line: 1 - File updated successfully")


# Thread 3: Logger
def logger():
    for i in range(1, 4):
        print("Logger - Line:", i, "Activity recorded")


if __name__ == "__main__":
    # Create three named threads
    t1 = threading.Thread(target=reader, name="Reader")
    t2 = threading.Thread(target=writer, name="Writer")
    t3 = threading.Thread(target=logger, name="Logger")

    # Start threads
    t1.start()
    t2.start()
    t3.start()

    # Wait for completion
    t1.join()
    t2.join()
    t3.join()

    print("\nAll threads completed!")
