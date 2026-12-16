import threading
import time
import random


class ProducerConsumerSystem:

    def __init__(
        self,
        buffer_size=5,
        num_producers=3,
        num_consumers=3,
        orders_per_producer=10,
        mode="mutex"
    ):

        self.buffer_size = buffer_size
        self.num_producers = num_producers
        self.num_consumers = num_consumers
        self.orders_per_producer = orders_per_producer
        self.mode = mode

        # =================================
        # SHARED BUFFER
        # =================================

        self.buffer = []

        # =================================
        # SYNCHRONIZATION
        # =================================

        self.mutex = threading.Lock()

        self.empty_slots = threading.Semaphore(
            buffer_size
        )

        self.full_slots = threading.Semaphore(0)

        self.condition = threading.Condition()

        # =================================
        # COUNTERS
        # =================================

        self.produced_count = 0
        self.consumed_count = 0

        # =================================
        # PERFORMANCE METRICS
        # =================================

        self.start_time = None
        self.end_time = None
        self.execution_time = 0
        self.throughput = 0

        # =================================
        # BUFFER METRICS
        # =================================

        self.max_buffer_size = 0

        self.buffer_total = 0
        self.buffer_samples = 0

        # =================================
        # WAITING METRICS
        # =================================

        self.producer_waits = 0
        self.consumer_waits = 0

        # =================================
        # THREAD STATES
        # =================================

        self.thread_states = {}

        # Lock for safely updating states
        self.state_lock = threading.Lock()

        # =================================
        # THREAD LISTS
        # =================================

        self.producer_threads = []
        self.consumer_threads = []


    # =========================================
    # UPDATE THREAD STATE
    # =========================================

    def set_thread_state(self, thread_name, state):

        with self.state_lock:

            self.thread_states[thread_name] = state

            print(
                f"[STATE] "
                f"{thread_name} → {state}"
            )


    # =========================================
    # UPDATE BUFFER METRICS
    # =========================================

    def update_buffer_metrics(self):

        current_size = len(self.buffer)

        if current_size > self.max_buffer_size:

            self.max_buffer_size = current_size

        self.buffer_total += current_size

        self.buffer_samples += 1


    # =========================================
    # PRODUCER
    # =========================================

    def producer(self, producer_id):

        name = f"P{producer_id}"

        self.set_thread_state(
            name,
            "RUNNING"
        )

        for i in range(self.orders_per_producer):

            order = f"Order-{producer_id}-{i + 1}"

            self.set_thread_state(
                name,
                "RUNNING"
            )

            # =================================
            # CONDITION VARIABLE
            # =================================

            if self.mode == "condition":

                with self.condition:

                    while len(self.buffer) >= self.buffer_size:

                        self.producer_waits += 1

                        self.set_thread_state(
                            name,
                            "WAITING"
                        )

                        print(
                            f"[{name}] "
                            f"WAITING - Buffer Full"
                        )

                        self.condition.wait()

                    self.set_thread_state(
                        name,
                        "PROCESSING"
                    )

                    self.buffer.append(order)

                    self.produced_count += 1

                    self.update_buffer_metrics()

                    print(
                        f"[{name}] "
                        f"Created {order} | "
                        f"Buffer: "
                        f"{len(self.buffer)}/"
                        f"{self.buffer_size}"
                    )

                    self.condition.notify_all()


            # =================================
            # SEMAPHORE
            # =================================

            elif self.mode == "semaphore":

                if len(self.buffer) >= self.buffer_size:

                    self.producer_waits += 1

                    self.set_thread_state(
                        name,
                        "WAITING"
                    )

                    print(
                        f"[{name}] "
                        f"WAITING - Buffer Full"
                    )

                self.empty_slots.acquire()

                self.set_thread_state(
                    name,
                    "PROCESSING"
                )

                with self.mutex:

                    self.buffer.append(order)

                    self.produced_count += 1

                    self.update_buffer_metrics()

                    print(
                        f"[{name}] "
                        f"Created {order} | "
                        f"Buffer: "
                        f"{len(self.buffer)}/"
                        f"{self.buffer_size}"
                    )

                self.full_slots.release()


            # =================================
            # MUTEX
            # =================================

            elif self.mode == "mutex":

                with self.mutex:

                    if len(self.buffer) < self.buffer_size:

                        self.set_thread_state(
                            name,
                            "PROCESSING"
                        )

                        self.buffer.append(order)

                        self.produced_count += 1

                        self.update_buffer_metrics()

                        print(
                            f"[{name}] "
                            f"Created {order} | "
                            f"Buffer: "
                            f"{len(self.buffer)}/"
                            f"{self.buffer_size}"
                        )

                    else:

                        self.producer_waits += 1

                        self.set_thread_state(
                            name,
                            "WAITING"
                        )

                        print(
                            f"[{name}] "
                            f"WAITING - Buffer Full"
                        )


            # =================================
            # UNSAFE
            # =================================

            elif self.mode == "unsafe":

                if len(self.buffer) < self.buffer_size:

                    self.set_thread_state(
                        name,
                        "PROCESSING"
                    )

                    self.buffer.append(order)

                    self.produced_count += 1

                    self.update_buffer_metrics()

                    print(
                        f"[{name}] "
                        f"Created {order} | "
                        f"Buffer: "
                        f"{len(self.buffer)}/"
                        f"{self.buffer_size}"
                    )

                else:

                    self.producer_waits += 1

                    self.set_thread_state(
                        name,
                        "WAITING"
                    )

                    print(
                        f"[{name}] "
                        f"Buffer Full"
                    )


            time.sleep(
                random.uniform(0.2, 0.8)
            )


        self.set_thread_state(
            name,
            "IDLE"
        )


    # =========================================
    # CONSUMER
    # =========================================

    def consumer(self, consumer_id):

        name = f"C{consumer_id}"

        self.set_thread_state(
            name,
            "RUNNING"
        )

        for i in range(self.orders_per_producer):

            self.set_thread_state(
                name,
                "RUNNING"
            )

            # =================================
            # CONDITION VARIABLE
            # =================================

            if self.mode == "condition":

                with self.condition:

                    while len(self.buffer) == 0:

                        self.consumer_waits += 1

                        self.set_thread_state(
                            name,
                            "WAITING"
                        )

                        print(
                            f"[{name}] "
                            f"WAITING - Buffer Empty"
                        )

                        self.condition.wait()

                    self.set_thread_state(
                        name,
                        "PROCESSING"
                    )

                    order = self.buffer.pop(0)

                    self.consumed_count += 1

                    self.update_buffer_metrics()

                    print(
                        f"[{name}] "
                        f"Processed {order} | "
                        f"Buffer: "
                        f"{len(self.buffer)}/"
                        f"{self.buffer_size}"
                    )

                    self.condition.notify_all()


            # =================================
            # SEMAPHORE
            # =================================

            elif self.mode == "semaphore":

                if len(self.buffer) == 0:

                    self.consumer_waits += 1

                    self.set_thread_state(
                        name,
                        "WAITING"
                    )

                    print(
                        f"[{name}] "
                        f"WAITING - Buffer Empty"
                    )

                self.full_slots.acquire()

                self.set_thread_state(
                    name,
                    "PROCESSING"
                )

                with self.mutex:

                    order = self.buffer.pop(0)

                    self.consumed_count += 1

                    self.update_buffer_metrics()

                    print(
                        f"[{name}] "
                        f"Processed {order} | "
                        f"Buffer: "
                        f"{len(self.buffer)}/"
                        f"{self.buffer_size}"
                    )

                self.empty_slots.release()


            # =================================
            # MUTEX
            # =================================

            elif self.mode == "mutex":

                with self.mutex:

                    if len(self.buffer) > 0:

                        self.set_thread_state(
                            name,
                            "PROCESSING"
                        )

                        order = self.buffer.pop(0)

                        self.consumed_count += 1

                        self.update_buffer_metrics()

                        print(
                            f"[{name}] "
                            f"Processed {order} | "
                            f"Buffer: "
                            f"{len(self.buffer)}/"
                            f"{self.buffer_size}"
                        )

                    else:

                        self.consumer_waits += 1

                        self.set_thread_state(
                            name,
                            "WAITING"
                        )

                        print(
                            f"[{name}] "
                            f"WAITING - Buffer Empty"
                        )


            # =================================
            # UNSAFE
            # =================================

            elif self.mode == "unsafe":

                if len(self.buffer) > 0:

                    self.set_thread_state(
                        name,
                        "PROCESSING"
                    )

                    order = self.buffer.pop(0)

                    self.consumed_count += 1

                    self.update_buffer_metrics()

                    print(
                        f"[{name}] "
                        f"Processed {order} | "
                        f"Buffer: "
                        f"{len(self.buffer)}/"
                        f"{self.buffer_size}"
                    )

                else:

                    self.consumer_waits += 1

                    self.set_thread_state(
                        name,
                        "WAITING"
                    )

                    print(
                        f"[{name}] "
                        f"Buffer Empty"
                    )


            time.sleep(
                random.uniform(0.5, 1.2)
            )


        self.set_thread_state(
            name,
            "IDLE"
        )


    # =========================================
    # START SIMULATION
    # =========================================

    def start(self):

        self.start_time = time.time()

        print("\n==============================")
        print("THREAD SYNCHRONIZATION SYSTEM")
        print("==============================")

        print(
            f"Mode: {self.mode.upper()}"
        )

        print(
            f"Producers: {self.num_producers}"
        )

        print(
            f"Consumers: {self.num_consumers}"
        )

        print(
            f"Buffer Size: {self.buffer_size}"
        )

        print(
            f"Orders/Producer: "
            f"{self.orders_per_producer}"
        )

        print("==============================\n")


        # =================================
        # INITIALIZE STATES
        # =================================

        for i in range(self.num_producers):

            self.thread_states[
                f"P{i + 1}"
            ] = "IDLE"


        for i in range(self.num_consumers):

            self.thread_states[
                f"C{i + 1}"
            ] = "IDLE"


        # =================================
        # CREATE PRODUCERS
        # =================================

        for i in range(self.num_producers):

            thread = threading.Thread(
                target=self.producer,
                args=(i + 1,)
            )

            self.producer_threads.append(thread)


        # =================================
        # CREATE CONSUMERS
        # =================================

        for i in range(self.num_consumers):

            thread = threading.Thread(
                target=self.consumer,
                args=(i + 1,)
            )

            self.consumer_threads.append(thread)


        # =================================
        # START THREADS
        # =================================

        for thread in self.producer_threads:

            thread.start()


        for thread in self.consumer_threads:

            thread.start()


        # =================================
        # WAIT FOR THREADS
        # =================================

        for thread in self.producer_threads:

            thread.join()


        for thread in self.consumer_threads:

            thread.join()


        # =================================
        # FINAL METRICS
        # =================================

        self.end_time = time.time()

        self.execution_time = (
            self.end_time -
            self.start_time
        )


        if self.execution_time > 0:

            self.throughput = (
                self.consumed_count /
                self.execution_time
            )


        if self.buffer_samples > 0:

            average_buffer_size = (
                self.buffer_total /
                self.buffer_samples
            )

            average_buffer_utilization = (
                average_buffer_size /
                self.buffer_size
            ) * 100

        else:

            average_buffer_size = 0

            average_buffer_utilization = 0


        # =================================
        # FINAL OUTPUT
        # =================================

        print("\n==============================")
        print("SIMULATION COMPLETE")
        print("==============================")

        print(
            f"Produced: "
            f"{self.produced_count}"
        )

        print(
            f"Consumed: "
            f"{self.consumed_count}"
        )

        print(
            f"Execution Time: "
            f"{self.execution_time:.2f} seconds"
        )

        print(
            f"Throughput: "
            f"{self.throughput:.2f} orders/sec"
        )

        print(
            f"Maximum Buffer Usage: "
            f"{self.max_buffer_size}/"
            f"{self.buffer_size}"
        )

        print(
            f"Average Buffer Usage: "
            f"{average_buffer_utilization:.2f}%"
        )

        print(
            f"Producer Waits: "
            f"{self.producer_waits}"
        )

        print(
            f"Consumer Waits: "
            f"{self.consumer_waits}"
        )

        print("\nThread States:")

        for name, state in self.thread_states.items():

            print(
                f"  {name}: {state}"
            )

        print("==============================")