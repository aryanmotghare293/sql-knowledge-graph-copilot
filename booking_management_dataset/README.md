# Booking Management Dataset

Synthetic, interconnected MySQL import dataset for `booking_management_db`.

## Files and row counts
- business_owners.csv
- customers.csv
- businesses.csv
- locations.csv
- employees.csv
- services.csv
- availability.csv
- bookings.csv
- payments.csv
- reviews.csv

## Import order (foreign-key safe)
1. business_owners
2. customers
3. businesses
4. locations
5. employees
6. services
7. availability
8. bookings
9. payments
10. reviews

## MySQL Workbench import
Use Table Data Import Wizard for each CSV in the order above.
Select the matching existing table, comma delimiter, UTF-8, and ensure the first row is treated as column headers.
The CSV columns match the table definitions from the SQL setup.

## Notes
- All records are synthetic and intended for development, SQL practice, and demos.
- IDs are explicit and consistent across foreign-key relationships.
- The dataset covers multiple Indian cities and INR service prices.
- Booking employees and services belong to the same business as each booking.
- Reviews reference completed bookings.
- Payment rows are not one-to-one with bookings; some bookings have no payment row, and payment status includes paid/pending/refunded/failed.
- Availability rows are sample employee schedules; they are not guaranteed to cover every booking slot.
