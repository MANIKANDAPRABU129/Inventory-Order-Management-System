# Database Schema

```mermaid
erDiagram
    USERS ||--o{ ORDERS : places
    USERS ||--o{ REVIEWS : writes
    USERS ||--o{ NOTIFICATIONS : receives
    USERS ||--o{ FILE_ASSETS : uploads
    CATEGORIES ||--o{ PRODUCTS : contains
    PRODUCTS ||--|| INVENTORY : tracks
    PRODUCTS ||--o{ ORDER_ITEMS : appears_in
    PRODUCTS ||--o{ REVIEWS : receives
    ORDERS ||--o{ ORDER_ITEMS : has
    ORDERS ||--|| PAYMENTS : paid_by
    ORDERS ||--o{ REVIEWS : enables
    FILE_ASSETS ||--o| PRODUCTS : product_image
    FILE_ASSETS ||--o| USERS : profile_image
```

## Key Constraints

- `users.email` is unique.
- `categories.name` is unique.
- `products.sku` is unique.
- `inventory.product_id` is unique.
- `payments.order_id` is unique.
- `reviews.customer_id + product_id + order_id` is unique.
- `reviews.rating` must be between 1 and 5.

