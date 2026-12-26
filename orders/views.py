
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.contrib import messages

from cart.models import Cart
from payments.models import Payment
from payments.views import get_razorpay_client

from .forms import CheckoutForm
from .models import Order, OrderItem

from django.conf import settings


@login_required
def checkout(request):

    cart = Cart.objects.filter(user=request.user).first()

    if not cart or not cart.items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart:cart_detail')

    cart_items = list(
        cart.items.select_related('product').all()
    )

    for item in cart_items:
        item.subtotal = item.product.price * item.quantity

    total_amount = sum(
        (item.product.price * item.quantity for item in cart_items),
        Decimal('0.00')
    )

    if request.method == 'POST':

        form = CheckoutForm(request.POST)

        if form.is_valid():

            payment_method = form.cleaned_data['payment_method']

            try:
                with transaction.atomic():

                    order = form.save(commit=False)
                    order.user = request.user
                    order.total_amount = total_amount
                    order.save()

                    payment = Payment.objects.create(
                        order=order,
                        payment_method=payment_method,
                        payment_status='PENDING',
                        amount=total_amount
                    )

                    for item in cart_items:

                        OrderItem.objects.create(
                            order=order,
                            product=item.product,
                            product_name=item.product.name,
                            price=item.product.price,
                            quantity=item.quantity,
                            subtotal=item.product.price * item.quantity
                        )

                    if payment_method == 'RAZORPAY':

                        client = get_razorpay_client()

                        razorpay_order = client.order.create({
                            'amount': int(total_amount * 100),
                            'currency': 'INR',
                            'receipt': f'order_{order.id}',
                        })

                        payment.razorpay_order_id = razorpay_order['id']
                        payment.save(update_fields=['razorpay_order_id', 'updated_at'])

                    cart.items.all().delete()

                if payment_method == 'COD':

                    messages.success(
                        request,
                        'Your order has been placed successfully!'
                    )

                    return redirect(
                        'orders:order_success',
                        order_id=order.id
                    )

                return render(
                    request,
                    'payments/razorpay_checkout.html',
                    {
                        'order': order,
                        'payment': payment,
                        'razorpay_order': razorpay_order,
                        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
                    }
                )

            except Exception:
                messages.error(
                    request,
                    'Unable to initialize payment. Please try again.'
                )
                return redirect('orders:checkout')

    else:
        form = CheckoutForm()

    context = {
        'form': form,
        'cart_items': cart_items,
        'total_amount': total_amount,
    }

    return render(request, 'orders/checkout.html', context)


@login_required
def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(
        request,
        'orders/order_success.html',
        {'order': order}
    )


@login_required
def order_history(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(
        request,
        'orders/order_history.html',
        {'orders': orders}
    )


@login_required
def cancel_order(request, order_id):

    if request.method != 'POST':
        return redirect('orders:order_history')

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    if order.status in ['PENDING', 'CONFIRMED']:

        order.status = 'CANCELLED'
        order.save(update_fields=['status', 'updated_at'])

        messages.success(
            request,
            f'Order #{order.id} has been cancelled successfully.'
        )

    else:

        messages.error(
            request,
            'This order cannot be cancelled because it is already being processed.'
        )

    return redirect('orders:order_history')
