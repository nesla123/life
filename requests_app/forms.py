from django import forms
from .models import HelpRequest


class HelpRequestForm(forms.ModelForm):
    class Meta:
        model = HelpRequest
        fields = ['name', 'phone', 'email', 'help_type', 'description', 'location', 'city', 'urgency_level', 'blood_group_needed']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your full name'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 XXXXX XXXXX'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'help_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control', 'placeholder': 'Describe what help you need...'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Address / Landmark'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Thrissur'}),
            'urgency_level': forms.Select(attrs={'class': 'form-select'}),
            'blood_group_needed': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. O+ (for blood requests)'}),
        }
