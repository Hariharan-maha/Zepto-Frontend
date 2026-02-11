from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Product, Order, OrderItem, Cart, CartItem,
    UserProfile, OrderTracking, Review
)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price_display', 'count_in_stock', 'category', 'rating')
    list_filter = ('category', 'rating', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Product Info', {
            'fields': ('name', 'description', 'category', 'image')
        }),
        ('Pricing & Stock', {
            'fields': ('price_cents', 'count_in_stock')
        }),
        ('Rating', {
            'fields': ('rating',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def price_display(self, obj):
        return f"${obj.price_cents / 100:.2f}"
    price_display.short_description = "Price"


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('price_cents', 'product')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'email', 'total_display', 'status_badge', 'created_at')
    list_filter = ('status', 'created_at', 'user')
    search_fields = ('order_id', 'email', 'first_name', 'last_name')
    readonly_fields = ('order_id', 'stripe_session_id', 'stripe_payment_intent', 'created_at', 'updated_at')
    inlines = [OrderItemInline]
    fieldsets = (
        ('Order Info', {
            'fields': ('order_id', 'user', 'status', 'notes')
        }),
        ('Contact', {
            'fields': ('email', 'first_name', 'last_name', 'phone')
        }),
        ('Shipping Address', {
            'fields': ('address', 'city', 'state', 'zip_code', 'country')
        }),
        ('Pricing', {
            'fields': ('total_cents', 'tax_cents', 'shipping_cents')
        }),
        ('Payment', {
            'fields': ('stripe_session_id', 'stripe_payment_intent'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'shipped_at', 'delivered_at'),
            'classes': ('collapse',)
        }),
    )

    def total_display(self, obj):
        return f"${obj.total_cents / 100:.2f}"
    total_display.short_description = "Total"

    def status_badge(self, obj):
        colors = {
            'pending': '#FFA500',
            'processing': '#1E90FF',
            'paid': '#32CD32',
            'shipped': '#9370DB',
            'delivered': '#00CED1',
            'cancelled': '#DC143C',
            'failed': '#FF6347',
        }
        color = colors.get(obj.status, '#808080')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = "Status"


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'cart', 'product', 'quantity')
    list_filter = ('added_at',)
    search_fields = ('cart__user__username', 'product__name')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'city', 'country')
    search_fields = ('user__username', 'user__email', 'city')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(OrderTracking)
class OrderTrackingAdmin(admin.ModelAdmin):
    list_display = ('order', 'status', 'carrier', 'tracking_number', 'last_update')
    list_filter = ('status', 'carrier')
    search_fields = ('order__order_id', 'tracking_number')
    readonly_fields = ('last_update',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('product__name', 'user__username', 'title')
    readonly_fields = ('created_at', 'updated_at')
