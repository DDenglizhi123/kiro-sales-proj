# Requirements Document

## Introduction

This document specifies the requirements for an internal LAN-based sales management web application. The system will manage customers, products, orders, deliveries, and payments for office use within a local network. The application uses Django as the backend framework with MySQL as the database.

## Glossary

- **Sales System**: The Django web application that manages sales operations
- **Authorized User**: An authenticated user with permissions to perform CRUD operations
- **Customer Record**: A business entity that purchases products
- **Product Record**: An inventory item available for sale
- **Order**: A sales transaction containing one or more products for a customer
- **Order Item**: A line item within an order representing a specific product and quantity
- **Delivery**: A shipment of ordered products to a customer
- **Delivery Item**: A line item within a delivery representing delivered quantity of an order item
- **Payment**: A financial transaction recording customer payment
- **VAT**: Value Added Tax applied to orders
- **Credit Term**: Payment arrangement allowing deferred payment

## Requirements

### Requirement 1: Customer Management

**User Story:** As an authorized user, I want to manage customer records, so that I can maintain accurate customer information for sales transactions

#### Acceptance Criteria

1. THE Sales System SHALL store customer records with company_name as a required unique identifier
2. THE Sales System SHALL store tin_number, vrn_number, and company_type for each customer record
3. THE Sales System SHALL provide company_type options of 'REA Contractor', 'Contractor', 'Company', 'Individual', and 'Others'
4. WHEN an authorized user creates a customer record, THE Sales System SHALL automatically record the creation timestamp
5. THE Sales System SHALL allow authorized users to create, update, search, and delete customer records

### Requirement 2: Product Management

**User Story:** As an authorized user, I want to manage product records, so that I can maintain an accurate inventory catalog with pricing information

#### Acceptance Criteria

1. THE Sales System SHALL store product records with sku as a required unique identifier
2. THE Sales System SHALL store item_name, unit, and up to three price tiers for each product record
3. THE Sales System SHALL provide unit options of 'KM', 'M', 'PC', 'SET', 'PKG', and 'EA'
4. THE Sales System SHALL require default_price1 and allow optional default_price2 and default_price3
5. WHEN an authorized user creates a product record, THE Sales System SHALL automatically record the creation timestamp
6. THE Sales System SHALL allow authorized users to create, update, search, and delete product records

### Requirement 3: Order Management

**User Story:** As an authorized user, I want to create and manage orders, so that I can record customer purchases with accurate pricing and payment terms

#### Acceptance Criteria

1. THE Sales System SHALL store order records with order_number as a required unique identifier
2. THE Sales System SHALL associate each order with exactly one customer record
3. THE Sales System SHALL require at least one order item for each order
4. THE Sales System SHALL store payment_term options of 'Instant' or 'Credit'
5. WHEN payment_term is 'Credit', THE Sales System SHALL allow storage of credit_days
6. THE Sales System SHALL store cash_percentage, advance_percentage, and credit_percentage for payment allocation
7. THE Sales System SHALL apply a VAT rate with a default value of 18.00 percent
8. THE Sales System SHALL automatically calculate and store total_value for each order
9. WHEN an authorized user creates an order, THE Sales System SHALL automatically record the creation date
10. THE Sales System SHALL allow authorized users to create, update, search, and delete order records

### Requirement 4: Order Item Management

**User Story:** As an authorized user, I want to add products to orders, so that I can specify quantities and prices for each product in a sale

#### Acceptance Criteria

1. THE Sales System SHALL associate each order item with exactly one order and exactly one product
2. WHEN an order item is created, THE Sales System SHALL default item_price to the product's default_price1
3. THE Sales System SHALL allow authorized users to override the default item_price
4. THE Sales System SHALL store quantity with a default value of 1
5. WHEN an order item is saved, THE Sales System SHALL automatically calculate total_price as item_price multiplied by quantity
6. WHEN an order item is deleted, THE Sales System SHALL delete the associated order if no other items exist

### Requirement 5: Delivery Management

**User Story:** As an authorized user, I want to manage product deliveries, so that I can track shipments to customers with driver and vehicle information

#### Acceptance Criteria

1. THE Sales System SHALL associate each delivery with exactly one order
2. THE Sales System SHALL store truck_plate_number, driver_name, driver_contact, and driver_license_number for each delivery
3. THE Sales System SHALL allow optional remarks and delivery_note_number for each delivery
4. THE Sales System SHALL ensure delivery_note_number is unique when provided
5. WHEN an authorized user creates a delivery, THE Sales System SHALL automatically record the delivery date
6. THE Sales System SHALL store a confirmed status with a default value of false
7. THE Sales System SHALL allow authorized users to create, update, search, and delete delivery records

### Requirement 6: Delivery Item Management

**User Story:** As an authorized user, I want to specify delivered quantities for order items, so that I can track partial or complete deliveries

#### Acceptance Criteria

1. THE Sales System SHALL associate each delivery item with exactly one delivery and exactly one order item
2. THE Sales System SHALL store delivered_quantity with a default value of 0
3. THE Sales System SHALL allow the same order item to appear in multiple delivery items across different deliveries
4. WHEN a delivery is deleted, THE Sales System SHALL delete all associated delivery items

### Requirement 7: Payment Management

**User Story:** As an authorized user, I want to record customer payments, so that I can track financial transactions and link them to deliveries

#### Acceptance Criteria

1. THE Sales System SHALL associate each payment with exactly one customer
2. THE Sales System SHALL store payment amount as a decimal value with 2 decimal places
3. THE Sales System SHALL allow optional remarks for each payment
4. THE Sales System SHALL allow a payment to be associated with multiple deliveries
5. WHEN an authorized user creates a payment, THE Sales System SHALL automatically record the payment date
6. THE Sales System SHALL allow authorized users to create, update, search, and delete payment records

### Requirement 8: Data Integrity and Validation

**User Story:** As a system administrator, I want the system to maintain data integrity, so that business rules are enforced at the database level

#### Acceptance Criteria

1. THE Sales System SHALL use decimal fields with appropriate precision for all monetary values
2. THE Sales System SHALL use decimal fields with appropriate precision for all percentage values
3. THE Sales System SHALL provide human-readable string representations for all model instances
4. THE Sales System SHALL include verbose names for all models to support admin interface readability
5. THE Sales System SHALL operate with timezone awareness enabled
6. WHEN an order item is deleted and it is the last item in an order, THE Sales System SHALL cascade delete the order
7. WHEN a customer is deleted, THE Sales System SHALL cascade delete all associated orders and payments
8. WHEN a product is deleted, THE Sales System SHALL cascade delete all associated order items
