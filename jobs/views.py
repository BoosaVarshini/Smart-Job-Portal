
from functools import wraps
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.db import models
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Count
from django.shortcuts import render, redirect, get_object_or_404

from .models import Job, JobApplication, UserProfile


# ROLE-BASED ACCESS DECORATOR
def role_required(role):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            profile = getattr(request.user, 'userprofile', None)

            if profile is None or profile.role != role:
                messages.error(
                    request,
                    'You are not authorized to access this page.'
                )
                return redirect('home')

            return view_func(request, *args, **kwargs)

        return wrapper
    return decorator


# HOME PAGE

def home(request):

    jobs = Job.objects.all().order_by('-posted_date')

    search_query = request.GET.get('q')
    category = request.GET.get('category')

    if search_query:
        jobs = jobs.filter(
            models.Q(title__icontains=search_query) |
            models.Q(location__icontains=search_query)
        )

    if category:
        jobs = jobs.filter(category=category)

    paginator = Paginator(jobs, 6)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    return render(request, 'jobs/home.html', {
        'jobs': page_obj,
        'page_obj': page_obj,
        'categories': Job.CATEGORY_CHOICES,
        'selected_category': category
    })


# JOB DETAILS
def job_detail(request, id):
    job = get_object_or_404(Job, id=id)

    has_applied = False

    if request.user.is_authenticated:
        has_applied = JobApplication.objects.filter(
            user=request.user,
            job=job
        ).exists()

    return render(request, 'jobs/job_detail.html', {
        'job': job,
        'has_applied': has_applied
    })


# APPLY FOR JOB

@login_required
@role_required('Job Seeker')
def apply_job(request, id):

    job = get_object_or_404(Job, id=id)

    application, created = JobApplication.objects.get_or_create(
        user=request.user,
        job=job
    )

    if created:
        messages.success(request, 'Application submitted successfully!')
    else:
        messages.info(request, 'You have already applied for this job.')

    return redirect('job_detail', id=job.id)


# MY APPLICATIONS
@login_required
@role_required('Job Seeker')
def my_applications(request):
    applications = JobApplication.objects.filter(
        user=request.user
    ).order_by('-applied_at')

    return render(request, 'jobs/my_applications.html', {
        'applications': applications
    })


# MY PROFILE
@login_required
def my_profile(request):
    return render(request, 'jobs/my_profile.html')


# EDIT PROFILE
@login_required
def edit_profile(request):

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()

        if not username:
            messages.error(request, 'Username is required.')
            return redirect('edit_profile')

        if User.objects.exclude(id=request.user.id).filter(
            username=username
        ).exists():
            messages.error(request, 'This username is already taken.')
            return redirect('edit_profile')

        user = request.user
        user.username = username
        user.first_name = first_name
        user.last_name = last_name
        user.email = email

        user.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('my_profile')

    return render(request, 'jobs/edit_profile.html')


# RECRUITER DASHBOARD
@login_required
@role_required('Recruiter')
def recruiter_dashboard(request):

    jobs = Job.objects.filter(
        posted_by=request.user
    ).annotate(
        applicant_count=Count('jobapplication')
    ).order_by('-posted_date')

    total_jobs = jobs.count()

    total_applicants = JobApplication.objects.filter(
        job__posted_by=request.user
    ).count()

    pending_applications = JobApplication.objects.filter(
        job__posted_by=request.user,
        status='Pending'
    ).count()

    accepted_applications = JobApplication.objects.filter(
        job__posted_by=request.user,
        status='Accepted'
    ).count()

    return render(request, 'jobs/recruiter_dashboard.html', {
        'jobs': jobs,
        'total_jobs': total_jobs,
        'total_applicants': total_applicants,
        'pending_applications': pending_applications,
        'accepted_applications': accepted_applications,
    })


# ADD JOB
@login_required
@role_required('Recruiter')
def add_job(request):

    if request.method == 'POST':

        title = request.POST.get('title')
        category = request.POST.get('category')
        company = request.POST.get('company')
        location = request.POST.get('location')
        salary = request.POST.get('salary')
        description = request.POST.get('description')

        Job.objects.create(
            title=title,
            category=category,
            company=company,
            location=location,
            salary=salary,
            description=description,
            posted_by=request.user
        )

        messages.success(request, 'Job added successfully!')

        return redirect('recruiter_dashboard')

    return render(request, 'jobs/add_job.html')
# EDIT JOB
@login_required
@role_required('Recruiter')
def edit_job(request, id):

    job = get_object_or_404(
        Job,
        id=id,
        posted_by=request.user
    )

    if request.method == 'POST':

        job.title = request.POST.get('title')
        job.company = request.POST.get('company')
        job.location = request.POST.get('location')
        job.salary = request.POST.get('salary')
        job.description = request.POST.get('description')

        job.save()

        messages.success(request, 'Job updated successfully!')

        return redirect('recruiter_dashboard')

    return render(request, 'jobs/edit_job.html', {
        'job': job
    })


