from django.test import TestCase
from django.db import IntegrityError
from django.core.exceptions import ValidationError
from decimal import Decimal
from .models import Customer, Product, Order


class CustomerModelTest(TestCase):
    """Unit tests for Customer model"""
    
    def test_customer_creation_with_valid_data(self):
        """Test creating a customer with valid data"""
        customer = Customer.objects.create(
            company_name="Test Company Ltd",
            tin_number="123456789",
            vrn_number="VRN123456",
            company_type="Company"
        )
        self.assertEqual(customer.company_name, "Test Company Ltd")
        self.assertEqual(customer.tin_number, "123456789")
        self.assertEqual(customer.vrn_number, "VRN123456")
        self.assertEqual(customer.company_type, "Company")
        self.assertIsNotNone(customer.created_at)
    
    def test_company_name_unique_constraint(self):
        """Test that company_name must be unique"""
        Customer.objects.create(
            company_name="Unique Company",
            tin_number="111111111",
            vrn_number="VRN111111",
            company_type="Company"
        )
        with self.assertRaises(IntegrityError):
            Customer.objects.create(
                company_name="Unique Company",
                tin_number="222222222",
                vrn_number="VRN222222",
                company_type="Individual"
            )
    
    def test_company_type_choices_validation(self):
        """Test that company_type accepts valid choices"""
        valid_types = ['REA Contractor', 'Contractor', 'Company', 'Individual', 'Others']
        for company_type in valid_types:
            customer = Customer.objects.create(
                company_name=f"Test {company_type} Company",
                tin_number="123456789",
                vrn_number="VRN123456",
                company_type=company_type
            )
            self.assertEqual(customer.company_type, company_type)
    
    def test_customer_str_method(self):
        """Test __str__ method returns company_name"""
        customer = Customer.objects.create(
            company_name="String Test Company",
            tin_number="123456789",
            vrn_number="VRN123456",
            company_type="Company"
        )
        self.assertEqual(str(customer), "String Test Company")


class ProductModelTest(TestCase):
    """Unit tests for Product model"""
    
    def test_product_creation_with_valid_data(self):
        """Test creating a product with valid data"""
        product = Product.objects.create(
            sku="PROD-001",
            item_name="Test Product",
            unit="PC",
            default_price1=Decimal("100.50"),
            default_price2=Decimal("95.00"),
            default_price3=Decimal("90.00")
        )
        self.assertEqual(product.sku, "PROD-001")
        self.assertEqual(product.item_name, "Test Product")
        self.assertEqual(product.unit, "PC")
        self.assertEqual(product.default_price1, Decimal("100.50"))
        self.assertEqual(product.default_price2, Decimal("95.00"))
        self.assertEqual(product.default_price3, Decimal("90.00"))
        self.assertIsNotNone(product.created_at)
    
    def test_sku_unique_constraint(self):
        """Test that sku must be unique"""
        Product.objects.create(
            sku="UNIQUE-SKU",
            item_name="First Product",
            unit="PC",
            default_price1=Decimal("100.00")
        )
        with self.assertRaises(IntegrityError):
            Product.objects.create(
                sku="UNIQUE-SKU",
                item_name="Second Product",
                unit="M",
                default_price1=Decimal("200.00")
            )
    
    def test_unit_choices_validation(self):
        """Test that unit accepts valid choices"""
        valid_units = ['KM', 'M', 'PC', 'SET', 'PKG', 'EA']
        for unit in valid_units:
            product = Product.objects.create(
                sku=f"SKU-{unit}",
                item_name=f"Product with {unit} unit",
                unit=unit,
                default_price1=Decimal("100.00")
            )
            self.assertEqual(product.unit, unit)
    
    def test_decimal_field_precision_for_prices(self):
        """Test decimal field precision for price fields"""
        product = Product.objects.create(
            sku="PRICE-TEST",
            item_name="Price Test Product",
            unit="PC",
            default_price1=Decimal("9999999999.99"),
            default_price2=Decimal("0.01"),
            default_price3=Decimal("12345.67")
        )
        self.assertEqual(product.default_price1, Decimal("9999999999.99"))
        self.assertEqual(product.default_price2, Decimal("0.01"))
        self.assertEqual(product.default_price3, Decimal("12345.67"))
    
    def test_product_str_method(self):
        """Test __str__ method returns sku and item_name"""
        product = Product.objects.create(
            sku="STR-001",
            item_name="String Test Product",
            unit="PC",
            default_price1=Decimal("100.00")
        )
        self.assertEqual(str(product), "STR-001 - String Test Product")


