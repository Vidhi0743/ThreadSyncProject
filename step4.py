import threading
import time
import random

# --------------------------------
# BOUNDED BUFFER
# --------------------------------

BUFFER_SIZE = 5

buffer = []

# Mutex
mutex = threading.Lock()


# --------------------------------
# PRODUCER
# --------------------------------

def producer(producer_id):

    for i in range(8):

        order = f"Order-{producer_id}-{i + 1}"

        # Enter critical section
        with mutex:

            if len(buffer) < BUFFER_SIZE:

                buffer.append(order)

                print(
                    f"Producer {producer_id}: "
                    f"Added {order} | "
                    f"Buffer: {len(buffer)}/{BUFFER_SIZE}"
                )

            else:

                print(
                    f"Producer {producer_id}: "
                    f"Buffer FULL → Order skipped"
                )

        # Outside critical section
        time.sleep(random.uniform(0.2, 0.8))


# --------------------------------
# CONSUMER
# --------------------------------

def consumer(consumer_id):

    for i in range(8):

        # Enter critical section
        with mutex:

            if len(buffer) > 0:

                order = buffer.pop(0)

                print(
                    f"Consumer {consumer_id}: "
                    f"Processing {order} | "
                    f"Buffer: {len(buffer)}/{BUFFER_SIZE}"
                )

            else:

                print(
                    f"Consumer {consumer_id}: "
                    f"Buffer EMPTY → No order"
                )

        # Outside critical section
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


print("\nMutex simulation completed.")