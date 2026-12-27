# Abid Ali Mobile Shop Management System

A complete desktop management system for a mobile phone shop, built for **Abid Ali** (Roll No. BSAIM-A-25-20, BS Artificial Intelligence, 3rd Semester Section A, University of Layyah). It manages IMEI-based phone inventory, accessories, purchases and suppliers, sales (POS), customers, repairs, warranty, installments (qist), expenses, reports, users and roles, and backup/restore — in one offline application.

## Demo

Watch the demo video on [LinkedIn](https://www.linkedin.com/feed/update/urn:li:activity:7542994014040580096/), or download [`Mobile-Shop-Demo.mp4`](https://raw.githubusercontent.com/Abidkhanbriyal44/data-structure/main/Mobile-Shop-Demo.mp4) and play it on your phone/PC. (The GitHub mobile app shows MP4 files as code text; the file itself is a normal video.)

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Modules](#modules)
- [Technology](#technology)
- [Installation](#installation)
- [How to Run](#how-to-run)
- [First Run](#first-run)
- [How to Use](#how-to-use)
- [Project Structure](#project-structure)
- [Documents](#documents)
- [Design](#design)
- [Testing](#testing)
- [Security](#security)
- [Limitations](#limitations)
- [Future Work](#future-work)
- [Author](#author)

## Overview

Mobile shops in Pakistan handle phones by IMEI, sell on cash and installments, repair customer devices, and track supplier balances — usually in registers. This system digitises that workflow: every phone is tracked by its 15-digit IMEI from purchase to sale, every qist payment is recorded against a schedule, and daily profit is calculated automatically. It works fully offline on a single Windows PC.

## Features

- IMEI phone inventory with duplicate and double-sale protection
- Accessories stock by quantity with low-stock alerts
- Purchase entry with supplier ledger and balances
- Sales POS: Cash, EasyPaisa, JazzCash, Bank, Card and Mixed payments
- Customer records with duplicate-phone protection and purchase history
- Repair job flow: Received → In Progress → Ready → Delivered
- Warranty check by IMEI and warranty claims
- Installment (qist) plans with schedule, due dates and payment recording
- Expenses and cash book
- Profit and loss reports with CSV export
- Users and roles: Admin, Manager, Salesman, Technician, Accountant
- Global search across phones, customers and invoices
- Backup and restore of the complete database
- Audit log of important actions
- Premium dark interface matching the Figma design

## Modules

| Module | Purpose |
|---|---|
| Dashboard | Sales, profit, stock and repair KPIs, chart, alerts |
| Inventory | Phones by IMEI and accessories by quantity |
| Sales POS | Billing, payment methods, invoice, returns |
| Customers | Customer records and history |
| Repairs | Repair jobs, status, charges, delivery |
| Installments | Qist plans, schedules, payments, overdue list |
| Reports | Daily/monthly sales, profit and loss, CSV export |
| Settings | Users, roles, shop details, backup/restore |

## Technology

| Layer | Technology |
|---|---|
| Language | Python 3 |
| Interface | Tkinter (desktop GUI) |
| Database | SQLite |
| Testing | Pytest |
| Design | Figma |
| Platform | Windows |

## Installation

1. Download `Mobile-Shop-System-Abid-Ali.zip`.
2. Unzip it to any folder, for example `D:\MobileShop`.
3. Make sure Python 3 is installed on the PC (from python.org, tick "Add Python to PATH").

No internet connection and no extra packages are required.

## How to Run

Open the unzipped `Mobile_Shop_System` folder and double-click:

```text
RUN-Mobile-Shop.bat
```

## First Run

1. The first-run screen asks to create the Admin account.
2. Enter name **Abid Ali** and choose your own password.
3. There is no default password. Keep the password safe; it cannot be recovered from the app.

Sample fictional data is included so every screen can be explored immediately.

## How to Use

- **Sell a phone:** Sales POS → type or scan the IMEI → add accessories if needed → choose payment method (for example EasyPaisa) → Complete Sale → invoice is generated and stock updates automatically.
- **Add stock:** Inventory → Add Phone → enter brand, model, IMEI, purchase and sale price.
- **Record a qist:** Installments → select plan → Record Payment → enter amount received.
- **Repair job:** Repairs → New Job → customer, device, fault, estimated charges → update status until Delivered.
- **Backup:** Settings → Backup → the complete database is saved to a file. Restore replaces data only after validation.

## Project Structure

```text
Mobile_Shop_System/
├── main.py                 Application entry point
├── gui/                    Screens and interface
├── services/               Business logic
├── models/                 Data models
├── data/                   SQLite database and sample data
├── assets/                 Logo, icons and branding
├── tests/                  Pytest test suite
├── README.md               This file
└── RUN-Mobile-Shop.bat     Windows launcher
```

## Documents

| File | Description |
|---|---|
| `Mobile-Shop-Management-System-SRS.pdf` | Software Requirements Specification, 28 pages, 86 functional requirements |
| `Abid-Ali-Mobile-Shop-Report.pdf` | Project report, 24 pages, screen screenshots and module explanations |
| `Mobile-Shop-System-Abid-Ali.zip` | Complete software, Abid Ali edition |
| `Mobile-Shop-Abid-Ali-2min-Demo.mp4` | Two-minute demo video of all screens |

All documents follow standard format: A4, 1-inch margins, Times New Roman 12pt, 1.5 line spacing, numbered headings, each section on a new page, and a table of contents whose headings match the document exactly.

## Design

- UI design (8 screens): https://www.figma.com/design/B2eIj4leEkJmG8WxiBNW6V
- Report cover page: https://www.figma.com/design/mKLDtM1hSAI3CNN1t6G7Gx
- Design system: dark navy background, teal primary colour, status colours, sidebar navigation, KPI cards, styled tables
- Logo: AA monogram inside a phone outline, with app icon, favicon and PNG sizes from 16 to 1024 px in `assets/`

## Testing

- **50/50 pytest tests passed**, including adversarial attack tests
- Verified cases: double-sale of the same IMEI, duplicate IMEI, accessory overselling, qist overpayment, discount greater than bill, negative quantity, SQL injection stored as data, wrong login, role permission checks, backup and restore
- Fresh-unzip verification passed; all screens smoke-tested

## Security

- Passwords are hashed with PBKDF2; no default password exists
- Role-based access: each role sees only its permitted modules
- All database queries are parameterised
- Backup restore validates the file before replacing live data
- Audit log records important actions with user and time

## Limitations

- Single-PC application; no multi-branch or cloud synchronisation
- Invoice printing uses an HTML invoice; direct thermal-printer driver is not integrated
- Barcode scanner works as keyboard input; hardware testing is pending
- Windows double-click launch is the final user-side test

## Future Work

- Urdu language toggle
- SMS/WhatsApp qist reminders
- Direct thermal and A4 printer integration
- Multi-user network mode for branches
- Online backup

## Author

**Abid Ali**
Roll No. BSAIM-A-25-20
BS Artificial Intelligence, 3rd Semester, Section A
Department of Artificial Intelligence, University of Layyah
Submitted to: Sir Arshad
