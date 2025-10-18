from django.conf import settings
from django.db import models
from django.utils import timezone
from properties.models import Property

User = settings.AUTH_USER_MODEL

class Report(models.Model):
    REASON_CHOICES = [
        ("FRAUD", "Fraud"),
        ("INAPPROPRIATE", "Inappropriate"),
        ("DUPLICATE", "Duplicate"),
        ("WRONG_INFO", "Wrong info"),
        ("SPAM", "Spam"),
        ("OTHER", "Other"),
    ]
    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("REVIEWED", "Reviewed"),
        ("RESOLVED", "Resolved"),
        ("DISMISSED", "Dismissed"),
    ]

    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reports")
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="reports", null=True, blank=True)
    reported_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reports_against", null=True, blank=True)
    reason = models.CharField(max_length=30, choices=REASON_CHOICES)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")
    created_at = models.DateTimeField(default=timezone.now)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        target = f"property {self.property_id}" if self.property_id else f"user {self.reported_user_id}"
        return f"Report {self.id} by {self.reporter_id} -> {target}"
