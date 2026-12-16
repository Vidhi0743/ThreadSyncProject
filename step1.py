import threading
import queue
import time
import random

# Shared queue
order_queue = queue.Queue()

# Producer function
def producer(producer_id):
    for i in range(5):
        order = f"Order-{producer_id}-{i + 1}"

        order_queue.put(order)

        print(f"Producer {producer_id}: Created {order}")

        time.sleep(random.uniform(0.5, 1.5))


# Consumer function
def consumer(consumer_id):
    for i in range(5):
        order = order_queue.get()

        print(f"Consumer {consumer_id}: Processing {order}")

        time.sleep(random.uniform(0.5, 1.5))

        print(f"Consumer {consumer_id}: Completed {order}")

        order_queue.task_done()


# Create threads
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


# Start producers
for thread in producers:
    thread.start()

# Start consumers
for thread in consumers:
    thread.start()


# Wait for producers to finish
for thread in producers:
    thread.join()

# Wait for consumers to finish
for thread in consumers:
    thread.join()

print("\nAll orders have been processed.")