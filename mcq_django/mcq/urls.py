from django.urls import path
from . import views

app_name = "mcq"

urlpatterns = [
    path("", views.home, name="home"),
    path("upload/", views.upload, name="upload"),
    path("generate/", views.generate, name="generate"),
    path("quiz/<int:pk>/", views.quiz, name="quiz"),
    path("result/<int:pk>/", views.result, name="result"),
    path("download/txt/<int:pk>/", views.download_txt, name="download_txt"),
    path("download/pdf/<int:pk>/", views.download_pdf, name="download_pdf"),
]
