from django.test import TestCase, Client
from django.urls import reverse
from .models import Project, ProjectMetric
import json

class ProjectMetricsAPITest(TestCase):
    def setUp(self):
        self.client = Client()
        self.project = Project.objects.create(
            title="Test Project",
            slug="test-project",
            short_description="Short desc",
            description="Full desc",
            technologies="Python, Django"
        )
        self.metric = ProjectMetric.objects.create(
            project=self.project,
            api_latency_p99=40.0,
            test_coverage=95.0,
            uptime_percentage=99.99,
            throughput_rps=1500.0
        )

    def test_project_metrics_api(self):
        """Test retrieving project metrics via API"""
        url = reverse('project_metrics_api', kwargs={'project_id': self.project.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)

        self.assertEqual(data['project_id'], self.project.id)
        self.assertEqual(data['metrics']['latency']['p99'], 40.0)
        self.assertEqual(data['metrics']['latency']['status'], 'pass')
        self.assertEqual(data['metrics']['coverage']['value'], 95.0)

    def test_project_simulate_api_call(self):
        """Test API call simulation"""
        url = reverse('project_simulate_api', kwargs={'project_id': self.project.id})
        payload = {
            'action': 'api_call',
            'payload': {
                'endpoint': '/api/health',
                'method': 'GET'
            }
        }
        response = self.client.post(
            url,
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue(data['success'])
        self.assertEqual(data['action'], 'api_call')
        self.assertIn('latency_ms', data)

    def test_project_simulate_form_submit(self):
        """Test form submission simulation"""
        url = reverse('project_simulate_api', kwargs={'project_id': self.project.id})
        payload = {
            'action': 'form_submit',
            'payload': {
                'form_type': 'contact',
                'data': {
                    'name': 'Test User',
                    'email': 'test@example.com',
                    'message': 'Hello world'
                }
            }
        }
        response = self.client.post(
            url,
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue(data['success'])
        self.assertIn('submission_id', data['response'])

    def test_project_simulate_form_submit_invalid(self):
        """Test form submission validation failure"""
        url = reverse('project_simulate_api', kwargs={'project_id': self.project.id})
        payload = {
            'action': 'form_submit',
            'payload': {
                'form_type': 'contact',
                'data': {
                    'name': 'Test User'
                    # missing email and message
                }
            }
        }
        response = self.client.post(
            url,
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 400)
        data = json.loads(response.content)
        self.assertFalse(data['success'])
        self.assertIn('missing_fields', data)
