import os


def write_file(path, content):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.lstrip("\n"))


# 1. manage.py
MANAGE_PY = r'''#!/usr/bin/env python
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "techbuddy_core.settings")
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
'''

# 2. techbuddy_core/settings.py
SETTINGS_PY = r'''from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = "ntc-techbuddy-capstone-secret-key"
DEBUG = True
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "exchange",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "techbuddy_core.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "techbuddy_core.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = []
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Manila"
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "dashboard"
'''

# 3. techbuddy_core/urls.py & wsgi.py
PROJECT_URLS_PY = r'''from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("exchange.urls")),
]
'''

WSGI_PY = r'''import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "techbuddy_core.settings")
application = get_wsgi_application()
'''

# 4. exchange/models.py
MODELS_PY = r'''from django.db import models
from django.contrib.auth.models import User


CATEGORY_CHOICES = [
    ("UNKNOWN_ISSUE", "Unknown / Not Sure What's Wrong (Needs Diagnosis)"),
    ("BSOD_OS", "BSOD, Windows Crash & OS Reinstall"),
    ("OVERHEAT", "Laptop Overheating, Fan Cleaning & Thermal"),
    ("SLOW_UPGRADE", "Slow Laptop Optimization, SSD & RAM Check"),
    ("NETWORK_DRIVER", "Wi-Fi, Bluetooth, Printer & Driver Fix"),
]


class RepairTicket(models.Model):
    STATUS_CHOICES = [
        ("OPEN", "Open for Volunteer"),
        ("IN_PROGRESS", "Scheduled / In Progress"),
        ("PENDING_VERIFICATION", "Awaiting Admin Verification"),
        ("VERIFIED", "Verified & Solved"),
        ("ESCALATED_TO_PRO", "Referred to Pro Service Center"),
        ("FLAGGED", "Flagged for Review"),
    ]

    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name="requested_tickets")
    volunteer = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="volunteered_tickets"
    )
    device_model = models.CharField(max_length=120)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="UNKNOWN_ISSUE")
    title = models.CharField(max_length=140)
    description = models.TextField()
    appointment_slot = models.CharField(max_length=120)
    contact_handle = models.CharField(max_length=120)
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default="OPEN")
    completion_proof = models.TextField(blank=True, default="")
    escalation_note = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.get_status_display()}] {self.device_model} - {self.title}"
'''

