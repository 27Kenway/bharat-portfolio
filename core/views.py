from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from .models import Project, ProjectMetric, Profile, SkillCategory, Experience, Education, Certification, ContactMessage
import json
import os
import logging
import resend
import time
import random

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


# API Views for Interactive Project Metrics & Live Feature Playground

@require_http_methods(["GET"])
def project_metrics_api(request, project_id):
    """
    API endpoint to retrieve project metrics for the interactive dashboard.
    Returns JSON with latency, coverage, uptime, throughput metrics.
    """
    try:
        project = Project.objects.get(id=project_id)
    except Project.DoesNotExist:
        return JsonResponse({'error': 'Project not found'}, status=404)

    # Get or create metrics (create with defaults if not exists)
    metric, created = ProjectMetric.objects.get_or_create(
        project=project,
        defaults={
            'api_latency_p50': 25.0,
            'api_latency_p95': 38.0,
            'api_latency_p99': 42.0,
            'test_coverage': 94.5,
            'uptime_percentage': 99.95,
            'throughput_rps': 1250.0,
            'error_rate': 0.05,
        }
    )

    data = {
        'project_id': project.id,
        'project_title': project.title,
        'metrics': {
            'latency': {
                'p50': metric.api_latency_p50,
                'p95': metric.api_latency_p95,
                'p99': metric.api_latency_p99,
                'grade': metric.get_latency_grade(),
                'unit': 'ms',
                'target': '< 45ms (p99)',
                'status': 'pass' if metric.api_latency_p99 < 45 else 'fail',
            },
            'coverage': {
                'value': metric.test_coverage,
                'grade': metric.get_coverage_grade(),
                'unit': '%',
                'target': '> 92%',
                'status': 'pass' if metric.test_coverage >= 92 else 'fail',
            },
            'uptime': {
                'value': metric.uptime_percentage,
                'grade': metric.get_uptime_grade(),
                'unit': '%',
                'target': '99.9%',
                'status': 'pass' if metric.uptime_percentage >= 99.9 else 'fail',
            },
            'throughput': {
                'value': metric.throughput_rps,
                'unit': 'req/s',
                'target': '> 1000 req/s',
                'status': 'pass' if metric.throughput_rps >= 1000 else 'fail',
            },
            'error_rate': {
                'value': metric.error_rate,
                'unit': '%',
                'target': '< 0.1%',
                'status': 'pass' if metric.error_rate < 0.1 else 'fail',
            },
        },
        'last_updated': metric.updated_at.isoformat(),
    }

    return JsonResponse(data)


@require_http_methods(["GET"])
def projects_list_api(request):
    """
    API endpoint to retrieve all projects with their metrics summary.
    Used for the metrics dashboard overview.
    """
    projects = Project.objects.all()
    data = {
        'projects': []
    }

    for project in projects:
        try:
            metric = project.metric
            data['projects'].append({
                'id': project.id,
                'title': project.title,
                'slug': project.slug,
                'short_description': project.short_description,
                'is_featured': project.is_featured,
                'metrics_summary': {
                    'latency_p99': metric.api_latency_p99,
                    'latency_grade': metric.get_latency_grade(),
                    'coverage': metric.test_coverage,
                    'coverage_grade': metric.get_coverage_grade(),
                    'uptime': metric.uptime_percentage,
                    'uptime_grade': metric.get_uptime_grade(),
                    'throughput': metric.throughput_rps,
                    'error_rate': metric.error_rate,
                }
            })
        except ProjectMetric.DoesNotExist:
            data['projects'].append({
                'id': project.id,
                'title': project.title,
                'slug': project.slug,
                'short_description': project.short_description,
                'is_featured': project.is_featured,
                'metrics_summary': None,
            })

    return JsonResponse(data)


