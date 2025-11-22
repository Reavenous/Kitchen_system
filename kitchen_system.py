import threading
import time
import random
import logging
import queue

# Simulation Parameters
NUM_CHEFS = 3          #Consumer Threads
NUM_WAITERS = 2        #Producer Threads
NUM_STOVES = 2         #Limited resources (Semaphore)
SIMULATION_TIME = 15  


# Logging Configuration
logging.basicConfig(
    level = logging.INFO,
    format = '%(asctime)s  [%(threadName)s]  %(message)s',
    datefmt='%H:%M:%S'
)

#---DATA STRUCTURES---
class Recipe:
    def __init__(self,name, cooking_time, ingredients):
        self.name = name
        self.cooking_time = cooking_time
        self.ingredients = ingredients


MENU = [
    Recipe("Burger", 2, {"Meat": 1, "Bun": 1, "Cheese": 1}),
    Recipe("Salad", 1, {"Lettuce": 2, "Tomato": 1}),
    Recipe("Steak", 3, {"Meat": 2, "Potato": 2}),
]




#---SHARED RESOURCES---

class Inventory:
    def __init__(self,initial_stock):
        self.lock = threading.Lock()
        self.stock = initial_stock

    def retrieve_ingredients(self, recipe):
        with self.lock:
            # 1. Check availability
            for item, amount in recipe.ingredients.items():
                if self.stock.get(item, 0) < amount:
                    logging.warning(f"NOT ENOUGH INGREDIENTS for {recipe.name}. Missing: {item}")
                    return False
                
            # 2. Deduct ingredients    
            for item, amount in recipe.ingredients.items():
                self.stock[item] -= amount

            logging.info(f"Ingredients retrieved for {recipe.name}.Remaining Meat: {self.stock.get('Meat', 0)}")
            return True


# ---WORKER THREADS---

class Waiter(threading.Thread):
    """
    PRODUCER: Generates orders and puts them into the queue.
    """
    def __init__(self, order_queue, name):
        super().__init__(name=name)
        self.order_queue = order_queue
        self.running = True

    def run(self):
        while self.running:
            time.sleep(random.uniform(0.5, 2.0))

            order = random.choice(MENU)
            logging.info(f"New order received: {order.name}")
            self.order_queue.put(order)

    def stop(self):
        self.running = False

class Chef(threading.Thread):
    """
    CONSUMER: Takes orders, acquires resources, cooks.
    """
    def __init__(self, order_queue, inventory, stove_semaphore, name):
        super().__init__(name=name)
        self.order_queue = order_queue
        self.inventory = inventory
        self.stove_semaphore = stove_semaphore
        self.running = True

    def run(self):
        while self.running:
            try:
                # Get an order
                order = self.order_queue.get(timeout = 1)
            except queue.Empty:
                continue

            logging.info(f"Received order to prepare: {order.name}")

            #Try to retrieve ingredients
            if self.inventory.retrieve_ingredients(order):
                # Try to acquire stove
                logging.info(f"Waiting for free stove to cook {order.name}")
                with self.stove_semaphore:
                    logging.info(f"Stove acquired...Cooking {order.name}...")
                    time.sleep(order.cooking_time)
                    logging.info(f"{order.name} is ready to be served!\n Stove released")
            else:
                logging.info(f"Could not prepare {order.name} due to insufficient ingredients.")    
            # Mark the order as done
            self.order_queue.task_done()

    def stop(self):
        self.running = False



# --- MAIN SIMULATION ---
if __name__ == "__main__":
    print("--- KITCHEN SYSTEM STARTING ---")
    # Initialize shared resources
    initial_stock = {"Meat": 10, "Bun": 10, "Cheese": 5,
                    "Lettuce": 10, "Tomato": 10, "Potato": 5}
    
    inventory = Inventory(initial_stock)

    order_queue = queue.Queue()

    stove_semaphore = threading.BoundedSemaphore(value = NUM_STOVES)


    # Create and start threads
    waiters = []
    chefs = []

    for i in range(NUM_WAITERS):
        w = Waiter(order_queue, name=f"Waiter-{i+1}")
        waiters.append(w)
        w.start()

    for i in range(NUM_CHEFS):
        c = Chef(order_queue, inventory, stove_semaphore, name=f"Chef-{i+1}")
        chefs.append(c)
        c.start()

    #Run simulation
    try:
        time.sleep(SIMULATION_TIME)
    except KeyboardInterrupt:
        logging.info("Stopping simulation due to keyboard interrupt.")

    #Shutdown
    print("\n --- CLOSING KITCHEN ---")

    for w in waiters:
        w.stop()
    for c in chefs:
        c.stop()

    for w in waiters:
        w.join()
    for c in chefs:
        c.join()

    print("--- SYSTEM SHUTDOWN COMPLETE ---")



