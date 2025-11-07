from django.db import models


class Customer(models.Model):
    """Model representing a customer business entity"""
    
    COMPANY_TYPE_CHOICES = [
        ('REA Contractor', 'REA Contractor'),
        ('Contractor', 'Contractor'),
        ('Company', 'Company'),
        ('Individual', 'Individual'),
        ('Others', 'Others'),
    ]
    
    company_name = models.CharField(max_length=255, unique=True)
    tin_number = models.CharField(max_length=50)
    vrn_number = models.CharField(max_length=50)
    company_type = models.CharField(max_length=50, choices=COMPANY_TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'
    
    def __str__(self):
        return self.company_name


class Product(models.Model):
    """Model representing a product available for sale"""
    
    UNIT_CHOICES = [
        ('KM', 'KM'),
        ('M', 'M'),
        ('PC', 'PC'),
        ('SET', 'SET'),
        ('PKG', 'PKG'),
        ('EA', 'EA'),
    ]
    
    sku = models.CharField(max_length=100, unique=True)
    item_name = models.CharField(max_length=255)
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES)
    default_price1 = models.DecimalField(max_digits=12, decimal_places=2)
    default_price2 = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    default_price3 = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
    
    def __str__(self):
        return f"{self.sku} - {self.item_name}"


class Order(models.Model):
    """Model representing a sales order with payment terms"""
    
    PAYMENT_TERM_CHOICES = [
        ('Instant', 'Instant'),
        ('Credit', 'Credit'),
    ]
    
    order_number = models.CharField(max_length=100, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders')
    created_date = models.DateField(auto_now_add=True)
    payment_term = models.CharField(max_length=20, choices=PAYMENT_TERM_CHOICES)
    payment_method = models.CharField(max_length=100)
    credit_days = models.IntegerField(null=True, blank=True)
    cash_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    advance_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    credit_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    vat_rate = models.DecimalField(max_digits=4, decimal_places=2, default=18.00)
    total_value = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
    class Meta:
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'
    
    def __str__(self):
        return f"{self.order_number} - {self.customer.company_name}"
    
    def update_total_value(self):
        """Calculate and update the total value of the order including VAT"""
        from django.db.models import Sum
        from decimal import Decimal
        subtotal = self.items.aggregate(Sum('total_price'))['total_price__sum'] or Decimal('0')
        vat_multiplier = Decimal('1') + (Decimal(str(self.vat_rate)) / Decimal('100'))
        self.total_value = subtotal * vat_multiplier
        self.save(update_fields=['total_value'])


class OrderItem(models.Model):
    """Model representing a line item in an order"""
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    item_price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.IntegerField(default=1)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    
    class Meta:
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'
    
    def __str__(self):
        return f"{self.order.order_number} - {self.product.sku} (Qty: {self.quantity})"
    
    def save(self, *args, **kwargs):
        """Calculate total_price and update parent order's total_value"""
        # Calculate line total
        self.total_price = self.item_price * self.quantity
        super().save(*args, **kwargs)
        # Update parent order total
        self.order.update_total_value()


class Delivery(models.Model):
    """Model representing a delivery of ordered products"""
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='deliveries')
    delivery_date = models.DateField(auto_now_add=True)
    truck_plate_number = models.CharField(max_length=50)
    driver_name = models.CharField(max_length=100)
    driver_contact = models.CharField(max_length=50)
    driver_license_number = models.CharField(max_length=50)
    remarks = models.TextField(blank=True, null=True)
    delivery_note_number = models.CharField(max_length=100, unique=True, blank=True, null=True)
    confirmed = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'Delivery'
        verbose_name_plural = 'Deliveries'
    
    def __str__(self):
        if self.delivery_note_number:
            return self.delivery_note_number
        return f"Delivery #{self.id} - Order {self.order.order_number}"


class DeliveryItem(models.Model):
    """Model representing a line item in a delivery with delivered quantity"""
    
    delivery = models.ForeignKey(Delivery, on_delete=models.CASCADE, related_name='delivery_items')
    order_item = models.ForeignKey(OrderItem, on_delete=models.CASCADE)
    delivered_quantity = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'Delivery Item'
        verbose_name_plural = 'Delivery Items'
    
    def __str__(self):
        return f"Delivery #{self.delivery.id} - {self.order_item.product.sku} (Delivered: {self.delivered_quantity})"


class Payment(models.Model):
    """Model representing a customer payment linked to deliveries"""
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='payments')
    payment_date = models.DateField(auto_now_add=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    remarks = models.TextField(blank=True, null=True)
    related_deliveries = models.ManyToManyField(Delivery, related_name='payments')
    
    class Meta:
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
    
    def __str__(self):
        return f"{self.customer.company_name} - ${self.amount} on {self.payment_date}"
