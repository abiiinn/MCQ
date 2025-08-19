from django import forms
from .models import UploadedDocument

class UploadForm(forms.ModelForm):
    class Meta:
        model = UploadedDocument
        fields = ["file"]

    def clean_file(self):
        f = self.cleaned_data["file"]
        name = f.name.lower()
        if not (name.endswith(".pdf") or name.endswith(".docx") or name.endswith(".txt")):
            raise forms.ValidationError("Only PDF, DOCX, or TXT files are allowed.")
        return f

    def save(self, commit=True):
        instance = super().save(commit=False)
        f = self.cleaned_data.get("file")

        if f:
            name = f.name.lower()
            if name.endswith(".pdf"):
                instance.file_type = "pdf"
            elif name.endswith(".docx"):
                instance.file_type = "docx"
            elif name.endswith(".txt"):
                instance.file_type = "txt"

            instance.original_name = f.name  # save original filename

        if commit:
            instance.save()
        return instance

class GenerateForm(forms.Form):
    title = forms.CharField(max_length=200)
    num_questions = forms.IntegerField(min_value=1, max_value=50, initial=10)