import threading
import time
import random

# --------------------------------
# BOUNDED BUFFER
# --------------------------------

BUFFER_SIZE = 5

buffer = []

# Mutex protects the shared buffer
mutex = threading.Lock()

# Number of empty spaces
empty_slots = threading.Semaphore(BUFFER_SIZE)

# Number of available orders
full_slots = threading.Semaphore(0)


# --------------------------------
# PRODUCER
# --------------------------------

def producer(producer_id):

    for i in range(8):

        order = f"Order-{producer_id}-{i + 1}"

        print(
            f"Producer {producer_id}: "
            f"Waiting for an empty slot..."
        )

        # Wait for an empty slot
        empty_slots.acquire()

        # Enter critical section
        with mutex:

            buffer.append(order)

            print(
                f"Producer {producer_id}: "
                f"Added {order} | "
                f"Buffer: {len(buffer)}/{BUFFER_SIZE}"
            )

        # Tell consumers that an order is available
        full_slots.release()

        time.sleep(random.uniform(0.2, 0.8))


# --------------------------------
# CONSUMER
# --------------------------------

def consumer(consumer_id):

    for i in range(8):

        print(
            f"Consumer {consumer_id}: "
            f"Waiting for an order..."
        )

        # Wait until an order exists
        full_slots.acquire()

        # Enter critical section
        with mutex:

            order = buffer.pop(0)

            print(
                f"Consumer {consumer_id}: "
                f"Processing {order} | "
                f"Buffer: {len(buffer)}/{BUFFER_SIZE}"
            )

        # Tell producers that a slot is available
        empty_slots.release()

        time.sleep(random.uniform(0.5, 1.2))


# --------------------------------
# CREATE THREADS
# --------------------------------

producers = []
consumers = []


for i in range(3):

    thread = threading.Thread(
        target=producer,
        args=(i + 1,)
    )

    producers.append(thread)


for i in range(3):

    thread = threading.Thread(
        target=consumer,
        args=(i + 1,)
    )

    consumers.append(thread)


# --------------------------------
# START THREADS
# --------------------------------

for thread in producers:
    thread.start()

for thread in consumers:
    thread.start()


# --------------------------------
# WAIT FOR THREADS
# --------------------------------

for thread in producers:
    thread.join()

for thread in consumers:
    thread.join()


print("\nSemaphore simulation completed.")