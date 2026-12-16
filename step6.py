import threading
import time

# Shared variable
counter = 0

# Number of operations performed by each thread
ITERATIONS = 10000


def increment(thread_id):
    global counter

    for i in range(ITERATIONS):

        # Read the current value
        current = counter

        # Small delay to increase the chance
        # of another thread accessing counter
        time.sleep(0.00001)

        # Write the updated value
        counter = current + 1

    print(f"Thread {thread_id} completed.")


# Create two threads
thread1 = threading.Thread(
    target=increment,
    args=(1,)
)

thread2 = threading.Thread(
    target=increment,
    args=(2,)
)


# Start threads
thread1.start()
thread2.start()


# Wait for both threads
thread1.join()
thread2.join()


# Expected result
expected = ITERATIONS * 2

print("\n-----------------------------")
print(f"Expected counter value: {expected}")
print(f"Actual counter value:   {counter}")
print("-----------------------------")

if counter != expected:
    print("⚠ RACE CONDITION DETECTED!")
else:
    print("No race condition detected.")