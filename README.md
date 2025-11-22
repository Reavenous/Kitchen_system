# Kitchen Order Management System (Parallel Backend)

A multi-threaded simulation of a restaurant backend system designed to demonstrate solutions to common concurrency problems in software engineering.

## Project Overview
This application simulates a real-time environment where **Producers** (Waiters) generate workload and **Consumers** (Chefs) process it using limited shared resources. The goal is to demonstrate **thread safety**, **resource management**, and **deadlock prevention**.

### Key Features & Concepts Implemented:
* **Producer-Consumer Pattern:** Implemented using `queue.Queue` to safely pass `Order` objects between Waiter threads and Chef threads without data corruption.
* **Race Condition Handling:** A **Mutex (Lock)** protects the critical section of the `Inventory`. This ensures that inventory counts remain accurate even when multiple threads try to access ingredients simultaneously.
* **Deadlock Prevention:** The system uses an **"All-or-Nothing" resource allocation strategy**. A chef must acquire *all* necessary ingredients for a recipe atomically. If any ingredient is missing, none are taken, preventing the "Hold and Wait" condition that leads to deadlocks.
* **Resource Starvation Handling:** A **Semaphore** limits the number of active stoves. This prevents resource exhaustion and models a real-world physical constraint (limited cooking stations).

## Architecture

### Threads
1.  **Waiters (Producers):** * Simulate incoming traffic/orders.
    * Place orders into a thread-safe FIFO buffer (`queue.Queue`).
2.  **Chefs (Consumers):**
    * Retrieve orders from the buffer.
    * Compete for shared resources (Ingredients, Stoves).
    * Process the task (Simulated cooking time).

### Shared Resources
* **Inventory:** A shared dictionary of ingredients protected by `threading.Lock`.
* **Stoves:** A limited resource pool managed by `threading.BoundedSemaphore`.

##  How to Run

### Prerequisites
* Python 3.x

### Execution
Run the main script from the terminal:
```bash
python kitchen_system.py
```

## Example output
```
[Waiter-1]  New order received: Burger
[Chef-1]    Received order to prepare: Burger
[Chef-1]    Waiting for free stove to cook Burger
[Chef-1]    Stove acquired...Cooking Burger...
[Chef-1]    Burger is ready to be served!
```

Project created for Parallel Programming course demonstrating synchronization primitives in Python

23.11.2025
Alexandre Basseville