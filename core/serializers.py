from django.db import transaction
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import User, HealthPost, Medicine, StockBatch, MedicineRequest


# ===================== Phase 2: Register + Login =====================
class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=6)
    health_post_name = serializers.CharField(max_length=150)
    address = serializers.CharField(max_length=200, required=False, allow_blank=True)
    contact = serializers.CharField(max_length=20)
    latitude = serializers.FloatField(min_value=26.0, max_value=31.0)
    longitude = serializers.FloatField(min_value=80.0, max_value=89.0)

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('This username is already taken.')
        return value

    @transaction.atomic
    def create(self, data):
        user = User.objects.create_user(
            username=data['username'],
            password=data['password'],
            phone=data['contact'],
            role='HEALTHPOST',
        )
        HealthPost.objects.create(
            user=user,
            name=data['health_post_name'],
            address=data.get('address', ''),
            contact=data['contact'],
            latitude=data['latitude'],
            longitude=data['longitude'],
        )
        return user


class LoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['role'] = user.role
        token['username'] = user.username
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user
        data['role'] = user.role
        data['username'] = user.username
        if hasattr(user, 'health_post'):
            data['name'] = user.health_post.name
        else:
            data['name'] = user.get_full_name() or user.username
        return data


# ===================== Phase 3: Stock =====================
class StockBatchSerializer(serializers.ModelSerializer):
    """Used to SHOW batches. days_left, is_near_expiry, can_dispatch are
    properties of the StockBatch model, so DRF adds them as read-only fields."""
    medicine_name = serializers.CharField(source='medicine.name', read_only=True)
    category = serializers.CharField(source='medicine.category', read_only=True)
    is_cold_chain = serializers.BooleanField(source='medicine.is_cold_chain', read_only=True)
    unit = serializers.CharField(source='medicine.unit', read_only=True)

    class Meta:
        model = StockBatch
        fields = ['id', 'medicine_name', 'category', 'is_cold_chain', 'unit',
                  'batch_no', 'quantity', 'expiry_date',
                  'days_left', 'is_near_expiry', 'can_dispatch']


class StockBatchCreateSerializer(serializers.Serializer):
    """Used by Admin to ADD stock (Stage 1: Stock Inflow)."""
    name = serializers.CharField(max_length=150)
    category = serializers.ChoiceField(choices=Medicine.CATEGORY_CHOICES)
    is_cold_chain = serializers.BooleanField(default=False)
    unit = serializers.CharField(max_length=30, default='units')
    batch_no = serializers.CharField(max_length=50)
    quantity = serializers.IntegerField(min_value=1)
    expiry_date = serializers.DateField()

    def validate_expiry_date(self, value):
        if value <= timezone.localdate():
            raise serializers.ValidationError('Expiry date must be in the future.')
        return value

    def validate(self, data):
        exists = StockBatch.objects.filter(
            medicine__name__iexact=data['name'].strip(),
            batch_no=data['batch_no'].strip(),
        ).exists()
        if exists:
            raise serializers.ValidationError('This batch number already exists for this medicine.')
        return data

    @transaction.atomic
    def create(self, data):
        name = data['name'].strip()
        # If the medicine already exists, use it (its category / cold-chain stay the same)
        medicine = Medicine.objects.filter(name__iexact=name).first()
        if medicine is None:
            medicine = Medicine.objects.create(
                name=name,
                category=data['category'],
                is_cold_chain=data['is_cold_chain'],
                unit=data['unit'].strip() or 'units',
            )
        return StockBatch.objects.create(
            medicine=medicine,
            batch_no=data['batch_no'].strip(),
            quantity=data['quantity'],
            expiry_date=data['expiry_date'],
        )


# ===================== Phase 3: Requests =====================
class MedicineRequestSerializer(serializers.ModelSerializer):
    health_post_name = serializers.CharField(source='health_post.name', read_only=True)
    health_post_code = serializers.CharField(source='health_post.code', read_only=True)
    medicine_name = serializers.CharField(source='medicine.name', read_only=True)
    unit = serializers.CharField(source='medicine.unit', read_only=True)
    is_cold_chain = serializers.BooleanField(source='medicine.is_cold_chain', read_only=True)

    class Meta:
        model = MedicineRequest
        fields = ['id', 'health_post_name', 'health_post_code',
                  'medicine', 'medicine_name', 'unit', 'is_cold_chain',
                  'quantity', 'urgency', 'status', 'admin_remark', 'created_at']
        # Health post cannot set these. Only the system / admin changes them.
        read_only_fields = ['status', 'admin_remark', 'created_at']

    def validate_quantity(self, value):
        if value < 1:
            raise serializers.ValidationError('Quantity must be at least 1.')
        return value