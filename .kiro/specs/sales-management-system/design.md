# Design Document: Sales Management System

## Overview

The Sales Management System is a Django-based web application designed for internal LAN use. The system provides comprehensive management of customers, products, orders, deliveries, and payments. The architecture follows Django's MVT (Model-View-Template) pattern with a focus on the data layer (models) that enforces business rules and maintains referential integrity.

## Architecture

### Technology Stack

- **Backend Framework**: Django (latest version)
- **Database**: MySQL
- **ORM**: Django ORM
- **Timezone Support**: Enabled (USE_TZ = True)

### Application Structure

```
sales_management/
├── customers/
│   └── models.py (Customer)
├── products/
│   └── models.py (Product)
├── orders/
│   └── models.py (Order, OrderItem)
├── deliveries/
│   └── models.py (Delivery, DeliveryItem)
└── payments/
    └── models.py (Payment)
```

**Note**: For this initial implementation, all models can be consolidated into a single `models.py` file within one Django app for simplicity.

## Components and Interfaces

### 1. Customer Model

**Purpose**: Stores customer information for sales transactions

**Fields**:
- `company_name`: CharField(max_length=255, unique=True) - Primary business identifier
- `tin_number`: CharField(max_length=50) - Tax Identification Number
- `vrn_number`: CharField(max_length=50) - VAT Registration Number
- `company_type`: CharField with choices - Business classification
- `created_at`: DateTimeField(auto_now_add=True) - Record creation timestamp

**Relationships**:
- One-to-Many with Order (via `orders` related_name)
- One-to-Many with Payment (via `payments` related_name)

**Business Logic**:
- `company_name` must be unique across all customers
- `__str__` returns both company_name and admin readability

### 2. Product Model

**Purpose**: Maintains product catalog with pricing tiers

**Fields**:
- `sku`: CharField(max_length=100, unique=True) - Stock Keeping Unit identifier
- `item_name`: CharField(max_length=255) - Product description
- `unit`: CharField with choices - Measurement unit
- `default_price1`: DecimalField(max_digits=12, decimal_places=2) - Primary price tier
- `default_price2`: DecimalField(max_digits=12, decimal_places=2, null=True, blank=True) - Secondary price tier
- `default_price3`: DecimalField(max_digits=12, decimal_places=2, null=True, blank=True) - Tertiary price tier
- `created_at`: DateTimeField(auto_now_add=True) - Record creation timestamp

**Relationships**:
- One-to-Many with OrderItem (implicit via ForeignKey)

**Business Logic**:
- `sku` must be unique across all products
- Unit choices: ['KM', 'M', 'PC', 'SET', 'PKG', 'EA']
- `__str__` returns SKU and item name for identification

### 3. Order Model

**Purpose**: Represents a sales transaction with payment terms

**Fields**:
- `order_number`: CharField(max_length=100, unique=True) - Order identifier
- `customer`: ForeignKey(Customer, on_delete=CASCADE) - Associated customer
- `created_date`: DateField(auto_now_add=True) - Order creation date
- `payment_term`: CharField with choices - Payment arrangement type
- `payment_method`: CharField(max_length=100) - User-defined payment method
- `credit_days`: IntegerField(null=True, blank=True) - Days until payment due
- `cash_percentage`: DecimalField(max_digits=5, decimal_places=2, null=True, blank=True) - Cash portion
- `advance_percentage`: DecimalField(max_digits=5, decimal_places=2, null=True, blank=True) - Advance portion
- `credit_percentage`: DecimalField(max_digits=5, decimal_places=2, null=True, blank=True) - Credit portion
- `vat_rate`: DecimalField(max_digits=4, decimal_places=2, default=18.00) - VAT percentage
- `total_value`: DecimalField(max_digits=12, decimal_places=2, default=0.00) - Calculated order total

**Relationships**:
- Many-to-One with Customer (via `customer` field)
- One-to-Many with OrderItem (via `items` related_name)
- One-to-Many with Delivery (via `deliveries` related_name)

**Business Logic**:
- `order_number` must be unique across all orders
- Payment term choices: ['Instant', 'Credit']
- `total_value` is automatically calculated from associated OrderItems
- Cascade delete when customer is deleted
- `__str__` returns order number and customer name

### 4. OrderItem Model

**Purpose**: Line item linking products to orders with quantity and pricing

