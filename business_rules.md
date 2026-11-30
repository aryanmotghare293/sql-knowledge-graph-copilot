
# Booking Management System - Business Rules

## 1. Database Overview

This database represents a multi-business booking management
platform.

It manages:
- Business owners
- Businesses
- Customers
- Employees
- Services
- Locations
- Employee availability
- Bookings
- Payments
- Customer reviews

Currency: INR (Indian Rupees).

## 2. Booking Status Rules

The bookings table contains booking_status.

Possible statuses:

- completed: Service was completed.
- confirmed: Booking was confirmed.
- pending: Booking is awaiting confirmation.
- cancelled: Booking was cancelled.
- no_show: Customer did not attend.

Rules:
- Count completed bookings using
  booking_status = 'completed'.
- Do not treat confirmed or pending bookings
  as completed.
- Calculate cancellation rate using
  cancelled bookings / total bookings.
- Exclude cancelled bookings when calculating
  completed service performance.

## 3. Payment and Revenue Rules

The payments table contains:

- payment_id
- booking_id
- amount
- payment_method
- payment_status
- transaction_date

Possible payment statuses:

- paid
- failed
- pending
- refunded

Rules:

- Use payments.amount for payment analysis.
- Use payment_status = 'paid' when calculating
  gross successful-payment amount.
- Use SUM(payments.amount) for total successful
  payment amount.
- Do not use services.price as actual revenue.
- Use payments.transaction_date for payment trends.
- Do not automatically subtract refunded payments
  from paid amounts. Refund modeling requires
  clarification of the transaction structure.

Important:
Call this metric "gross successful-payment amount",
not net revenue, unless refund accounting is verified.

## 4. Business Owner Revenue Analysis

Relationship path:

business_owners
    -> businesses
    -> bookings
    -> payments

Rules:

- Join business_owners to businesses using owner_id.
- Join businesses to bookings using business_id.
- Join bookings to payments using booking_id.
- Filter paid payments for gross successful-payment
  amount.
- Group results by owner_id and owner_name.
- Rank owners by total amount in descending order.
- Use LIMIT 1 when only the highest-ranked owner
  is requested.

## 5. Customer Analytics

Relationship:

customers -> bookings

Rules:

- Use customer_id to identify customers.
- Use COUNT(DISTINCT booking_id) for booking counts.
- Use customers.created_at for customer registration
  trends.
- Use payments for customer payment analysis.
- Avoid duplicate customer counts after joining
  multiple tables.

## 6. Employee Analytics

Relationship:

employees -> bookings

Rules:

- Use employee_id to identify employees.
- Count completed bookings using booking_status.
- Group employee performance by employee_id.
- Employees belong to businesses through business_id.
- Do not assume every employee works for every business.

## 7. Service Analytics

Relationship:

services -> bookings

Rules:

- Use service_id to identify services.
- Count bookings to identify popular services.
- Use completed bookings when measuring completed
  service performance.
- Use services.price only for listed service prices,
  not actual payment revenue.

## 8. Review and Rating Analytics

Relationship:

reviews -> customers
reviews -> businesses
reviews -> bookings

Rules:

- Use reviews.rating for rating analysis.
- Use AVG(rating) for average ratings.
- Use COUNT(review_id) for review counts.
- Exclude NULL ratings from average calculations.
- Use a minimum review count when ranking businesses
  to avoid misleading results from very few reviews.

## 9. Location Analytics

Relationship:

locations -> businesses

Rules:

- Use city and state for geographical analysis.
- Use business_id to connect locations with businesses.
- Count distinct businesses when measuring business
  presence by city.

## 10. SQL Generation Rules

When generating SQL:

1. Use only tables and columns present in the schema.
2. Follow actual foreign-key relationships.
3. Never invent column names.
4. Use explicit JOIN conditions.
5. Avoid duplicate aggregation in one-to-many joins.
6. Use COUNT(DISTINCT ...) where appropriate.
7. Use appropriate date columns for time-based analysis.
8. Use CTEs when they improve query readability.
9. Use window functions for ranking when appropriate.
10. Generate read-only SELECT queries only.

## 11. Important Data Integrity Considerations

- Each booking references a customer, business,
  employee and service.
- Employees belong to businesses.
- Services belong to businesses.
- A booking's employee and service should belong
  to the same business as the booking.
- Payments reference bookings.
- Reviews reference customers, businesses and bookings.

Validate cross-business employee/service assignments
before assuming all records are consistent.

## 12. Query Accuracy

Before generating a query, identify:

- What business metric is requested?
- Which table stores the actual metric?
- Which tables are required to connect the entities?
- Which status filters apply?
- Could joins duplicate the aggregated values?
- Which date column is appropriate?

Prefer correct business logic over generating
a shorter SQL query.
