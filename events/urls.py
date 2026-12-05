"""
URL configuration for final_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path
from . import views
from django.views.generic import RedirectView

urlpatterns = [
    path('events/', views.check_events, name='events'),
    path('rate/', views.rate, name='rate'),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("ratings/<int:pk>/edit/)", views.edit_rating, name="edit_rating"),
    path("ratings/<int:pk>/delete/)", views.delete_rating, name="delete_rating"),
    path("profile/", views.profile, name="profile"),
    path('', RedirectView.as_view(pattern_name='events'), name='home'),
    path('events/', views.check_events, name='events')
]

