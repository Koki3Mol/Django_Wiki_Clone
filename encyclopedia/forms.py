from django import forms
from .models import Entry

class EntryForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.warnings = [] 

    class Meta:
        model = Entry
        fields = ['title', 'content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 10, 'placeholder': 'Write your content ...'}),
        }

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        qs = Entry.objects.filter(title__iexact=title)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            self.warnings.append("An entry with this title already exists. You are creating a duplicate.")
        return title
    