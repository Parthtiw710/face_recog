from django.urls import path
from . import views
urlpatterns = [
    path('', views.home, name='home'),
    path('capture/', views.capture_images, name='capture'),
    path('recognize/', views.recognize_faces, name='recognize'),
    path('logs/', views.view_logs, name='logs'),
]