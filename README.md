# Bharat Portfolio

A personal portfolio website built with **Django 6.1.4**.

## Features
- **Responsive Design**: Tailwind CSS based with dark/light mode support.
- **Dynamic Content**: Managed via Django Admin.
- **Contact Form**: Securely powered by [Resend](https://resend.com) transactional email API.
- **Project Showcase**: Featured project cards with detail views.

## Technology Stack
- **Backend**: Django 6.1.4, SQLite
- **Frontend**: Tailwind CSS (CDN), Lucide Icons
- **Email**: Resend API
- **Deployment**: Local dev server ready

## Setup
1. Clone the repository.
2. Install requirements: `pip install -r requirements.txt`
3. Set environment variables in `.env`:
   ```
   RESEND_API_KEY=your_key_here
   ```
4. Run the server: `python manage.py runserver`

🤖 Generated with [Claude Code](https://claude.com/claude-code)