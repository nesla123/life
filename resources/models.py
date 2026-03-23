from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
import math

CATEGORY_CHOICES = [
    ('blood', 'Blood Donor'),
    ('food', 'Food Center'),
    ('shelter', 'Shelter'),
    ('ngo', 'NGO'),
    ('medical', 'Medical Assistance'),
    ('volunteer', 'Volunteer'),
]

VERIFICATION_STATUS = [
    ('pending', 'Pending'),
    ('approved', 'Approved'),
    ('rejected', 'Rejected'),
]

AVAILABILITY_STATUS = [
    ('available', 'Available'),
    ('unavailable', 'Unavailable'),
    ('limited', 'Limited'),
]

BLOOD_GROUP_CHOICES = [
    ('', 'N/A'),
    ('A+', 'A+'), ('A-', 'A-'),
    ('B+', 'B+'), ('B-', 'B-'),
    ('AB+', 'AB+'), ('AB-', 'AB-'),
    ('O+', 'O+'), ('O-', 'O-'),
]


class Resource(models.Model):
    resource_name = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField()
    address = models.CharField(max_length=300, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True, default='Kerala')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    contact_person = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    image = models.ImageField(upload_to='resource_images/', blank=True, null=True)
    proof_document = models.FileField(upload_to='proofs/', help_text='Upload ID, certificate, or proof of operation')
    availability_status = models.CharField(max_length=20, choices=AVAILABILITY_STATUS, default='available')
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUP_CHOICES, blank=True)
    capacity = models.PositiveIntegerField(null=True, blank=True, help_text='For shelters/food centers')
    is_verified = models.BooleanField(default=False)
    verification_status = models.CharField(max_length=20, choices=VERIFICATION_STATUS, default='pending')
    rejection_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='submitted_resources')
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_resources')
    verified_at = models.DateTimeField(null=True, blank=True)
    bookmark_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Resource'
        verbose_name_plural = 'Resources'

    def __str__(self):
        return f"{self.resource_name} ({self.get_category_display()})"

    def average_rating(self):
        ratings = self.ratings.all()
        if not ratings:
            return 0
        return round(sum(r.rating for r in ratings) / len(ratings), 1)

    def rating_count(self):
        return self.ratings.count()

    def distance_from(self, lat, lng):
        if not self.latitude or not self.longitude:
            return None
        R = 6371
        lat1, lon1 = math.radians(float(self.latitude)), math.radians(float(self.longitude))
        lat2, lon2 = math.radians(lat), math.radians(lng)
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        return round(R * c, 1)

    @property
    def category_color(self):
        colors = {
            'blood': 'danger',
            'food': 'success',
            'shelter': 'primary',
            'ngo': 'purple',
            'medical': 'warning',
            'volunteer': 'pink',
        }
        return colors.get(self.category, 'secondary')


class ResourceRating(models.Model):
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings')
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('resource', 'user')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} rated {self.resource.resource_name}: {self.rating}/5"


class ResourceBookmark(models.Model):
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='bookmarks')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookmarks')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('resource', 'user')

    def __str__(self):
        return f"{self.user.username} bookmarked {self.resource.resource_name}"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    link = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.user.username}: {self.title}"
