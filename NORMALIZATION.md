# Normalization Report

## Project
Online Food Ordering System

## Original Functional Dependencies

Customers: customer_id -> customer_name, email, phone, registered_date, metadata_created_by

Restaurants: restaurant_id -> restaurant_name, location, open_date, metadata_source

Menu_Items: item_id -> restaurant_id, item_name, category, price, created_at, metadata_added_by

Orders original version: order_id -> customer_id, item_id, order_date, delivery_date, order_status, metadata_order_channel

Payments: payment_id -> order_id, amount, payment_method, payment_status, created_at, metadata_entry_source

## Anomaly Identification

The original Orders table directly stored item_id. This caused a problem because one order could only contain one menu item. If the same order contained multiple items, order information would have to be repeated.

Insertion anomaly: a multi-item order could not be inserted cleanly without duplicating order-level data.

Update anomaly: changing order_status could require updating several repeated rows.

Deletion anomaly: deleting an item row could accidentally remove the only record of an order.

## Decomposition Steps

The original Orders table was decomposed into two tables:

Orders:
- order_id
- customer_id
- order_date
- delivery_date
- order_status
- metadata_order_channel

Order_Items:
- order_item_id
- order_id
- item_id
- quantity
- line_total
- created_at
- metadata_added_by

This separates order-level data from item-level data.

## Final Relational Schema in 3NF

Customers(customer_id PK, customer_name, email UNIQUE, phone, registered_date, metadata_created_by)

Restaurants(restaurant_id PK, restaurant_name, location, open_date, metadata_source)

Menu_Items(item_id PK, restaurant_id FK, item_name, category, price, created_at, metadata_added_by)

Orders(order_id PK, customer_id FK, order_date, delivery_date, order_status, metadata_order_channel)

Order_Items(order_item_id PK, order_id FK, item_id FK, quantity, line_total, created_at, metadata_added_by)

Payments(payment_id PK, order_id FK UNIQUE, amount, payment_method, payment_status, created_at, metadata_entry_source)

## 3NF Justification

The final schema is in Third Normal Form because each table has a primary key, all non-key attributes depend on the key, and no non-key attribute depends on another non-key attribute.
