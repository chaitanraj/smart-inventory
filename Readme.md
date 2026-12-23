# Smart Inventory

Inventory tracker for products across warehouses. You can record stock coming in and going out, see stock levels on a dashboard, and get alerts when something is low or running out fast. Screens update live for everyone who has the dashboard open.

Stack: React (Vite) + FastAPI + PostgreSQL, with Prophet for a simple demand forecast. Docker Compose for running everything.

## How to run

You need Docker. From the project folder:

```
docker compose up --build
```

Then open http://localhost:5173. The API is on http://localhost:8000 and its docs are at http://localhost:8000/docs. Ports 5173, 8000 and 5433 (Postgres) need to be free.

On the first start it creates the tables (Alembic migrations) and adds 90 days of sample data. After that your data is kept.

## How it is built

There are four parts:

- The database, which stores everything.
- The API, which the dashboard talks to. It lists data and saves stock movements.
- The alert service, a separate program that watches stock and raises alerts.
- The dashboard, the web page you use.

The API and the alert service don't talk to each other directly. When stock changes, the API sends a signal through the database. The alert service picks it up and checks that item. The API also picks it up and tells every open dashboard to refresh.

The alert service also checks everything when it starts, and again whenever a full minute passes with no stock changes, in case it missed something.

Folders:

```
backend/
  shared/       database connection and table models, used by both api and alerts
  api/          the API (routes in api/routers)
  alerts/       the alert service (rules.py, service.py, forecast.py, main.py)
  migrations/   Alembic migrations
  seed.py       sample data
  concurrency_check.py
frontend/
  src/          dashboard page, components, and the live update hook
docker-compose.yml
```

## Data model

```mermaid
erDiagram
    PRODUCTS ||--o{ STOCK_LEVELS : "stocked in"
    WAREHOUSES ||--o{ STOCK_LEVELS : holds
    PRODUCTS ||--o{ STOCK_MOVEMENTS : has
    WAREHOUSES ||--o{ STOCK_MOVEMENTS : has
    PRODUCTS ||--o{ ALERTS : has
    WAREHOUSES ||--o{ ALERTS : has

    PRODUCTS {
        int id PK
        string sku UK
        string name
    }
    WAREHOUSES {
        int id PK
        string name
        string city
    }
    STOCK_LEVELS {
        int id PK
        int product_id FK
        int warehouse_id FK
        int quantity "check >= 0"
        int reorder_level
        datetime updated_at
    }
    STOCK_MOVEMENTS {
        int id PK
        int product_id FK
        int warehouse_id FK
        string movement_type "IN or OUT"
        int quantity "check > 0"
        datetime created_at
    }
    ALERTS {
        int id PK
        int product_id FK
        int warehouse_id FK
        string alert_type "LOW_STOCK or FAST_DEPLETING"
        string status "OPEN or RESOLVED"
        string message
        datetime created_at
        datetime resolved_at
    }
```

In short:

- products and warehouses are the two main lists.
- stock_levels has one row per product per warehouse (unique on the pair) with the current quantity. Adding a product or warehouse creates its rows with 0 stock.
- stock_movements is every IN and OUT ever recorded. Rows are only added, never changed.
- alerts are written by the alert service. The API only reads them.

Why it looks like this:

- Product and warehouse details are stored once, and other tables point to them by id. The one exception is the alert message, which is saved as plain text and includes the product name and city.
- The current quantity is kept in stock_levels so the dashboard doesn't have to add up the whole history on every load, and so there is exactly one row to lock when stock changes. Every change made through the API is also saved in stock_movements. (The sample data gives each item an opening stock with no movement row, so its history covers the changes since then.)
- The database itself enforces the important rules: quantity can't go below 0, a movement quantity must be above 0, and movement_type, alert_type and status only accept the listed values. Even buggy code can't break these rules.

## API

Responses are JSON. 404 and 409 errors come back as `{"detail": "..."}`. For 422 validation errors, `detail` is a list of the problems.

| Method | Path | What it does |
|---|---|---|
| GET | /products | list products |
| POST | /products | add a product, with 0 stock in every warehouse (409 if the SKU exists) |
| GET | /warehouses | list warehouses |
| POST | /warehouses | add a warehouse, with 0 stock of every product |
| GET | /stock | stock per product per warehouse, optional ?warehouse_id= |
| GET | /movements | recent movements, optional ?product_id=, ?warehouse_id=, ?limit= |
| POST | /movements | record an IN or OUT |
| GET | /movements/daily | IN and OUT totals per day, ?days= (default 30) |
| GET | /alerts | alerts, optional ?status=OPEN or RESOLVED |
| GET | /health | returns {"status": "ok"} if the API is running |
| WS | /ws | live update messages |

POST /movements returns 201 when saved, 404 if that product and warehouse pair doesn't exist, 409 if there isn't enough stock, and 422 if the body is invalid (for example a quantity of 0).

## Alert service

The alert logic is kept fully apart from the API:

- It runs as its own program (backend/alerts), in its own container.
- It has no routes and never imports anything from the API. The API never decides what is an alert.
- The rules are two small functions in alerts/rules.py that don't touch the database, so they are easy to read and test.

The rules:

- Low stock: quantity is at or below the reorder level.
- Fast depleting: the units expected to go out in the next 3 days are more than what's left, so it may run out within 3 days.

An alert is opened when a rule becomes true and resolved when it becomes false again, for example after a restock. There is only ever one open alert of each type per item.

## Forecasting (Prophet)

