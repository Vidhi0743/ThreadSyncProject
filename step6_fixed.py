import threading
import time

counter = 0

ITERATIONS = 10000

# Mutex
mutex = threading.Lock()


def increment(thread_id):
    global counter

    for i in range(ITERATIONS):

        # Critical section
        with mutex:

            current = counter

            time.sleep(0.00001)

            counter = current + 1

    print(f"Thread {thread_id} completed.")


thread1 = threading.Thread(
    target=increment,
    args=(1,)
)

thread2 = threading.Thread(
    target=increment,
    args=(2,)
)


thread1.start()
thread2.start()

thread1.join()
thread2.join()


expected = ITERATIONS * 2

print("\n-----------------------------")
print(f"Expected counter value: {expected}")
print(f"Actual counter value:   {counter}")
print("-----------------------------")

if counter == expected:
    print("✓ Race condition prevented using mutex.")
else:
    print("⚠ Incorrect result.")