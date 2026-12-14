from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import (User, HealthPost, Medicine, StockBatch,
                         MedicineRequest, DeliveryRoute, RoadLink)


class Command(BaseCommand):
    help = 'Add sample data (Sindhupalchok health posts, stock, requests)'

    def add_arguments(self, parser):
        # --reset deletes ALL old data (including users) before adding sample data
        parser.add_argument('--reset', action='store_true')

    def handle(self, *args, **options):
        if options['reset']:
            for model in (MedicineRequest, DeliveryRoute, StockBatch, Medicine,
                          RoadLink, HealthPost, User):
                model.objects.all().delete()
            self.stdout.write('Old data deleted.')

        today = timezone.localdate()

        # ---------- 1. Admin ----------
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@ruralconnect.np', 'admin123',
                                          first_name='District Logistics Officer')

        # ---------- 2. Health posts (sample coordinates, approximate) ----------
        posts = [
            ('HP01', 'melamchi',    'Melamchi Health Post',    27.8333, 85.5667),
            ('HP02', 'bahrabise',   'Bahrabise Health Post',   27.7833, 85.8917),
            ('HP03', 'tarkeghyang', 'Tarkeghyang Health Post', 28.0000, 85.5500),
            ('HP04', 'tatopani',    'Tatopani Health Post',    27.9333, 85.9500),
            ('HP05', 'thangpalkot', 'Thangpalkot Health Post', 27.8000, 85.6500),
            ('HP06', 'jalbire',     'Jalbire Health Post',     27.8200, 85.7900),
        ]
        post_obj = {}
        for code, username, name, lat, lng in posts:
            user, _ = User.objects.get_or_create(
                username=username, defaults={'role': 'HEALTHPOST', 'phone': '9800000000'})
            user.set_password('post1234')
            user.save()
            hp, _ = HealthPost.objects.get_or_create(
                user=user,
                defaults={'code': code, 'name': name, 'address': 'Sindhupalchok',
                          'latitude': lat, 'longitude': lng, 'contact': '9800000000'})
            post_obj[code] = hp

        # ---------- 3. Road graph (sample distances in km) ----------
        links = [
            ('HOSP', 'HP01', 38), ('HOSP', 'HP02', 40), ('HOSP', 'HP05', 14),
            ('HOSP', 'HP06', 18), ('HP05', 'HP06', 10), ('HP05', 'HP01', 30),
            ('HP01', 'HP03', 32), ('HP06', 'HP02', 22), ('HP02', 'HP04', 34),
        ]
        for a, b, km in links:
            RoadLink.objects.get_or_create(from_code=a, to_code=b, defaults={'distance_km': km})

        # ---------- 4. Medicines ----------
        items = [
            ('BCG Vaccine', 'VACCINE', True, 'vials'),
            ('Measles-Rubella Vaccine', 'VACCINE', True, 'vials'),
            ('Pentavalent Vaccine', 'VACCINE', True, 'vials'),
            ('Paracetamol 500mg', 'MEDICINE', False, 'tablets'),
            ('ORS Packet', 'MEDICINE', False, 'packets'),
            ('Amoxicillin 250mg', 'MEDICINE', False, 'capsules'),
            ('Zinc Tablet', 'MEDICINE', False, 'tablets'),
        ]
        med = {}
        for name, cat, cold, unit in items:
            med[name], _ = Medicine.objects.get_or_create(
                name=name, defaults={'category': cat, 'is_cold_chain': cold, 'unit': unit})

        # ---------- 5. Stock batches (days = days until expiry) ----------
        batches = [
            ('BCG Vaccine',            'BCG-2601', 200, 400),
            ('Measles-Rubella Vaccine', 'MR-2601',  150, 300),
            ('Measles-Rubella Vaccine', 'MR-2501',   80,  60),   # near expiry (blocked)
            ('Pentavalent Vaccine',    'PENTA-2601', 120, 365),
            ('Paracetamol 500mg',      'PCM-2601', 5000, 700),
            ('Paracetamol 500mg',      'PCM-2501', 2000, 120),   # near expiry (blocked)
            ('ORS Packet',             'ORS-2601', 1500, 500),
            ('Amoxicillin 250mg',      'AMX-2601', 2500, 450),
            ('Zinc Tablet',            'ZNC-2601', 3000, 600),
        ]
        for name, batch_no, qty, days in batches:
            StockBatch.objects.get_or_create(
                medicine=med[name], batch_no=batch_no,
                defaults={'quantity': qty, 'expiry_date': today + timedelta(days=days)})

        # ---------- 6. Sample requests ----------
        if not MedicineRequest.objects.exists():
            requests = [
                ('HP03', 'BCG Vaccine',            40, 'EMERGENCY', 'APPROVED'),
                ('HP04', 'Measles-Rubella Vaccine', 30, 'EMERGENCY', 'APPROVED'),
                ('HP01', 'ORS Packet',             200, 'NORMAL',    'APPROVED'),
                ('HP02', 'Paracetamol 500mg',      500, 'NORMAL',    'PENDING'),
                ('HP05', 'Zinc Tablet',            300, 'NORMAL',    'PENDING'),
                ('HP06', 'Amoxicillin 250mg',      250, 'EMERGENCY', 'PENDING'),
            ]
            for code, mname, qty, urgency, status in requests:
                MedicineRequest.objects.create(
                    health_post=post_obj[code], medicine=med[mname],
                    quantity=qty, urgency=urgency, status=status)

        self.stdout.write(self.style.SUCCESS('Sample data added.'))
        self.stdout.write('Admin login: admin / admin123')
        self.stdout.write('Health post login: melamchi / post1234 (same password for all)')