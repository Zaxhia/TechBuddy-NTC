import json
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
