
from django.contrib import admin, messages
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from django.db import transaction

from .models import Category, Product, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock', 'available')
    list_filter = ('category', 'available')
    search_fields = ('name', 'description')


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.action(description="Approve selected orders (Processing)")
def approve_orders(modeladmin, request, queryset):
    updated = queryset.exclude(
        status__in=['Cancelled', 'Completed']
    ).update(status='Processing')

    modeladmin.message_user(
        request,
        f'{updated} order(s) approved.',
        messages.SUCCESS
    )


@admin.action(description="Mark selected orders as Completed")
def complete_orders(modeladmin, request, queryset):
    updated = queryset.exclude(
        status='Cancelled'
    ).update(status='Completed')

    modeladmin.message_user(
        request,
        f'{updated} order(s) marked as completed.',
        messages.SUCCESS
    )


@admin.action(description="Cancel selected orders and restore stock")
def cancel_orders(modeladmin, request, queryset):
    cancelled_count = 0
    skipped_count = 0

    with transaction.atomic():
        order_ids = list(queryset.values_list('id', flat=True))

        for order_id in order_ids:
            order = Order.objects.select_for_update().get(id=order_id)

            if order.status == 'Cancelled':
                skipped_count += 1
                continue

            items = order.items.select_related('product').all()

            for item in items:
                if item.product_id is None:
                    continue

                product = Product.objects.select_for_update().get(
                    id=item.product_id
                )

                was_out_of_stock = product.stock == 0

                product.stock += item.quantity

                if was_out_of_stock:
                    product.available = True

                product.save(update_fields=['stock', 'available'])

            order.status = 'Cancelled'
            order.save(update_fields=['status'])

            cancelled_count += 1

    if cancelled_count:
        modeladmin.message_user(
            request,
            f'{cancelled_count} order(s) cancelled and stock restored.',
            messages.SUCCESS
        )

    if skipped_count:
        modeladmin.message_user(
            request,
            f'{skipped_count} already-cancelled order(s) were skipped.',
            messages.WARNING
        )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'customer',
        'full_name',
        'phone',
        'total_amount',
        'status',
        'created_at',
    )

    list_filter = ('status', 'created_at')

    search_fields = (
        'customer__username',
        'full_name',
        'email',
        'phone',
    )

    readonly_fields = ('created_at', 'status')

    fields = (
        'customer',
        'full_name',
        'email',
        'phone',
        'address',
        'total_amount',
        'status',
        'created_at',
    )

    inlines = [OrderItemInline]

    actions = [
        approve_orders,
        complete_orders,
        cancel_orders,
    ]


class CustomerOrderInline(admin.TabularInline):
    model = Order
    extra = 0
    can_delete = False

    fields = (
        'id',
        'full_name',
        'total_amount',
        'status',
        'created_at',
    )

    readonly_fields = (
        'id',
        'full_name',
        'total_amount',
        'status',
        'created_at',
    )


admin.site.unregister(User)


@admin.register(User)
class CustomerAdmin(UserAdmin):
    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'is_active',
        'is_staff',
        'date_joined',
        'last_login',
    )

    list_filter = (
        'is_active',
        'is_staff',
        'date_joined',
    )

    search_fields = (
        'username',
        'email',
        'first_name',
        'last_name',
    )

    inlines = [CustomerOrderInline]