**Fields**:
- `order`: ForeignKey(Order, on_delete=CASCADE) - Parent order
- `product`: ForeignKey(Product, on_delete=CASCADE) - Associated product
- `item_price`: DecimalField(max_digits=12, decimal_places=2) - Unit price for this order
- `quantity`: IntegerField(default=1) - Number of units
- `total_price`: DecimalField(max_digits=12, decimal_places=2) - Calculated line total

**Relationships**:
- Many-to-One with Order (via `order` field)
- Many-to-One with Product (via `product` field)
- One-to-Many with DeliveryItem (implicit via ForeignKey)

**Business Logic**:
- `item_price` defaults to product's `default_price1` on creation
- `total_price` is automatically calculated as `item_price * quantity` in save() method
- After save, triggers recalculation of parent Order's `total_value`
- Cascade delete when order or product is deleted
- `__str__` returns order number, product SKU, and quantity

### 5. Delivery Model

**Purpose**: Tracks shipment of products with logistics information

**Fields**:
- `order`: ForeignKey(Order, on_delete=CASCADE) - Associated order
- `delivery_date`: DateField(auto_now_add=True) - Shipment date
- `truck_plate_number`: CharField(max_length=50) - Vehicle identifier
- `driver_name`: CharField(max_length=100) - Driver full name
- `driver_contact`: CharField(max_length=50) - Driver phone/contact
- `driver_license_number`: CharField(max_length=50) - Driver license ID
- `remarks`: TextField(blank=True, null=True) - Additional notes
- `delivery_note_number`: CharField(max_length=100, unique=True, blank=True, null=True) - Official delivery note ID
- `confirmed`: BooleanField(default=False) - Delivery confirmation status

