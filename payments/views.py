
import razorpay

from django.conf import settings
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.utils import timezone
from django.db import transaction

from .models import Payment


def get_razorpay_client():
    return razorpay.Client(
        auth=(
            settings.RAZORPAY_KEY_ID,
            settings.RAZORPAY_KEY_SECRET
        )
    )


@login_required
@require_POST
def verify_payment(request):

    razorpay_order_id = request.POST.get('razorpay_order_id')
    razorpay_payment_id = request.POST.get('razorpay_payment_id')
    razorpay_signature = request.POST.get('razorpay_signature')

    if not all([
        razorpay_order_id,
        razorpay_payment_id,
        razorpay_signature
    ]):
        messages.error(request, 'Payment verification details are missing.')
        return redirect('orders:order_history')

    payment = get_object_or_404(
        Payment,
        razorpay_order_id=razorpay_order_id,
        order__user=request.user,
        payment_method='RAZORPAY'
    )

    if payment.payment_status != 'PENDING':
        messages.info(request, 'This payment has already been processed.')
        return redirect(
            'orders:order_success',
            order_id=payment.order.id
        )

    client = get_razorpay_client()

    try:
        # Verify payment signature
        client.utility.verify_payment_signature({
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature,
        })

        # Fetch payment details from Razorpay
        razorpay_payment = client.payment.fetch(razorpay_payment_id)

    except razorpay.errors.SignatureVerificationError:
        messages.error(
            request,
            'Payment verification failed. Please try again.'
        )
        return redirect(
            'orders:order_success',
            order_id=payment.order.id
        )

    except Exception:
        messages.error(
            request,
            'Unable to verify payment with Razorpay. Please try again.'
        )
        return redirect(
            'orders:order_success',
            order_id=payment.order.id
        )

    # Verify Razorpay order ID
    if razorpay_payment['order_id'] != payment.razorpay_order_id:
        messages.error(request, 'Payment order mismatch.')
        return redirect(
            'orders:order_success',
            order_id=payment.order.id
        )

    # Verify payment amount
    expected_amount = int(payment.amount * 100)

    if razorpay_payment['amount'] != expected_amount:
        messages.error(request, 'Payment amount mismatch.')
        return redirect(
            'orders:order_success',
            order_id=payment.order.id
        )

    # Accept only captured payments
    if razorpay_payment['status'] != 'captured':
        messages.warning(
            request,
            'Payment is not yet captured. Please contact support.'
        )
        return redirect(
            'orders:order_success',
            order_id=payment.order.id
        )

    # Update payment status safely
    with transaction.atomic():

        payment = Payment.objects.select_for_update().get(
            pk=payment.pk
        )

        if payment.payment_status == 'PENDING':

            payment.transaction_id = razorpay_payment_id
            payment.payment_status = 'PAID'
            payment.paid_at = timezone.now()

            payment.save(update_fields=[
                'transaction_id',
                'payment_status',
                'paid_at',
                'updated_at'
            ])

    messages.success(request, 'Payment completed successfully!')

    return redirect(
        'orders:order_success',
        order_id=payment.order.id
    )
