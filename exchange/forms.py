from django import forms
from .models import TechTicket, StudentTechProfile

class TechSkillForm(forms.ModelForm):
    class Meta:
        model = StudentTechProfile
        fields = ['primary_skill']
        widgets = {
            'primary_skill': forms.Select(attrs={'class': 'form-input'}),
        }

class TechTicketForm(forms.ModelForm):
    class Meta:
        model = TechTicket
        fields = ['issue_title', 'skill_needed', 'appointment_slot', 'device_symptoms', 'safety_pledge']
        widgets = {
            'issue_title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g., Windows 11 Blue Screen (CRITICAL_PROCESS_DIED) on boot'
            }),
            'skill_needed': forms.Select(attrs={'class': 'form-input'}),
            'appointment_slot': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g., Nov 20, 2:00 PM - Campus Library Tech Corner'
            }),
            'device_symptoms': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 3,
                'placeholder': 'Describe laptop model, error code, overheating behavior, or when the issue started...'
            }),
        }

    def clean_safety_pledge(self):
        pledge = self.cleaned_data.get('safety_pledge')
        if not pledge:
            raise forms.ValidationError("You must confirm the TANGLAW Device Safety Pledge (back up personal files before technician inspection).")
        return pledge
