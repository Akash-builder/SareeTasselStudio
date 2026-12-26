
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import DesignRequest
from .forms import DesignRequestForm


User = get_user_model()


class DesignRequestTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='designcustomer',
            password='TestPassword123!'
        )

        self.other_user = User.objects.create_user(
            username='othercustomer',
            password='TestPassword123!'
        )

        self.create_url = reverse(
            'design_requests:create_request'
        )

        self.my_requests_url = reverse(
            'design_requests:my_requests'
        )

        self.design_request = DesignRequest.objects.create(
            user=self.user,
            title='Pearl Bridal Tassels',
            description='Elegant pearl tassels for a bridal saree.',
            color_preferences='Pink and Gold',
            material_preferences='Silk and Pearls',
            quantity=2,
            budget=1500.00
        )

    # -------------------------------
    # CREATE DESIGN REQUEST TESTS
    # -------------------------------

    def test_create_request_requires_login(self):
        response = self.client.get(self.create_url)

        self.assertEqual(response.status_code, 302)

    def test_create_request_page_loads(self):
        self.client.login(
            username='designcustomer',
            password='TestPassword123!'
        )

        response = self.client.get(self.create_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'design_requests/create_request.html'
        )
        self.assertIsInstance(
            response.context['form'],
            DesignRequestForm
        )

    def test_create_request_successfully(self):
        self.client.login(
            username='designcustomer',
            password='TestPassword123!'
        )

        data = {
            'title': 'Traditional Silk Tassels',
            'description': 'Traditional handmade saree tassels.',
            'color_preferences': 'Red and Gold',
            'material_preferences': 'Silk and Beads',
            'quantity': 3,
            'budget': '2000.00',
            'special_instructions': 'Use premium quality materials.'
        }

        response = self.client.post(self.create_url, data)

        self.assertRedirects(
            response,
            self.my_requests_url
        )

        self.assertEqual(
            DesignRequest.objects.count(),
            2
        )

        new_request = DesignRequest.objects.get(
            title='Traditional Silk Tassels'
        )

        self.assertEqual(new_request.user, self.user)
        self.assertEqual(new_request.quantity, 3)
        self.assertEqual(new_request.status, 'PENDING')

    def test_create_request_with_invalid_quantity(self):
        self.client.login(
            username='designcustomer',
            password='TestPassword123!'
        )

        data = {
            'title': 'Invalid Design',
            'description': 'Test description',
            'color_preferences': 'Pink',
            'material_preferences': 'Silk',
            'quantity': 0,
            'budget': '1000.00',
        }

        response = self.client.post(self.create_url, data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(DesignRequest.objects.count(), 1)
        self.assertFormError(
            response.context['form'],
            'quantity',
            'Ensure this value is greater than or equal to 1.'
        )

    def test_create_request_with_invalid_budget(self):
        self.client.login(
            username='designcustomer',
            password='TestPassword123!'
        )

        data = {
            'title': 'Invalid Budget Design',
            'description': 'Test description',
            'color_preferences': 'Pink',
            'material_preferences': 'Silk',
            'quantity': 2,
            'budget': '0',
        }

        response = self.client.post(self.create_url, data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(DesignRequest.objects.count(), 1)
        self.assertFalse(response.context['form'].is_valid())

    # -------------------------------
    # MY REQUESTS TESTS
    # -------------------------------

    def test_my_requests_requires_login(self):
        response = self.client.get(self.my_requests_url)

        self.assertEqual(response.status_code, 302)

    def test_my_requests_page_loads(self):
        self.client.login(
            username='designcustomer',
            password='TestPassword123!'
        )

        response = self.client.get(self.my_requests_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'design_requests/my_requests.html'
        )

    def test_my_requests_displays_only_logged_in_users_requests(self):
        DesignRequest.objects.create(
            user=self.other_user,
            title='Other Customer Design',
            description='Another customer design.',
            color_preferences='Blue',
            material_preferences='Beads',
            quantity=1,
            budget=500.00
        )

        self.client.login(
            username='designcustomer',
            password='TestPassword123!'
        )

        response = self.client.get(self.my_requests_url)

        requests = response.context['design_requests']

        self.assertEqual(requests.count(), 1)
        self.assertEqual(requests.first().user, self.user)

    # -------------------------------
    # REQUEST DETAIL TESTS
    # -------------------------------

    def test_request_detail_requires_login(self):
        url = reverse(
            'design_requests:request_detail',
            args=[self.design_request.id]
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)

    def test_request_detail_page_loads(self):
        self.client.login(
            username='designcustomer',
            password='TestPassword123!'
        )

        url = reverse(
            'design_requests:request_detail',
            args=[self.design_request.id]
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'design_requests/request_detail.html'
        )

        self.assertEqual(
            response.context['design_request'],
            self.design_request
        )

    def test_customer_cannot_view_another_users_request(self):
        url = reverse(
            'design_requests:request_detail',
            args=[self.design_request.id]
        )

        self.client.login(
            username='othercustomer',
            password='TestPassword123!'
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)

    def test_request_detail_returns_404_for_invalid_id(self):
        self.client.login(
            username='designcustomer',
            password='TestPassword123!'
        )

        url = reverse(
            'design_requests:request_detail',
            args=[99999]
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)


class DesignRequestModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='modelcustomer',
            password='TestPassword123!'
        )

    def test_design_request_string_representation(self):
        design_request = DesignRequest.objects.create(
            user=self.user,
            title='Modern Beaded Tassels',
            description='Modern design.',
            color_preferences='Purple',
            material_preferences='Beads',
            quantity=2,
            budget=800.00
        )

        self.assertEqual(
            str(design_request),
            'Modern Beaded Tassels - modelcustomer'
        )

    def test_design_request_default_status(self):
        design_request = DesignRequest.objects.create(
            user=self.user,
            title='Silk Tassels',
            description='Silk design.',
            color_preferences='Gold',
            material_preferences='Silk',
            quantity=1,
            budget=500.00
        )

        self.assertEqual(
            design_request.status,
            'PENDING'
        )