# 5. exchange/views.py
VIEWS_PY = r'''import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import RepairTicket, CATEGORY_CHOICES

ADMIN_API_TOKEN = "NTC-TANGLAW-2026"
HISTORY_STATUSES = ["VERIFIED", "ESCALATED_TO_PRO"]


def register_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created! Please sign in with your username and password.")
            return redirect("login")
    else:
        form = UserCreationForm()
    return render(request, "exchange/register.html", {"form": form})


@login_required
def dashboard(request):
    if request.method == "POST":
        action = request.POST.get("form_action")

        if action == "create_ticket":
            device_model = request.POST.get("device_model", "").strip()
            category = request.POST.get("category", "UNKNOWN_ISSUE")
            title = request.POST.get("title", "").strip()
            description = request.POST.get("description", "").strip()
            appointment_slot = request.POST.get("appointment_slot", "").strip()
            contact_handle = request.POST.get("contact_handle", "").strip()
            backup_pledge = request.POST.get("backup_pledge")

            if not backup_pledge:
                messages.error(request, "Please confirm the TANGLAW Data Backup Pledge before posting.")
            elif device_model and title and appointment_slot and contact_handle:
                RepairTicket.objects.create(
                    requester=request.user,
                    device_model=device_model,
                    category=category,
                    title=title,
                    description=description,
                    appointment_slot=appointment_slot,
                    contact_handle=contact_handle,
                )
                messages.success(request, "Hardware assistance request posted to the active campus board!")
            else:
                messages.error(request, "Please fill out all required fields.")
            return redirect("dashboard")

    active_filter = request.GET.get("filter", "active")
    base_qs = RepairTicket.objects.select_related("requester", "volunteer").order_by("-created_at")

    if active_filter == "history":
        tickets = base_qs.filter(status__in=HISTORY_STATUSES)
    elif active_filter == "open":
        tickets = base_qs.filter(status="OPEN")
    elif active_filter == "mine":
        tickets = base_qs.filter(Q(requester=request.user) | Q(volunteer=request.user)).exclude(
            status__in=HISTORY_STATUSES
        )
    else:
        active_filter = "active"
        tickets = base_qs.exclude(status__in=HISTORY_STATUSES)

    open_total = base_qs.filter(status="OPEN").count()
    active_mine = (
        base_qs.filter(Q(requester=request.user) | Q(volunteer=request.user))
        .exclude(status__in=HISTORY_STATUSES)
        .count()
    )
    solved_total = base_qs.filter(status="VERIFIED").count()
    referred_total = base_qs.filter(status="ESCALATED_TO_PRO").count()
    history_total = solved_total + referred_total

    return render(request, "exchange/dashboard.html", {
        "tickets": tickets,
        "category_choices": CATEGORY_CHOICES,
        "active_filter": active_filter,
        "open_total": open_total,
        "active_mine": active_mine,
        "solved_total": solved_total,
        "referred_total": referred_total,
        "history_total": history_total,
    })


@login_required
def claim_ticket(request, ticket_id):
    ticket = get_object_or_404(RepairTicket, id=ticket_id)
    if request.method == "POST" and ticket.status == "OPEN" and ticket.requester != request.user:
        ticket.volunteer = request.user
        ticket.status = "IN_PROGRESS"
        ticket.save()
        messages.success(
            request, f"You volunteered to help {ticket.requester.username}! Coordinate via their contact link."
        )
    return redirect("dashboard")


@login_required
def submit_proof(request, ticket_id):
    ticket = get_object_or_404(RepairTicket, id=ticket_id, requester=request.user)
    if request.method == "POST" and ticket.status == "IN_PROGRESS":
        proof = request.POST.get("completion_proof", "").strip()
        if len(proof) < 8:
            messages.error(request, "Please write a brief summary of what was fixed or diagnosed.")
        else:
            ticket.completion_proof = proof
            ticket.status = "PENDING_VERIFICATION"
            ticket.save()
            messages.success(request, "Completion proof submitted! Awaiting faculty admin verification.")
    return redirect("dashboard")


@login_required
def escalate_ticket(request, ticket_id):
    ticket = get_object_or_404(RepairTicket, id=ticket_id, volunteer=request.user)
    if request.method == "POST" and ticket.status == "IN_PROGRESS":
        note = request.POST.get("escalation_note", "").strip()
        if not note:
            messages.error(request, "Please state why this device requires an authorized service center.")
        else:
            ticket.escalation_note = note
            ticket.status = "ESCALATED_TO_PRO"
            ticket.save()
            messages.info(
                request,
                "Ticket marked as Referred to Pro Service Center and moved to the History archive.",
            )
    return redirect("/?filter=history")


# --- REST API ENDPOINTS FOR TKINTER DESKTOP ADMIN DASHBOARD ---

def api_tickets(request):
    if request.headers.get("X-Admin-Token") != ADMIN_API_TOKEN:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    tickets = RepairTicket.objects.select_related("requester", "volunteer").order_by("-created_at")
    data = []
    for t in tickets:
        note = t.completion_proof if t.completion_proof else (
            f"[PRO ESCALATION] {t.escalation_note}" if t.escalation_note else "Awaiting student proof..."
        )
        data.append({
            "id": t.id,
            "device_model": t.device_model,
            "category": t.get_category_display(),
            "title": t.title,
            "requester": t.requester.username,
            "volunteer": t.volunteer.username if t.volunteer else "Unassigned",
            "appointment_slot": t.appointment_slot,
            "contact_handle": t.contact_handle,
            "status": t.status,
            "status_label": t.get_status_display(),
            "note": note,
        })
    return JsonResponse({"tickets": data})


@csrf_exempt
def api_update_ticket(request, ticket_id):
    if request.headers.get("X-Admin-Token") != ADMIN_API_TOKEN:
        return JsonResponse({"error": "Unauthorized"}, status=401)

    if request.method == "POST":
        ticket = get_object_or_404(RepairTicket, id=ticket_id)
        payload = json.loads(request.body.decode("utf-8"))
        new_status = payload.get("status")

        if new_status == "VERIFIED" and ticket.status != "PENDING_VERIFICATION":
            return JsonResponse(
                {"error": "Verification blocked: Requester must submit completion proof first."},
                status=400,
            )

        if new_status in ["VERIFIED", "FLAGGED", "OPEN"]:
            if new_status == "OPEN":
                ticket.volunteer = None
                ticket.completion_proof = ""
                ticket.escalation_note = ""
            ticket.status = new_status
            ticket.save()
            return JsonResponse({"ok": True, "status": ticket.status})

    return JsonResponse({"error": "Invalid request"}, status=400)
'''

# 6. exchange/urls.py & admin.py
APP_URLS_PY = r'''from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("register/", views.register_view, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="exchange/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="login"), name="logout"),
    path("ticket/<int:ticket_id>/claim/", views.claim_ticket, name="claim_ticket"),
    path("ticket/<int:ticket_id>/proof/", views.submit_proof, name="submit_proof"),
    path("ticket/<int:ticket_id>/escalate/", views.escalate_ticket, name="escalate_ticket"),
    path("api/tickets/", views.api_tickets, name="api_tickets"),
    path("api/tickets/<int:ticket_id>/update/", views.api_update_ticket, name="api_update_ticket"),
]
'''

ADMIN_PY = r'''from django.contrib import admin
from .models import RepairTicket

admin.site.register(RepairTicket)
'''

