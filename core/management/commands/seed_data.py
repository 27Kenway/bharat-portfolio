"""
Django management command to seed the database with Bharat Kumar's resume data.
Run with: python manage.py seed_data
"""
from datetime import date
from django.core.management.base import BaseCommand
from django.db import connection, transaction
from core.models import (
    Profile, SkillCategory, Skill, Experience, ExperienceBullet,
    Education, Certification, Project
)


class Command(BaseCommand):
    help = 'Seed database with Bharat Kumar\'s resume data'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting database seeding...'))

        # Clean up orphaned ProjectMetric table (leftover from old schema) if it exists
        with connection.cursor() as cursor:
            try:
                cursor.execute('DELETE FROM core_projectmetric')
            except Exception:
                # Table doesn't exist on fresh deployments - that's fine
                pass

        with transaction.atomic():
            self.seed_profile()
            self.seed_skills()
            self.seed_experience()
            self.seed_education()
            self.seed_certifications()
            self.seed_projects()

        self.stdout.write(self.style.SUCCESS('Database seeding completed successfully!'))

    def seed_profile(self):
        """Create/update the main profile"""
        profile, created = Profile.objects.update_or_create(
            pk=1,
            defaults={
                'name': 'Bharat Kumar',
                'headline': 'Software Engineer | Generative AI & Python Backend | RAG, LLM Evaluation, Azure',
                'location': 'Delhi, India',
                'email': 'bharatkr1999@gmail.com',
                'phone': '+91-8130812219',
                'linkedin': 'https://linkedin.com/in/bharat-kumar-7780051a1',
                'github': 'https://github.com/27Kenway',
                'kaggle': '',
                'huggingface': '',
                'summary': (
                    'Software Engineer (Generative AI & Python Backend) with 2.8+ years owning an enterprise '
                    'RAG due-diligence platform for a Leading Big 4 Accounting & Consulting firm client across '
                    'the EU, US and AU regions: LLM upgrades, retrieval optimization, evaluation automation '
                    'and 20+ Python microservices on Azure.'
                ),
                'value_proposition': (
                    'I build production-grade RAG systems and LLM evaluation pipelines that deliver measurable '
                    'impact — 37pp improvement in response quality, 82.6% cost reduction in evaluation, and '
                    '31% latency reduction in search. Every recommendation is backed by rigorous evaluation data '
                    'and adopted by technical leadership.'
                ),
            }
        )
        self.stdout.write(f'  {"Created" if created else "Updated"} Profile')

    def seed_skills(self):
        """Seed skill categories and skills"""
        # Clear existing skills (optional - comment out if you want to preserve manual edits)
        Skill.objects.all().delete()
        SkillCategory.objects.all().delete()

        categories_data = [
            {
                'name': 'Generative AI & LLMs',
                'slug': 'generative-ai-llms',
                'icon': 'brain',
                'order': 1,
                'skills': [
                    'Azure OpenAI (GPT-6, GPT-5.6, GPT-5.5, GPT-5, GPT-4.1, GPT-4o, GPT-4 Vision)',
                    'OpenAI APIs (Responses, Chat Completions)',
                    'Azure AI Foundry',
                    'Prompt & Context Engineering',
                    'Reasoning-Effort Tuning',
                    'Prompt Caching',
                    'Token-Budget Design',
                    'Structured Outputs',
                    'Fine-tuning',
                ]
            },
            {
                'name': 'RAG & Search',
                'slug': 'rag-search',
                'icon': 'search',
                'order': 2,
                'skills': [
                    'Azure AI Search (vector search, pre/post-filtering, semantic reranking, Top-K tuning)',
                    'Embeddings (text-embedding-ada-002)',
                    'FAISS',
                    'LangChain',
                    'RecursiveCharacterTextSplitter',
                    'Multi-Document Retrieval',
                    'Chat-History Summarization',
                    'AI Agents',
                ]
            },
            {
                'name': 'Evaluation & Observability',
                'slug': 'evaluation-observability',
                'icon': 'bar-chart-2',
                'order': 3,
                'skills': [
                    'LLM-as-a-Judge (OpenAI Decisions API)',
                    'Golden Datasets',
                    'SME Score Alignment',
                    'Faithfulness / Answer Relevancy / Correctness',
                    'Automated Evaluation Pipelines',
                    'Latency & Cost Benchmarking',
                    'Application Insights',
                    'Grafana',
                ]
            },
            {
                'name': 'Backend & Data',
                'slug': 'backend-data',
                'icon': 'server',
                'order': 4,
                'skills': [
                    'Python',
                    'FastAPI',
                    'Flask',
                    'Django REST Framework',
                    'REST APIs',
                    'Microservices',
                    'Multi-threading & Throttling',
                    'Unit Testing',
                    'SQL Server',
                    'C#',
                    'NumPy',
                ]
            },
            {
                'name': 'Azure Cloud & DevOps',
                'slug': 'azure-cloud-devops',
                'icon': 'cloud',
                'order': 5,
                'skills': [
                    'Azure Functions',
                    'Service Bus',
                    'Event Grid',
                    'Blob Storage',
                    'Key Vault',
                    'Managed Identity',
                    'Azure AD (Entra ID)',
                    'Document Intelligence',
                    'Azure DevOps (Repos, Pipelines, Boards)',
                    'Docker',
                    'Kubernetes (fundamentals)',
                    'Git',
                    'CI/CD',
                ]
            },
            {
                'name': 'Security & Quality',
                'slug': 'security-quality',
                'icon': 'shield',
                'order': 6,
                'skills': [
                    'Input Validation',
                    'Log-Injection Prevention',
                    'OAuth 2.0 Scope Validation',
                    'Secret Management',
                    'Dependency Management',
                    'Mend',
                    'Aqua Scan',
                    'SonarQube',
                ]
            },
            {
                'name': 'AI Tools & Multimodal',
                'slug': 'ai-tools-multimodal',
                'icon': 'cpu',
                'order': 7,
                'skills': [
                    'Claude',
                    'GitHub Copilot',
                    'Microsoft Copilot',
                    'Factory.ai Droid',
                    'GPT-4 Vision',
                    'Postman',
                    'Jupyter',
                ]
            },
        ]

        for cat_data in categories_data:
            skills = cat_data.pop('skills')
            category = SkillCategory.objects.create(**cat_data)
            for i, skill_name in enumerate(skills):
                Skill.objects.create(category=category, name=skill_name, order=i)

        self.stdout.write(f'  Created {SkillCategory.objects.count()} skill categories with {Skill.objects.count()} skills')

    def seed_experience(self):
        """Seed work experience"""
        ExperienceBullet.objects.all().delete()
        Experience.objects.all().delete()

        exp = Experience.objects.create(
            company='Hexaware Technologies',
            role='Software Engineer',
            location='Noida, India',
            start_date=date(2024, 1, 1),
            end_date=None,
            is_current=True,
            description=(
                'Digital Diligence Assistant (DDA), Client: Big 4 Accounting & Consulting firm. '
                'Owning enterprise RAG due-diligence platform across EU, US, AU regions with 20+ Python microservices on Azure.'
            ),
            order=1
        )

        bullets_data = [
            # LLM & RAG Engineering
            ('Raised public-search accuracy from 73.3% to 86.7% (+13.4 pp) by leading a repeatable benchmark of 10 GPT-5.5 / GPT-5.6 / GPT-6 configurations (3 runs each across Excel, non-Excel and golden-dataset prompts; quality, latency, cost, reasoning level) and integrating GPT-5.6 into all four search and prompt-improvement flows with a deployment-migration script.', 1),
            ('Lifted top-rated Instant Insights responses from 48% to 85% (+37 pp) and cut lowest-rated responses from 14% to 1% by benchmarking GPT-5.6 against GPT-4.1 on 258 prompts across 3 datasets to drive the model upgrade.', 2),
            ('Improved public-search evaluation scores from 94.7% to 98.7% (+4.0 pp) and cut response time from 44.7s to 31.7s (29% faster) by designing a GPT-5 token budget (255K context + 8K chat history, 93.75% of the input limit) and a dual-model chat-history summarization flow: a lightweight model condenses prior turns, a reasoning model writes the final answer.', 3),
            ('Fixed a production gap where answers cited only some of the selected documents, improving accuracy by 2.8 to 4.7 pp across all evaluation areas (document retrieval from 83.3% to 88.0%), by tuning Top-K retrieval and making it dynamic on selected-document count.', 4),
            ('Cut Excel vector-search latency 31% (from 7.17s to 4.95s) and improved relevance by up to 4.3 pp by proving Azure AI Search vector pre-filtering through benchmarking; the change was approved for production.', 5),
            ('Reduced prompt-improvement generation time to about 10 seconds by tuning model reasoning effort, and lifted internal user-satisfaction scores ~25% across two production applications through fine-tuning and prompt engineering of Azure OpenAI models.', 6),

            # Evaluation & Cost Optimization
            ('Cut LLM-as-a-Judge cost per evaluation run 82.6% (from $0.0947 to $0.0165, ~5.7x cheaper) versus the GPT-4.1-mini baseline, without loss of output quality, by leading a proof of concept on the OpenAI Decisions API (schema-guaranteed predicate / choice / score answers replacing brittle JSON parsing), Microsoft-Decision-1 (Azure AI Foundry) and Chat Completions, and designing a single-call GPT-6-luna judge with prompt caching.', 7),
            ('Brought automated evaluation scores within ~3 pp of SME manual review on a 190-prompt golden dataset by building an LLM-as-a-Judge framework (GPT-4.1-mini, text-embedding-ada-002; faithfulness, answer relevancy and correctness on a 1 to 5 scale; 93% of responses scoring 4+) and re-engineering its scoring rubric for 6 edge-case categories.', 8),

            # Backend Performance, Security & Cloud Infrastructure
            ('Hardened 10+ Python microservices (FastAPI) with API-middleware request validation (UUID and database-existence checks, script-tag detection, special-character checks, user-role verification), log-injection prevention, and authentication decorators with OAuth 2.0 scope validation via Microsoft Identity.', 9),
            ('Remediated Mend and Aqua Scan vulnerability findings by upgrading and locking dependency versions across 18 microservices and removing a hard-coded secret from source control.', 10),
            ('Replaced a legacy access tool with Azure AD authentication across 8 automated evaluation pipelines (dev, QA, UAT, staging) in 3 regions (EU, US, AU), adding header token propagation and a regional endpoint fallback for host-resolution errors.', 11),
            ('Strengthened data integrity by auditing high-volume SQL Server tables, identifying ~267 columns missing constraints, and delivering reviewed T-SQL NOT NULL and foreign-key migration scripts with data migration, UTC defaults and rollback.', 12),
            ('Prevented malformed Azure Document Intelligence output from breaking downstream processing with explicit failure handling in extraction polling.', 13),
            ('Reduced CPU load in Excel ingestion with adaptive throttling, multi-threaded conversion, connection reuse, batched database operations and once-per-workbook template loading, all covered by unit tests; built an Azure Event Grid publisher for cross-region system-prompt cache synchronization.', 14),
            ('Stood up and validated a new pre-production environment (Key Vault, Application Insights, Blob Storage, Managed Identity) hosting the platform and AI agents, completing end-to-end validation of 6 core product flows and resolving a release-blocking storage access failure caused by a new network security policy.', 15),
            ('Enabled SonarQube quality-gate analysis by writing unit-test suites for 10 Python services and fixing failing tests in 5 more.', 16),

            # Technical Leadership & Ownership
            ('Owned 60+ user stories and 400+ tasks end to end: analysis, development, code review, deployment, documentation.', 17),
            ('Authored 10 technical reports on proofs of concept and model evaluations for technical leadership; the recommended production model, search pre-filtering and single-call evaluation design were all adopted.', 18),
            ('Delivered production support across 70+ monitoring rotations in the EU, US and AU regions, including root-cause analysis of performance-test failures and production defects.', 19),
        ]

        for text, order in bullets_data:
            ExperienceBullet.objects.create(experience=exp, text=text, order=order)

        self.stdout.write(f'  Created Experience with {len(bullets_data)} bullet points')

    def seed_education(self):
        """Seed education"""
        Education.objects.all().delete()

        Education.objects.create(
            institution='Maharaja Agrasen Institute of Technology',
            degree='B.Tech',
            field_of_study='Computer Science',
            location='New Delhi',
            start_date=date(2019, 1, 1),
            end_date=date(2023, 6, 1),
            cgpa='8.9 / 10',
            description='',
            order=1
        )

        self.stdout.write('  Created Education entry')

    def seed_certifications(self):
        """Seed certifications"""
        Certification.objects.all().delete()

        Certification.objects.create(
            name='Microsoft Certified: Azure Fundamentals',
            issuer='Microsoft',
            issue_date=date(2024, 6, 1),
            expiry_date=None,
            credential_url='',
            order=1
        )

        Certification.objects.create(
            name='Claude Certified Associate — Foundations (CCAO-F)',
            issuer='Anthropic',
            issue_date=date(2026, 10, 1),
            expiry_date=date(2027, 10, 1),
            credential_url='',
            order=2
        )

        self.stdout.write('  Created 2 Certifications')

    def seed_projects(self):
        """Seed portfolio projects"""
        Project.objects.all().delete()

        projects_data = [
            {
                'title': 'Digital Diligence Assistant (DDA)',
                'slug': 'digital-diligence-assistant',
                'short_description': 'Enterprise generative AI platform for M&A due diligence with RAG, AI agents, and multi-region Azure deployment',
                'start_date': date(2023, 6, 1),
                'end_date': None,
                'description': (
                    'Delivered an enterprise generative AI platform that ingests deal documents, answers questions with RAG, '
                    'generates diligence insights and runs AI agents that turn raw ERP data into standardized databooks, '
                    'deployed across 3 regions (US, EU, AU).\n\n'
                    'Built an event-driven ingestion pipeline on Azure Functions that classifies files, converts Office files '
                    'to PDF (LibreOffice, Adobe), extracts text with Form Recognizer and images with GPT-4V, then chunks and '
                    'indexes content in Azure AI Search.\n\n'
                    'Built the RAG-based "Explore Your Data" chat with semantic and multi-step search plus an agent mode '
                    'for advanced data analysis, and "Instant Insights", which generates reports from a prompt library on '
                    'dedicated OpenAI instances behind APIM.\n\n'
                    'Work on Excel Add-in databook analysis pipelines (line description, question, answer, commentary) on '
                    'async worker microservices with Service Bus and Cosmos DB, and the PowerPoint Add-in that moves '
                    'platform responses into report slides.\n\n'
                    'Contributed to multi-agent workflows on AgentEx and Temporal: a Data Transformation Agent (ERP trial '
                    'balance to flat file and branded databook), a Diligence Insights Agent and an Outside-In Research Agent.\n\n'
                    'Supported production in a highly available multi-region Azure setup: AKS autoscaling with KEDA, Azure '
                    'Front Door, EKM-encrypted OpenAI keys, InfoSec compliance.'
                ),
                'technologies': (
                    'Python, .NET, OpenAI (GPT models, GPT-4V), Azure AI Foundry & AI Search, Form Recognizer, '
                    'AKS, KEDA, Functions, Logic Apps, Data Factory, Cosmos DB, Azure SQL, Redis, Service Bus, '
                    'APIM, Front Door, Temporal, AgentEx, Office.js, Azure DevOps'
                ),
                'architecture_tags': (
                    'Event-driven ingestion, RAG with semantic & multi-step search, Multi-agent workflows (AgentEx, Temporal), '
                    'Multi-region HA (AKS, KEDA, Front Door), Async worker microservices (Service Bus, Cosmos DB)'
                ),
                'github_url': '',
                'live_demo_url': '',
                'is_featured': True,
                'order': 1,
            },
            {
                'title': 'GitHub Copilot Agent with RAG Integration',
                'slug': 'github-copilot-rag-agent',
                'short_description': 'Vector-database-backed RAG agent grounding code suggestions in internal documentation',
                'start_date': date(2024, 7, 1),
                'end_date': date(2025, 1, 1),
                'description': (
                    'Engineered a vector-database-backed RAG agent that grounds code suggestions in internal documentation '
                    'and project stores, improving suggestion relevance ~45% over baseline LLM completions in internal '
                    'benchmarking and cutting developer search time ~40% and debugging hours ~25% (internal feedback).'
                ),
                'technologies': 'Python, Azure OpenAI, GitHub API, Vector DB, Flask',
                'architecture_tags': 'RAG agent, Vector database, Code grounding, Internal documentation retrieval',
                'github_url': '',
                'live_demo_url': '',
                'is_featured': True,
                'order': 2,
            },
        ]

        for proj_data in projects_data:
            Project.objects.create(**proj_data)

        self.stdout.write(f'  Created {len(projects_data)} Projects')