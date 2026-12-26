
import tempfile

from django.test import TestCase
from django.urls import reverse
from django.core.files.base import ContentFile
from django.contrib.auth import get_user_model

from .forms import RegistrationForm, ProfileUpdateForm

from django.test import TestCase, Client, override_settings


User = get_user_model()


class AccountsViewsTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testcustomer',
            password='StudioPass!482',
            email='customer@example.com',
            first_name='Test',
            last_name='Customer',
            phone_number='9876543210',
            role='CUSTOMER'
        )

        self.media_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.media_dir.cleanup)

    # -------------------------
    # Registration tests
    # -------------------------

    def test_registration_page_loads(self):
        response = self.client.get(reverse('register'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/register.html')
        self.assertIsInstance(response.context['form'], RegistrationForm)

    def test_customer_registration_success(self):
        response = self.client.post(reverse('register'), {
            'username': 'newcustomer',
            'first_name': 'New',
            'last_name': 'Customer',
            'email': 'NEWCUSTOMER@example.com',
            'phone_number': '9876543211',
            'password1': 'StudioPass!482',
            'password2': 'StudioPass!482',
        })

        self.assertRedirects(response, reverse('login'))

        new_user = User.objects.get(username='newcustomer')
        self.assertEqual(new_user.email, 'newcustomer@example.com')
        self.assertEqual(new_user.role, 'CUSTOMER')
        self.assertTrue(new_user.check_password('StudioPass!482'))

    def test_registration_rejects_invalid_phone(self):
        response = self.client.post(reverse('register'), {
            'username': 'invalidcustomer',
            'first_name': 'Invalid',
            'last_name': 'Customer',
            'email': 'invalid@example.com',
            'phone_number': '12345',
            'password1': 'StudioPass!482',
            'password2': 'StudioPass!482',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username='invalidcustomer').exists()
        )

    def test_registration_rejects_duplicate_email(self):
        response = self.client.post(reverse('register'), {
            'username': 'anothercustomer',
            'first_name': 'Another',
            'last_name': 'Customer',
            'email': 'CUSTOMER@example.com',
            'phone_number': '9876543212',
            'password1': 'StudioPass!482',
            'password2': 'StudioPass!482',
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username='anothercustomer').exists()
        )

    # -------------------------
    # Login tests
    # -------------------------

    def test_customer_login_success(self):
        response = self.client.post(reverse('login'), {
            'username': 'testcustomer',
            'password': 'StudioPass!482',
        })

        self.assertRedirects(
            response,
            reverse('customer_dashboard')
        )

        self.assertEqual(
            int(self.client.session['_auth_user_id']),
            self.user.pk
        )

    def test_customer_login_rejects_invalid_credentials(self):
        response = self.client.post(reverse('login'), {
            'username': 'testcustomer',
            'password': 'WrongPassword123',
        })

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_admin_account_cannot_use_customer_login(self):
        User.objects.create_user(
            username='testadmin',
            password='StudioPass!482',
            role='ADMIN'
        )

        response = self.client.post(reverse('login'), {
            'username': 'testadmin',
            'password': 'StudioPass!482',
        })

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    # -------------------------
    # Dashboard tests
    # -------------------------

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('customer_dashboard'))

        self.assertEqual(response.status_code, 302)

    def test_customer_dashboard_loads(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('customer_dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/dashboard.html')

        self.assertEqual(response.context['total_orders'], 0)
        self.assertEqual(response.context['cart_item_count'], 0)
        self.assertEqual(response.context['cart_total'], 0)
        self.assertEqual(response.context['total_design_requests'], 0)
        self.assertEqual(response.context['total_payments'], 0)

    # -------------------------
    # Logout tests
    # -------------------------

    def test_customer_logout(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('logout'))

        self.assertRedirects(response, reverse('login'))
        self.assertNotIn('_auth_user_id', self.client.session)

    # -------------------------
    # Profile tests
    # -------------------------

    def test_profile_requires_login(self):
        response = self.client.get(reverse('customer_profile'))

        self.assertEqual(response.status_code, 302)

    def test_customer_profile_loads(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('customer_profile'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/profile.html')

    # -------------------------
    # Edit profile tests
    # -------------------------

    def test_edit_profile_page_loads(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('edit_profile'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'accounts/edit_profile.html'
        )
        self.assertIsInstance(response.context['form'], ProfileUpdateForm)

    def test_edit_profile_success(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('edit_profile'), {
            'first_name': 'Updated',
            'last_name': 'Customer',
            'email': 'updated@example.com',
            'phone_number': '9876543213',
        })

        self.assertRedirects(
            response,
            reverse('customer_profile')
        )

        self.user.refresh_from_db()

        self.assertEqual(self.user.first_name, 'Updated')
        self.assertEqual(self.user.email, 'updated@example.com')

    def test_edit_profile_rejects_invalid_phone(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('edit_profile'), {
            'first_name': 'Test',
            'last_name': 'Customer',
            'email': 'customer@example.com',
            'phone_number': '123',
        })

        self.assertEqual(response.status_code, 200)

        self.user.refresh_from_db()
        self.assertEqual(self.user.phone_number, '9876543210')

    # -------------------------
    # Change password tests
    # -------------------------

    def test_change_password_page_loads(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('change_password'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            'accounts/change_password.html'
        )

    def test_change_password_success(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('change_password'), {
            'old_password': 'StudioPass!482',
            'new_password1': 'NewStudioPass!593',
            'new_password2': 'NewStudioPass!593',
        })

        self.assertRedirects(
            response,
            reverse('customer_profile')
        )

        self.user.refresh_from_db()
        self.assertTrue(
            self.user.check_password('NewStudioPass!593')
        )

        # The user should remain logged in.
        self.assertIn('_auth_user_id', self.client.session)

    def test_change_password_rejects_incorrect_old_password(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('change_password'), {
            'old_password': 'WrongOldPassword123',
            'new_password1': 'NewStudioPass!593',
            'new_password2': 'NewStudioPass!593',
        })

        self.assertEqual(response.status_code, 200)

        self.user.refresh_from_db()
        self.assertTrue(
            self.user.check_password('StudioPass!482')
        )

    # -------------------------
    # Remove profile picture tests
    # -------------------------

    def test_remove_picture_requires_post(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('remove_profile_picture')
        )

        self.assertEqual(response.status_code, 405)

    def test_remove_picture_when_no_picture_exists(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('remove_profile_picture')
        )

        self.assertRedirects(
            response,
            reverse('customer_profile')
        )

    @override_settings(
        STORAGES={
            'default': {
                'BACKEND': 'django.core.files.storage.FileSystemStorage',
            },
            'staticfiles': {
                'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
            },
        }
    )
    def test_remove_existing_profile_picture(self):
        self.client.force_login(self.user)

        with self.settings(MEDIA_ROOT=self.media_dir.name):
            self.user.profile_picture.save(
                'test_picture.png',
                ContentFile(b'test image content'),
                save=True
            )

            self.assertTrue(self.user.profile_picture)

            response = self.client.post(
                reverse('remove_profile_picture')
            )

            self.user.refresh_from_db()

            self.assertRedirects(
                response,
                reverse('customer_profile')
            )
            self.assertFalse(self.user.profile_picture)
