from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    User,
    HealthPost,
    RoadEdge,
    Medicine,
    StockBatch,
    MedicineRequest,
    DeliveryRoute,
)

admin.site.register(User, UserAdmin)
admin.site.register(HealthPost)
admin.site.register(RoadEdge)
admin.site.register(Medicine)
admin.site.register(StockBatch)
admin.site.register(MedicineRequest)
admin.site.register(DeliveryRoute)