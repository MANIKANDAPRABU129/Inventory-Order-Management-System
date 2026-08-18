# Inventory & Order Management System

FastAPI backend for inventory, products, categories, orders, payments, reviews, notifications, dashboards, and file uploads.

The application is configured for PostgreSQL. The default database URL is `postgresql+psycopg2://postgres:123@localhost:5432/order_management_db`.

## Tech Stack

- FastAPI
- SQLAlchemy ORM
- PostgreSQL
- Pydantic v2
- JWT authentication
- Alembic migrations
- BackgroundTasks for notification dispatch hooks

## Project Structure

```text
app/
  api/
    deps.py
    routes/
  core/
    config.py
    security.py
  db/
    base.py
    init_db.py
    seed.py
    session.py
  models/
  repositories/
  schemas/
  services/
  main.py
docs/
  postman_collection.json
  schema.md
migrations/
uploads/
data/
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
createdb -U postgres order_management_db
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload
```

If `createdb` is not available, create the database manually in pgAdmin or psql:

```sql
CREATE DATABASE order_management_db;
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
GET /health
```

## Demo Users

Run `python -m app.db.seed` to create these accounts:

| Role | Email | Password |
| --- | --- | --- |
| Admin | admin@example.com | Password@123 |
| Staff | staff@example.com | Password@123 |
| Customer | customer@example.com | Password@123 |

If the database is empty, the first user registered through `/auth/register` may request any role. After that, public registration creates customers only. Admin users can create staff/admin users through `/auth/users`.

## Main API Groups

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/profile`
- `PUT /auth/profile`
- `PUT /auth/change-password`
- `POST /auth/profile/image`
- `POST /categories`
- `GET /categories`
- `GET /categories/{id}`
- `PUT /categories/{id}`
- `DELETE /categories/{id}`
- `POST /products`
- `GET /products`
- `GET /products/{id}`
- `PUT /products/{id}`
- `POST /products/{id}/image`
- `DELETE /products/{id}`
- `POST /inventory`
- `GET /inventory`
- `GET /inventory/{product_id}`
- `PUT /inventory/{product_id}`
- `POST /inventory/{product_id}/add-stock`
- `POST /inventory/{product_id}/remove-stock`
- `GET /inventory/low-stock`
- `POST /orders`
- `GET /orders`
- `GET /orders/{id}`
- `PUT /orders/{id}/confirm`
- `PUT /orders/{id}/ship`
- `PUT /orders/{id}/deliver`
- `PUT /orders/{id}/cancel`
- `POST /payments`
- `GET /payments/{id}`
- `POST /payments/{id}/refund`
- `POST /reviews`
- `GET /reviews/product/{product_id}`
- `PUT /reviews/{id}`
- `DELETE /reviews/{id}`
- `GET /notifications`
- `PUT /notifications/{id}/read`
- `GET /dashboard/admin`
- `GET /dashboard/staff`
- `GET /dashboard/customer`

## Business Rules Covered

- JWT authentication and role-based access control.
- Category names and product SKUs are unique.
- Product stock cannot become negative.
- Customers cannot order inactive or unavailable products.
- Backend calculates order totals.
- Stock is reduced when an order is created.
- Pending orders can be confirmed or cancelled.
- Confirmed orders can be shipped or cancelled.
- Shipped orders can be delivered.
- Delivered and cancelled orders are terminal states.
- Cancelling an order restores stock.
- A payment cannot be duplicated for one order.
- A refunded payment cannot be refunded again.
- Only delivered orders can be reviewed.
- A customer can review a product only if the delivered order contains it.
- Duplicate reviews for the same customer, product, and order are prevented.
- Notifications are generated for order, payment, and low-stock events.
- Image uploads validate content type and size.

## Useful Filters

Products:

```text
GET /products?q=phone&category_id=1&min_price=100&max_price=20000&status=active&page=1&page_size=20
```

Categories:

```text
GET /categories?q=elect&status=active
```

Orders:

```text
GET /orders?status=pending&page=1&page_size=20
```
