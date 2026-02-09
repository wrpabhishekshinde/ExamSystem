from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('exam/<int:exam_id>/', views.take_exam, name='take_exam'),
    path('result/<int:exam_id>/', views.result_detail, name='result_detail'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    # Admin Frontend URLs
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/create-exam/', views.create_exam, name='create_exam'),
    path('admin-dashboard/manage-questions/<int:exam_id>/', views.manage_questions, name='manage_questions'),
]
