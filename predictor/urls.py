from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard_view, name='dashboard'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    
    path('test-center/', views.test_center_view, name='test_center'),
    path('api/generate-test/', views.generate_test_api, name='generate_test'),
    path('api/evaluate-test/', views.evaluate_test_api, name='evaluate_test'),
    
    path('analytics/', views.analytics_view, name='analytics'),
    path('recommendations/', views.recommendations_view, name='recommendations'),
    path('profile/', views.profile_view, name='profile'),
]
