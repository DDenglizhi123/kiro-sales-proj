# Implementation Plan

- [x] 1. Set up Django project structure and database configuration
  - Create Django project and main app for sales management
  - Configure MySQL database connection in settings.py
  - Set USE_TZ = True for timezone support
  - Configure INSTALLED_APPS with the new app
  - _Requirements: 8.5_

- [x] 2. Implement Customer model
  - Create Customer model with company_name, tin_number, vrn_number, company_type, and created_at fields
  - Add unique constraint on company_name
  - Define company_type choices: ['REA Contractor', 'Contractor', 'Company', 'Individual', 'Others']
  - Implement __str__ method returning company_name
  - Add verbose_name and verbose_name_plural for admin
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 8.4_

- [x] 3. Implement Product model
  - Create Product model with sku, item_name, unit, default_price1, default_price2, default_price3, and created_at fields
  - Add unique constraint on sku
  - Define unit choices: ['KM', 'M', 'PC', 'SET', 'PKG', 'EA']
  - Use DecimalField(max_digits=12, decimal_places=2) for all price fields
  - Implement __str__ method returning sku and item_name
  - Add verbose_name and verbose_name_plural for admin
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 8.1, 8.4_

- [x] 4. Implement Order model with payment terms
  - Create Order model with order_number, customer ForeignKey, created_date, payment_term, payment_method, credit_days, cash_percentage, advance_percentage, credit_percentage, vat_rate, and total_value fields
  - Add unique constraint on order_number
  - Define payment_term choices: ['Instant', 'Credit']
  - Set ForeignKey to Customer with on_delete=CASCADE and related_name='orders'
  - Set vat_rate default to 18.00
  - Set total_value default to 0.00
  - Use DecimalField with appropriate precision for percentage and monetary fields
  - Implement __str__ method returning order_number and customer name
  - Add verbose_name and verbose_name_plural for admin
  - _Requirements: 3.1, 3.2, 3.4, 3.5, 3.6, 3.7, 3.9, 8.1, 8.2, 8.4, 8.7_

- [x] 5. Implement OrderItem model with auto-calculation
  - Create OrderItem model with order ForeignKey, product ForeignKey, item_price, quantity, and total_price fields
  - Set ForeignKey to Order with on_delete=CASCADE and related_name='items'
  - Set ForeignKey to Product with on_delete=CASCADE
  - Set quantity default to 1
  - Use DecimalField(max_digits=12, decimal_places=2) for price fields
  - Implement save() method to calculate total_price as item_price * quantity
  - Implement save() method to trigger Order.update_total_value() after saving
  - Implement __str__ method returning order number, product SKU, and quantity
  - Add verbose_name and verbose_name_plural for admin
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 8.1, 8.4, 8.8_

- [x] 6. Add Order total_value calculation method
  - Implement update_total_value() method in Order model
  - Calculate subtotal by summing all OrderItem total_price values
  - Apply VAT rate to subtotal: total_value = subtotal * (1 + vat_rate / 100)
  - Use update_fields parameter to save only total_value
  - _Requirements: 3.8, 8.1_

- [x] 7. Implement Delivery model
  - Create Delivery model with order ForeignKey, delivery_date, truck_plate_number, driver_name, driver_contact, driver_license_number, remarks, delivery_note_number, and confirmed fields
  - Set ForeignKey to Order with on_delete=CASCADE and related_name='deliveries'
  - Add unique constraint on delivery_note_number with blank=True, null=True
  - Set confirmed default to False
  - Implement __str__ method returning delivery_note_number or delivery ID with order number
  - Add verbose_name and verbose_name_plural for admin
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 8.4_

- [x] 8. Implement DeliveryItem model
  - Create DeliveryItem model with delivery ForeignKey, order_item ForeignKey, and delivered_quantity fields
  - Set ForeignKey to Delivery with on_delete=CASCADE and related_name='delivery_items'
  - Set ForeignKey to OrderItem with on_delete=CASCADE
  - Set delivered_quantity default to 0
  - Implement __str__ method returning delivery ID, order item details, and delivered quantity
  - Add verbose_name and verbose_name_plural for admin
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 8.4_

- [x] 9. Implement Payment model with ManyToMany relationship
  - Create Payment model with customer ForeignKey, payment_date, amount, remarks, and related_deliveries ManyToManyField
  - Set ForeignKey to Customer with on_delete=CASCADE and related_name='payments'
  - Set ManyToManyField to Delivery with related_name='payments'
  - Use DecimalField(max_digits=12, decimal_places=2) for amount
  - Implement __str__ method returning customer name, amount, and payment date
  - Add verbose_name and verbose_name_plural for admin
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 8.1, 8.4_

- [x] 10. Create and apply database migrations
  - Run python manage.py makemigrations to generate migration files
  - Review generated migrations for correctness
  - Run python manage.py migrate to apply migrations to MySQL database
  - Verify all tables, relationships, and constraints are created correctly
  - _Requirements: All requirements_

- [x] 11. Register models with Django admin
  - Create admin.py and register all models (Customer, Product, Order, OrderItem, Delivery, DeliveryItem, Payment)
  - Configure admin list_display for each model to show key fields
  - Add search_fields for searchable models
  - Configure inline editing for OrderItem within Order admin
  - Configure inline editing for DeliveryItem within Delivery admin
  - _Requirements: 1.5, 2.6, 3.10, 5.7, 7.6_

- [x] 12. Write model validation tests
  - [x] 12.1 Write unit tests for Customer model
    - Test customer creation with valid data
    - Test company_name unique constraint
    - Test company_type choices validation
    - Test __str__ method output
    - _Requirements: 1.1, 1.2, 1.3_
  - [x] 12.2 Write unit tests for Product model
    - Test product creation with valid data
    - Test sku unique constraint
    - Test unit choices validation
    - Test decimal field precision for prices
    - Test __str__ method output
    - _Requirements: 2.1, 2.2, 2.3, 2.4_
  - [x] 12.3 Write unit tests for Order model
    - Test order creation with valid data
    - Test order_number unique constraint
    - Test payment_term choices validation
    - Test ForeignKey relationship with Customer
    - Test __str__ method output
    - _Requirements: 3.1, 3.2, 3.4_

- [x] 13. Write business logic tests
  - [x] 13.1 Write tests for OrderItem calculations
    - Test total_price calculation (item_price * quantity)
    - Test default item_price from product's default_price1
    - Test Order total_value update after OrderItem save
    - _Requirements: 4.2, 4.5_
  - [x] 13.2 Write tests for Order total_value calculation
    - Test total_value calculation with single OrderItem
    - Test total_value calculation with multiple OrderItems
    - Test VAT rate application to subtotal
    - _Requirements: 3.8_

- [x] 14. Write relationship and cascade tests
  - [x] 14.1 Write tests for cascade deletion
    - Test Customer deletion cascades to Orders and Payments
    - Test Product deletion cascades to OrderItems
    - Test Order deletion cascades to OrderItems and Deliveries
    - Test OrderItem deletion cascades to DeliveryItems
    - Test Delivery deletion cascades to DeliveryItems
    - _Requirements: 8.6, 8.7, 8.8_
  - [x] 14.2 Write tests for ManyToMany relationships
    - Test Payment can be linked to multiple Deliveries
    - Test Delivery can be linked to multiple Payments
    - Test OrderItem can appear in multiple DeliveryItems
    - _Requirements: 6.3, 7.4_