The "expected to go out in the next 3 days" number comes from a small Prophet forecast in alerts/forecast.py.

- For each item in each warehouse it takes daily sales (OUT) for the 60 days before today, fits Prophet with a weekly pattern, and predicts 3 days, starting with today.
- This can pick up a weekly pattern that a flat average misses, like higher sales on weekends.
- It runs when the alert service starts and then about once a day, not on every sale. Each sale just compares the new quantity with the saved prediction, so normal checks stay fast. While the forecasts are being rebuilt, alert checks wait.
- If an item has fewer than 14 days with sales in that period, or its forecast fails, it falls back to the 7-day average times 3, so one failed forecast doesn't stop alerts.
- Each fast depleting alert says which method was used, "(prophet)" or "(7-day average)".

## Dashboard

The dashboard only shows real data from the API: summary numbers, the stock table (filter by warehouse, low items highlighted), a daily IN vs OUT chart, a form to record movements, alerts (open ones first, then resolved) and the last 10 movements.

It shows a loading state on first load, an error message with a Retry button if the API can't be reached, and the API's own error text when a movement fails (for example "Insufficient stock"). A dot in the header shows whether the live connection is on or reconnecting.

## Real-time updates: WebSockets vs polling

I used WebSockets.

With polling, every browser asks "anything new?" every few seconds. It is simple and works fine for a few users, but most requests come back with nothing, the load grows with the number of open tabs, and updates are still a few seconds late.

With a WebSocket, each browser keeps one connection open and the server pushes a message only when something actually changes. Updates show up in about a second, and there are no repeated requests while nothing changes. The cost is that the server holds open connections and the client has to handle reconnecting.

A few choices that keep it simple and safe:

- The message only says what changed (`{"event": "stock_changed"}` or `{"event": "alerts_changed"}`), not the data. The dashboard then refetches through the normal API, so there is one source of truth, and a missed message is corrected by the next update, a reconnect or a page reload.
- The stock signal is sent inside the same database transaction as the movement, so a movement that fails sends nothing.
- If the connection drops, the client reconnects after 2 seconds and refetches everything.
- The updates only go from server to browser, so Server-Sent Events would also work here. I picked WebSockets because the assignment lists them as a bonus.
- With several api servers, each one only knows its own connections. That still works here because every api instance listens to the same Postgres NOTIFY, so each one updates its own users. For much bigger scale I'd move to something like Redis pub/sub.

## Concurrent updates to the same item

The problem is two people taking stock from the same item at the same time. Both read the same quantity, both pass the "enough stock?" check, and both write. One update gets lost and you can sell stock that doesn't exist.

POST /movements does everything in one transaction:

```
BEGIN;
SELECT ... FROM stock_levels WHERE product_id = ? AND warehouse_id = ? FOR UPDATE;
-- check there is enough stock, else 409 and rollback
UPDATE stock_levels SET quantity = ...;
INSERT INTO stock_movements ...;
COMMIT;
```

`FOR UPDATE` locks that one row. A second request for the same item waits at the SELECT until the first one commits, then reads the new quantity. Other items are not blocked, and normal reads (like the dashboard) are not blocked either. The `quantity >= 0` check constraint is a last safety net.

This is pessimistic locking. Optimistic locking (a version column, retry on conflict) would also work, but stock rows for popular items are exactly where conflicts happen, so waiting is simpler than retrying.

I tested it on freshly seeded data by running backend/concurrency_check.py against the running API. It sends 5 more OUT requests than there is stock for one item, all at once:

```
Starting quantity: 73, sending 78 concurrent OUT requests
201 Created: 73
409 Conflict: 5
Final quantity: 0
PASS
```

## What works

- Products, warehouses, stock levels and movement history in Postgres with migrations and seed data
- Recording IN and OUT movements, race-safe
- Separate alert service for low stock and fast depleting items
- Prophet forecast for the fast depleting rule, with a fallback
- Live dashboard updates over WebSocket, with reconnect
- Dashboard with summary, stock table, daily chart, movement form, alerts and recent movements, including loading and error states
- Whole stack runs with one docker compose command

## Known limitations

- The sample data is generated, not real.
- The forecast is only a simple demo. It hasn't been checked for accuracy against real data or against simpler methods, and the forecasts are kept in memory, so they are rebuilt when the alert service restarts.
- The forecast is slow to react to sudden jumps in sales. A jump today isn't seen until the next daily run, and for the two sample items with a recent spike it expects only about half of what the 7-day average does (both still raise an alert).
- Prophet fits one model per item per warehouse, which took under a second each in a local test. Fine here, slow with thousands of items.
- No login or user roles.
- No editing or deleting of products and warehouses, no dashboard form to add them, and reorder levels can only be changed in the database.
- Only one alert service should run at a time. Two could open the same alert twice, because the one-open-alert rule is enforced in code, not by the database.
- An open alert's message isn't updated as stock changes, so "X left" can be out of date until the alert is resolved.
- WebSocket connections are kept in memory in each API process.
- If the API loses its database listener, it doesn't reconnect, so live updates stop until the API restarts.
- It's set up to run on one machine: the dashboard calls localhost and the API only allows localhost.
- No index on stock_movements by product, warehouse and date. Fine for this data size, needed at scale.
- GET /movements has no maximum limit, and GET /alerts returns every alert ever raised.
- Days in the daily chart are in UTC.
- Running `python seed.py` by hand wipes all data and reseeds. Docker uses `--if-empty`, so it never does that.
- The only automated test is the concurrency check, and it needs the app running.