"""
URL configuration for skillswap project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('skills/', views.skills_list_view, name='skills_list'),
    path('proposals/', views.proposals_list_view, name='proposals_list'),
    path('profile/', views.profile_view, name='profile'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('proposals/create/', views.proposal_create_view, name='proposal_create'),
    path('exchanges/', views.exchanges_list_view, name='exchanges_list'),
    path('exchanges/<int:exchange_id>/', views.exchange_detail_view, name='exchange_detail'),
    path('exchanges/<int:exchange_id>/complete/', views.complete_exchange, name='exchange_complete'),
    path('exchanges/<int:exchange_id>/cancel/', views.cancel_exchange, name='exchange_cancel'),
    path('exchanges/create/from_proposal/<int:proposal_id>/', views.exchange_create_from_proposal, name='exchange_create_from_proposal'),
    path('exchanges/<int:exchange_id>/message/', views.send_message, name='send_message'),
    path('exchanges/<int:exchange_id>/review/', views.review_create_view, name='review_create'),
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('skills/add/', views.skill_create_view, name='skill_create'),
    path('register/', views.register_view, name='register'),
    path('about/', views.about_view, name='about'),
    path('contacts/', views.contacts_view, name='contacts'),
]