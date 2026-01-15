# design_decisions.md

## 1. Database Structure

### Choice
Relational Database (PostgreSQL).

### Schema
- **Events**: Stores available inventory (`available_tickets`).
- **Bookings**: Stores individual transactions (`user_id`, `event_id`, `status`).

### Rationale
-  Essential ACID properties, to ensure data consistency and integrity.
- PostgreSQL provides robust row-level locking (`SELECT FOR UPDATE`) needed for the concurrency strategy.

## 2. Race Condition Handling

### Strategy
 - Pessimistic Locking via `SELECT ... FOR UPDATE`.

### Alternatives Considered & Rejected

#### Optimistic Locking (Version numbers)
 - Read version, try to update with `WHERE version = read_version`. If 0 rows updated, retry.
- **Why Rejected**: In a high-contention scenario (the "last seat"), optimistic locking results in massive retries. If 100 users try to book the last seat, 1 succeeds and 99 fail/retry. Pessimistic locking queues them, ensuring fairer and more deterministic execution without application-level retry loops hammering the DB.

#### Queue-based (Async)
- **Concept**: Accept all requests to a queue (Kafka/RabbitMQ), process sequentially consumers.
- **Why Rejected**: Adds significant infrastructure complexity


## 3. Scaling to 1 Million RPS

### The Bottleneck
**The Row Lock**.
In the current design, every booking for "Event A" must go through the lock on the row.
If 1 million users want tickets for Event A, they are effectively in a single line. 
