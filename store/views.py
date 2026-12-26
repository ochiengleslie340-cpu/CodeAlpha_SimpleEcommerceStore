
import json

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django import forms
from django.db import transaction
from django.db.models import Q, Sum

from .models import Product, Category, Order, OrderItem


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


def home(request):
    products = Product.objects.filter(
        available=True
    ).order_by('-created_at')

    categories = Category.objects.all()

    search_query = request.GET.get('q', '').strip()

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    selected_category = request.GET.get('category', '').strip()

    if selected_category.isdigit():
        products = products.filter(
            category_id=int(selected_category)
        )
    else:
        selected_category = ''

    context = {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': selected_category,
    }

    return render(request, 'store/home.html', context)


def about(request):
    return render(request, 'store/about.html')


def contact(request):
    return render(request, 'store/contact.html')


def product_detail(request, slug):
    product = get_object_or_404(
        Product,
        slug=slug,
        available=True
    )

    return render(
        request,
        'store/product_detail.html',
        {'product': product}
    )


def cart(request):
    return render(request, 'store/cart.html')


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(
        request,
        'registration/register.html',
        {'form': form}
    )


@login_required
def my_orders(request):
    orders = Order.objects.filter(
        customer=request.user
    ).prefetch_related(
        'items__product'
    ).order_by('-created_at')

    return render(
        request,
        'store/my_orders.html',
        {'orders': orders}
    )


@login_required
def checkout(request):
    error = None

    if request.method == 'POST':
        try:
            cart_data = json.loads(request.POST.get('cart_data', '[]'))

            if not isinstance(cart_data, list) or not cart_data:
                raise ValueError("Your shopping cart is empty.")

            with transaction.atomic():
                order_items = []
                total = 0

                for item in cart_data:
                    product = Product.objects.select_for_update().get(
                        id=int(item['id']),
                        available=True
                    )

                    quantity = int(item['quantity'])

                    if quantity < 1 or quantity > product.stock:
                        raise ValueError(
                            f"Insufficient stock for {product.name}."
                        )

                    total += product.price * quantity
                    order_items.append((product, quantity))

                order = Order.objects.create(
                    customer=request.user,
                    full_name=request.POST['full_name'],
                    email=request.POST['email'],
                    phone=request.POST['phone'],
                    address=request.POST['address'],
                    total_amount=total
                )

                for product, quantity in order_items:
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=quantity,
                        price=product.price
                    )

                    product.stock -= quantity

                    if product.stock == 0:
                        product.available = False

                    product.save()

            return redirect('order_success', order_id=order.id)

        except (ValueError, KeyError, TypeError, Product.DoesNotExist):
            error = "Your order could not be processed. Please check your cart and available stock."
        except Exception:
            error = "Something went wrong while placing your order. Please try again."

    return render(
        request,
        'store/checkout.html',
        {'error': error}
    )


@login_required
def order_success(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        customer=request.user
    )

    return render(
        request,
        'store/order_success.html',
        {'order': order}
    )


def staff_required(user):
    return user.is_authenticated and user.is_active and user.is_staff


@user_passes_test(staff_required)
def sales_dashboard(request):
    orders = Order.objects.all()

    total_orders = orders.count()

    total_revenue = orders.filter(
        status='Completed'
    ).aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    pending_orders = orders.filter(status='Pending').count()
    processing_orders = orders.filter(status='Processing').count()
    completed_orders = orders.filter(status='Completed').count()
    cancelled_orders = orders.filter(status='Cancelled').count()

    low_stock_products = Product.objects.filter(
        stock__lte=5
    ).order_by('stock', 'name')

    recent_orders = orders.select_related(
        'customer'
    ).order_by('-created_at')[:10]

    context = {
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'completed_orders': completed_orders,
        'cancelled_orders': cancelled_orders,
        'low_stock_products': low_stock_products,
        'recent_orders': recent_orders,
    }

    return render(
        request,
        'store/sales_dashboard.html',
        context
    )
