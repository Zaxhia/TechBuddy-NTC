TechBuddy NTC — Campus Peer Hardware & OS Support System

Institution: National Teachers College (NTC)

Course: NTC_PC15 – Python Programming 2 w/ Lab

Architecture: Full-Stack Web Portal (Django) + Administrative Desktop Client (Tkinter)

Project Overview & Rationale

In a modern university environment, personal laptops and desktop computers are essential tools for coursework, research, and laboratory exercises. However, everyday hardware and operating system issues—such as Windows Blue Screen of Death (BSOD) crashes, thermal overheating, sluggish storage performance, and network or driver failures—frequently disrupt students' academic productivity. Commercial repair shops are often expensive and pose privacy risks for personal school files, while students who need simple troubleshooting guidance may not even know what is wrong with their device.

TechBuddy NTC addresses this gap by establishing an inclusive, campus-wide peer-to-peer IT and hardware support system designed for all National Teachers College (NTC) students across every degree program and year level. Rather than restricting assistance to formal technician titles, the platform encourages everyday students to collaborate, diagnose common computer problems, and help classmates safely on campus while maintaining a clean, verifiable record of resolved cases.

System Architecture

The platform integrates two synchronized Python applications connected to a centralized SQLite database:

Student Web Portal (Django Framework):

A responsive, browser-based support board built using Django's Model-View-Template (MVT) architecture. Students register personal accounts, submit hardware or OS assistance requests—complete with an "Unknown / Not Sure What's Wrong" diagnostic category, preferred campus meetup schedule, and direct contact link (Messenger / NTC Email)—coordinate schedules with peer volunteers, submit written post-session summaries, and browse a dedicated History archive of solved and referred tickets.

Administrative Desktop Dashboard (Python Tkinter):

A standalone desktop client built with tkinter and ttk.Treeview that communicates with the Django server over a token-authenticated REST API (/api/tickets/). Faculty or laboratory administrators can monitor live campus requests, inspect student resolution notes, verify completed peer assists, flag tickets for review, and export CSV audit reports.

Key Features & Academic Safeguards

Open-to-All Peer Collaboration: Designed for every NTC student regardless of course, empowering classmates to voluntarily step in and assist after confirming availability via direct social media or email contact.

TANGLAW Data Safety Pledge: Embeds digital stewardship directly into the workflow by requiring device owners to affirm they have backed up important academic files prior to any peer inspection.

Pro Service Center Escalation: Enables student volunteers to safely refer complex or high-risk hardware faults to an authorized service center, automatically archiving the ticket in History.

Active Board vs. History Archive: Separates ongoing support requests from Verified & Solved and Referred to Pro Center cases so the active help board remains focused and clutter-free.

3-Step Verification Guardrail: Enforces accountability by blocking administrators from marking a ticket as Verified & Solved until the device owner submits written proof describing what was fixed.

Installation & Setup Guide

Follow the steps below to clone, configure, and run TechBuddy NTC on your Windows, macOS, or Linux machine.

Step 1: Clone the Repository

Open your terminal (Command Prompt, PowerShell, or VS Code Terminal) and clone this repository:

git clone https://github.com/Zaxhia/TechBuddy-NTC.git
cd TechBuddy-NTC


Step 2: Install Django

Ensure Python 3 is installed on your system, then install the Django web framework:

pip install django


Step 3: Initialize the Local Database

Generate and apply the database schema migrations on your local machine:

python manage.py makemigrations exchange
python manage.py migrate


(Note: Each installation starts with a fresh local db.sqlite3 database. Once running, register your own student account(s) to create and test live support tickets.)

Step 4: Launch the Student Web Portal (Terminal 1)

Start the Django development server:

python manage.py runserver


Keep Terminal 1 running, open your web browser, and navigate to http://127.0.0.1:8000/. Register a student account and sign in to post or volunteer for hardware support requests.

Step 5: Launch the Tkinter Admin Dashboard (Terminal 2)

Open a second terminal inside the TechBuddy-NTC folder (while Terminal 1 remains active) and run:

python admin_dashboard.py


The TechBuddy NTC Admin Center desktop window will launch and automatically synchronize with your local Django server, allowing you to inspect tickets, verify completed assists, and export CSV audit reports.