@csrf_exempt
@require_http_methods(["POST"])
def project_simulate_api(request, project_id):
    """
    Live feature playground endpoint: /api/projects/<id>/simulate/
    Simulates API calls, form submissions, and other interactive features.
    Accepts JSON payload with 'action' and optional 'payload'.
    """
    try:
        project = Project.objects.get(id=project_id)
    except Project.DoesNotExist:
        return JsonResponse({'error': 'Project not found'}, status=404)

    try:
        payload = json.loads(request.body) if request.body else {}
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON payload'}, status=400)

    action = payload.get('action', 'api_call')
    input_data = payload.get('payload', {})

    # Simulate processing delay (realistic API latency)
    simulated_latency = random.uniform(15, 45)  # ms
    time.sleep(simulated_latency / 1000.0)

    # Simulate different actions
    if action == 'api_call':
        endpoint = input_data.get('endpoint', '/api/health')
        method = input_data.get('method', 'GET')

        # Simulate response based on endpoint
        responses = {
            '/api/health': {'status': 'healthy', 'timestamp': time.time(), 'version': '1.0.0'},
            '/api/data': {'data': [1, 2, 3, 4, 5], 'count': 5, 'page': 1},
            '/api/search': {'results': [{'id': 1, 'title': 'Result 1'}, {'id': 2, 'title': 'Result 2'}], 'total': 2},
            '/api/submit': {'success': True, 'id': random.randint(1000, 9999), 'message': 'Submitted successfully'},
        }

        response_data = responses.get(endpoint, {'message': f'Simulated response for {method} {endpoint}'})

        return JsonResponse({
            'success': True,
            'action': 'api_call',
            'endpoint': endpoint,
            'method': method,
            'latency_ms': round(simulated_latency, 2),
            'response': response_data,
            'timestamp': time.time(),
        })

    elif action == 'form_submit':
        form_type = input_data.get('form_type', 'contact')
        form_data = input_data.get('data', {})

        # Simulate form validation
        required_fields = {
            'contact': ['name', 'email', 'message'],
            'signup': ['email', 'password'],
            'feedback': ['rating', 'comment'],
        }

        missing = [f for f in required_fields.get(form_type, []) if f not in form_data or not form_data[f]]

        if missing:
            return JsonResponse({
                'success': False,
                'action': 'form_submit',
                'form_type': form_type,
                'latency_ms': round(simulated_latency, 2),
                'error': 'Validation failed',
                'missing_fields': missing,
                'timestamp': time.time(),
            }, status=400)

        return JsonResponse({
            'success': True,
            'action': 'form_submit',
            'form_type': form_type,
            'latency_ms': round(simulated_latency, 2),
            'response': {'message': f'{form_type.title()} form submitted successfully', 'submission_id': random.randint(10000, 99999)},
            'timestamp': time.time(),
        })

    elif action == 'load_test':
        # Simulate a quick load test
        concurrent_requests = min(input_data.get('concurrent', 10), 100)
        duration_ms = input_data.get('duration', 1000)

        total_requests = int((duration_ms / 1000) * concurrent_requests * 10)  # simulate
        avg_latency = simulated_latency * random.uniform(0.8, 1.5)
        error_rate = random.uniform(0, 0.5)

        return JsonResponse({
            'success': True,
            'action': 'load_test',
            'latency_ms': round(simulated_latency, 2),
            'results': {
                'concurrent_requests': concurrent_requests,
                'duration_ms': duration_ms,
                'total_requests': total_requests,
                'avg_latency_ms': round(avg_latency, 2),
                'p95_latency_ms': round(avg_latency * 1.5, 2),
                'p99_latency_ms': round(avg_latency * 2.2, 2),
                'error_rate_percent': round(error_rate, 2),
                'throughput_rps': round(total_requests / (duration_ms / 1000), 2),
            },
            'timestamp': time.time(),
        })

    else:
        return JsonResponse({
            'success': False,
            'error': f'Unknown action: {action}',
            'supported_actions': ['api_call', 'form_submit', 'load_test'],
        }, status=400)