from django import forms
from .models import Tweet

class TweetForm(forms.ModelForm):

    class Meta:
        model = Tweet

        fields = ['text', 'image']

        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-control', #ye bootsstrap ke liye
                'placeholder': "What's happening?"
            }),

            'image': forms.FileInput(attrs={
                'class': 'form-control'
            })
        }
