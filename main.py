from core import ProducerConsumerSystem


print("==============================")
print(" THREAD SYNCHRONIZATION ")
print("       SIMULATOR")
print("==============================")

print("\nSelect Synchronization Method:")

print("1. Mutex")
print("2. Semaphore")
print("3. Condition Variable")
print("4. Unsafe / No Synchronization")


choice = input("\nEnter choice: ")


if choice == "1":
    mode = "mutex"

elif choice == "2":
    mode = "semaphore"

elif choice == "3":
    mode = "condition"

elif choice == "4":
    mode = "unsafe"

else:
    print("Invalid choice.")
    exit()


system = ProducerConsumerSystem(
    buffer_size=5,
    num_producers=3,
    num_consumers=3,
    orders_per_producer=10,
    mode=mode
)

system.start()