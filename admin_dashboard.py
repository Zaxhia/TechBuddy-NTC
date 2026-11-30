import csv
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