class OrderModelTest(TestCase):
    """Unit tests for Order model"""
    
    def setUp(self):
        """Set up test customer for order tests"""
        self.customer = Customer.objects.create(
            company_name="Order Test Customer",
            tin_number="123456789",
            vrn_number="VRN123456",
            company_type="Company"
        )
    
    def test_order_creation_with_valid_data(self):
        """Test creating an order with valid data"""
        order = Order.objects.create(
            order_number="ORD-001",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash",
            vat_rate=Decimal("18.00")
        )
        self.assertEqual(order.order_number, "ORD-001")
        self.assertEqual(order.customer, self.customer)
        self.assertEqual(order.payment_term, "Instant")
        self.assertEqual(order.payment_method, "Cash")
        self.assertEqual(order.vat_rate, Decimal("18.00"))
        self.assertEqual(order.total_value, Decimal("0.00"))
        self.assertIsNotNone(order.created_date)
    
    def test_order_number_unique_constraint(self):
        """Test that order_number must be unique"""
        Order.objects.create(
            order_number="UNIQUE-ORD",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash"
        )
        with self.assertRaises(IntegrityError):
            Order.objects.create(
                order_number="UNIQUE-ORD",
                customer=self.customer,
                payment_term="Credit",
                payment_method="Bank Transfer"
            )
    
    def test_payment_term_choices_validation(self):
        """Test that payment_term accepts valid choices"""
        valid_terms = ['Instant', 'Credit']
        for term in valid_terms:
            order = Order.objects.create(
                order_number=f"ORD-{term}",
                customer=self.customer,
                payment_term=term,
                payment_method="Cash"
            )
            self.assertEqual(order.payment_term, term)
    
    def test_foreignkey_relationship_with_customer(self):
        """Test ForeignKey relationship with Customer"""
        order = Order.objects.create(
            order_number="REL-001",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash"
        )
        self.assertEqual(order.customer.company_name, "Order Test Customer")
        self.assertIn(order, self.customer.orders.all())
    
    def test_order_str_method(self):
        """Test __str__ method returns order_number and customer name"""
        order = Order.objects.create(
            order_number="STR-001",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash"
        )
        self.assertEqual(str(order), "STR-001 - Order Test Customer")



