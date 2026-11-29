TechBuddy NTC — Campus Peer Hardware & OS Support System

Institution: National Teachers College (NTC)

Course: NTC_PC15 – Python Programming 2 w/ Lab

Architecture: Full-Stack Web Portal (Django) + Desktop Administrative Dashboard (Tkinter)

System Description

TechBuddy NTC is an inclusive, campus-wide peer-to-peer IT and hardware support system designed for all National Teachers College (NTC) students across every program and year level. Rather than requiring formal technician titles, the platform empowers everyday students to help classmates troubleshoot common laptop and PC problems—such as Windows Blue Screen of Death (BSOD) crashes, laptop overheating, slow performance, and Wi-Fi or driver issues—while keeping an organized archive of resolved cases.

The system integrates two synchronized Python applications backed by a single SQLite database:

Student Web Portal (Django): A responsive web dashboard where students register accounts, post hardware/OS help requests with their preferred campus meetup schedule and social media/email contact handle, coordinate directly with peer volunteers, submit post-session completion summaries, and view a dedicated History archive of solved and referred tickets.

Administrative Desktop Dashboard (Tkinter): A standalone desktop client built with Python tkinter and ttk.Treeview that connects to the Django backend via a token-secured REST API (/api/tickets/). Faculty or lab administrators can monitor live campus requests, inspect student resolution notes, verify completed peer assists, flag tickets for review, and export CSV audit reports.

Core Features

Open-to-All Student Support Board: Accessible to any NTC student, including an "Unknown / Not Sure What's Wrong (Needs Diagnosis)" category for beginners who only know their device symptoms.

Direct Peer Coordination & Voluntary Claiming: Displays each requester's preferred campus meetup slot and direct contact link (Messenger / NTC Email) so volunteers can message and confirm schedules before claiming a ticket.

TANGLAW Data Safety Pledge: Requires students to confirm they have backed up important academic files before letting anyone inspect their device.

Pro Service Center Escalation: Allows student volunteers to safely refer risky or complex hardware faults to an authorized service center, automatically moving the ticket to the History archive.

Clean Active Board vs. History Archive: Separates active requests from Verified & Solved and Referred to Pro Center tickets so the main help board stays clutter-free.

3-Step Verification Guardrail: Prevents administrators from marking a ticket as Verified & Solved until the device owner submits written proof of what was fixed.

Step-by-Step Setup & Running Instructions

Follow these steps on your Windows, macOS, or Linux laptop to run the complete system:

1. Clone the Repository

Open your terminal (Command Prompt, PowerShell, or VS Code Terminal) and run:

git clone https://github.com/Zaxhia/TechBuddy-NTC.git
cd TechBuddy-NTC


2. Install Django

Make sure Python 3 is installed, then install Django:

pip install django


3. Initialize Your Local Database

Create and apply the database migrations on your machine:

python manage.py makemigrations exchange
python manage.py migrate


(Note: Because each user sets up their own local db.sqlite3 database, you will register your own student accounts and create fresh test tickets when you run the app.)

4. Start the Django Web Portal (Terminal 1)

Run the local development server:

python manage.py runserver


Keep Terminal 1 running.

Open your web browser and go to: http://127.0.0.1:8000/

Click Register to create a student account, then sign in to post or volunteer for hardware support tickets.

5. Launch the Tkinter Admin Dashboard (Terminal 2)

Open a second terminal inside the TechBuddy-NTC folder (while Terminal 1 is still running) and execute:

python admin_dashboard.py


The TechBuddy NTC Admin Center desktop window will open and sync automatically with your Django server.

You can filter tickets, inspect student completion proof, click Verify & Approve Assist, or click Export CSV Audit Report.
