from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from .models import Profile, SkillCategory, Experience, Education, Certification, Project, ContactMessage
import os
import logging
import resend

logger = logging.getLogger(__name__)

# Initialize Resend with API key from environment
resend.api_key = os.environ.get('RESEND_API_KEY', '')


def home(request):
    """Main portfolio page view"""
    # Get or create profile
    profile = Profile.objects.first()

    # Get all data
    skill_categories = SkillCategory.objects.prefetch_related('skills').all()
    experiences = Experience.objects.prefetch_related('bullets').all()
    education = Education.objects.all()
    certifications = Certification.objects.all()
    projects = Project.objects.all()
    featured_projects = Project.objects.filter(is_featured=True)

    context = {
        'profile': profile,
        'skill_categories': skill_categories,
        'experiences': experiences,
        'education': education,
        'certifications': certifications,
        'projects': projects,
        'featured_projects': featured_projects,
    }

    return render(request, 'core/home.html', context)


def project_detail(request, slug):
    """Project detail page"""
    project = Project.objects.filter(slug=slug).first()
    if not project:
        return redirect('home')

    context = {
        'project': project,
        'profile': Profile.objects.first(),
    }
    return render(request, 'core/project_detail.html', context)


def contact(request):
    """Handle contact form submission"""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        # Server-side validation
        errors = {}
        if not name:
            errors['name'] = 'Name is required'
        if not email:
            errors['email'] = 'Email is required'
        elif '@' not in email:
            errors['email'] = 'Enter a valid email address'
        if not subject:
            errors['subject'] = 'Subject is required'
        if not message:
            errors['message'] = 'Message is required'
        elif len(message) < 10:
            errors['message'] = 'Message must be at least 10 characters'

        if errors:
            for field, error in errors.items():
                messages.error(request, f'{field.capitalize()}: {error}')
            # Return with form data to repopulate
            context = {
                'profile': Profile.objects.first(),
                'form_data': request.POST,
                'form_errors': errors,
            }
            return render(request, 'core/home.html', context)

        # Save to database
        contact_msg = ContactMessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message
        )

        # Send email notification via Resend
        try:
            if resend.api_key:
                # Resend test mode: can only send to verified sender email (gokujob1234@gmail.com)
                # To send to any recipient, verify a domain at resend.com/domains
                response = resend.Emails.send({
                    'from': 'Portfolio Contact <onboarding@resend.dev>',
                    'to': ['gokujob1234@gmail.com'],  # Test mode: only verified owner email
                    'subject': f'Portfolio Contact: {subject}',
                    'text': f'From: {name} ({email})\n\n{message}',
                })
                logger.info(f'Contact email sent via Resend: {response}')
            else:
                logger.warning('RESEND_API_KEY not configured; skipping email send')
        except Exception as e:
            logger.error(f'Failed to send contact email via Resend: {e}')

        messages.success(request, 'Thank you for your message! I\'ll get back to you soon.')
        return redirect('home')

    return redirect('home')