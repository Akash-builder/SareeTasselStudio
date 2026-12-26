from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from payments.models import Payment
from orders.models import Order


User = get_user_model()


class PaymentTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='payment_customer',
            password='TestPassword123'
        )

        self.order = Order.objects.create(
            user=self.user,
            full_name='Test Customer',
            phone_number='9876543210',
            address='12 MG Road',
            city='Bengaluru',
            state='Karnataka',
            pincode='560001',
            total_amount=500.00,
        )

        self.payment = Payment.objects.create(
            order=self.order,
            payment_method='RAZORPAY',
            payment_status='PENDING',
            amount=500.00,
            razorpay_order_id='order_test123'
        )

    def test_payment_verification_requires_login(self):
        response = self.client.post(
            reverse('payments:verify_payment'),
            {}
        )

        self.assertEqual(response.status_code, 302)

    def test_payment_verification_rejects_missing_details(self):
        self.client.login(
            username='payment_customer',
            password='TestPassword123'
        )

        response = self.client.post(
            reverse('payments:verify_payment'),
            {}
        )

        self.assertEqual(response.status_code, 302)

        self.payment.refresh_from_db()

        self.assertEqual(
            self.payment.payment_status,
            'PENDING'
        )

    def test_customer_cannot_verify_another_users_payment(self):
        another_user = User.objects.create_user(
            username='another_customer',
            password='TestPassword123'
        )

        self.client.login(
            username='another_customer',
            password='TestPassword123'
        )

        response = self.client.post(
            reverse('payments:verify_payment'),
            {
                'razorpay_order_id': 'order_test123',
                'razorpay_payment_id': 'pay_test123',
                'razorpay_signature': 'invalid_signature',
            }
        )

        self.assertEqual(response.status_code, 404)


import razorpay
from unittest.mock import Mock, patch


class PaymentAdditionalTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='additional_payment_customer',
            password='TestPassword123'
        )

        self.order = Order.objects.create(
            user=self.user,
            full_name='Test Customer',
            phone_number='9876543210',
            address='12 MG Road',
            city='Bengaluru',
            state='Karnataka',
            pincode='560001',
            total_amount=500.00
        )

        self.payment = Payment.objects.create(
            order=self.order,
            payment_method='RAZORPAY',
            payment_status='PENDING',
            amount=500.00,
            razorpay_order_id='order_additional123'
        )

        self.verify_url = reverse(
            'payments:verify_payment'
        )

        self.payment_data = {
            'razorpay_order_id': 'order_additional123',
            'razorpay_payment_id': 'pay_additional123',
            'razorpay_signature': 'valid_signature'
        }

        self.client.login(
            username='additional_payment_customer',
            password='TestPassword123'
        )

    def create_mock_client(self, payment_details=None):
        mock_client = Mock()

        mock_client.payment.fetch.return_value = (
            payment_details or {
                'order_id': 'order_additional123',
                'amount': 50000,
                'status': 'captured'
            }
        )

        return mock_client

    # ---------------------------------
    # SUCCESSFUL PAYMENT TEST
    # ---------------------------------

    def test_successful_payment_verification(self):
        mock_client = self.create_mock_client()

        with patch(
            'payments.views.get_razorpay_client',
            return_value=mock_client
        ):
            response = self.client.post(
                self.verify_url,
                self.payment_data
            )

        self.payment.refresh_from_db()

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            self.payment.payment_status,
            'PAID'
        )

        self.assertEqual(
            self.payment.transaction_id,
            'pay_additional123'
        )

        self.assertIsNotNone(self.payment.paid_at)

        mock_client.utility.verify_payment_signature.assert_called_once()

    # ---------------------------------
    # SIGNATURE VERIFICATION TESTS
    # ---------------------------------

    def test_invalid_payment_signature(self):
        mock_client = self.create_mock_client()

        mock_client.utility.verify_payment_signature.side_effect = (
            razorpay.errors.SignatureVerificationError(
                'Invalid signature'
            )
        )

        with patch(
            'payments.views.get_razorpay_client',
            return_value=mock_client
        ):
            response = self.client.post(
                self.verify_url,
                self.payment_data
            )

        self.payment.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            self.payment.payment_status,
            'PENDING'
        )

    def test_razorpay_api_exception(self):
        mock_client = self.create_mock_client()

        mock_client.payment.fetch.side_effect = Exception(
            'Razorpay API unavailable'
        )

        with patch(
            'payments.views.get_razorpay_client',
            return_value=mock_client
        ):
            response = self.client.post(
                self.verify_url,
                self.payment_data
            )

        self.payment.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            self.payment.payment_status,
            'PENDING'
        )

    # ---------------------------------
    # PAYMENT VALIDATION TESTS
    # ---------------------------------

    def test_payment_order_id_mismatch(self):
        mock_client = self.create_mock_client({
            'order_id': 'different_order_id',
            'amount': 50000,
            'status': 'captured'
        })

        with patch(
            'payments.views.get_razorpay_client',
            return_value=mock_client
        ):
            response = self.client.post(
                self.verify_url,
                self.payment_data
            )

        self.payment.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            self.payment.payment_status,
            'PENDING'
        )

    def test_payment_amount_mismatch(self):
        mock_client = self.create_mock_client({
            'order_id': 'order_additional123',
            'amount': 40000,
            'status': 'captured'
        })

        with patch(
            'payments.views.get_razorpay_client',
            return_value=mock_client
        ):
            response = self.client.post(
                self.verify_url,
                self.payment_data
            )

        self.payment.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            self.payment.payment_status,
            'PENDING'
        )

    def test_payment_not_captured(self):
        mock_client = self.create_mock_client({
            'order_id': 'order_additional123',
            'amount': 50000,
            'status': 'authorized'
        })

        with patch(
            'payments.views.get_razorpay_client',
            return_value=mock_client
        ):
            response = self.client.post(
                self.verify_url,
                self.payment_data
            )

        self.payment.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            self.payment.payment_status,
            'PENDING'
        )

    # ---------------------------------
    # ALREADY PROCESSED PAYMENT TEST
    # ---------------------------------

    def test_already_processed_payment(self):
        self.payment.payment_status = 'PAID'
        self.payment.transaction_id = 'pay_previously_paid'
        self.payment.save()

        with patch(
            'payments.views.get_razorpay_client'
        ) as mock_gateway:
            response = self.client.post(
                self.verify_url,
                self.payment_data
            )

        self.assertRedirects(
            response,
            reverse(
                'orders:order_success',
                args=[self.order.id]
            )
        )

        mock_gateway.assert_not_called()

    # ---------------------------------
    # HTTP METHOD TEST
    # ---------------------------------

    def test_payment_verification_rejects_get_request(self):
        response = self.client.get(self.verify_url)

        self.assertEqual(response.status_code, 405)
