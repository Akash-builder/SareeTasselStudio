from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import Product, ProductCategory


class ProductModelTest(TestCase):

    def setUp(self):
        self.category = ProductCategory.objects.create(
            name="Traditional",
            description="Traditional saree tassels"
        )

    def test_category_creation(self):
        self.assertEqual(
            self.category.name,
            "Traditional"
        )

    def test_product_creation(self):
        product = Product.objects.create(
            category=self.category,
            name="Silk Tassels",
            description="Beautiful silk tassel design",
            price=350
        )

        self.assertEqual(product.name, "Silk Tassels")
        self.assertEqual(product.price, 350)
        self.assertTrue(product.is_available)

    def test_negative_price_validation(self):
        product = Product(
            category=self.category,
            name="Invalid Product",
            description="Testing invalid price",
            price=-100
        )

        with self.assertRaises(ValidationError):
            product.full_clean()

    def test_category_protection(self):
        Product.objects.create(
            category=self.category,
            name="Bridal Tassels",
            description="Bridal design",
            price=850
        )

        with self.assertRaises(Exception):
            self.category.delete()


class ProductViewsTest(TestCase):

    def setUp(self):
        User = get_user_model()

        self.user = User.objects.create_user(
            username='productcustomer',
            password='StudioPass!482'
        )

        self.traditional = ProductCategory.objects.create(
            name='Traditional',
            description='Traditional tassel designs'
        )

        self.bridal = ProductCategory.objects.create(
            name='Bridal',
            description='Bridal tassel designs'
        )

        self.product1 = Product.objects.create(
            category=self.traditional,
            name='Traditional Silk Tassels',
            description='Beautiful traditional silk tassels',
            price=350,
            is_available=True
        )

        self.product2 = Product.objects.create(
            category=self.bridal,
            name='Pearl Bridal Tassels',
            description='Elegant pearl bridal tassels',
            price=850,
            is_available=True
        )

        self.unavailable_product = Product.objects.create(
            category=self.traditional,
            name='Unavailable Tassels',
            description='Currently unavailable product',
            price=400,
            is_available=False
        )

    # -------------------------
    # Product listing tests
    # -------------------------

    def test_product_list_requires_login(self):
        response = self.client.get(
            reverse('products:product_list')
        )

        self.assertEqual(response.status_code, 302)

    def test_product_list_loads(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('products:product_list')
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'products/product_list.html'
        )

        self.assertContains(
            response,
            'Traditional Silk Tassels'
        )

        self.assertContains(
            response,
            'Pearl Bridal Tassels'
        )

    def test_product_list_excludes_unavailable_products(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('products:product_list')
        )

        products = list(response.context['products'])

        self.assertIn(self.product1, products)
        self.assertIn(self.product2, products)
        self.assertNotIn(self.unavailable_product, products)

    # -------------------------
    # Product search tests
    # -------------------------

    def test_product_search_by_name(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('products:product_list'),
            {'search': 'Silk'}
        )

        products = list(response.context['products'])

        self.assertEqual(products, [self.product1])
        self.assertEqual(response.context['search_query'], 'Silk')

    def test_product_search_is_case_insensitive(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('products:product_list'),
            {'search': 'PEARL'}
        )

        products = list(response.context['products'])

        self.assertEqual(products, [self.product2])

    # -------------------------
    # Category filter tests
    # -------------------------

    def test_product_category_filter(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('products:product_list'),
            {'category': self.bridal.id}
        )

        products = list(response.context['products'])

        self.assertEqual(products, [self.product2])
        self.assertEqual(
            response.context['selected_category'],
            str(self.bridal.id)
        )

    # -------------------------
    # Product detail tests
    # -------------------------

    def test_product_detail_loads(self):
        response = self.client.get(
            reverse(
                'products:product_detail',
                args=[self.product1.id]
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response,
            'products/product_detail.html'
        )

        self.assertEqual(
            response.context['product'],
            self.product1
        )

    def test_unavailable_product_detail_returns_404(self):
        response = self.client.get(
            reverse(
                'products:product_detail',
                args=[self.unavailable_product.id]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_nonexistent_product_detail_returns_404(self):
        response = self.client.get(
            reverse(
                'products:product_detail',
                args=[99999]
            )
        )

        self.assertEqual(response.status_code, 404)
