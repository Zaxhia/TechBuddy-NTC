from django.db import models
from django.contrib.auth.models import User


CATEGORY_CHOICES = [
    ("UNKNOWN_ISSUE", "Unknown / Not Sure What's Wrong (Needs Diagnosis)"),
    ("BSOD_OS", "BSOD, Windows Crash & OS Reinstall"),
    ("OVERHEAT", "Laptop Overheating, Fan Cleaning & Thermal"),
    ("SLOW_UPGRADE", "Slow Laptop Optimization, SSD & RAM Check"),
    ("NETWORK_DRIVER", "Wi-Fi, Bluetooth, Printer & Driver Fix"),
]


class RepairTicket(models.Model):
    STATUS_CHOICES = [
        ("OPEN", "Open for Volunteer"),
        ("IN_PROGRESS", "Scheduled / In Progress"),
        ("PENDING_VERIFICATION", "Awaiting Admin Verification"),
        ("VERIFIED", "Verified & Solved"),
        ("ESCALATED_TO_PRO", "Referred to Pro Service Center"),
        ("FLAGGED", "Flagged for Review"),
    ]

    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name="requested_tickets")
    volunteer = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="volunteered_tickets"
    )
    device_model = models.CharField(max_length=120)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="UNKNOWN_ISSUE")
    title = models.CharField(max_length=140)
    description = models.TextField()
    appointment_slot = models.CharField(max_length=120)
    contact_handle = models.CharField(max_length=120)
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default="OPEN")
    completion_proof = models.TextField(blank=True, default="")
    escalation_note = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.get_status_display()}] {self.device_model} - {self.title}"