class OrderItemCalculationTest(TestCase):
    """Unit tests for OrderItem calculation logic"""
    
    def setUp(self):
        """Set up test data for OrderItem tests"""
        self.customer = Customer.objects.create(
            company_name="OrderItem Test Customer",
            tin_number="123456789",
            vrn_number="VRN123456",
            company_type="Company"
        )
        self.product = Product.objects.create(
            sku="CALC-001",
            item_name="Calculation Test Product",
            unit="PC",
            default_price1=Decimal("100.00"),
            default_price2=Decimal("90.00"),
            default_price3=Decimal("80.00")
        )
        self.order = Order.objects.create(
            order_number="CALC-ORD-001",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash"
        )
    
    def test_total_price_calculation(self):
        """Test that total_price is calculated as item_price * quantity"""
        from .models import OrderItem
        
        order_item = OrderItem.objects.create(
            order=self.order,
            product=self.product,
            item_price=Decimal("100.00"),
            quantity=5
        )
        
        self.assertEqual(order_item.total_price, Decimal("500.00"))
    
    def test_total_price_calculation_with_decimal_quantity(self):
        """Test total_price calculation with different quantities"""
        from .models import OrderItem
        
        order_item = OrderItem.objects.create(
            order=self.order,
            product=self.product,
            item_price=Decimal("25.50"),
            quantity=3
        )
        
        self.assertEqual(order_item.total_price, Decimal("76.50"))
    
    def test_default_item_price_from_product(self):
        """Test that item_price defaults to product's default_price1"""
        from .models import OrderItem
        
        # Create OrderItem with item_price set to product's default_price1
        order_item = OrderItem.objects.create(
            order=self.order,
            product=self.product,
            item_price=self.product.default_price1,
            quantity=2
        )
        
        self.assertEqual(order_item.item_price, Decimal("100.00"))
        self.assertEqual(order_item.total_price, Decimal("200.00"))
    
    def test_order_total_value_update_after_orderitem_save(self):
        """Test that Order total_value is updated after OrderItem save"""
        from .models import OrderItem
        
        # Initial order total should be 0
        self.assertEqual(self.order.total_value, Decimal("0.00"))
        
        # Create first order item
        OrderItem.objects.create(
            order=self.order,
            product=self.product,
            item_price=Decimal("100.00"),
            quantity=2
        )
        
        # Refresh order from database
        self.order.refresh_from_db()
        
        # Total should be (100 * 2) * (1 + 18/100) = 200 * 1.18 = 236.00
        self.assertEqual(self.order.total_value, Decimal("236.00"))


class OrderTotalValueCalculationTest(TestCase):
    """Unit tests for Order total_value calculation logic"""
    
    def setUp(self):
        """Set up test data for Order total_value tests"""
        self.customer = Customer.objects.create(
            company_name="Total Value Test Customer",
            tin_number="987654321",
            vrn_number="VRN987654",
            company_type="Company"
        )
        self.product1 = Product.objects.create(
            sku="TOTAL-001",
            item_name="Total Test Product 1",
            unit="PC",
            default_price1=Decimal("100.00")
        )
        self.product2 = Product.objects.create(
            sku="TOTAL-002",
            item_name="Total Test Product 2",
            unit="M",
            default_price1=Decimal("50.00")
        )
    
    def test_total_value_calculation_with_single_orderitem(self):
        """Test total_value calculation with a single OrderItem"""
        from .models import OrderItem
        
        order = Order.objects.create(
            order_number="TOTAL-ORD-001",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash",
            vat_rate=Decimal("18.00")
        )
        
        OrderItem.objects.create(
            order=order,
            product=self.product1,
            item_price=Decimal("100.00"),
            quantity=3
        )
        
        order.refresh_from_db()
        
        # Subtotal: 100 * 3 = 300
        # Total with VAT: 300 * 1.18 = 354.00
        self.assertEqual(order.total_value, Decimal("354.00"))
    
    def test_total_value_calculation_with_multiple_orderitems(self):
        """Test total_value calculation with multiple OrderItems"""
        from .models import OrderItem
        
        order = Order.objects.create(
            order_number="TOTAL-ORD-002",
            customer=self.customer,
            payment_term="Credit",
            payment_method="Bank Transfer",
            vat_rate=Decimal("18.00")
        )
        
        OrderItem.objects.create(
            order=order,
            product=self.product1,
            item_price=Decimal("100.00"),
            quantity=2
        )
        
        OrderItem.objects.create(
            order=order,
            product=self.product2,
            item_price=Decimal("50.00"),
            quantity=4
        )
        
        order.refresh_from_db()
        
        # Subtotal: (100 * 2) + (50 * 4) = 200 + 200 = 400
        # Total with VAT: 400 * 1.18 = 472.00
        self.assertEqual(order.total_value, Decimal("472.00"))
    
    def test_vat_rate_application_to_subtotal(self):
        """Test that VAT rate is correctly applied to subtotal"""
        from .models import OrderItem
        
        # Test with custom VAT rate
        order = Order.objects.create(
            order_number="TOTAL-ORD-003",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash",
            vat_rate=Decimal("10.00")  # Custom 10% VAT
        )
        
        OrderItem.objects.create(
            order=order,
            product=self.product1,
            item_price=Decimal("100.00"),
            quantity=5
        )
        
        order.refresh_from_db()
        
        # Subtotal: 100 * 5 = 500
        # Total with 10% VAT: 500 * 1.10 = 550.00
        self.assertEqual(order.total_value, Decimal("550.00"))
    
    def test_vat_rate_zero_application(self):
        """Test total_value calculation with zero VAT rate"""
        from .models import OrderItem
        
        order = Order.objects.create(
            order_number="TOTAL-ORD-004",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash",
            vat_rate=Decimal("0.00")  # No VAT
        )
        
        OrderItem.objects.create(
            order=order,
            product=self.product1,
            item_price=Decimal("100.00"),
            quantity=2
        )
        
        order.refresh_from_db()
        
        # Subtotal: 100 * 2 = 200
        # Total with 0% VAT: 200 * 1.00 = 200.00
        self.assertEqual(order.total_value, Decimal("200.00"))


