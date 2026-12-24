# Database Schema: booking_management_db

## Table: availability

Rows: 497

| Column | Type | Nullable | Key |
|---|---|---|---|
| availability_id | INTEGER | NO | PRI |
| employee_id | INTEGER | NO | MUL |
| available_date | DATE | NO |  |
| start_time | TIME | NO |  |
| end_time | TIME | NO |  |
| is_available | TINYINT | YES |  |

## Table: bookings

Rows: 1000

| Column | Type | Nullable | Key |
|---|---|---|---|
| booking_id | INTEGER | NO | PRI |
| customer_id | INTEGER | NO | MUL |
| business_id | INTEGER | NO | MUL |
| employee_id | INTEGER | NO | MUL |
| service_id | INTEGER | NO | MUL |
| booking_date | DATE | NO |  |
| start_time | TIME | NO |  |
| end_time | TIME | NO |  |
| booking_status | VARCHAR(30) | YES |  |
| created_at | TIMESTAMP | YES |  |

## Table: business_owners

Rows: 20

| Column | Type | Nullable | Key |
|---|---|---|---|
| owner_id | INTEGER | NO | PRI |
| owner_name | VARCHAR(150) | NO |  |
| email | VARCHAR(150) | NO |  |
| phone | VARCHAR(20) | YES |  |
| created_at | TIMESTAMP | YES |  |

## Table: businesses

Rows: 30

| Column | Type | Nullable | Key |
|---|---|---|---|
| business_id | INTEGER | NO | PRI |
| owner_id | INTEGER | NO | MUL |
| business_name | VARCHAR(150) | NO |  |
| business_type | VARCHAR(100) | YES |  |
| email | VARCHAR(150) | YES |  |
| phone | VARCHAR(20) | YES |  |
| status | VARCHAR(30) | YES |  |

## Table: customers

Rows: 300

| Column | Type | Nullable | Key |
|---|---|---|---|
| customer_id | INTEGER | NO | PRI |
| first_name | VARCHAR(100) | NO |  |
| last_name | VARCHAR(100) | YES |  |
| email | VARCHAR(150) | NO |  |
| phone | VARCHAR(20) | YES |  |
| created_at | TIMESTAMP | YES |  |

## Table: employees

Rows: 122

| Column | Type | Nullable | Key |
|---|---|---|---|
| employee_id | INTEGER | NO | PRI |
| business_id | INTEGER | NO | MUL |
| employee_name | VARCHAR(150) | NO |  |
| email | VARCHAR(150) | YES |  |
| phone | VARCHAR(20) | YES |  |
| designation | VARCHAR(100) | YES |  |

## Table: locations

Rows: 40

| Column | Type | Nullable | Key |
|---|---|---|---|
| location_id | INTEGER | NO | PRI |
| business_id | INTEGER | NO | MUL |
| city | VARCHAR(100) | YES |  |
| state | VARCHAR(100) | YES |  |
| address | TEXT | YES |  |
| postal_code | VARCHAR(15) | YES |  |

## Table: payments

Rows: 865

| Column | Type | Nullable | Key |
|---|---|---|---|
| payment_id | INTEGER | NO | PRI |
| booking_id | INTEGER | NO | MUL |
| amount | DECIMAL(10, 2) | NO |  |
| payment_method | VARCHAR(50) | YES |  |
| payment_status | VARCHAR(30) | YES |  |
| transaction_date | TIMESTAMP | YES |  |

## Table: reviews

Rows: 400

| Column | Type | Nullable | Key |
|---|---|---|---|
| review_id | INTEGER | NO | PRI |
| customer_id | INTEGER | NO | MUL |
| business_id | INTEGER | NO | MUL |
| booking_id | INTEGER | NO | MUL |
| rating | DECIMAL(2, 1) | YES |  |
| review_text | TEXT | YES |  |
| created_at | TIMESTAMP | YES |  |

## Table: services

Rows: 105

| Column | Type | Nullable | Key |
|---|---|---|---|
| service_id | INTEGER | NO | PRI |
| business_id | INTEGER | NO | MUL |
| service_name | VARCHAR(150) | NO |  |
| description | TEXT | YES |  |
| price | DECIMAL(10, 2) | NO |  |
| duration_minutes | INTEGER | NO |  |

## Foreign Key Relationships

- availability.employee_id → employees.employee_id
- bookings.customer_id → customers.customer_id
- bookings.business_id → businesses.business_id
- bookings.employee_id → employees.employee_id
- bookings.service_id → services.service_id
- businesses.owner_id → business_owners.owner_id
- employees.business_id → businesses.business_id
- locations.business_id → businesses.business_id
- payments.booking_id → bookings.booking_id
- reviews.customer_id → customers.customer_id
- reviews.business_id → businesses.business_id
- reviews.booking_id → bookings.booking_id
- services.business_id → businesses.business_id
