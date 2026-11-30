from django.urls import path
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
