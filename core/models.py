from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


# ---------------------------------------------------------------
# 1. User (only 2 roles: ADMIN and HEALTHPOST)
# ---------------------------------------------------------------
class User(AbstractUser):
    ROLE_CHOICES = [
        ('ADMIN', 'Admin (District Health Logistics Officer)'),
        ('HEALTHPOST', 'Health Post In-charge'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='HEALTHPOST')
    phone = models.CharField(max_length=20, blank=True)

    def save(self, *args, **kwargs):
        # A superuser created by "createsuperuser" is always an ADMIN
        if self.is_superuser:
            self.role = 'ADMIN'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.username} ({self.role})'


# ---------------------------------------------------------------
# 2. Health Post (profile of a HEALTHPOST user)
# ---------------------------------------------------------------
class HealthPost(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='health_post')
    # code is the node name in the road graph, e.g. HP01
    code = models.CharField(max_length=10, unique=True, blank=True)
    name = models.CharField(max_length=150)
    address = models.CharField(max_length=200, blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    contact = models.CharField(max_length=20, blank=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # If code is empty, create one from the id (HP07, HP08 ...)
        if not self.code:
            self.code = f'HP{self.pk:02d}'
            super().save(update_fields=['code'])

    def __str__(self):
        return self.name


# ---------------------------------------------------------------
# 3. Medicine / Vaccine (what the item is)
# ---------------------------------------------------------------
class Medicine(models.Model):
    CATEGORY_CHOICES = [('VACCINE', 'Vaccine'), ('MEDICINE', 'Medicine')]

    name = models.CharField(max_length=150, unique=True)
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES)
    is_cold_chain = models.BooleanField(default=False)  # needs 2-8 C storage
    unit = models.CharField(max_length=30, default='units')  # vials, tablets ...

    def __str__(self):
        return self.name

    def dispatchable_quantity(self):
        """Total quantity from batches that are allowed to go to rural posts."""
        return sum(b.quantity for b in self.batches.all() if b.can_dispatch)


# ---------------------------------------------------------------
# 4. Stock Batch (Stage 1: stock inflow with batch no + expiry)
# ---------------------------------------------------------------
class StockBatch(models.Model):
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name='batches')
    batch_no = models.CharField(max_length=50)
    quantity = models.PositiveIntegerField()
    expiry_date = models.DateField()
    added_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('medicine', 'batch_no')
        ordering = ['expiry_date']   # earliest expiry first (FEFO)

    @property
    def days_left(self):
        return (self.expiry_date - timezone.localdate()).days

    @property
    def is_expired(self):
        return self.days_left < 0

    @property
    def is_near_expiry(self):
        """Red alert: less than 6 months shelf-life left."""
        return self.days_left < settings.MIN_SHELF_LIFE_DAYS

    @property
    def can_dispatch(self):
        """Blocked from rural dispatch if near expiry / expired / empty."""
        return (not self.is_near_expiry) and self.quantity > 0

    def __str__(self):
        return f'{self.medicine.name} - {self.batch_no}'


# ---------------------------------------------------------------
# 5. Delivery Route (result of the Priority VRP algorithm)
# ---------------------------------------------------------------
class DeliveryRoute(models.Model):
    STATUS_CHOICES = [
        ('PLANNED', 'Planned'),
        ('DISPATCHED', 'Dispatched'),
        ('COMPLETED', 'Completed'),
    ]

    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                   null=True, related_name='routes')
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='PLANNED')
    total_distance_km = models.FloatField(default=0)
    total_time_hrs = models.FloatField(default=0)
    cold_chain_warning = models.BooleanField(default=False)
    warning_message = models.CharField(max_length=255, blank=True)
    path_json = models.TextField(blank=True)   # ordered path coordinates for the map
    dispatched_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f'Route #{self.pk} ({self.status})'


# ---------------------------------------------------------------
# 6. Request from a Health Post
# ---------------------------------------------------------------
class MedicineRequest(models.Model):
    URGENCY_CHOICES = [('EMERGENCY', 'Emergency'), ('NORMAL', 'Normal')]
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('DISPATCHED', 'Dispatched'),
        ('DELIVERED', 'Delivered'),
    ]

    health_post = models.ForeignKey(HealthPost, on_delete=models.CASCADE, related_name='requests')
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name='requests')
    quantity = models.PositiveIntegerField()
    urgency = models.CharField(max_length=10, choices=URGENCY_CHOICES, default='NORMAL')
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='PENDING')
    admin_remark = models.CharField(max_length=255, blank=True)

    # Filled when the request becomes part of a route
    route = models.ForeignKey(DeliveryRoute, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='requests')
    stop_order = models.PositiveSmallIntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.health_post.name} - {self.medicine.name} x{self.quantity}'


# ---------------------------------------------------------------
# 7. Road Link (edge of the graph used by Dijkstra)
# ---------------------------------------------------------------
class RoadLink(models.Model):
    # codes are node names: 'HOSP' (hospital) or a HealthPost.code like 'HP01'
    from_code = models.CharField(max_length=10)
    to_code = models.CharField(max_length=10)
    distance_km = models.FloatField()

    class Meta:
        unique_together = ('from_code', 'to_code')

    def __str__(self):
        return f'{self.from_code} <-> {self.to_code} ({self.distance_km} km)'