# DELETE JOB
@login_required
@role_required('Recruiter')
def delete_job(request, id):

    job = get_object_or_404(
        Job,
        id=id,
        posted_by=request.user
    )

    if request.method == 'POST':

        job.delete()

        messages.success(request, 'Job deleted successfully!')

        return redirect('recruiter_dashboard')

    return render(request, 'jobs/delete_job.html', {
        'job': job
    })


# VIEW APPLICANTS
@login_required
@role_required('Recruiter')
def view_applicants(request, id):

    job = get_object_or_404(
        Job,
        id=id,
        posted_by=request.user
    )

    applications = JobApplication.objects.filter(
        job=job
    ).order_by('-applied_at')

    return render(request, 'jobs/view_applicants.html', {
        'job': job,
        'applications': applications
    })


# ACCEPT OR REJECT APPLICATION

@login_required
@role_required('Recruiter')
def update_application_status(request, id):

    application = get_object_or_404(
        JobApplication,
        id=id,
        job__posted_by=request.user
    )

    if request.method == 'POST':

        status = request.POST.get('status')

        if status in ['Accepted', 'Rejected']:

            application.status = status
            application.save()

            send_mail(
                subject=f'Job Application {status}',
                message=(
                    f'Hello {application.user.username},\n\n'
                    f'Your application for '
                    f'{application.job.title} at '
                    f'{application.job.company} has been {status.lower()}.\n\n'
                    'Thank you for using Smart Job Portal.'
                ),
                from_email='noreply@smartjobportal.com',
                recipient_list=[application.user.email],
                fail_silently=False
            )

            messages.success(
                request,
                f'Application {status.lower()} successfully!'
            )

    return redirect(
        'view_applicants',
        id=application.job.id
    )


# LOGIN
def login_view(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            profile = getattr(user, 'userprofile', None)

            if profile and profile.role == 'Recruiter':
                return redirect('recruiter_dashboard')

            elif profile and profile.role == 'Job Seeker':
                return redirect('jobseeker_dashboard')

            return redirect('home')

        else:
            messages.error(request, 'Invalid username or password')

    return render(request, 'jobs/login.html')


# REGISTRATION
def register_view(request):

    if request.method == 'POST':

        form = UserCreationForm(request.POST)
        role = request.POST.get('role')

        if form.is_valid():

            if role in ['Job Seeker', 'Recruiter']:

                user = form.save()

                UserProfile.objects.create(
                    user=user,
                    role=role
                )

                messages.success(
                    request,
                    'Account created successfully! Please login.'
                )

                return redirect('login')

            else:
                messages.error(
                    request,
                    'Please select a valid role.'
                )

    else:
        form = UserCreationForm()

    return render(request, 'jobs/register.html', {
        'form': form
    })


# LOGOUT
def logout_view(request):
    logout(request)
    return redirect('home')


# RECRUITER ANALYTICS

@login_required
@role_required('Recruiter')
def recruiter_analytics(request):

    jobs = Job.objects.filter(posted_by=request.user)

    total_jobs = jobs.count()

    applications = JobApplication.objects.filter(job__posted_by=request.user)

    total_applicants = applications.count()

    pending_applications = applications.filter(
        status='Pending'
    ).count()

    accepted_applications = applications.filter(
        status='Accepted'
    ).count()

    rejected_applications = applications.filter(
        status='Rejected'
    ).count()

    context = {
        'total_jobs': total_jobs,
        'total_applicants': total_applicants,
        'pending_applications': pending_applications,
        'accepted_applications': accepted_applications,
        'rejected_applications': rejected_applications,
    }

    return render(request, 'jobs/recruiter_analytics.html', context)



# JOB SEEKER DASHBOARD
@login_required
@role_required('Job Seeker')
def jobseeker_dashboard(request):

    applications = JobApplication.objects.filter(
        user=request.user
    )

    context = {
        'total_jobs': Job.objects.count(),
        'total_applications': applications.count(),
        'pending_applications': applications.filter(status='Pending').count(),
        'accepted_applications': applications.filter(status='Accepted').count(),
        'rejected_applications': applications.filter(status='Rejected').count(),
        'recent_applications': applications.select_related('job').order_by('-applied_at')[:5],
    }

    return render(request, 'jobs/jobseeker_dashboard.html', context)

@login_required
@role_required('Job Seeker')
def jobseeker_profile(request):

    profile = request.user.userprofile

    if request.method == 'POST':

        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()

        profile.phone = request.POST.get('phone', '')
        profile.education = request.POST.get('education', '')
        profile.skills = request.POST.get('skills', '')

        if request.FILES.get('resume'):
            profile.resume = request.FILES['resume']

        profile.save()
        

        messages.success(request, 'Profile updated successfully!')

        return redirect('jobseeker_profile')

    return render(
        request,
        'jobs/jobseeker_profile.html',
        {'profile': profile}
    )
