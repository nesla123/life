"""
Custom management command: python manage.py create_sample_data
Creates demo resources, users, and help requests for testing.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from resources.models import Resource, Notification
from requests_app.models import HelpRequest
from users.models import UserProfile
import os


SAMPLE_RESOURCES = [
    {
        'resource_name': 'Thrissur City Blood Bank',
        'category': 'blood',
        'description': 'Government-run blood bank providing 24/7 blood storage, donation drives, and emergency transfusions. All blood groups available.',
        'address': 'Near District Hospital, MG Road',
        'city': 'Thrissur',
        'state': 'Kerala',
        'latitude': 10.5276,
        'longitude': 76.2144,
        'contact_person': 'Dr. Meera Nair',
        'phone': '+91 98400 12345',
        'email': 'bloodbank@thrissur.gov.in',
        'availability_status': 'available',
        'blood_group': '',
        'verification_status': 'approved',
        'is_verified': True,
    },
    {
        'resource_name': 'Hope Shelter Home',
        'category': 'shelter',
        'description': 'Emergency shelter for displaced families and individuals. Capacity for 150 persons. Clean beds, meals, and counselling services provided.',
        'address': 'Poothole Road, Thrissur',
        'city': 'Thrissur',
        'state': 'Kerala',
        'latitude': 10.5312,
        'longitude': 76.2189,
        'contact_person': 'Fr. Thomas Mathew',
        'phone': '+91 98700 23456',
        'email': 'hopeshelter@gmail.com',
        'availability_status': 'available',
        'capacity': 150,
        'verification_status': 'approved',
        'is_verified': True,
    },
    {
        'resource_name': 'Annadanam Food Center',
        'category': 'food',
        'description': 'Daily free meals for 500+ people. Open 7 days a week. Breakfast 7–9 AM, Lunch 12–2 PM, Dinner 7–9 PM.',
        'address': 'Guruvayur Temple Road',
        'city': 'Guruvayur',
        'state': 'Kerala',
        'latitude': 10.5955,
        'longitude': 76.0422,
        'contact_person': 'Anita Suresh',
        'phone': '+91 97440 34567',
        'email': 'annadanam@temple.org',
        'availability_status': 'available',
        'capacity': 500,
        'verification_status': 'approved',
        'is_verified': True,
    },
    {
        'resource_name': 'HelpNow Kerala NGO',
        'category': 'ngo',
        'description': 'Registered NGO providing disaster relief, flood response, and community support across North Kerala. 24/7 helpline.',
        'address': 'Calicut Road, Kozhikode',
        'city': 'Kozhikode',
        'state': 'Kerala',
        'latitude': 11.2588,
        'longitude': 75.7804,
        'contact_person': 'Simi Nair',
        'phone': '+91 95500 56789',
        'email': 'helpnow@ngo.org',
        'availability_status': 'available',
        'verification_status': 'approved',
        'is_verified': True,
    },
    {
        'resource_name': 'Ernakulam MediCare Camp',
        'category': 'medical',
        'description': 'Mobile medical camp offering free consultations, medicines, and first aid. Visits different localities weekly.',
        'address': 'Marine Drive',
        'city': 'Ernakulam',
        'state': 'Kerala',
        'latitude': 9.9816,
        'longitude': 76.2999,
        'contact_person': 'Dr. Arjun Pillai',
        'phone': '+91 96300 45678',
        'email': 'medicare@camp.org',
        'availability_status': 'limited',
        'verification_status': 'approved',
        'is_verified': True,
    },
    {
        'resource_name': 'Kerala Volunteer Corps',
        'category': 'volunteer',
        'description': 'Trained emergency response volunteers available for flood rescue, relief distribution, and community mobilisation.',
        'address': 'Civil Station',
        'city': 'Thrissur',
        'state': 'Kerala',
        'latitude': 10.5265,
        'longitude': 76.2175,
        'contact_person': 'Rohan Menon',
        'phone': '+91 94400 67890',
        'email': 'volunteers@kerala.org',
        'availability_status': 'available',
        'verification_status': 'approved',
        'is_verified': True,
    },
    {
        'resource_name': 'Rainbow Food Kitchen',
        'category': 'food',
        'description': 'Community kitchen run by volunteers. Serves hot meals daily. Special nutrition packs for children and elderly.',
        'address': 'East Fort',
        'city': 'Thiruvananthapuram',
        'state': 'Kerala',
        'latitude': 8.5241,
        'longitude': 76.9366,
        'contact_person': 'Rekha James',
        'phone': '+91 91234 56789',
        'availability_status': 'available',
        'verification_status': 'pending',
        'is_verified': False,
    },
]

SAMPLE_HELP_REQUESTS = [
    {'name': 'Priya Kumar', 'phone': '+91 99887 12345', 'help_type': 'blood', 'description': 'Need O+ blood urgently for surgery at Amrita Hospital. Patient is critical.', 'location': 'Amrita Hospital, AIMS Ponekkara', 'city': 'Ernakulam', 'urgency_level': 'critical', 'blood_group_needed': 'O+'},
    {'name': 'Raju Varghese', 'phone': '+91 88776 23456', 'help_type': 'shelter', 'description': 'Family of 5 displaced due to house flooding. Need temporary shelter for 3–4 days.', 'location': 'Aluva Town', 'city': 'Ernakulam', 'urgency_level': 'high'},
    {'name': 'Meena Thomas', 'phone': '+91 77665 34567', 'help_type': 'food', 'description': 'Old age home running low on food supplies. 40 residents. Need immediate grocery support.', 'location': 'Palakkad Town', 'city': 'Palakkad', 'urgency_level': 'medium'},
    {'name': 'Suresh Babu', 'phone': '+91 66554 45678', 'help_type': 'medical', 'description': 'Need wheelchair and crutches for accident recovery. Unable to afford from shop.', 'location': 'Kozhikode Medical College', 'city': 'Kozhikode', 'urgency_level': 'low'},
]


class Command(BaseCommand):
    help = 'Creates sample data for LifeLine Hub (resources, help requests, demo users)'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('\nCreating sample data...'))

        # Create demo user
        if not User.objects.filter(username='demo_user').exists():
            demo = User.objects.create_user(
                username='demo_user',
                email='demo@lifelinehub.org',
                password='demo@1234',
                first_name='Demo',
                last_name='User'
            )
            UserProfile.objects.get_or_create(user=demo)
            self.stdout.write(self.style.SUCCESS('  Created demo user (demo_user / demo@1234)'))
        else:
            demo = User.objects.get(username='demo_user')

        # Get or create a staff user for verified_by
        admin = User.objects.filter(is_staff=True).first()

        # Create resources
        created = 0
        for data in SAMPLE_RESOURCES:
            if not Resource.objects.filter(resource_name=data['resource_name']).exists():
                # We need a dummy proof file path (won't exist on disk, but DB will have record)
                resource = Resource(
                    submitted_by=demo,
                    verified_by=admin if data.get('is_verified') else None,
                    proof_document='proofs/sample_proof.pdf',
                    **data
                )
                resource.save()
                created += 1

        self.stdout.write(self.style.SUCCESS(f'  Created {created} sample resources'))

        # Create help requests
        req_created = 0
        for data in SAMPLE_HELP_REQUESTS:
            if not HelpRequest.objects.filter(name=data['name'], phone=data['phone']).exists():
                HelpRequest.objects.create(submitted_by=demo, **data)
                req_created += 1

        self.stdout.write(self.style.SUCCESS(f'  Created {req_created} sample help requests'))

        self.stdout.write('\n' + self.style.SUCCESS('Sample data created successfully!'))
        self.stdout.write(self.style.WARNING('  Demo login: username=demo_user  password=demo@1234\n'))
