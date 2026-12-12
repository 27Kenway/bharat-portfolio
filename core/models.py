from django.db import models
from django.urls import reverse


class SkillCategory(models.Model):
    """Categories for grouping skills (e.g., LLMs & GenAI, Computer Vision, Backend & Cloud, MLOps & Data)"""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Lucide icon name or CSS class")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = "Skill Categories"
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Skill(models.Model):
    """Individual skills within a category"""
    name = models.CharField(max_length=100)
    category = models.ForeignKey(SkillCategory, on_delete=models.CASCADE, related_name='skills')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'name']
        unique_together = ['name', 'category']

    def __str__(self):
        return f"{self.name} ({self.category.name})"


class Profile(models.Model):
    """Main profile information - only one instance should exist"""
    name = models.CharField(max_length=100, default="Bharat Kumar")
    headline = models.CharField(max_length=200, default="Software Engineer | Generative AI & Python Backend")
    location = models.CharField(max_length=100, default="Delhi, India")
    email = models.EmailField(default="bharatkr1999@gmail.com")
    phone = models.CharField(max_length=20, default="+91-8130812219")
    linkedin = models.URLField(default="https://linkedin.com/in/bharat-kumar-7780051a1")
    github = models.URLField(default="https://github.com/27Kenway")
    kaggle = models.URLField(blank=True, default="")
    huggingface = models.URLField(blank=True, default="")
    summary = models.TextField(default="Software Engineer (Generative AI & Python Backend) with 2.5+ years owning an enterprise RAG due-diligence platform for a Leading Big 4 Accounting & Consulting firm client across the EU, US and AU regions: LLM upgrades, retrieval optimization, evaluation automation and 20+ Python microservices on Azure.")
    value_proposition = models.TextField(default="I build production-grade RAG systems and LLM evaluation pipelines that deliver measurable impact — 37pp improvement in response quality, 82.6% cost reduction in evaluation, and 31% latency reduction in search. Every recommendation is backed by rigorous evaluation data and adopted by technical leadership.")
    resume = models.FileField(upload_to='resume/', blank=True, null=True, help_text="Upload your PDF resume for download")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profile"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        # Ensure only one profile exists
        if not self.pk and Profile.objects.exists():
            raise ValueError("Only one Profile instance is allowed. Edit the existing one instead.")
        super().save(*args, **kwargs)


class Experience(models.Model):
    """Work experience entries"""
    company = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    location = models.CharField(max_length=100, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True, help_text="Leave blank if current position")
    is_current = models.BooleanField(default=False)
    description = models.TextField(blank=True, help_text="Brief description of the role/project")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-start_date', 'order']
        verbose_name_plural = "Experiences"

    def __str__(self):
        return f"{self.role} at {self.company}"


class ExperienceBullet(models.Model):
    """Quantified bullet points for each experience"""
    experience = models.ForeignKey(Experience, on_delete=models.CASCADE, related_name='bullets')
    text = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        verbose_name = "Experience Bullet"
        verbose_name_plural = "Experience Bullets"

    def __str__(self):
        return f"{self.experience.company} - {self.text[:50]}"


class Education(models.Model):
    """Education entries"""
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=200)
    field_of_study = models.CharField(max_length=200, blank=True)
    location = models.CharField(max_length=100, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    cgpa = models.CharField(max_length=20, blank=True, help_text="e.g., 8.9/10")
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-end_date', 'order']
        verbose_name_plural = "Education"

    def __str__(self):
        return f"{self.degree} at {self.institution}"


class Certification(models.Model):
    """Certifications"""
    name = models.CharField(max_length=200)
    issuer = models.CharField(max_length=200)
    issue_date = models.DateField()
    expiry_date = models.DateField(null=True, blank=True)
    credential_url = models.URLField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-issue_date', 'order']

    def __str__(self):
        return f"{self.name} ({self.issuer})"


class Project(models.Model):
    """Portfolio projects"""
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    short_description = models.TextField(help_text="Brief summary for project cards")
    description = models.TextField(help_text="Full project description with problem-solution-impact")
    technologies = models.TextField(help_text="Comma-separated list of technologies")
    architecture_tags = models.TextField(blank=True, help_text="Comma-separated pipeline/architecture tags")
    start_date = models.DateField(blank=True, null=True, help_text="Project start date")
    end_date = models.DateField(blank=True, null=True, help_text="Leave blank if ongoing")
    github_url = models.URLField(blank=True)
    live_demo_url = models.URLField(blank=True)
    featured_image = models.ImageField(upload_to='projects/', blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', 'order', '-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('project_detail', kwargs={'slug': self.slug})

    def get_tech_list(self):
        return [t.strip() for t in self.technologies.split(',') if t.strip()]

    def get_architecture_tags_list(self):
        return [t.strip() for t in self.architecture_tags.split(',') if t.strip()]


class ProjectMetric(models.Model):
    """Project performance metrics for interactive dashboard"""
    project = models.OneToOneField(Project, on_delete=models.CASCADE, related_name='metric')
    # API Latency metrics (milliseconds)
    api_latency_p50 = models.FloatField(default=0, help_text="Median API latency in ms")
    api_latency_p95 = models.FloatField(default=0, help_text="95th percentile API latency in ms")
    api_latency_p99 = models.FloatField(default=0, help_text="99th percentile API latency in ms")
    # Test coverage percentage
    test_coverage = models.FloatField(default=0, help_text="Test coverage percentage (0-100)")
    # Uptime percentage
    uptime_percentage = models.FloatField(default=99.9, help_text="Uptime percentage (e.g., 99.9)")
    # Throughput (requests per second)
    throughput_rps = models.FloatField(default=0, help_text="Throughput in requests per second")
    # Error rate percentage
    error_rate = models.FloatField(default=0, help_text="Error rate percentage (0-100)")
    # Last updated
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Project Metric"
        verbose_name_plural = "Project Metrics"

    def __str__(self):
        return f"Metrics for {self.project.title}"

    def get_latency_grade(self):
        """Return a letter grade based on p99 latency"""
        if self.api_latency_p99 < 45:
            return 'A'
        elif self.api_latency_p99 < 100:
            return 'B'
        elif self.api_latency_p99 < 200:
            return 'C'
        elif self.api_latency_p99 < 500:
            return 'D'
        return 'F'

    def get_coverage_grade(self):
        """Return a letter grade based on test coverage"""
        if self.test_coverage >= 95:
            return 'A'
        elif self.test_coverage >= 90:
            return 'B'
        elif self.test_coverage >= 80:
            return 'C'
        elif self.test_coverage >= 70:
            return 'D'
        return 'F'

    def get_uptime_grade(self):
        """Return a letter grade based on uptime"""
        if self.uptime_percentage >= 99.99:
            return 'A'
        elif self.uptime_percentage >= 99.9:
            return 'B'
        elif self.uptime_percentage >= 99.5:
            return 'C'
        elif self.uptime_percentage >= 99.0:
            return 'D'
        return 'F'


class ContactMessage(models.Model):
    """Contact form submissions"""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Contact Message"
        verbose_name_plural = "Contact Messages"

    def __str__(self):
        return f"{self.name} - {self.subject}"