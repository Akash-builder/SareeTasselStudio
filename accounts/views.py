from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from .forms import RegistrationForm, ProfileUpdateForm
from django.contrib.auth.decorators import login_required
from .models import User
from django.views.decorators.http import require_POST
from decimal import Decimal
from orders.models import Order
from cart.models import Cart
from design_requests.models import DesignRequest
from payments.models import Payment
from products.models import Product


def register(request):

    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('login')

    else:
        form = RegistrationForm()

    return render(request, 'accounts/register.html', {
        'form': form
    })

def customer_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if isinstance(user, User) and user.role == 'CUSTOMER':
            login(request, user)
            return redirect('customer_dashboard')

        messages.error(request, "Invalid credentials or customer account.")

    return render(request, 'accounts/login.html')

@login_required
def customer_dashboard(request):

    # 1. Customer orders
    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    total_orders = orders.count()
    recent_orders = orders[:5]

    # 2. Customer shopping cart
    cart = Cart.objects.filter(
        user=request.user
    ).first()

    cart_items = []
    cart_item_count = 0
    cart_total = Decimal('0.00')

    if cart:
        cart_items = cart.items.select_related(
            'product'
        )

        for item in cart_items:
            cart_item_count += item.quantity
            cart_total += item.product.price * item.quantity

    # 3. Custom design requests
    design_requests = DesignRequest.objects.filter(
        user=request.user
    ).order_by('-created_at')

    total_design_requests = design_requests.count()
    recent_design_requests = design_requests[:5]

    # 4. Payment history
    payments = Payment.objects.filter(
        order__user=request.user
    ).select_related(
        'order'
    ).order_by('-created_at')

    total_payments = payments.count()
    recent_payments = payments[:5]

    # 5. Featured products
    featured_products = Product.objects.filter(
        is_available=True
    ).order_by('-created_at')[:4]

    # Dashboard information
    context = {
        'total_orders': total_orders,
        'recent_orders': recent_orders,

        'cart_item_count': cart_item_count,
        'cart_total': cart_total,
        'cart_items': cart_items,

        'total_design_requests': total_design_requests,
        'recent_design_requests': recent_design_requests,

        'total_payments': total_payments,
        'recent_payments': recent_payments,

        'featured_products': featured_products,
    }

    return render(
        request,
        'accounts/dashboard.html',
        context
    )

def customer_logout(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')

@login_required
def customer_profile(request):
    return render(request, 'accounts/profile.html')


@login_required
def edit_profile(request):

    if request.method == 'POST':
        form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Profile updated successfully!"
            )

            return redirect('customer_profile')

    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'accounts/edit_profile.html', {
        'form': form
    })

@login_required
def change_password(request):

    if request.method == 'POST':
        form = PasswordChangeForm(
            user=request.user,
            data=request.POST
        )

        if form.is_valid():
            user = form.save()

            # Keep the customer logged in
            update_session_auth_hash(request, user)

            messages.success(
                request,
                "Your password has been changed successfully!"
            )

            return redirect('customer_profile')

    else:
        form = PasswordChangeForm(user=request.user)

    return render(request, 'accounts/change_password.html', {
        'form': form
    })


@login_required
@require_POST
def remove_profile_picture(request):
    user = request.user

    if user.profile_picture:
        user.profile_picture.delete(save=True)
        messages.success(
            request,
            "Profile picture removed successfully."
        )

    return redirect('customer_profile')