class CascadeDeletionTest(TestCase):
    """Unit tests for cascade deletion behavior"""
    
    def setUp(self):
        """Set up test data for cascade deletion tests"""
        self.customer = Customer.objects.create(
            company_name="Cascade Test Customer",
            tin_number="111222333",
            vrn_number="VRN111222",
            company_type="Company"
        )
        self.product = Product.objects.create(
            sku="CASCADE-001",
            item_name="Cascade Test Product",
            unit="PC",
            default_price1=Decimal("100.00")
        )
    
    def test_customer_deletion_cascades_to_orders(self):
        """Test that deleting a Customer cascades to Orders"""
        from .models import OrderItem
        
        # Create order for customer
        order = Order.objects.create(
            order_number="CASCADE-ORD-001",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash"
        )
        
        # Verify order exists
        self.assertEqual(Order.objects.filter(order_number="CASCADE-ORD-001").count(), 1)
        
        # Delete customer
        customer_id = self.customer.id
        self.customer.delete()
        
        # Verify order was cascade deleted
        self.assertEqual(Order.objects.filter(order_number="CASCADE-ORD-001").count(), 0)
        self.assertEqual(Order.objects.filter(customer_id=customer_id).count(), 0)
    
    def test_customer_deletion_cascades_to_payments(self):
        """Test that deleting a Customer cascades to Payments"""
        from .models import Payment
        
        # Create payment for customer
        payment = Payment.objects.create(
            customer=self.customer,
            amount=Decimal("500.00"),
            remarks="Test payment"
        )
        
        # Verify payment exists
        self.assertEqual(Payment.objects.filter(customer=self.customer).count(), 1)
        
        # Delete customer
        customer_id = self.customer.id
        self.customer.delete()
        
        # Verify payment was cascade deleted
        self.assertEqual(Payment.objects.filter(customer_id=customer_id).count(), 0)
    
    def test_product_deletion_cascades_to_orderitems(self):
        """Test that deleting a Product cascades to OrderItems"""
        from .models import OrderItem
        
        # Create order and order item
        order = Order.objects.create(
            order_number="CASCADE-ORD-002",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash"
        )
        
        order_item = OrderItem.objects.create(
            order=order,
            product=self.product,
            item_price=Decimal("100.00"),
            quantity=2
        )
        
        # Verify order item exists
        self.assertEqual(OrderItem.objects.filter(product=self.product).count(), 1)
        
        # Delete product
        product_id = self.product.id
        self.product.delete()
        
        # Verify order item was cascade deleted
        self.assertEqual(OrderItem.objects.filter(product_id=product_id).count(), 0)
    
    def test_order_deletion_cascades_to_orderitems(self):
        """Test that deleting an Order cascades to OrderItems"""
        from .models import OrderItem
        
        # Create order and order items
        order = Order.objects.create(
            order_number="CASCADE-ORD-003",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash"
        )
        
        order_item1 = OrderItem.objects.create(
            order=order,
            product=self.product,
            item_price=Decimal("100.00"),
            quantity=2
        )
        
        # Create another product for second order item
        product2 = Product.objects.create(
            sku="CASCADE-002",
            item_name="Second Product",
            unit="M",
            default_price1=Decimal("50.00")
        )
        
        order_item2 = OrderItem.objects.create(
            order=order,
            product=product2,
            item_price=Decimal("50.00"),
            quantity=3
        )
        
        # Verify order items exist
        self.assertEqual(OrderItem.objects.filter(order=order).count(), 2)
        
        # Delete order
        order_id = order.id
        order.delete()
        
        # Verify order items were cascade deleted
        self.assertEqual(OrderItem.objects.filter(order_id=order_id).count(), 0)
    
    def test_order_deletion_cascades_to_deliveries(self):
        """Test that deleting an Order cascades to Deliveries"""
        from .models import Delivery
        
        # Create order and delivery
        order = Order.objects.create(
            order_number="CASCADE-ORD-004",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash"
        )
        
        delivery = Delivery.objects.create(
            order=order,
            truck_plate_number="ABC-123",
            driver_name="John Doe",
            driver_contact="555-1234",
            driver_license_number="DL123456"
        )
        
        # Verify delivery exists
        self.assertEqual(Delivery.objects.filter(order=order).count(), 1)
        
        # Delete order
        order_id = order.id
        order.delete()
        
        # Verify delivery was cascade deleted
        self.assertEqual(Delivery.objects.filter(order_id=order_id).count(), 0)
    
    def test_orderitem_deletion_cascades_to_deliveryitems(self):
        """Test that deleting an OrderItem cascades to DeliveryItems"""
        from .models import OrderItem, Delivery, DeliveryItem
        
        # Create order, order item, delivery, and delivery item
        order = Order.objects.create(
            order_number="CASCADE-ORD-005",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash"
        )
        
        order_item = OrderItem.objects.create(
            order=order,
            product=self.product,
            item_price=Decimal("100.00"),
            quantity=5
        )
        
        delivery = Delivery.objects.create(
            order=order,
            truck_plate_number="XYZ-789",
            driver_name="Jane Smith",
            driver_contact="555-5678",
            driver_license_number="DL789012"
        )
        
        delivery_item = DeliveryItem.objects.create(
            delivery=delivery,
            order_item=order_item,
            delivered_quantity=3
        )
        
        # Verify delivery item exists
        self.assertEqual(DeliveryItem.objects.filter(order_item=order_item).count(), 1)
        
        # Delete order item
        order_item_id = order_item.id
        order_item.delete()
        
        # Verify delivery item was cascade deleted
        self.assertEqual(DeliveryItem.objects.filter(order_item_id=order_item_id).count(), 0)
    
    def test_delivery_deletion_cascades_to_deliveryitems(self):
        """Test that deleting a Delivery cascades to DeliveryItems"""
        from .models import OrderItem, Delivery, DeliveryItem
        
        # Create order, order item, delivery, and delivery items
        order = Order.objects.create(
            order_number="CASCADE-ORD-006",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash"
        )
        
        order_item = OrderItem.objects.create(
            order=order,
            product=self.product,
            item_price=Decimal("100.00"),
            quantity=10
        )
        
        delivery = Delivery.objects.create(
            order=order,
            truck_plate_number="DEF-456",
            driver_name="Bob Johnson",
            driver_contact="555-9012",
            driver_license_number="DL345678"
        )
        
        delivery_item1 = DeliveryItem.objects.create(
            delivery=delivery,
            order_item=order_item,
            delivered_quantity=5
        )
        
        # Verify delivery items exist
        self.assertEqual(DeliveryItem.objects.filter(delivery=delivery).count(), 1)
        
        # Delete delivery
        delivery_id = delivery.id
        delivery.delete()
        
        # Verify delivery items were cascade deleted
        self.assertEqual(DeliveryItem.objects.filter(delivery_id=delivery_id).count(), 0)



