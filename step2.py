import threading
import time
import random

# -----------------------------
# BOUNDED BUFFER
# -----------------------------

BUFFER_SIZE = 5

buffer = []

# Used to protect access to the buffer
lock = threading.Lock()

# Producer function
def producer(producer_id):
    for i in range(5):

        order = f"Order-{producer_id}-{i + 1}"

        with lock:
            if len(buffer) < BUFFER_SIZE:
                buffer.append(order)

                print(
                    f"Producer {producer_id}: "
                    f"Added {order} | Buffer: {len(buffer)}/{BUFFER_SIZE}"
                )
            else:
                print(
                    f"Producer {producer_id}: "
                    f"Buffer FULL - cannot add {order}"
                )

        time.sleep(random.uniform(0.5, 1))


# Consumer function
def consumer(consumer_id):
    for i in range(5):

        with lock:
            if len(buffer) > 0:

                order = buffer.pop(0)

                print(
                    f"Consumer {consumer_id}: "
                    f"Processing {order} | Buffer: {len(buffer)}/{BUFFER_SIZE}"
                )

            else:
                print(
                    f"Consumer {consumer_id}: "
                    f"Buffer EMPTY - waiting"
                )

        time.sleep(random.uniform(0.5, 1))


# -----------------------------
# CREATE THREADS
# -----------------------------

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


# -----------------------------
# START THREADS
# -----------------------------

for thread in producers:
    thread.start()

for thread in consumers:
    thread.start()


# -----------------------------
# WAIT FOR THREADS
# -----------------------------

for thread in producers:
    thread.join()

for thread in consumers:
    thread.join()


print("\nSimulation completed.")