**Relationships**:
- Many-to-One with Order (via `order` field)
- One-to-Many with DeliveryItem (via `delivery_items` related_name)
- Many-to-Many with Payment (via Payment's `related_deliveries` field)

**Business Logic**:
- `delivery_note_number` must be unique when provided
- Cascade delete when order is deleted
- `__str__` returns delivery note number or delivery ID with order number

### 6. DeliveryItem Model

**Purpose**: Tracks delivered quantities for specific order items

**Fields**:
- `delivery`: ForeignKey(Delivery, on_delete=CASCADE) - Parent delivery
- `order_item`: ForeignKey(OrderItem, on_delete=CASCADE) - Associated order item
- `delivered_quantity`: IntegerField(default=0) - Number of units delivered

**Relationships**:
- Many-to-One with Delivery (via `delivery` field)
- Many-to-One with OrderItem (via `order_item` field)

**Business Logic**:
- Same order item can appear in multiple deliveries (partial deliveries)
- Cascade delete when delivery or order item is deleted
- `__str__` returns delivery ID, order item details, and delivered quantity

### 7. Payment Model

**Purpose**: Records customer payments and links them to deliveries

**Fields**:
- `customer`: ForeignKey(Customer, on_delete=CASCADE) - Paying customer
- `payment_date`: DateField(auto_now_add=True) - Payment received date
- `amount`: DecimalField(max_digits=12, decimal_places=2) - Payment amount
- `remarks`: TextField(blank=True, null=True) - Additional notes
- `related_deliveries`: ManyToManyField(Delivery) - Associated deliveries

**Relationships**:
- Many-to-One with Customer (via `customer` field)
- Many-to-Many with Delivery (via `related_deliveries` field)

**Business Logic**:
- One payment can cover multiple deliveries
- Cascade delete when customer is deleted
- `__str__` returns customer name, amount, and payment date

## Data Models

### Entity Relationship Diagram

```mermaid
erDiagram
    Customer ||--o{ Order : "places"
    Customer ||--o{ Payment : "makes"
    Product ||--o{ OrderItem : "included_in"
    Order ||--|{ OrderItem : "contains"
    Order ||--o{ Delivery : "shipped_via"
    OrderItem ||--o{ DeliveryItem : "delivered_as"
    Delivery ||--|{ DeliveryItem : "contains"
    Delivery }o--o{ Payment : "covered_by"

    Customer {
        string company_name UK
        string tin_number
        string vrn_number
        string company_type
        datetime created_at
    }

    Product {
        string sku UK
        string item_name
        string unit
        decimal default_price1
        decimal default_price2
        decimal default_price3
        datetime created_at
    }

    Order {
        string order_number UK
        int customer_id FK
        date created_date
        string payment_term
        string payment_method
        int credit_days
        decimal cash_percentage
        decimal advance_percentage
        decimal credit_percentage
        decimal vat_rate
        decimal total_value
    }

    OrderItem {
        int order_id FK
        int product_id FK
        decimal item_price
        int quantity
        decimal total_price
    }

    Delivery {
        int order_id FK
        date delivery_date
        string truck_plate_number
        string driver_name
        string driver_contact
        string driver_license_number
        text remarks
        string delivery_note_number UK
        boolean confirmed
    }

    DeliveryItem {
        int delivery_id FK
        int order_item_id FK
        int delivered_quantity
    }

    Payment {
        int customer_id FK
        date payment_date
        decimal amount
        text remarks
    }
```

### Cascade Behavior

- **Customer deletion**: Cascades to Orders and Payments
- **Product deletion**: Cascades to OrderItems
- **Order deletion**: Cascades to OrderItems and Deliveries
- **OrderItem deletion**: Cascades to DeliveryItems
- **Delivery deletion**: Cascades to DeliveryItems

## Error Handling

### Model-Level Validation

1. **Unique Constraints**: Django will raise `IntegrityError` for duplicate values in unique fields
2. **Required Fields**: Django will raise `ValidationError` for missing required fields
3. **Decimal Precision**: Django will raise `ValidationError` for values exceeding max_digits or decimal_places
4. **Choice Fields**: Django will raise `ValidationError` for invalid choice values

### Custom Validation in save() Methods

1. **OrderItem.save()**: 
   - Validates quantity > 0
   - Calculates total_price = item_price * quantity
   - Updates parent Order's total_value

2. **Order.save()**:
   - Recalculates total_value from all OrderItems
   - Applies VAT rate to subtotal

### Database Constraints

- All ForeignKey relationships use `on_delete=CASCADE` for referential integrity
- Unique constraints on: company_name, sku, order_number, delivery_note_number
- NOT NULL constraints on all required fields

## Testing Strategy

### Unit Tests

1. **Model Creation Tests**:
   - Test successful creation of each model with valid data
   - Test unique constraint violations
   - Test required field validations

2. **Relationship Tests**:
   - Test ForeignKey relationships (Customer → Order, Order → OrderItem, etc.)
   - Test ManyToMany relationships (Payment ↔ Delivery)
   - Test cascade deletion behavior

3. **Business Logic Tests**:
   - Test OrderItem total_price calculation
   - Test Order total_value calculation
   - Test default value assignments (item_price from product)

4. **String Representation Tests**:
   - Test __str__ methods return expected formats

### Integration Tests

1. **Complete Order Flow**:
   - Create Customer → Create Order → Add OrderItems → Verify total_value

2. **Delivery Flow**:
   - Create Order with Items → Create Delivery → Add DeliveryItems → Verify quantities

3. **Payment Flow**:
   - Create Customer → Create Orders → Create Deliveries → Record Payment → Link to Deliveries

### Data Integrity Tests

1. Test that deleting a Customer cascades to Orders and Payments
2. Test that deleting a Product cascades to OrderItems
3. Test that deleting an Order cascades to OrderItems and Deliveries
4. Test that OrderItem can appear in multiple DeliveryItems

## Implementation Notes

### DecimalField Usage

All monetary and percentage values use `DecimalField` to avoid floating-point precision issues:
- Money fields: `max_digits=12, decimal_places=2` (supports up to 9,999,999,999.99)
- Percentage fields: `max_digits=5, decimal_places=2` (supports 0.00 to 100.00)
- VAT rate: `max_digits=4, decimal_places=2` (supports 0.00 to 99.99)

### Auto-Calculation Logic

**OrderItem.save()**:
```python
def save(self, *args, **kwargs):
    # Calculate line total
    self.total_price = self.item_price * self.quantity
    super().save(*args, **kwargs)
    # Update parent order total
    self.order.update_total_value()
```

**Order.update_total_value()**:
```python
def update_total_value(self):
    from django.db.models import Sum
    subtotal = self.items.aggregate(Sum('total_price'))['total_price__sum'] or 0
    self.total_value = subtotal * (1 + self.vat_rate / 100)
    self.save(update_fields=['total_value'])
```

### Admin Interface Considerations

- All models include `verbose_name` and `verbose_name_plural` for readability
- `__str__` methods provide meaningful representations
- Related names are descriptive (e.g., `orders`, `items`, `delivery_items`)

### MySQL-Specific Considerations

- Use `utf8mb4` character set for full Unicode support
- Ensure proper indexing on ForeignKey fields (Django handles this automatically)
- Consider adding database indexes on frequently queried fields (company_name, sku, order_number)
