# Ticketing System API

A REST API for booking event tickets, built with FastAPI and PostgreSQL.

## Features
- Initialize Events with ticket inventory.
- Book Tickets with concurrency handling (Pessimistic Locking).
- Cancel Tickets.
- Dockerized setup.

## Requirements
- Docker & Docker Compose

## Quick Start

1. **Start the System**
   ```bash
   docker-compose up -d --build
   ```
   This starts the API at `http://localhost:8000` and a PostgreSQL DB.

2. **Run Tests**
   Run the provided concurrency test script to verify race condition handling.
   ```bash
   python3 tests/test_concurrency.py
   ```
   
   The test will:
   - Create an event.
   - Make 20 concurrent booking requests for 5 tickets.
   - Verify that exactly 5 succeed and rest fail.
   - Verify the "Max 2 per user" constraint.

3. **API Endpoints**
   - Hit url http://localhost:8000/docs to view the API documentation.