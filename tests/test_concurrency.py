import threading
import requests
import time

BASE_URL = "http://localhost:8000"

def create_event(total_tickets: int):
    try:
        response = requests.post(f"{BASE_URL}/events", json={
            "name": "Test Event",
            "total_tickets": total_tickets
        })
        if response.status_code != 200:
            print(f"Failed to create event: {response.text}")
            return None
        return response.json()["id"]
    except requests.RequestException as e:
        print(f"Request failed: {e}")
        return None

def book_ticket(event_id: int, user_id: str, results: list):
    try:
        response = requests.post(f"{BASE_URL}/bookings", json={
            "event_id": event_id,
            "user_id": user_id
        })
        results.append(response.status_code)
    except requests.RequestException:
        results.append(500)

def test_concurrency():
    print("Waiting for service to be ready...")
    ready = False
    for _ in range(10):
        try:
            requests.get(BASE_URL)
            ready = True
            break
        except requests.RequestException:
            time.sleep(1)
    
    if not ready:
        print("Service not reachable.")
        return

    print("Service is ready. Starting multithreaded concurrency test.")
    
    event_id = create_event(5)
    if not event_id:
        return

    print(f"Created Event {event_id} with 5 tickets.")

    num_requests = 20
    print(f"Making {num_requests} concurrent booking requests using threading.Thread")
    
    start_time = time.time()
    
    results = []
    threads = []
    
    for i in range(num_requests):
        user_id = f"user_{i}"
        t = threading.Thread(target=book_ticket, args=(event_id, user_id, results))
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
            
    duration = time.time() - start_time
    
    success_count = results.count(200)
    fail_count = len(results) - success_count
    
    print(f"\nTest Completed in {duration:.2f} seconds.")
    print(f"Successes: {success_count} (Expected: 5)")
    print(f"Failures: {fail_count} (Expected: 15)")
    
    if success_count == 5 and fail_count == 15:
        print("PASSED: Strictly 5 tickets booked.")
    else:
        print("FAILED: Incorrect number of bookings.")

    print("\nTesting user limit (max 2 tickets)...")
    user_id = "greedy_user"
    event_id_2 = create_event(100)
    
    r1 = requests.post(f"{BASE_URL}/bookings", json={"event_id": event_id_2, "user_id": user_id})
    r2 = requests.post(f"{BASE_URL}/bookings", json={"event_id": event_id_2, "user_id": user_id})
    r3 = requests.post(f"{BASE_URL}/bookings", json={"event_id": event_id_2, "user_id": user_id})
    
    if r1.status_code == 200 and r2.status_code == 200 and r3.status_code == 400:
        print("PASSED: User limit enforced.")
    else:
        print(f"FAILED: User limit check failed. Statuses: {r1.status_code}, {r2.status_code}, {r3.status_code}")

if __name__ == "__main__":
    test_concurrency()
