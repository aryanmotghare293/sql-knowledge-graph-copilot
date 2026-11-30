# Booking Management Database Schema

## Table: availability

| Column | Type | Nullable | Key |
|---|---|---|---|
| availability_id | int | NO | PRI |
| employee_id | int | NO | MUL |
| available_date | date | NO |  |
| start_time | time | NO |  |
| end_time | time | NO |  |
| is_available | tinyint(1) | YES |  |

## Table: bookings

| Column | Type | Nullable | Key |
|---|---|---|---|
| booking_id | int | NO | PRI |
| customer_id | int | NO | MUL |
| business_id | int | NO | MUL |
| employee_id | int | NO | MUL |
| service_id | int | NO | MUL |
| booking_date | date | NO |  |
| start_time | time | NO |  |
| end_time | time | NO |  |
| booking_status | varchar(30) | YES |  |
| created_at | timestamp | YES |  |

## Table: business_owners

| Column | Type | Nullable | Key |
|---|---|---|---|
| owner_id | int | NO | PRI |
| owner_name | varchar(150) | NO |  |
| email | varchar(150) | NO | UNI |
| phone | varchar(20) | YES |  |
| created_at | timestamp | YES |  |

## Table: businesses

| Column | Type | Nullable | Key |
|---|---|---|---|
| business_id | int | NO | PRI |
| owner_id | int | NO | MUL |
| business_name | varchar(150) | NO |  |
| business_type | varchar(100) | YES |  |
| email | varchar(150) | YES |  |
| phone | varchar(20) | YES |  |
| status | varchar(30) | YES |  |

## Table: customers

| Column | Type | Nullable | Key |
|---|---|---|---|
| customer_id | int | NO | PRI |
| first_name | varchar(100) | NO |  |
| last_name | varchar(100) | YES |  |
| email | varchar(150) | NO | UNI |
| phone | varchar(20) | YES |  |
| created_at | timestamp | YES |  |

## Table: employees

| Column | Type | Nullable | Key |
|---|---|---|---|
| employee_id | int | NO | PRI |
| business_id | int | NO | MUL |
| employee_name | varchar(150) | NO |  |
| email | varchar(150) | YES |  |
| phone | varchar(20) | YES |  |
| designation | varchar(100) | YES |  |

## Table: locations

| Column | Type | Nullable | Key |
|---|---|---|---|
| location_id | int | NO | PRI |
| business_id | int | NO | MUL |
| city | varchar(100) | YES |  |
| state | varchar(100) | YES |  |
| address | text | YES |  |
| postal_code | varchar(15) | YES |  |

## Table: payments

| Column | Type | Nullable | Key |
|---|---|---|---|
| payment_id | int | NO | PRI |
| booking_id | int | NO | MUL |
| amount | decimal(10,2) | NO |  |
| payment_method | varchar(50) | YES |  |
| payment_status | varchar(30) | YES |  |
| transaction_date | timestamp | YES |  |

## Table: reviews

| Column | Type | Nullable | Key |
|---|---|---|---|
| review_id | int | NO | PRI |
| customer_id | int | NO | MUL |
| business_id | int | NO | MUL |
| booking_id | int | NO | MUL |
| rating | decimal(2,1) | YES |  |
| review_text | text | YES |  |
| created_at | timestamp | YES |  |

## Table: services

| Column | Type | Nullable | Key |
|---|---|---|---|
| service_id | int | NO | PRI |
| business_id | int | NO | MUL |
| service_name | varchar(150) | NO |  |
| description | text | YES |  |
| price | decimal(10,2) | NO |  |
| duration_minutes | int | NO |  |

## Foreign Key Relationships

- availability.employee_id → employees.employee_id
- bookings.business_id → businesses.business_id
- bookings.customer_id → customers.customer_id
- bookings.employee_id → employees.employee_id
- bookings.service_id → services.service_id
- businesses.owner_id → business_owners.owner_id
- employees.business_id → businesses.business_id
- locations.business_id → businesses.business_id
- payments.booking_id → bookings.booking_id
- reviews.booking_id → bookings.booking_id
- reviews.business_id → businesses.business_id
- reviews.customer_id → customers.customer_id
- services.business_id → businesses.business_id