# 7. HTML Templates
BASE_HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TechBuddy NTC | Campus Peer Hardware & OS Support</title>
    <style>
        :root {
            --navy: #0f294a;
            --navy-light: #1a3c6b;
            --gold: #eab308;
            --gold-bg: #fef9c3;
            --bg: #f1f5f9;
            --card: #ffffff;
            --text: #1e293b;
            --muted: #64748b;
            --border: #e2e8f0;
            --green: #15803d;
            --green-bg: #dcfce7;
            --blue: #1d4ed8;
            --blue-bg: #dbeafe;
            --purple: #6d28d9;
            --purple-bg: #ede9fe;
            --red: #b91c1c;
            --red-bg: #fee2e2;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
            background: var(--bg);
            color: var(--text);
            line-height: 1.5;
        }
        .navbar {
            background: var(--navy);
            color: #fff;
            padding: 14px 28px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 12px;
            box-shadow: 0 2px 8px rgba(15, 41, 74, 0.18);
        }
        .brand-wrap { display: flex; align-items: center; gap: 22px; flex-wrap: wrap; }
        .brand {
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 700;
            font-size: 1.2rem;
            color: #fff;
            text-decoration: none;
        }
        .brand-badge {
            background: var(--gold);
            color: var(--navy);
            padding: 2px 8px;
            border-radius: 6px;
            font-size: 0.75rem;
            font-weight: 800;
            letter-spacing: 0.5px;
        }
        .nav-links { display: flex; gap: 8px; }
        .nav-link {
            color: #cbd5e1;
            text-decoration: none;
            font-size: 0.88rem;
            font-weight: 600;
            padding: 6px 12px;
            border-radius: 6px;
            transition: background 0.15s, color 0.15s;
        }
        .nav-link:hover, .nav-link.active {
            background: rgba(255, 255, 255, 0.14);
            color: #ffffff;
        }
        .nav-right { display: flex; align-items: center; gap: 14px; font-size: 0.9rem; }
        .container { max-width: 1180px; margin: 24px auto; padding: 0 20px; }
        .card {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
            margin-bottom: 18px;
        }
        .btn {
            display: inline-block;
            border: none;
            border-radius: 8px;
            padding: 9px 16px;
            font-weight: 600;
            font-size: 0.88rem;
            cursor: pointer;
            text-decoration: none;
            transition: opacity 0.15s;
        }
        .btn:hover { opacity: 0.92; }
        .btn-primary { background: var(--navy); color: #fff; }
        .btn-gold { background: var(--gold); color: var(--navy); }
        .btn-green { background: var(--green); color: #fff; }
        .btn-outline { background: transparent; border: 1px solid #94a3b8; color: #fff; padding: 6px 12px; }
        .btn-warn { background: #fff7ed; color: #c2410c; border: 1px solid #fdba74; }
        input[type="text"], input[type="password"], select, textarea {
            width: 100%;
            padding: 9px 12px;
            border: 1px solid #cbd5e1;
            border-radius: 8px;
            font-size: 0.9rem;
            margin-top: 4px;
            margin-bottom: 12px;
            font-family: inherit;
        }
        input:focus, select:focus, textarea:focus {
            outline: none;
            border-color: var(--navy);
            box-shadow: 0 0 0 3px rgba(15, 41, 74, 0.1);
        }
        label { font-size: 0.85rem; font-weight: 600; color: #334155; }
        .alert {
            padding: 12px 16px;
            border-radius: 8px;
            margin-bottom: 16px;
            font-size: 0.9rem;
            font-weight: 500;
            background: var(--blue-bg);
            color: var(--blue);
            border: 1px solid #93c5fd;
        }
        .alert-error { background: var(--red-bg); color: var(--red); border-color: #fca5a5; }
        .alert-success { background: var(--green-bg); color: var(--green); border-color: #86efac; }
    </style>
</head>
<body>
    <nav class="navbar">
        <div class="brand-wrap">
            <a href="{% url 'dashboard' %}" class="brand">
                <span>TechBuddy</span>
                <span class="brand-badge">NTC CAMPUS HELP</span>
            </a>
            {% if user.is_authenticated %}
                <div class="nav-links">
                    <a href="{% url 'dashboard' %}?filter=active" class="nav-link {% if active_filter != 'history' %}active{% endif %}">
                        Active Help Board
                    </a>
                    <a href="{% url 'dashboard' %}?filter=history" class="nav-link {% if active_filter == 'history' %}active{% endif %}">
                        History: Solved & Referred ({{ history_total }})
                    </a>
                </div>
            {% endif %}
        </div>
        <div class="nav-right">
            {% if user.is_authenticated %}
                <span>Signed in as <strong>{{ user.username }}</strong></span>
                <form method="post" action="{% url 'logout' %}" style="margin:0;">
                    {% csrf_token %}
                    <button type="submit" class="btn btn-outline">Logout</button>
                </form>
            {% else %}
                <a href="{% url 'login' %}" class="btn btn-outline">Login</a>
                <a href="{% url 'register' %}" class="btn btn-gold">Register</a>
            {% endif %}
        </div>
    </nav>

    <div class="container">
        {% if messages %}
            {% for msg in messages %}
                <div class="alert {% if msg.tags == 'error' %}alert-error{% elif msg.tags == 'success' %}alert-success{% endif %}">
                    {{ msg }}
                </div>
            {% endfor %}
        {% endif %}
        {% block content %}{% endblock %}
    </div>
</body>
</html>
'''

DASHBOARD_HTML = r'''{% extends "exchange/base.html" %}
{% block content %}
<style>
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 14px;
        margin-bottom: 20px;
    }
    .kpi-card {
        background: #fff;
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 16px;
        border-top: 4px solid var(--navy);
    }
    .kpi-num { font-size: 1.65rem; font-weight: 800; color: var(--navy); }
    .kpi-label { font-size: 0.8rem; color: var(--muted); font-weight: 600; text-transform: uppercase; }
    .main-grid {
        display: grid;
        grid-template-columns: 370px 1fr;
        gap: 22px;
        align-items: start;
    }
    @media (max-width: 900px) {
        .kpi-grid { grid-template-columns: repeat(2, 1fr); }
        .main-grid { grid-template-columns: 1fr; }
    }
    .filter-bar {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
        margin-bottom: 16px;
    }
    .filter-pill {
        padding: 7px 14px;
        border-radius: 20px;
        font-size: 0.84rem;
        font-weight: 600;
        text-decoration: none;
        background: #e2e8f0;
        color: #334155;
    }
    .filter-pill.active { background: var(--navy); color: #fff; }
    .ticket-card {
        background: #fff;
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 18px;
        margin-bottom: 14px;
    }
    .ticket-card.history-card {
        background: #fcfcfd;
        border-left: 4px solid var(--purple);
    }
    .ticket-card.history-card.pro-card {
        border-left-color: #ea580c;
    }
    .badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
    }
    .b-open { background: var(--green-bg); color: var(--green); }
    .b-progress { background: var(--blue-bg); color: var(--blue); }
    .b-pending { background: var(--gold-bg); color: #854d0e; }
    .b-verified { background: var(--purple-bg); color: var(--purple); }
    .b-pro { background: #ffedd5; color: #9a3412; }
    .b-flagged { background: var(--red-bg); color: var(--red); }
    .meta-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 10px 12px;
        font-size: 0.85rem;
        margin: 10px 0;
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 8px;
    }
    .pledge-box {
        display: flex;
        align-items: flex-start;
        gap: 8px;
        font-size: 0.84rem;
        background: #f8fafc;
        padding: 10px;
        border-radius: 8px;
        border: 1px solid #e2e8f0;
        margin-bottom: 10px;
        cursor: pointer;
    }
    .pledge-box input { width: auto; margin-top: 3px; }
    .about-list {
        margin: 8px 0 0 0;
        padding-left: 18px;
        font-size: 0.85rem;
        color: #334155;
    }
    .about-list li { margin-bottom: 6px; }
    .history-banner {
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        color: #1e3a8a;
        padding: 12px 16px;
        border-radius: 10px;
        font-size: 0.88rem;
        margin-bottom: 14px;
    }
</style>

<div class="kpi-grid">
    <div class="kpi-card">
        <div class="kpi-num">{{ open_total }}</div>
        <div class="kpi-label">Open Campus Requests</div>
    </div>
    <div class="kpi-card" style="border-top-color: var(--blue);">
        <div class="kpi-num">{{ active_mine }}</div>
        <div class="kpi-label">Your Active Tickets</div>
    </div>
    <div class="kpi-card" style="border-top-color: var(--green);">
        <div class="kpi-num">{{ solved_total }}</div>
        <div class="kpi-label">Solved Peer Assists</div>
    </div>
    <div class="kpi-card" style="border-top-color: #ea580c;">
        <div class="kpi-num">{{ referred_total }}</div>
        <div class="kpi-label">Referred to Pro Center</div>
    </div>
</div>

<div class="main-grid">
    <div>
        <div class="card" style="border-left: 4px solid var(--gold);">
            <h3 style="margin-top:0; color:var(--navy);">About TechBuddy NTC</h3>
            <p style="font-size:0.86rem; color:#334155; margin-bottom:8px;">
                A student-to-student hardware and OS support board open to <strong>all NTC courses</strong>. No technician titles—just students helping classmates troubleshoot everyday laptop and PC issues.
            </p>
            <ul class="about-list">
                <li><strong>Post Any Issue:</strong> Even if you aren't sure what's wrong, post your device and symptoms.</li>
                <li><strong>Voluntary Help:</strong> Message the student first to confirm your schedule before claiming.</li>
            </ul>
        </div>

        <div class="card">
            <h3 style="margin-top:0; color:var(--navy);">Request Device Assistance</h3>
            <form method="post">
                {% csrf_token %}
                <input type="hidden" name="form_action" value="create_ticket">

                <label>Device Model & OS</label>
                <input type="text" name="device_model" placeholder="e.g., Asus VivoBook 15 (Windows 11)" required>

                <label>Issue Category</label>
                <select name="category">
                    {% for code, label in category_choices %}
                        <option value="{{ code }}">{{ label }}</option>
                    {% endfor %}
                </select>

                <label>Short Issue Summary</label>
                <input type="text" name="title" placeholder="e.g., Laptop keeps freezing or won't connect to Wi-Fi" required>

                <label>Symptoms & Details</label>
                <textarea name="description" rows="2" placeholder="Describe what happens, any error messages, or when it started..."></textarea>

                <label>Preferred Meetup Date, Time & Campus Spot</label>
                <input type="text" name="appointment_slot" placeholder="e.g., Dec 2, 1:30 PM - NTC Library 1F" required>

                <label>Social Media Link or NTC Email (For Direct Contact)</label>
                <input type="text" name="contact_handle" placeholder="e.g., m.me/juan.ntc or juan@ntc.edu.ph" required>

                <label class="pledge-box">
                    <input type="checkbox" name="backup_pledge" required>
                    <span><strong>TANGLAW Safety Pledge:</strong> I backed up my important school files before letting anyone inspect my device.</span>
                </label>

                <button type="submit" class="btn btn-primary" style="width:100%; margin-top:4px;">Post Hardware Help Request</button>
            </form>
        </div>
    </div>

    <div>
        <div class="filter-bar">
            <a href="?filter=active" class="filter-pill {% if active_filter == 'active' %}active{% endif %}">Active Help Board</a>
            <a href="?filter=open" class="filter-pill {% if active_filter == 'open' %}active{% endif %}">Open Only ({{ open_total }})</a>
            <a href="?filter=mine" class="filter-pill {% if active_filter == 'mine' %}active{% endif %}">My Active Tickets ({{ active_mine }})</a>
            <a href="?filter=history" class="filter-pill {% if active_filter == 'history' %}active{% endif %}">History: Solved & Referred ({{ history_total }})</a>
        </div>

        {% if active_filter == 'history' %}
            <div class="history-banner">
                <strong>Completed & Referred Archive:</strong> Tickets listed here have already been resolved by peer volunteers or referred to an authorized service center, keeping the main board focused on open requests.
            </div>
        {% endif %}

        {% for t in tickets %}
            <div class="ticket-card {% if t.status == 'VERIFIED' or t.status == 'ESCALATED_TO_PRO' %}history-card {% if t.status == 'ESCALATED_TO_PRO' %}pro-card{% endif %}{% endif %}">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
                    <span class="badge {% if t.status == 'OPEN' %}b-open{% elif t.status == 'IN_PROGRESS' %}b-progress{% elif t.status == 'PENDING_VERIFICATION' %}b-pending{% elif t.status == 'VERIFIED' %}b-verified{% elif t.status == 'ESCALATED_TO_PRO' %}b-pro{% else %}b-flagged{% endif %}">
                        {{ t.get_status_display }}
                    </span>
                    <span style="font-size:0.8rem; color:var(--muted);">Ticket #{{ t.id }} • {{ t.get_category_display }}</span>
                </div>

                <h3 style="margin:10px 0 4px 0; color:var(--navy);">{{ t.device_model }} — {{ t.title }}</h3>
                <p style="margin:0; font-size:0.9rem; color:#334155;">{{ t.description }}</p>

                <div class="meta-box">
                    <div><strong>Posted by:</strong> {{ t.requester.username }}</div>
                    <div><strong>Peer Volunteer:</strong> {% if t.volunteer %}{{ t.volunteer.username }}{% else %}<em>Waiting for a classmate</em>{% endif %}</div>
                    <div><strong>Meetup Slot:</strong> {{ t.appointment_slot }}</div>
                    <div><strong>Direct Contact:</strong> <span style="color:var(--blue); font-weight:600;">{{ t.contact_handle }}</span></div>
                </div>

                {% if t.status == "OPEN" and t.requester != user %}
                    <form method="post" action="{% url 'claim_ticket' t.id %}" style="margin-top:8px;">
                        {% csrf_token %}
                        <button type="submit" class="btn btn-green">Volunteer to Help (After Confirming Schedule)</button>
                    </form>
                {% endif %}

                {% if t.status == "IN_PROGRESS" and t.requester == user %}
                    <form method="post" action="{% url 'submit_proof' t.id %}" style="margin-top:10px; background:#f8fafc; padding:12px; border-radius:8px; border:1px solid #cbd5e1;">
                        {% csrf_token %}
                        <label>Session Done? Submit What Was Fixed (Required to Move to History):</label>
                        <input type="text" name="completion_proof" placeholder="e.g., Cleaned laptop fan & updated driver; overheating fixed" required>
                        <button type="submit" class="btn btn-primary">Confirm Repair Done & Submit Proof</button>
                    </form>
                {% endif %}

                {% if t.status == "IN_PROGRESS" and t.volunteer == user %}
                    <details style="margin-top:10px;">
                        <summary style="cursor:pointer; font-size:0.84rem; color:#c2410c; font-weight:600;">
                            Too difficult or risky for student repair? Refer to Pro Service Center
                        </summary>
                        <form method="post" action="{% url 'escalate_ticket' t.id %}" style="margin-top:8px;">
                            {% csrf_token %}
                            <input type="text" name="escalation_note" placeholder="e.g., Suspected motherboard hardware fault; advised authorized service center" required>
                            <button type="submit" class="btn btn-warn">Refer to Pro & Move to History</button>
                        </form>
                    </details>
                {% endif %}

                {% if t.completion_proof %}
                    <div style="margin-top:8px; font-size:0.85rem; color:var(--green); background:var(--green-bg); padding:8px 12px; border-radius:6px;">
                        <strong>Solution Summary:</strong> "{{ t.completion_proof }}"
                    </div>
                {% endif %}

                {% if t.escalation_note %}
                    <div style="margin-top:8px; font-size:0.85rem; color:#9a3412; background:#ffedd5; padding:8px 12px; border-radius:6px;">
                        <strong>Pro Service Center Referral Note:</strong> {{ t.escalation_note }}
                    </div>
                {% endif %}
            </div>
        {% empty %}
            <div class="card" style="text-align:center; color:var(--muted); padding:36px;">
                {% if active_filter == 'history' %}
                    No solved or referred tickets in the history archive yet.
                {% else %}
                    No active hardware requests right now. Need help with your laptop or PC? Post a request on the left!
                {% endif %}
            </div>
        {% endfor %}
    </div>
</div>
{% endblock %}
'''

LOGIN_HTML = r'''{% extends "exchange/base.html" %}
{% block content %}
<div class="card" style="max-width:420px; margin:40px auto;">
    <h2 style="margin-top:0; color:var(--navy);">Student Sign In</h2>
    <p style="font-size:0.88rem; color:var(--muted);">Sign in to access the NTC Campus Hardware & OS Peer Support Board.</p>
    <form method="post">
        {% csrf_token %}
        {{ form.as_p }}
        <button type="submit" class="btn btn-primary" style="width:100%;">Login to TechBuddy</button>
    </form>
    <p style="font-size:0.85rem; text-align:center; margin-top:14px;">
        Don't have an account yet? <a href="{% url 'register' %}">Register here</a>
    </p>
</div>
{% endblock %}
'''

REGISTER_HTML = r'''{% extends "exchange/base.html" %}
{% block content %}
<div class="card" style="max-width:440px; margin:40px auto;">
    <h2 style="margin-top:0; color:var(--navy);">Create Student Account</h2>
    <p style="font-size:0.88rem; color:var(--muted);">Open to all NTC students across all courses. You will be asked to sign in after registering.</p>
    <form method="post">
        {% csrf_token %}
        {{ form.as_p }}
        <button type="submit" class="btn btn-gold" style="width:100%;">Create Account</button>
    </form>
    <p style="font-size:0.85rem; text-align:center; margin-top:14px;">
        Already have an account? <a href="{% url 'login' %}">Sign in</a>
    </p>
</div>
{% endblock %}
'''

# 8. admin_dashboard.py (Tkinter Desktop Admin Dashboard)
ADMIN_DASHBOARD_PY = r'''import csv
import json
import urllib.request
import urllib.error
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

API_BASE = "http://127.0.0.1:8000/api"
API_TOKEN = "NTC-TANGLAW-2026"


class TechBuddyAdminApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TechBuddy NTC — Faculty & Lab Administrative Dashboard")
        self.root.geometry("1120x680")
        self.root.configure(bg="#f1f5f9")
        self.all_tickets = []

        self._setup_styles()
        self._build_ui()
        self.sync_tickets()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=28, background="#ffffff", fieldbackground="#ffffff")
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#0f294a", foreground="#ffffff")
        style.map("Treeview", background=[("selected", "#dbeafe")], foreground=[("selected", "#0f294a")])

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#0f294a", pady=12, padx=20)
        header.pack(fill="x")

        tk.Label(
            header,
            text="TechBuddy NTC  |  Campus Hardware Support Admin Center",
            font=("Segoe UI", 13, "bold"),
            bg="#0f294a",
            fg="#ffffff",
        ).pack(side="left")

        self.conn_var = tk.StringVar(value="Connecting...")
        tk.Label(
            header,
            textvariable=self.conn_var,
            font=("Segoe UI", 9, "bold"),
            bg="#eab308",
            fg="#0f294a",
            padx=10,
            pady=3,
        ).pack(side="right")

        kpi_frame = tk.Frame(self.root, bg="#f1f5f9", padx=20, pady=12)
        kpi_frame.pack(fill="x")

        self.kpi_total = tk.StringVar(value="0")
        self.kpi_pending = tk.StringVar(value="0")
        self.kpi_verified = tk.StringVar(value="0")
        self.kpi_pro = tk.StringVar(value="0")

        cards = [
            ("TOTAL TICKETS", self.kpi_total, "#0f294a"),
            ("AWAITING VERIFICATION", self.kpi_pending, "#d97706"),
            ("VERIFIED & SOLVED", self.kpi_verified, "#15803d"),
            ("REFERRED TO PRO CENTER", self.kpi_pro, "#c2410c"),
        ]
        for title, var, color in cards:
            card = tk.Frame(kpi_frame, bg="#ffffff", highlightbackground="#cbd5e1", highlightthickness=1, padx=14, pady=10)
            card.pack(side="left", expand=True, fill="x", padx=5)
            tk.Label(card, textvariable=var, font=("Segoe UI", 18, "bold"), bg="#ffffff", fg=color).pack(anchor="w")
            tk.Label(card, text=title, font=("Segoe UI", 8, "bold"), bg="#ffffff", fg="#64748b").pack(anchor="w")

        toolbar = tk.Frame(self.root, bg="#f1f5f9", padx=20, pady=4)
        toolbar.pack(fill="x")

        tk.Label(toolbar, text="Search:", font=("Segoe UI", 9, "bold"), bg="#f1f5f9", fg="#334155").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.apply_filters())
        tk.Entry(toolbar, textvariable=self.search_var, width=28, font=("Segoe UI", 9)).pack(side="left", padx=(6, 16))

        tk.Label(toolbar, text="Status:", font=("Segoe UI", 9, "bold"), bg="#f1f5f9", fg="#334155").pack(side="left")
        self.status_filter_var = tk.StringVar(value="ALL")
        status_box = ttk.Combobox(
            toolbar,
            textvariable=self.status_filter_var,
            values=["ALL", "OPEN", "IN_PROGRESS", "PENDING_VERIFICATION", "VERIFIED", "ESCALATED_TO_PRO", "FLAGGED"],
            state="readonly",
            width=22,
        )
        status_box.pack(side="left", padx=6)
        status_box.bind("<<ComboboxSelected>>", lambda e: self.apply_filters())

        tk.Button(
            toolbar, text="Sync with Django Server", command=self.sync_tickets,
            bg="#0f294a", fg="#ffffff", font=("Segoe UI", 9, "bold"), padx=12, pady=4, relief="flat", cursor="hand2"
        ).pack(side="right")

        table_frame = tk.Frame(self.root, bg="#f1f5f9", padx=20, pady=8)
        table_frame.pack(fill="both", expand=True)

        cols = ("id", "device", "title", "requester", "volunteer", "status", "note")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")

        headings = [
            ("id", "ID", 45),
            ("device", "Device Model", 165),
            ("title", "Hardware / OS Issue", 190),
            ("requester", "Requester", 95),
            ("volunteer", "Volunteer", 95),
            ("status", "Status", 145),
            ("note", "Resolution Proof / Referral Note", 290),
        ]
        for col_id, text, width in headings:
            self.tree.heading(col_id, text=text)
            self.tree.column(col_id, width=width, anchor="w")

        self.tree.tag_configure("oddrow", background="#f8fafc")
        self.tree.tag_configure("evenrow", background="#ffffff")
        self.tree.bind("<<TreeviewSelect>>", self.on_select_row)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        bottom = tk.Frame(self.root, bg="#ffffff", highlightbackground="#cbd5e1", highlightthickness=1, padx=20, pady=12)
        bottom.pack(fill="x", padx=20, pady=(4, 16))

        self.detail_var = tk.StringVar(value="Select a ticket above to inspect meetup details, contact handle, and student proof.")
        tk.Label(
            bottom, textvariable=self.detail_var, font=("Segoe UI", 9), bg="#ffffff", fg="#1e293b", justify="left", wraplength=1040
        ).pack(anchor="w", pady=(0, 10))

        btn_row = tk.Frame(bottom, bg="#ffffff")
        btn_row.pack(fill="x")

        tk.Button(
            btn_row, text="Verify & Approve Assist", command=lambda: self.update_status("VERIFIED"),
            bg="#15803d", fg="#ffffff", font=("Segoe UI", 9, "bold"), padx=14, pady=6, relief="flat", cursor="hand2"
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            btn_row, text="Flag for Review", command=lambda: self.update_status("FLAGGED"),
            bg="#b91c1c", fg="#ffffff", font=("Segoe UI", 9, "bold"), padx=14, pady=6, relief="flat", cursor="hand2"
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            btn_row, text="Reopen Ticket", command=lambda: self.update_status("OPEN"),
            bg="#475569", fg="#ffffff", font=("Segoe UI", 9, "bold"), padx=14, pady=6, relief="flat", cursor="hand2"
        ).pack(side="left")

        tk.Button(
            btn_row, text="Export CSV Audit Report", command=self.export_csv,
            bg="#eab308", fg="#0f294a", font=("Segoe UI", 9, "bold"), padx=14, pady=6, relief="flat", cursor="hand2"
        ).pack(side="right")

    def sync_tickets(self):
        req = urllib.request.Request(f"{API_BASE}/tickets/", headers={"X-Admin-Token": API_TOKEN})
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
                self.all_tickets = payload.get("tickets", [])
                self.conn_var.set(f"Connected  |  Total Tickets: {len(self.all_tickets)}")
                self._update_kpis()
                self.apply_filters()
        except Exception as exc:
            self.conn_var.set("Server Offline")
            messagebox.showerror("Connection Error", f"Could not reach Django server at {API_BASE}.\n\nDetails: {exc}")

    def _update_kpis(self):
        self.kpi_total.set(str(len(self.all_tickets)))
        self.kpi_pending.set(str(sum(1 for t in self.all_tickets if t["status"] == "PENDING_VERIFICATION")))
        self.kpi_verified.set(str(sum(1 for t in self.all_tickets if t["status"] == "VERIFIED")))
        self.kpi_pro.set(str(sum(1 for t in self.all_tickets if t["status"] == "ESCALATED_TO_PRO")))

    def apply_filters(self):
        query = self.search_var.get().strip().lower()
        status_filter = self.status_filter_var.get()

        for row in self.tree.get_children():
            self.tree.delete(row)

        idx = 0
        for t in self.all_tickets:
            if status_filter != "ALL" and t["status"] != status_filter:
                continue
            searchable = f"{t['device_model']} {t['title']} {t['requester']} {t['volunteer']}".lower()
            if query and query not in searchable:
                continue

            tag = "evenrow" if idx % 2 == 0 else "oddrow"
            self.tree.insert(
                "", "end", iid=str(t["id"]), tags=(tag,),
                values=(t["id"], t["device_model"], t["title"], t["requester"], t["volunteer"], t["status"], t["note"])
            )
            idx += 1

    def on_select_row(self, _event):
        selected = self.tree.selection()
        if not selected:
            return
        tid = int(selected[0])
        ticket = next((t for t in self.all_tickets if t["id"] == tid), None)
        if ticket:
            self.detail_var.set(
                f"Ticket #{ticket['id']}  |  Device: {ticket['device_model']}  |  Meetup: {ticket['appointment_slot']}  |  "
                f"Contact: {ticket['contact_handle']}\nProof / Note: {ticket['note']}"
            )

    def update_status(self, new_status):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Ticket Selected", "Please click a ticket row in the table first.")
            return

        tid = selected[0]
        body = json.dumps({"status": new_status}).encode("utf-8")
        req = urllib.request.Request(
            f"{API_BASE}/tickets/{tid}/update/",
            data=body,
            headers={"Content-Type": "application/json", "X-Admin-Token": API_TOKEN},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                if resp.status == 200:
                    self.sync_tickets()
                    messagebox.showinfo("Updated", f"Ticket #{tid} updated to {new_status}.")
        except urllib.error.HTTPError as err:
            err_data = json.loads(err.read().decode("utf-8"))
            messagebox.showwarning("Verification Guardrail", err_data.get("error", "Action blocked."))
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def export_csv(self):
        if not self.all_tickets:
            messagebox.showinfo("No Data", "No tickets available to export.")
            return
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="TechBuddy_NTC_Audit_Report.csv",
        )
        if filepath:
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Device", "Category", "Issue", "Requester", "Volunteer", "Schedule", "Contact", "Status", "Proof/Note"])
                for t in self.all_tickets:
                    writer.writerow([
                        t["id"], t["device_model"], t["category"], t["title"], t["requester"],
                        t["volunteer"], t["appointment_slot"], t["contact_handle"], t["status"], t["note"]
                    ])
            messagebox.showinfo("Export Complete", f"Audit report saved to:\n{filepath}")


if __name__ == "__main__":
    root = tk.Tk()
    app = TechBuddyAdminApp(root)
    root.mainloop()
'''


def main():
    files = {
        "manage.py": MANAGE_PY,
        "techbuddy_core/__init__.py": "",
        "techbuddy_core/settings.py": SETTINGS_PY,
        "techbuddy_core/urls.py": PROJECT_URLS_PY,
        "techbuddy_core/wsgi.py": WSGI_PY,
        "exchange/__init__.py": "",
        "exchange/models.py": MODELS_PY,
        "exchange/views.py": VIEWS_PY,
        "exchange/urls.py": APP_URLS_PY,
        "exchange/admin.py": ADMIN_PY,
        "exchange/templates/exchange/base.html": BASE_HTML,
        "exchange/templates/exchange/dashboard.html": DASHBOARD_HTML,
        "exchange/templates/exchange/login.html": LOGIN_HTML,
        "exchange/templates/exchange/register.html": REGISTER_HTML,
        "admin_dashboard.py": ADMIN_DASHBOARD_PY,
    }
    for path, content in files.items():
        write_file(path, content)
    print("TechBuddy NTC project built successfully!")


if __name__ == "__main__":
    main()