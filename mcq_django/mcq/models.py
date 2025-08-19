from django.db import models

class UploadedDocument(models.Model):
    FILE_TYPES = (
        ("pdf", "PDF"),
        ("docx", "DOCX"),
        ("txt", "TXT"),
    )

    file = models.FileField(upload_to="uploads/")
    file_type = models.CharField(max_length=10, choices=FILE_TYPES, blank=True)  # not required on initial upload
    original_name = models.CharField(max_length=255, blank=True)  # allow blank, we set this in form.save()
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.original_name or "Unnamed Document"

class MCQSet(models.Model):
    title = models.CharField(max_length=200)
    source = models.ForeignKey(UploadedDocument, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class MCQ(models.Model):
    mcq_set = models.ForeignKey(MCQSet, related_name="questions", on_delete=models.CASCADE)
    question_text = models.TextField()
    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500)
    option_d = models.CharField(max_length=500)
    correct_option = models.CharField(max_length=1, choices=[(c, c) for c in "ABCD"])  # "A"/"B"/"C"/"D"

    def __str__(self):
        return self.question_text[:60]