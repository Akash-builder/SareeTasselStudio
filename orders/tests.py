
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from products.models import Product, ProductCategory
from cart.models import Cart, CartItem
from .models import Order, OrderItem


User = get_user_model()


class OrderTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='order_customer',
            email='order@example.com',
            password='TestPassword123'
        )

        self.other_user = User.objects.create_user(
            username='another_customer',
            email='another@example.com',
            password='TestPassword123'
        )

        self.category = ProductCategory.objects.create(
            name='Traditional',
            description='Traditional saree tassels'
        )

        self.product = Product.objects.create(
            category=self.category,
            name='Traditional Silk Tassels',
            description='Beautiful silk tassels',
            price=Decimal('350.00'),
            is_available=True
        )

    def test_order_creation(self):
        order = Order.objects.create(
            user=self.user,
            full_name='Test Customer',
            phone_number='9876543210',
            address='12 MG Road',
            city='Bengaluru',
            state='Karnataka',
            pincode='560001',
            total_amount=Decimal('700.00')
        )

        self.assertEqual(order.status, 'PENDING')
        self.assertEqual(order.total_amount, Decimal('700.00'))

    def test_order_item_creation(self):
        order = Order.objects.create(
            user=self.user,
            full_name='Test Customer',
            phone_number='9876543210',
            address='12 MG Road',
            city='Bengaluru',
            state='Karnataka',
            pincode='560001',
            total_amount=Decimal('700.00')
        )

        item = OrderItem.objects.create(
            order=order,
            product=self.product,
            product_name=self.product.name,
            price=Decimal('350.00'),
            quantity=2,
            subtotal=Decimal('700.00')
        )

        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.subtotal, Decimal('700.00'))

    def test_customer_can_view_order_history(self):
        Order.objects.create(
            user=self.user,
            full_name='Test Customer',
            phone_number='9876543210',
            address='12 MG Road',
            city='Bengaluru',
            state='Karnataka',
            pincode='560001',
            total_amount=Decimal('350.00')
        )

        self.client.login(
            username='order_customer',
            password='TestPassword123'
        )

        response = self.client.get(
            reverse('orders:order_history')
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['orders']), 1)

    def test_customer_cannot_view_another_users_order(self):
        order = Order.objects.create(
            user=self.other_user,
            full_name='Another Customer',
            phone_number='9876543210',
            address='12 MG Road',
            city='Bengaluru',
            state='Karnataka',
            pincode='560001',
            total_amount=Decimal('350.00')
        )

        self.client.login(
            username='order_customer',
            password='TestPassword123'
        )

        response = self.client.get(
            reverse('orders:order_success', args=[order.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_checkout_creates_order_and_clears_cart(self):
        self.client.login(
            username='order_customer',
            password='TestPassword123'
        )

        cart = Cart.objects.create(user=self.user)


        CartItem.objects.create(
            cart=cart,
            product=self.product,
            quantity=2
        )

        response = self.client.post(
            reverse('orders:checkout'),
            {
                'full_name': 'Test Customer',
                'phone_number': '9876543210',
                'address': '12 MG Road',
                'city': 'Bengaluru',
                'state': 'Karnataka',
                'pincode': '560001',
                'payment_method': 'COD',
            }
        )

        self.assertEqual(response.status_code, 302)

        order = Order.objects.get(user=self.user)

        self.assertEqual(order.total_amount, Decimal('700.00'))
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(cart.items.count(), 0)

    
    def test_customer_can_cancel_pending_order(self):
        order = Order.objects.create(
            user=self.user,
            full_name='Test Customer',
            phone_number='9876543210',
            address='12 MG Road',
            city='Bengaluru',
            state='Karnataka',
            pincode='560001',
            total_amount=Decimal('350.00'),
            status='PENDING'
        )

        self.client.login(
            username='order_customer',
            password='TestPassword123'
        )

        response = self.client.post(
            reverse('orders:cancel_order', args=[order.id])
        )

        order.refresh_from_db()
        self.assertEqual(order.status, 'CANCELLED')
        self.assertEqual(response.status_code, 302)

    def test_customer_cannot_cancel_processing_order(self):
        order = Order.objects.create(
            user=self.user,
            full_name='Test Customer',
            phone_number='9876543210',
            address='12 MG Road',
            city='Bengaluru',
            state='Karnataka',
            pincode='560001',
            total_amount=Decimal('350.00'),
            status='PROCESSING'
        )

        self.client.login(
            username='order_customer',
            password='TestPassword123'
        )

        self.client.post(
            reverse('orders:cancel_order', args=[order.id])
        )

        order.refresh_from_db()
        self.assertEqual(order.status, 'PROCESSING')

    def test_customer_cannot_cancel_another_users_order(self):
        order = Order.objects.create(
            user=self.other_user,
            full_name='Another Customer',
            phone_number='9876543210',
            address='12 MG Road',
            city='Bengaluru',
            state='Karnataka',
            pincode='560001',
            total_amount=Decimal('350.00')
        )

        self.client.login(
            username='order_customer',
            password='TestPassword123'
        )

        response = self.client.post(
            reverse('orders:cancel_order', args=[order.id])
        )

        self.assertEqual(response.status_code, 404)


from unittest.mock import patch, Mock


class OrderAdditionalTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='additional_customer',
            email='additional@example.com',
            password='TestPassword123'
        )

        self.other_user = User.objects.create_user(
            username='additional_other',
            email='otheradditional@example.com',
            password='TestPassword123'
        )

        self.category = ProductCategory.objects.create(
            name='Modern',
            description='Modern saree tassels'
        )

        self.product = Product.objects.create(
            category=self.category,
            name='Modern Beaded Tassels',
            description='Beautiful modern tassels',
            price=Decimal('500.00'),
            is_available=True
        )

        self.cart = Cart.objects.create(user=self.user)

        CartItem.objects.create(
            cart=self.cart,
            product=self.product,
            quantity=2
        )

        self.checkout_url = reverse('orders:checkout')
        self.history_url = reverse('orders:order_history')

        self.checkout_data = {
            'full_name': 'Test Customer',
            'phone_number': '9876543210',
            'address': '12 MG Road',
            'city': 'Bengaluru',
            'state': 'Karnataka',
            'pincode': '560001',
            'payment_method': 'COD',
        }

    def create_order(self, user=None, status='PENDING'):
        return Order.objects.create(
            user=user or self.user,
            full_name='Test Customer',
            phone_number='9876543210',
            address='12 MG Road',
            city='Bengaluru',
            state='Karnataka',
            pincode='560001',
            total_amount=Decimal('1000.00'),
            status=status
        )

    # ---------------------------------
    # CHECKOUT TESTS
    # ---------------------------------

    def test_checkout_requires_login(self):
        response = self.client.get(self.checkout_url)

        self.assertEqual(response.status_code, 302)

    def test_checkout_page_loads(self):
        self.client.login(
            username='additional_customer',
            password='TestPassword123'
        )

        response = self.client.get(self.checkout_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'orders/checkout.html'
        )

        self.assertEqual(
            response.context['total_amount'],
            Decimal('1000.00')
        )

    def test_checkout_with_empty_cart_redirects(self):
        self.client.login(
            username='additional_customer',
            password='TestPassword123'
        )

        self.cart.items.all().delete()

        response = self.client.get(self.checkout_url)

        self.assertRedirects(
            response,
            reverse('cart:cart_detail')
        )

        self.assertEqual(Order.objects.count(), 0)

    def test_checkout_with_invalid_form(self):
        self.client.login(
            username='additional_customer',
            password='TestPassword123'
        )

        invalid_data = self.checkout_data.copy()
        invalid_data['full_name'] = ''

        response = self.client.post(
            self.checkout_url,
            invalid_data
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['form'].is_valid())
        self.assertEqual(Order.objects.count(), 0)

    def test_checkout_with_razorpay_success(self):
        self.client.login(
            username='additional_customer',
            password='TestPassword123'
        )

        mock_client = Mock()
        mock_client.order.create.return_value = {
            'id': 'razorpay_test_order_123'
        }

        razorpay_data = self.checkout_data.copy()
        razorpay_data['payment_method'] = 'RAZORPAY'

        with patch(
            'orders.views.get_razorpay_client',
            return_value=mock_client
        ):
            response = self.client.post(
                self.checkout_url,
                razorpay_data
            )

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            'payments/razorpay_checkout.html'
        )

        order = Order.objects.get(user=self.user)

        self.assertEqual(
            order.total_amount,
            Decimal('1000.00')
        )

        self.assertEqual(order.items.count(), 1)

        self.assertEqual(
            order.items.first().quantity,
            2
        )

        self.assertEqual(
            self.cart.items.count(),
            0
        )

        payment = order.payment

        self.assertEqual(
            payment.payment_method,
            'RAZORPAY'
        )

        self.assertEqual(
            payment.razorpay_order_id,
            'razorpay_test_order_123'
        )

    def test_checkout_razorpay_initialization_failure(self):
        self.client.login(
            username='additional_customer',
            password='TestPassword123'
        )

        razorpay_data = self.checkout_data.copy()
        razorpay_data['payment_method'] = 'RAZORPAY'

        with patch(
            'orders.views.get_razorpay_client',
            side_effect=Exception('Payment gateway error')
        ):
            response = self.client.post(
                self.checkout_url,
                razorpay_data
            )

        self.assertRedirects(
            response,
            self.checkout_url
        )

        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(self.cart.items.count(), 1)

    # ---------------------------------
    # ORDER SUCCESS TESTS
    # ---------------------------------

    def test_order_success_page_loads(self):
        order = self.create_order()

        self.client.login(
            username='additional_customer',
            password='TestPassword123'
        )

        response = self.client.get(
            reverse(
                'orders:order_success',
                args=[order.id]
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            'orders/order_success.html'
        )

        self.assertEqual(
            response.context['order'],
            order
        )

    def test_order_success_requires_login(self):
        order = self.create_order()

        response = self.client.get(
            reverse(
                'orders:order_success',
                args=[order.id]
            )
        )

        self.assertEqual(response.status_code, 302)

    def test_order_success_returns_404_for_invalid_order(self):
        self.client.login(
            username='additional_customer',
            password='TestPassword123'
        )

        response = self.client.get(
            reverse(
                'orders:order_success',
                args=[99999]
            )
        )

        self.assertEqual(response.status_code, 404)

    # ---------------------------------
    # ORDER HISTORY TESTS
    # ---------------------------------

    def test_order_history_requires_login(self):
        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, 302)

    def test_order_history_shows_only_customer_orders(self):
        self.create_order(user=self.user)

        self.create_order(user=self.other_user)

        self.client.login(
            username='additional_customer',
            password='TestPassword123'
        )

        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, 200)

        orders = response.context['orders']

        self.assertEqual(orders.count(), 1)
        self.assertEqual(orders.first().user, self.user)

    # ---------------------------------
    # CANCEL ORDER TESTS
    # ---------------------------------

    def test_cancel_order_get_redirects_to_history(self):
        order = self.create_order()

        self.client.login(
            username='additional_customer',
            password='TestPassword123'
        )

        response = self.client.get(
            reverse(
                'orders:cancel_order',
                args=[order.id]
            )
        )

        self.assertRedirects(
            response,
            self.history_url
        )

        order.refresh_from_db()

        self.assertEqual(order.status, 'PENDING')

    def test_customer_can_cancel_confirmed_order(self):
        order = self.create_order(status='CONFIRMED')

        self.client.login(
            username='additional_customer',
            password='TestPassword123'
        )

        response = self.client.post(
            reverse(
                'orders:cancel_order',
                args=[order.id]
            )
        )

        order.refresh_from_db()

        self.assertEqual(order.status, 'CANCELLED')
        self.assertEqual(response.status_code, 302)

    def test_customer_cannot_cancel_delivered_order(self):
        order = self.create_order(status='DELIVERED')

        self.client.login(
            username='additional_customer',
            password='TestPassword123'
        )

        response = self.client.post(
            reverse(
                'orders:cancel_order',
                args=[order.id]
            )
        )

        order.refresh_from_db()

        self.assertEqual(order.status, 'DELIVERED')
        self.assertEqual(response.status_code, 302)

    def test_cancel_order_requires_login(self):
        order = self.create_order()

        response = self.client.post(
            reverse(
                'orders:cancel_order',
                args=[order.id]
            )
        )

        self.assertEqual(response.status_code, 302)
