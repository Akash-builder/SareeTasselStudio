
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from products.models import Product, ProductCategory
from .models import Cart, CartItem


User = get_user_model()


class CartTests(TestCase):

    def setUp(self):
        # Create a customer
        self.user = User.objects.create_user(
            username='testcustomer',
            email='customer@example.com',
            password='TestPassword123'
        )

        # Create another customer
        self.other_user = User.objects.create_user(
            username='othercustomer',
            email='other@example.com',
            password='TestPassword123'
        )

        # Create a product category
        self.category = ProductCategory.objects.create(
            name='Traditional',
            description='Traditional saree tassels'
        )

        # Create a product
        self.product = Product.objects.create(
            category=self.category,
            name='Traditional Silk Tassels',
            description='Beautiful traditional silk tassels',
            price=Decimal('350.00'),
            is_available=True
        )

        # Log in the first customer
        self.client.login(
            username='testcustomer',
            password='TestPassword123'
        )

    def test_add_product_to_cart(self):
        response = self.client.post(
            reverse('cart:add_to_cart', args=[self.product.id]),
            {'quantity': 2}
        )

        self.assertEqual(response.status_code, 302)

        cart = Cart.objects.get(user=self.user)
        cart_item = CartItem.objects.get(
            cart=cart,
            product=self.product
        )

        self.assertEqual(cart_item.quantity, 2)

    def test_adding_same_product_increases_quantity(self):
        url = reverse(
            'cart:add_to_cart',
            args=[self.product.id]
        )

        self.client.post(url, {'quantity': 2})
        self.client.post(url, {'quantity': 3})

        cart = Cart.objects.get(user=self.user)
        cart_item = CartItem.objects.get(
            cart=cart,
            product=self.product
        )

        self.assertEqual(cart_item.quantity, 5)

    def test_update_cart_quantity(self):
        cart = Cart.objects.create(user=self.user)

        cart_item = CartItem.objects.create(
            cart=cart,
            product=self.product,
            quantity=2
        )

        response = self.client.post(
            reverse('cart:update_cart', args=[cart_item.id]),
            {'quantity': 4}
        )

        self.assertEqual(response.status_code, 302)

        cart_item.refresh_from_db()
        self.assertEqual(cart_item.quantity, 4)

    def test_remove_product_from_cart(self):
        cart = Cart.objects.create(user=self.user)

        cart_item = CartItem.objects.create(
            cart=cart,
            product=self.product,
            quantity=2
        )

        response = self.client.post(
            reverse('cart:remove_from_cart', args=[cart_item.id])
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            CartItem.objects.filter(id=cart_item.id).exists()
        )

    def test_customer_cannot_modify_another_users_cart(self):
        cart = Cart.objects.create(user=self.other_user)

        cart_item = CartItem.objects.create(
            cart=cart,
            product=self.product,
            quantity=2
        )

        response = self.client.post(
            reverse('cart:update_cart', args=[cart_item.id]),
            {'quantity': 5}
        )

        self.assertEqual(response.status_code, 404)

        cart_item.refresh_from_db()
        self.assertEqual(cart_item.quantity, 2)


class CartAdditionalTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='cartcustomer',
            password='CartPass!482'
        )

        self.other_user = User.objects.create_user(
            username='othercartcustomer',
            password='CartPass!482'
        )

        self.category = ProductCategory.objects.create(
            name='Modern',
            description='Modern tassel designs'
        )

        self.product = Product.objects.create(
            category=self.category,
            name='Modern Beaded Tassels',
            description='Modern beaded design',
            price=Decimal('500.00'),
            is_available=True
        )

        self.unavailable_product = Product.objects.create(
            category=self.category,
            name='Unavailable Tassels',
            description='Unavailable design',
            price=Decimal('400.00'),
            is_available=False
        )

        self.cart = Cart.objects.create(user=self.user)

        self.cart_item = CartItem.objects.create(
            cart=self.cart,
            product=self.product,
            quantity=2
        )

    # -------------------------
    # Cart detail tests
    # -------------------------

    def test_cart_detail_loads(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('cart:cart_detail')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'cart/cart_detail.html'
        )

    def test_cart_detail_calculates_total(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('cart:cart_detail')
        )

        self.assertEqual(
            response.context['total_price'],
            Decimal('1000.00')
        )

        self.assertEqual(
            response.context['cart_items'][0].subtotal,
            Decimal('1000.00')
        )

    def test_cart_detail_creates_cart_if_missing(self):
        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse('cart:cart_detail')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            Cart.objects.filter(user=self.other_user).exists()
        )

    def test_cart_detail_requires_login(self):
        response = self.client.get(
            reverse('cart:cart_detail')
        )

        self.assertEqual(response.status_code, 302)

    # -------------------------
    # Add to cart edge cases
    # -------------------------

    def test_add_product_with_invalid_quantity(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('cart:add_to_cart', args=[self.product.id]),
            {'quantity': 'invalid'}
        )

        self.assertEqual(response.status_code, 302)

        item = CartItem.objects.get(
            cart=self.cart,
            product=self.product
        )

        self.assertEqual(item.quantity, 3)

    def test_add_product_with_zero_quantity(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('cart:add_to_cart', args=[self.product.id]),
            {'quantity': 0}
        )

        self.assertEqual(response.status_code, 302)

        item = CartItem.objects.get(
            cart=self.cart,
            product=self.product
        )

        self.assertEqual(item.quantity, 3)

    def test_add_unavailable_product_returns_404(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse(
                'cart:add_to_cart',
                args=[self.unavailable_product.id]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_add_nonexistent_product_returns_404(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('cart:add_to_cart', args=[99999])
        )

        self.assertEqual(response.status_code, 404)

    def test_add_to_cart_requires_post(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('cart:add_to_cart', args=[self.product.id])
        )

        self.assertEqual(response.status_code, 405)

    # -------------------------
    # Update cart edge cases
    # -------------------------

    def test_update_cart_with_invalid_quantity(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse(
                'cart:update_cart',
                args=[self.cart_item.id]
            ),
            {'quantity': 'invalid'}
        )

        self.assertEqual(response.status_code, 302)

        self.cart_item.refresh_from_db()
        self.assertEqual(self.cart_item.quantity, 1)

    def test_update_cart_with_zero_quantity(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse(
                'cart:update_cart',
                args=[self.cart_item.id]
            ),
            {'quantity': 0}
        )

        self.assertEqual(response.status_code, 302)

        self.cart_item.refresh_from_db()
        self.assertEqual(self.cart_item.quantity, 1)

    def test_update_another_users_cart_returns_404(self):
        other_cart = Cart.objects.create(
            user=self.other_user
        )

        other_item = CartItem.objects.create(
            cart=other_cart,
            product=self.product,
            quantity=2
        )

        self.client.force_login(self.user)

        response = self.client.post(
            reverse(
                'cart:update_cart',
                args=[other_item.id]
            ),
            {'quantity': 5}
        )

        self.assertEqual(response.status_code, 404)

        other_item.refresh_from_db()
        self.assertEqual(other_item.quantity, 2)

    def test_update_cart_requires_post(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                'cart:update_cart',
                args=[self.cart_item.id]
            )
        )

        self.assertEqual(response.status_code, 405)

    # -------------------------
    # Remove cart edge cases
    # -------------------------

    def test_remove_another_users_cart_returns_404(self):
        other_cart = Cart.objects.create(
            user=self.other_user
        )

        other_item = CartItem.objects.create(
            cart=other_cart,
            product=self.product,
            quantity=2
        )

        self.client.force_login(self.user)

        response = self.client.post(
            reverse(
                'cart:remove_from_cart',
                args=[other_item.id]
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            CartItem.objects.filter(id=other_item.id).exists()
        )

    def test_remove_cart_item_requires_post(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse(
                'cart:remove_from_cart',
                args=[self.cart_item.id]
            )
        )

        self.assertEqual(response.status_code, 405)

    # -------------------------
    # Authentication tests
    # -------------------------

    def test_add_to_cart_requires_login(self):
        response = self.client.post(
            reverse('cart:add_to_cart', args=[self.product.id])
        )

        self.assertEqual(response.status_code, 302)

    def test_update_cart_requires_login(self):
        response = self.client.post(
            reverse(
                'cart:update_cart',
                args=[self.cart_item.id]
            ),
            {'quantity': 3}
        )

        self.assertEqual(response.status_code, 302)

    def test_remove_from_cart_requires_login(self):
        response = self.client.post(
            reverse(
                'cart:remove_from_cart',
                args=[self.cart_item.id]
            )
        )

        self.assertEqual(response.status_code, 302)
