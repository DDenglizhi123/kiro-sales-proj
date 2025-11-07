from django.contrib import admin
from .models import Customer, Product, Order, OrderItem, Delivery, DeliveryItem, Payment


class OrderItemInline(admin.TabularInline):
    """Inline admin for OrderItem within Order admin"""
    model = OrderItem
    extra = 1
    fields = ('product', 'item_price', 'quantity', 'total_price')
    readonly_fields = ('total_price',)


class DeliveryItemInline(admin.TabularInline):
    """Inline admin for DeliveryItem within Delivery admin"""
    model = DeliveryItem
    extra = 1
    fields = ('order_item', 'delivered_quantity')


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """Admin configuration for Customer model"""
    list_display = ('company_name', 'company_type', 'tin_number', 'vrn_number', 'created_at')
    search_fields = ('company_name', 'tin_number', 'vrn_number')
    list_filter = ('company_type', 'created_at')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin configuration for Product model"""
    list_display = ('sku', 'item_name', 'unit', 'default_price1', 'default_price2', 'default_price3', 'created_at')
    search_fields = ('sku', 'item_name')
    list_filter = ('unit', 'created_at')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin configuration for Order model"""
    list_display = ('order_number', 'customer', 'created_date', 'payment_term', 'total_value', 'vat_rate')
    search_fields = ('order_number', 'customer__company_name')
    list_filter = ('payment_term', 'created_date')
    inlines = [OrderItemInline]
    readonly_fields = ('total_value', 'created_date')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Admin configuration for OrderItem model"""
    list_display = ('order', 'product', 'item_price', 'quantity', 'total_price')
    search_fields = ('order__order_number', 'product__sku', 'product__item_name')
    readonly_fields = ('total_price',)


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    """Admin configuration for Delivery model"""
    list_display = ('delivery_note_number', 'order', 'delivery_date', 'driver_name', 'truck_plate_number', 'confirmed')
    search_fields = ('delivery_note_number', 'order__order_number', 'driver_name', 'truck_plate_number')
    list_filter = ('confirmed', 'delivery_date')
    inlines = [DeliveryItemInline]
    readonly_fields = ('delivery_date',)


@admin.register(DeliveryItem)
class DeliveryItemAdmin(admin.ModelAdmin):
    """Admin configuration for DeliveryItem model"""
    list_display = ('delivery', 'order_item', 'delivered_quantity')
    search_fields = ('delivery__delivery_note_number', 'order_item__product__sku')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Admin configuration for Payment model"""
    list_display = ('customer', 'amount', 'payment_date')
    search_fields = ('customer__company_name',)
    list_filter = ('payment_date',)
    readonly_fields = ('payment_date',)
    filter_horizontal = ('related_deliveries',)
