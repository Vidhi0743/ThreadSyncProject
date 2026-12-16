import threading
import time
import random

# --------------------------------
# BOUNDED BUFFER
# --------------------------------

BUFFER_SIZE = 5

buffer = []

# Condition variable
condition = threading.Condition()


# --------------------------------
# PRODUCER
# --------------------------------

def producer(producer_id):

    for i in range(8):

        order = f"Order-{producer_id}-{i + 1}"

        with condition:

            # Wait while buffer is full
            while len(buffer) >= BUFFER_SIZE:

                print(
                    f"Producer {producer_id}: "
                    f"Buffer FULL → WAITING"
                )

                condition.wait()

            # Add order
            buffer.append(order)

            print(
                f"Producer {producer_id}: "
                f"Added {order} | "
                f"Buffer: {len(buffer)}/{BUFFER_SIZE}"
            )

            # Tell waiting consumers that an item is available
            condition.notify_all()

        time.sleep(random.uniform(0.2, 0.8))


# --------------------------------
# CONSUMER
# --------------------------------

def consumer(consumer_id):

    for i in range(8):

        with condition:

            # Wait while buffer is empty
            while len(buffer) == 0:

                print(
                    f"Consumer {consumer_id}: "
                    f"Buffer EMPTY → WAITING"
                )

                condition.wait()

            # Remove order
            order = buffer.pop(0)

            print(
                f"Consumer {consumer_id}: "
                f"Processing {order} | "
                f"Buffer: {len(buffer)}/{BUFFER_SIZE}"
            )

            # Tell waiting producers that space is available
            condition.notify_all()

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


print("\nSimulation completed successfully.")