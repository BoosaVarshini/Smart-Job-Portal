
from django.contrib import admin
from .models import Job, JobApplication,UserProfile
admin.site.register(UserProfile)


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'location', 'salary', 'posted_date')
    search_fields = ('title', 'company', 'location')
    list_filter = ('location', 'posted_date')
    ordering = ('-posted_date',)


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('user', 'job', 'applied_at', 'status')
    search_fields = ('user__username', 'job__title')
    list_filter = ('applied_at', 'status')
    ordering = ('-applied_at',)
