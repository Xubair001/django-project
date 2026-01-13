from django.db import models


class TimeStampedModel(models.Model):
    """
    Abstract base model with common timestamp fields.
    Provides created_at and updated_at fields for audit trails.
    """

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]
