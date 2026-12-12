from django.contrib import admin
from .models import (
    Profile, SkillCategory, Skill, Experience, ExperienceBullet,
    Education, Certification, Project, ContactMessage, ProjectMetric
)


class SkillInline(admin.TabularInline):
    model = Skill
    extra = 1
    ordering = ['order', 'name']


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon', 'order']
    list_editable = ['order']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [SkillInline]


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'order']
    list_filter = ['category']
    list_editable = ['order']
    ordering = ['category', 'order', 'name']


class ExperienceBulletInline(admin.TabularInline):
    model = ExperienceBullet
    extra = 1
    ordering = ['order']
    fields = ['text', 'order']


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ['role', 'company', 'location', 'start_date', 'end_date', 'is_current', 'order']
    list_filter = ['is_current', 'company']
    list_editable = ['order']
    ordering = ['-start_date', 'order']
    inlines = [ExperienceBulletInline]
    fieldsets = (
        ('Basic Info', {
            'fields': ('company', 'role', 'location', 'description')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date', 'is_current')
        }),
        ('Ordering', {
            'fields': ('order',)
        }),
    )


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ['degree', 'institution', 'field_of_study', 'end_date', 'cgpa', 'order']
    list_editable = ['order']
    ordering = ['-end_date', 'order']


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ['name', 'issuer', 'issue_date', 'expiry_date', 'order']
    list_editable = ['order']
    ordering = ['-issue_date', 'order']


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_featured', 'order', 'github_url', 'live_demo_url', 'created_at']
    list_filter = ['is_featured']
    list_editable = ['order', 'is_featured']
    prepopulated_fields = {'slug': ('title',)}
    ordering = ['-is_featured', 'order', '-created_at']
    fieldsets = (
        ('Basic Info', {
            'fields': ('title', 'slug', 'short_description', 'description')
        }),
        ('Technical Details', {
            'fields': ('technologies', 'architecture_tags')
        }),
        ('Links & Media', {
            'fields': ('github_url', 'live_demo_url', 'featured_image')
        }),
        ('Display', {
            'fields': ('is_featured', 'order')
        }),
    )


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    list_editable = ['is_read']
    readonly_fields = ['name', 'email', 'subject', 'message', 'created_at']
    ordering = ['-created_at']

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        # Only allow marking as read/unread
        return True


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    fieldsets = (
        ('Basic Info', {
            'fields': ('name', 'headline', 'location')
        }),
        ('Contact', {
            'fields': ('email', 'phone', 'linkedin', 'github', 'kaggle', 'huggingface')
        }),
        ('Summary', {
            'fields': ('summary', 'value_proposition')
        }),
        ('Resume', {
            'fields': ('resume',)
        }),
    )

    def has_add_permission(self, request):
        # Only allow adding if no profile exists
        return not Profile.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ProjectMetric)
class ProjectMetricAdmin(admin.ModelAdmin):
    list_display = ['project', 'api_latency_p99', 'test_coverage', 'uptime_percentage', 'throughput_rps', 'error_rate', 'updated_at']
    list_editable = ['api_latency_p99', 'test_coverage', 'uptime_percentage', 'throughput_rps', 'error_rate']
    readonly_fields = ['updated_at']
    fieldsets = (
        ('Project', {
            'fields': ('project',)
        }),
        ('Latency Metrics (ms)', {
            'fields': ('api_latency_p50', 'api_latency_p95', 'api_latency_p99')
        }),
        ('Quality Metrics', {
            'fields': ('test_coverage', 'uptime_percentage', 'error_rate')
        }),
        ('Throughput', {
            'fields': ('throughput_rps',)
        }),
        ('Metadata', {
            'fields': ('updated_at',)
        }),
    )

    def has_add_permission(self, request):
        # Only allow adding metrics for projects that don't have them yet
        return not ProjectMetric.objects.filter(project__isnull=False).count() == Project.objects.count()