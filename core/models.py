from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    """
    Custom User model supporting ONLY 2 roles:
    1. ADMIN (District Health Logistics Officer)
    2. HEALTH_POST (Rural Health Post In-charge)
    """
    ROLE_CHOICES = (
        ('ADMIN', 'Admin (District Officer)'),
        ('HEALTH_POST', 'Health Post In-charge'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='HEALTH_POST')
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.username} ({self.role})"


class HealthPost(models.Model):
    """
    Represents the District Hospital (is_depot=True) and Rural Health Posts (is_depot=False).
    Stores GPS coordinates for Leaflet Map & VRP routing.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='health_post'
    )
    name = models.CharField(max_length=150)
    municipality = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    contact_number = models.CharField(max_length=20, blank=True)
    is_depot = models.BooleanField(
        default=False,
        help_text="True only for the District Hospital starting depot"
    )

    def __str__(self):
        tag = "DEPOT" if self.is_depot else "Health Post"
        return f"{self.name} [{tag}]"


class RoadEdge(models.Model):
    """
    Weighted road graph edges between locations (used by NetworkX Dijkstra/VRP).
    """
    source = models.ForeignKey(
        HealthPost, on_delete=models.CASCADE, related_name='outgoing_roads'
    )
    destination = models.ForeignKey(
        HealthPost, on_delete=models.CASCADE, related_name='incoming_roads'
    )
    distance_km = models.FloatField()
    travel_time_hours = models.FloatField(
        help_text="Estimated travel time in hours considering mountain terrain"
    )

    class Meta:
        unique_together = ('source', 'destination')

    def __str__(self):
        return f"{self.source.name} <-> {self.destination.name} ({self.distance_km} km)"


class Medicine(models.Model):
    """
    Master catalog of Medicines and Vaccines available in the system.
    """
    CATEGORY_CHOICES = (
        ('VACCINE', 'Vaccine'),
        ('MEDICINE', 'Medicine'),
    )
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    unit = models.CharField(max_length=50, default='Vials')
    is_cold_chain = models.BooleanField(
        default=False,
        help_text="Requires cold box & < 24 hr delivery constraint"
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        cold = "Cold-Chain" if self.is_cold_chain else "Standard"
        return f"{self.name} ({self.category} - {cold})"


class StockBatch(models.Model):
    """
    Tracks District Hospital stock by Batch Number and Expiry Date.
    Supports automatic 6-month minimum shelf-life check for rural dispatch.
    """
    medicine = models.ForeignKey(
        Medicine, on_delete=models.CASCADE, related_name='batches'
    )
    batch_number = models.CharField(max_length=50, unique=True)
    quantity = models.PositiveIntegerField()
    expiry_date = models.DateField()
    added_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def days_remaining(self):
        return (self.expiry_date - timezone.now().date()).days

    @property
    def months_remaining(self):
        return round(self.days_remaining / 30.0, 1)

    @property
    def is_blocked_for_rural_dispatch(self):
        # Block batches with less than 6 months (~180 days) shelf life
        return self.days_remaining < 180

    @property
    def expiry_status(self):
        if self.days_remaining <= 0:
            return 'EXPIRED'
        if self.days_remaining < 180:
            return 'NEAR_EXPIRY'  # Red alert in Admin UI
        return 'SAFE'

    def __str__(self):
        return f"{self.medicine.name} | Batch: {self.batch_number} | Qty: {self.quantity}"


class MedicineRequest(models.Model):
    """
    Requests made by Rural Health Posts.
    Drives the 3-stage stock flow: PENDING -> APPROVED -> DISPATCHED -> DELIVERED.
    """
    URGENCY_CHOICES = (
        ('EMERGENCY', 'Emergency / Outbreak'),
        ('NORMAL', 'Normal'),
    )
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('DISPATCHED', 'Dispatched'),
        ('DELIVERED', 'Delivered'),
    )

    health_post = models.ForeignKey(
        HealthPost, on_delete=models.CASCADE, related_name='requests'
    )
    medicine = models.ForeignKey(
        Medicine, on_delete=models.CASCADE, related_name='requests'
    )
    quantity = models.PositiveIntegerField()
    urgency = models.CharField(
        max_length=20, choices=URGENCY_CHOICES, default='NORMAL'
    )
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='PENDING'
    )
    assigned_batch = models.ForeignKey(
        StockBatch, on_delete=models.SET_NULL, null=True, blank=True
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.health_post.name} - {self.medicine.name} ({self.urgency} / {self.status})"


class DeliveryRoute(models.Model):
    """
    Stores routes generated by the Priority Vehicle Routing Algorithm.
    """
    ROUTE_STATUS = (
        ('PLANNED', 'Planned'),
        ('DISPATCHED', 'Dispatched'),
        ('COMPLETED', 'Completed'),
    )

    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True
    )
    ordered_stops = models.JSONField(
        default=list,
        help_text="Ordered stop details computed by Priority VRP"
    )
    route_coordinates = models.JSONField(
        default=list,
        help_text="List of [lat, lng] coordinates for Leaflet Map polyline"
    )
    total_distance_km = models.FloatField(default=0.0)
    estimated_hours = models.FloatField(default=0.0)
    cold_chain_warning = models.BooleanField(
        default=False,
        help_text="True if estimated_hours > 24 for cold-chain deliveries"
    )
    status = models.CharField(
        max_length=20, choices=ROUTE_STATUS, default='PLANNED'
    )
    requests = models.ManyToManyField(
        MedicineRequest, related_name='delivery_routes', blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Route #{self.id} | {self.total_distance_km} km | {self.status}"
