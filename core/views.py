from datetime import timedelta

from django.conf import settings
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import HealthPost, Medicine, StockBatch, MedicineRequest
from .permissions import IsAdminRole, IsHealthPostRole
from .serializers import (
    RegisterSerializer, LoginSerializer,
    StockBatchSerializer, StockBatchCreateSerializer,
    MedicineRequestSerializer,
)


# ===================== Phase 2: Auth + dashboards =====================
class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []      # an old/expired token must not block register

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'message': 'Registered successfully. Please login.'}, status=201)


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        data = {'id': user.id, 'username': user.username, 'role': user.role}
        if hasattr(user, 'health_post'):
            data['health_post'] = {'code': user.health_post.code, 'name': user.health_post.name}
        return Response(data)


class AdminDashboardView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        limit = timezone.localdate() + timedelta(days=settings.MIN_SHELF_LIFE_DAYS)
        return Response({
            'total_health_posts': HealthPost.objects.count(),
            'pending_requests': MedicineRequest.objects.filter(status='PENDING').count(),
            'approved_requests': MedicineRequest.objects.filter(status='APPROVED').count(),
            'total_batches': StockBatch.objects.count(),
            'near_expiry_batches': StockBatch.objects.filter(expiry_date__lt=limit).count(),
        })


class HealthPostDashboardView(APIView):
    permission_classes = [IsHealthPostRole]

    def get(self, request):
        post = request.user.health_post
        counts = {}
        for status in ['PENDING', 'APPROVED', 'DISPATCHED', 'DELIVERED', 'REJECTED']:
            counts[status] = post.requests.filter(status=status).count()
        return Response({'name': post.name, 'code': post.code, 'request_counts': counts})


# ===================== Phase 3: Stock =====================
class PublicStockView(APIView):
    """Anyone (even without login) can SEE the stock. Read-only."""
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        data = []
        for m in Medicine.objects.prefetch_related('batches').order_by('category', 'name'):
            data.append({
                'id': m.id,
                'name': m.name,
                'category': m.category,
                'is_cold_chain': m.is_cold_chain,
                'unit': m.unit,
                # only batches that are allowed to go to rural posts
                'available_quantity': m.dispatchable_quantity(),
            })
        return Response(data)


class StockBatchListCreateView(generics.ListCreateAPIView):
    """Admin: GET = list all batches, POST = add a new batch."""
    permission_classes = [IsAdminRole]
    queryset = StockBatch.objects.select_related('medicine').order_by('expiry_date')
    serializer_class = StockBatchSerializer

    def create(self, request, *args, **kwargs):
        serializer = StockBatchCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        batch = serializer.save()
        return Response(StockBatchSerializer(batch).data, status=201)


# ===================== Phase 3: Requests =====================
class MyRequestListCreateView(generics.ListCreateAPIView):
    """Health post: GET = my requests, POST = send a new request."""
    permission_classes = [IsHealthPostRole]
    serializer_class = MedicineRequestSerializer

    def get_queryset(self):
        # a health post can only see ITS OWN requests
        return (MedicineRequest.objects
                .filter(health_post=self.request.user.health_post)
                .select_related('medicine', 'health_post'))

    def perform_create(self, serializer):
        serializer.save(health_post=self.request.user.health_post)


class AdminRequestListView(generics.ListAPIView):
    """Admin: see requests of all health posts."""
    permission_classes = [IsAdminRole]
    serializer_class = MedicineRequestSerializer
    queryset = MedicineRequest.objects.select_related('medicine', 'health_post')


class RequestDecisionView(APIView):
    """Admin approves or rejects ONE pending request."""
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        req = get_object_or_404(MedicineRequest, pk=pk)

        if req.status != 'PENDING':
            return Response({'detail': 'Only pending requests can be approved or rejected.'}, status=400)

        action = request.data.get('action')
        if action == 'approve':
            # Stock already promised to other approved requests is "reserved"
            reserved = (MedicineRequest.objects
                        .filter(medicine=req.medicine, status='APPROVED')
                        .aggregate(total=Sum('quantity'))['total'] or 0)
            free = req.medicine.dispatchable_quantity() - reserved
            if free < req.quantity:
                return Response(
                    {'detail': f'Not enough dispatchable stock. Free stock: {free}.'}, status=400)
            req.status = 'APPROVED'
        elif action == 'reject':
            req.status = 'REJECTED'
        else:
            return Response({'detail': "action must be 'approve' or 'reject'."}, status=400)

        req.admin_remark = request.data.get('remark', '')
        req.save()
        return Response(MedicineRequestSerializer(req).data)