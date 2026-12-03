from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('job/<int:id>/', views.job_detail, name='job_detail'),
    path('apply/<int:id>/', views.apply_job, name='apply_job'),
    path('my-applications/', views.my_applications, name='my_applications'),
    path('my-profile/', views.my_profile, name='my_profile'),
    path('recruiter-dashboard/', views.recruiter_dashboard, name='recruiter_dashboard'),
    path('add-job/', views.add_job, name='add_job'),
    path('edit-job/<int:id>/', views.edit_job, name='edit_job'),
    path('delete-job/<int:id>/', views.delete_job, name='delete_job'),
    path('job/<int:id>/applicants/', views.view_applicants, name='view_applicants'),
    path('update-application/<int:id>/', views.update_application_status, name='update_application_status'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path(
    'recruiter-analytics/',
    views.recruiter_analytics,
    name='recruiter_analytics'
),
path(
    'jobseeker-dashboard/',
    views.jobseeker_dashboard,
    name='jobseeker_dashboard'
),
path('jobseeker-profile/', views.jobseeker_profile, name='jobseeker_profile'),
# Forgot Password
path(
    'password-reset/',
    auth_views.PasswordResetView.as_view(
        template_name='jobs/password_reset.html'
    ),
    name='password_reset'
),

# Password Reset Email Sent
path(
    'password-reset/done/',
    auth_views.PasswordResetDoneView.as_view(
        template_name='jobs/password_reset_done.html'
    ),
    name='password_reset_done'
),

# Enter New Password
path(
    'reset/<uidb64>/<token>/',
    auth_views.PasswordResetConfirmView.as_view(
        template_name='jobs/password_reset_confirm.html'
    ),
    name='password_reset_confirm'
),

# Password Reset Complete
path(
    'reset/done/',
    auth_views.PasswordResetCompleteView.as_view(
        template_name='jobs/password_reset_complete.html'
    ),
    name='password_reset_complete'
),
]