class ManyToManyRelationshipTest(TestCase):
    """Unit tests for ManyToMany relationship behavior"""
    
    def setUp(self):
        """Set up test data for ManyToMany relationship tests"""
        self.customer = Customer.objects.create(
            company_name="M2M Test Customer",
            tin_number="444555666",
            vrn_number="VRN444555",
            company_type="Company"
        )
        self.product = Product.objects.create(
            sku="M2M-001",
            item_name="M2M Test Product",
            unit="PC",
            default_price1=Decimal("100.00")
        )
    
    def test_payment_can_be_linked_to_multiple_deliveries(self):
        """Test that a Payment can be linked to multiple Deliveries"""
        from .models import OrderItem, Delivery, Payment
        
        # Create two orders with deliveries
        order1 = Order.objects.create(
            order_number="M2M-ORD-001",
            customer=self.customer,
            payment_term="Credit",
            payment_method="Bank Transfer"
        )
        
        order2 = Order.objects.create(
            order_number="M2M-ORD-002",
            customer=self.customer,
            payment_term="Credit",
            payment_method="Bank Transfer"
        )
        
        delivery1 = Delivery.objects.create(
            order=order1,
            truck_plate_number="M2M-111",
            driver_name="Driver One",
            driver_contact="555-1111",
            driver_license_number="DL111111"
        )
        
        delivery2 = Delivery.objects.create(
            order=order2,
            truck_plate_number="M2M-222",
            driver_name="Driver Two",
            driver_contact="555-2222",
            driver_license_number="DL222222"
        )
        
        delivery3 = Delivery.objects.create(
            order=order1,
            truck_plate_number="M2M-333",
            driver_name="Driver Three",
            driver_contact="555-3333",
            driver_license_number="DL333333"
        )
        
        # Create payment and link to multiple deliveries
        payment = Payment.objects.create(
            customer=self.customer,
            amount=Decimal("1500.00"),
            remarks="Payment for multiple deliveries"
        )
        
        payment.related_deliveries.add(delivery1, delivery2, delivery3)
        
        # Verify payment is linked to all three deliveries
        self.assertEqual(payment.related_deliveries.count(), 3)
        self.assertIn(delivery1, payment.related_deliveries.all())
        self.assertIn(delivery2, payment.related_deliveries.all())
        self.assertIn(delivery3, payment.related_deliveries.all())
    
    def test_delivery_can_be_linked_to_multiple_payments(self):
        """Test that a Delivery can be linked to multiple Payments"""
        from .models import Delivery, Payment
        
        # Create order and delivery
        order = Order.objects.create(
            order_number="M2M-ORD-003",
            customer=self.customer,
            payment_term="Credit",
            payment_method="Partial Payments"
        )
        
        delivery = Delivery.objects.create(
            order=order,
            truck_plate_number="M2M-444",
            driver_name="Driver Four",
            driver_contact="555-4444",
            driver_license_number="DL444444"
        )
        
        # Create multiple payments and link to the same delivery
        payment1 = Payment.objects.create(
            customer=self.customer,
            amount=Decimal("500.00"),
            remarks="First partial payment"
        )
        payment1.related_deliveries.add(delivery)
        
        payment2 = Payment.objects.create(
            customer=self.customer,
            amount=Decimal("300.00"),
            remarks="Second partial payment"
        )
        payment2.related_deliveries.add(delivery)
        
        payment3 = Payment.objects.create(
            customer=self.customer,
            amount=Decimal("200.00"),
            remarks="Final payment"
        )
        payment3.related_deliveries.add(delivery)
        
        # Verify delivery is linked to all three payments
        self.assertEqual(delivery.payments.count(), 3)
        self.assertIn(payment1, delivery.payments.all())
        self.assertIn(payment2, delivery.payments.all())
        self.assertIn(payment3, delivery.payments.all())
    
    def test_orderitem_can_appear_in_multiple_deliveryitems(self):
        """Test that an OrderItem can appear in multiple DeliveryItems (partial deliveries)"""
        from .models import OrderItem, Delivery, DeliveryItem
        
        # Create order with order item
        order = Order.objects.create(
            order_number="M2M-ORD-004",
            customer=self.customer,
            payment_term="Instant",
            payment_method="Cash"
        )
        
        order_item = OrderItem.objects.create(
            order=order,
            product=self.product,
            item_price=Decimal("100.00"),
            quantity=100  # Large quantity for partial deliveries
        )
        
        # Create multiple deliveries with the same order item
        delivery1 = Delivery.objects.create(
            order=order,
            truck_plate_number="M2M-555",
            driver_name="Driver Five",
            driver_contact="555-5555",
            driver_license_number="DL555555"
        )
        
        delivery_item1 = DeliveryItem.objects.create(
            delivery=delivery1,
            order_item=order_item,
            delivered_quantity=30
        )
        
        delivery2 = Delivery.objects.create(
            order=order,
            truck_plate_number="M2M-666",
            driver_name="Driver Six",
            driver_contact="555-6666",
            driver_license_number="DL666666"
        )
        
        delivery_item2 = DeliveryItem.objects.create(
            delivery=delivery2,
            order_item=order_item,
            delivered_quantity=40
        )
        
        delivery3 = Delivery.objects.create(
            order=order,
            truck_plate_number="M2M-777",
            driver_name="Driver Seven",
            driver_contact="555-7777",
            driver_license_number="DL777777"
        )
        
        delivery_item3 = DeliveryItem.objects.create(
            delivery=delivery3,
            order_item=order_item,
            delivered_quantity=30
        )
        
        # Verify the same order item appears in multiple delivery items
        delivery_items = DeliveryItem.objects.filter(order_item=order_item)
        self.assertEqual(delivery_items.count(), 3)
        
        # Verify delivered quantities
        self.assertEqual(delivery_item1.delivered_quantity, 30)
        self.assertEqual(delivery_item2.delivered_quantity, 40)
        self.assertEqual(delivery_item3.delivered_quantity, 30)
        
        # Verify total delivered quantity matches order quantity
        total_delivered = sum(di.delivered_quantity for di in delivery_items)
        self.assertEqual(total_delivered, 100)
        self.assertEqual(total_delivered, order_item.quantity)
    
    def test_manytomany_relationship_bidirectional_access(self):
        """Test bidirectional access of ManyToMany relationship between Payment and Delivery"""
        from .models import Delivery, Payment
        
        # Create order and deliveries
        order = Order.objects.create(
            order_number="M2M-ORD-005",
            customer=self.customer,
            payment_term="Credit",
            payment_method="Bank Transfer"
        )
        
        delivery1 = Delivery.objects.create(
            order=order,
            truck_plate_number="M2M-888",
            driver_name="Driver Eight",
            driver_contact="555-8888",
            driver_license_number="DL888888"
        )
        
        delivery2 = Delivery.objects.create(
            order=order,
            truck_plate_number="M2M-999",
            driver_name="Driver Nine",
            driver_contact="555-9999",
            driver_license_number="DL999999"
        )
        
        # Create payment and link deliveries
        payment = Payment.objects.create(
            customer=self.customer,
            amount=Decimal("2000.00"),
            remarks="Test bidirectional access"
        )
        
        payment.related_deliveries.add(delivery1, delivery2)
        
        # Test forward access (Payment -> Deliveries)
        self.assertEqual(payment.related_deliveries.count(), 2)
        self.assertIn(delivery1, payment.related_deliveries.all())
        self.assertIn(delivery2, payment.related_deliveries.all())
        
        # Test reverse access (Delivery -> Payments)
        self.assertEqual(delivery1.payments.count(), 1)
        self.assertEqual(delivery2.payments.count(), 1)
        self.assertIn(payment, delivery1.payments.all())
        self.assertIn(payment, delivery2.payments.all())
