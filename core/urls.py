from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('index.html', views.index, name='index_html'), # Support direct file URLs
    path('about.html', views.about, name='about'),
    path('contact.html', views.contact, name='contact'),
    path('dashboard.html', views.dashboard, name='dashboard'),
    path('forgot.html', views.forgot, name='forgot'),
    path('help.html', views.help_page, name='help'),
    path('login.html', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('results.html', views.results, name='results'),
    path('signup.html', views.signup_view, name='signup'),
    path('upload.html', views.upload, name='upload'),
]
