from django import forms
from .models import Resource, ResourceRating, CATEGORY_CHOICES, BLOOD_GROUP_CHOICES


class ResourceSubmitForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = [
            'resource_name', 'category', 'description', 'address', 'city', 'state',
            'latitude', 'longitude', 'contact_person', 'phone', 'email', 'website',
            'image', 'proof_document', 'availability_status', 'blood_group', 'capacity',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'address': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'resource_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. City Blood Bank'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Thrissur'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_person': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 XXXXX XXXXX'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'website': forms.URLInput(attrs={'class': 'form-control'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any', 'placeholder': 'e.g. 10.5276'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any', 'placeholder': 'e.g. 76.2144'}),
            'availability_status': forms.Select(attrs={'class': 'form-select'}),
            'blood_group': forms.Select(attrs={'class': 'form-select'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Optional'}),
            'proof_document': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
            'image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }
        labels = {
            'proof_document': 'Proof Document (ID / Certificate / License) *',
            'blood_group': 'Blood Group (for Blood Donors)',
            'capacity': 'Capacity (for Shelters / Food Centers)',
        }

    def clean_proof_document(self):
        doc = self.cleaned_data.get('proof_document')
        if not doc:
            raise forms.ValidationError("Proof document is required for verification.")
        allowed = ['.pdf', '.jpg', '.jpeg', '.png']
        import os
        ext = os.path.splitext(doc.name)[1].lower()
        if ext not in allowed:
            raise forms.ValidationError("Only PDF, JPG, JPEG, PNG files are allowed.")
        if doc.size > 5 * 1024 * 1024:
            raise forms.ValidationError("File size must be under 5MB.")
        return doc


class ResourceSearchForm(forms.Form):
    query = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-control form-control-lg',
        'placeholder': 'Search by name, city, or description...'
    }))
    category = forms.ChoiceField(
        required=False,
        choices=[('', 'All Categories')] + list(CATEGORY_CHOICES),
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    city = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-control', 'placeholder': 'Filter by city...'
    }))
    availability = forms.ChoiceField(
        required=False,
        choices=[('', 'Any Availability'), ('available', 'Available'), ('limited', 'Limited')],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    verified_only = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))
    blood_group = forms.ChoiceField(
        required=False,
        choices=[('', 'Any Blood Group')] + list(BLOOD_GROUP_CHOICES[1:]),
        widget=forms.Select(attrs={'class': 'form-select'})
    )


class RatingForm(forms.ModelForm):
    rating = forms.IntegerField(
        min_value=1, max_value=5,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '5'})
    )

    class Meta:
        model = ResourceRating
        fields = ['rating', 'feedback']
        widgets = {
            'feedback': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Share your experience...'}),
        }


class RejectionForm(forms.Form):
    reason = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Explain why this resource is being rejected...'}),
        label='Rejection Reason'
    )
