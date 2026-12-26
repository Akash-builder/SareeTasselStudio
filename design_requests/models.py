
from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator


class DesignRequest(models.Model):

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('REVIEWING', 'Reviewing'),
        ('QUOTED', 'Quote Provided'),
        ('APPROVED', 'Approved'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('REJECTED', 'Rejected'),
        ('CANCELLED', 'Cancelled'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='design_requests'
    )

    title = models.CharField(max_length=200)

    description = models.TextField()

    color_preferences = models.CharField(max_length=200)

    material_preferences = models.CharField(max_length=200)

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    budget = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    reference_image = models.ImageField(
        upload_to='design_requests/',
        blank=True,
        null=True
    )

    special_instructions = models.TextField(
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    admin_response = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - {self.user.username}"
