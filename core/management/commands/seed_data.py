from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import User, HealthPost, RoadEdge, Medicine, StockBatch, MedicineRequest


class Command(BaseCommand):
    help = "Seeds RuralConnect database with sample Sindhupalchok Nepal health post data"

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding RuralConnect database...")

        # 1. Create Admin User
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@ruralconnect.gov.np',
                'first_name': 'District',
                'last_name': 'Officer',
                'role': 'ADMIN',
                'phone': '9841000001',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()

        # 2. Create District Hospital Depot
        depot, _ = HealthPost.objects.get_or_create(
            name='Chautara District Hospital',
            defaults={
                'municipality': 'Chautara Sangachokgadhi',
                'latitude': 27.7716,
                'longitude': 85.7161,
                'contact_number': '011-620100',
                'is_depot': True,
            }
        )

        # 3. Create Rural Health Posts + Users
        hp_data = [
            ('nawalpur_hp', 'Nawalpur Health Post', 'Indrawati', 27.8105, 85.6472, '9841111101'),
            ('melamchi_hp', 'Melamchi Primary Health Center', 'Melamchi', 27.8286, 85.5736, '9841111102'),
            ('jalbire_hp', 'Jalbire Primary Health Center', 'Balephi', 27.8075, 85.7747, '9841111103'),
            ('barhabise_hp', 'Barhabise Primary Health Center', 'Barhabise', 27.7875, 85.8994, '9841111104'),
            ('tatopani_hp', 'Tatopani Health Post', 'Bhotekoshi', 27.9497, 85.9481, '9841111105'),
        ]

        posts = {'Chautara District Hospital': depot}
        for uname, name, muni, lat, lng, phone in hp_data:
            hp_user, u_created = User.objects.get_or_create(
                username=uname,
                defaults={
                    'email': f'{uname}@ruralconnect.gov.np',
                    'role': 'HEALTH_POST',
                    'phone': phone,
                }
            )
            if u_created:
                hp_user.set_password('health123')
                hp_user.save()

            hp, _ = HealthPost.objects.get_or_create(
                name=name,
                defaults={
                    'user': hp_user,
                    'municipality': muni,
                    'latitude': lat,
                    'longitude': lng,
                    'contact_number': phone,
                    'is_depot': False,
                }
            )
            posts[name] = hp

        # 4. Create Road Graph Edges (Distance km & Mountain Drive Time hrs)
        edges = [
            ('Chautara District Hospital', 'Nawalpur Health Post', 16.0, 0.8),
            ('Nawalpur Health Post', 'Melamchi Primary Health Center', 14.0, 0.7),
            ('Chautara District Hospital', 'Jalbire Primary Health Center', 18.0, 0.9),
            ('Jalbire Primary Health Center', 'Barhabise Primary Health Center', 24.0, 1.2),
            ('Chautara District Hospital', 'Barhabise Primary Health Center', 34.0, 1.5),
            ('Barhabise Primary Health Center', 'Tatopani Health Post', 26.0, 1.5),
            ('Nawalpur Health Post', 'Jalbire Primary Health Center', 20.0, 1.1),
        ]

        for src_name, dst_name, dist, hrs in edges:
            src = posts[src_name]
            dst = posts[dst_name]
            RoadEdge.objects.get_or_create(
                source=src,
                destination=dst,
                defaults={'distance_km': dist, 'travel_time_hours': hrs}
            )

        # 5. Create Medicines & Vaccines
        med_data = [
            ('BCG Vaccine', 'VACCINE', 'Vials', True, 'Tuberculosis vaccine for newborns'),
            ('Measles-Rubella (MR) Vaccine', 'VACCINE', 'Vials', True, 'Cold-chain required vaccine'),
            ('Oral Rehydration Salts (ORS)', 'MEDICINE', 'Packets', False, 'Emergency diarrhea treatment'),
            ('Paracetamol 500mg', 'MEDICINE', 'Strips', False, 'Fever and pain relief'),
            ('Amoxicillin 250mg', 'MEDICINE', 'Strips', False, 'Essential antibiotic'),
        ]

        meds = {}
        for m_name, cat, unit, cold, desc in med_data:
            med, _ = Medicine.objects.get_or_create(
                name=m_name,
                defaults={
                    'category': cat,
                    'unit': unit,
                    'is_cold_chain': cold,
                    'description': desc,
                }
            )
            meds[m_name] = med

        # 6. Create Stock Batches (Safe + Near-Expiry for Testing Shelf-Life Filter)
        today = timezone.now().date()
        batches = [
            ('BCG Vaccine', 'BCG-2026-01', 200, today + timedelta(days=365)),
            ('BCG Vaccine', 'BCG-2025-OLD', 50, today + timedelta(days=90)),  # < 6 months (Blocked!)
            ('Measles-Rubella (MR) Vaccine', 'MR-2026-05', 180, today + timedelta(days=400)),
            ('Oral Rehydration Salts (ORS)', 'ORS-2026-11', 500, today + timedelta(days=500)),
            ('Paracetamol 500mg', 'PCM-2026-08', 600, today + timedelta(days=450)),
            ('Amoxicillin 250mg', 'AMX-2026-03', 300, today + timedelta(days=300)),
        ]

        for m_name, b_no, qty, exp in batches:
            StockBatch.objects.get_or_create(
                batch_number=b_no,
                defaults={
                    'medicine': meds[m_name],
                    'quantity': qty,
                    'expiry_date': exp,
                    'added_by': admin_user,
                }
            )

        # 7. Create Sample Medicine Requests (Only if none exist yet)
        if MedicineRequest.objects.count() == 0:
            MedicineRequest.objects.create(
                health_post=posts['Tatopani Health Post'],
                medicine=meds['Oral Rehydration Salts (ORS)'],
                quantity=100,
                urgency='EMERGENCY',
                status='APPROVED',
                notes='Acute diarrhea outbreak reported near border area.'
            )
            MedicineRequest.objects.create(
                health_post=posts['Melamchi Primary Health Center'],
                medicine=meds['BCG Vaccine'],
                quantity=40,
                urgency='NORMAL',
                status='APPROVED',
                notes='Monthly immunization schedule.'
            )
            MedicineRequest.objects.create(
                health_post=posts['Barhabise Primary Health Center'],
                medicine=meds['Measles-Rubella (MR) Vaccine'],
                quantity=50,
                urgency='EMERGENCY',
                status='APPROVED',
                notes='Urgent measles vaccination drive.'
            )
            MedicineRequest.objects.create(
                health_post=posts['Jalbire Primary Health Center'],
                medicine=meds['Paracetamol 500mg'],
                quantity=80,
                urgency='NORMAL',
                status='PENDING',
                notes='Routine monthly stock replenishment.'
            )

        self.stdout.write(self.style.SUCCESS("Seed data created successfully!"))
        self.stdout.write("Admin Login     -> username: admin | pass: admin123")
        self.stdout.write("HealthPost Login-> username: melamchi_hp | pass: health123")