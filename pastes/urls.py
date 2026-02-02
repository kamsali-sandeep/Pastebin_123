from django.urls import path
from . import views

urlpatterns = [
    path("", views.home),  # 👈 ADD THIS LINE
    path("api/healthz", views.healthz),
    path("api/pastes", views.create_paste),
    path("api/pastes/<uuid:id>", views.get_paste_api),
    path("p/<uuid:id>", views.view_paste_html),
]