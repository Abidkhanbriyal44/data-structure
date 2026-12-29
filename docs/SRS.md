# Abid Ali Mobile Shop — Mobile Shop Management System SRS v1.0

Prepared for: **Abid Ali** (Shop Owner), Abid Ali Mobile Shop, Layyah, Pakistan
Date: 26 December 2026 | Prepared by: Imtiaz Ahmad

## 3.1 User Management, Login and Roles

- **REQ-001:** The system must allow the owner/admin to create user accounts with name, username, password, phone and role (Admin, Manager, Salesman, Technician, Accountant).
- **REQ-002:** The system must authenticate users with username and password and reject invalid credentials with a clear message.
- **REQ-003:** Passwords must be stored hashed, never in plain text.
- **REQ-004:** The system must enforce role-based permissions: only Admin can manage users, delete records and view profit reports; Salesman can sell and view stock; Technician can manage repairs; Accountant can view financial reports.
- **REQ-005:** The system must allow Admin to activate, deactivate and reset the password of any user account.
- **REQ-006:** The system must automatically lock/log out a session after a configurable period of inactivity.
- **REQ-007:** The system must record login/logout activity with user, date and time in an audit log.
- **REQ-008:** The system must prevent a deactivated user from logging in.

## 3.2 Dashboard

- **REQ-009:** The dashboard must show today's sales total, today's profit, total phones in stock, low-stock items and pending repairs.
- **REQ-010:** The dashboard must show installment dues due today/overdue and warranty claims pending.
- **REQ-011:** The dashboard must show top-selling brands/models of the current month in a chart.
- **REQ-012:** The dashboard must show recent sales, recent purchases and recent repair jobs in summary lists.
- **REQ-013:** Dashboard figures must respect the logged-in user's role permissions (profit hidden from Salesman).

## 3.3 Mobile Phone Inventory (IMEI-Based)

- **REQ-014:** The system must register each phone with brand, model, variant (RAM/storage), colour, condition (New/Used), IMEI-1, IMEI-2 (if dual SIM), purchase price, sale price and supplier.
- **REQ-015:** The system must reject a duplicate IMEI anywhere in the system.
- **REQ-016:** The system must validate IMEI format (15 digits) and warn on invalid entry.
- **REQ-017:** Each phone must have a status: In Stock, Sold, Reserved, In Repair, Returned, Damaged.
- **REQ-018:** The system must search phones by IMEI, brand, model, colour, price range and status.
- **REQ-019:** The system must show stock count grouped by brand and model with total stock value at purchase and sale price.
- **REQ-020:** The system must warn when stock of a model falls below a configurable low-stock threshold.
- **REQ-021:** The system must support barcode/IMEI scanning input from a USB scanner as keyboard input.
- **REQ-022:** The system must record stock-in and stock-out history for every IMEI with date, user and reason.
- **REQ-023:** The system must allow price change of a model with old/new price history.

## 3.4 Accessories Inventory

- **REQ-024:** The system must register accessories (charger, cable, cover, protector, earbuds, etc.) with name, category, brand, compatible model, quantity, purchase price and sale price.
- **REQ-025:** Accessories must be quantity-based (no IMEI) with automatic quantity increase on purchase and decrease on sale.
- **REQ-026:** The system must prevent selling an accessory beyond available quantity.
- **REQ-027:** The system must show low-stock and out-of-stock accessory alerts.
- **REQ-028:** The system must search accessories by name, category, brand and compatible model.

## 3.5 Purchase and Suppliers

- **REQ-029:** The system must maintain supplier records: name, shop/company, phone, address, city and balance payable.
- **REQ-030:** The system must create a purchase invoice with supplier, date, items (phones with IMEI / accessories with quantity), unit cost, discount and total.
- **REQ-031:** On saving a purchase, phones must enter inventory as In Stock and accessory quantities must increase automatically.
- **REQ-032:** The system must support partial payment to supplier and maintain supplier ledger (purchases, payments, balance).
- **REQ-033:** The system must prevent editing a purchase whose phones are already sold, except by Admin with audit entry.
- **REQ-034:** The system must show purchase history filterable by supplier and date range.

## 3.6 Sales and Point of Sale (POS)

- **REQ-035:** The POS screen must add a phone by IMEI scan/search and accessories by name/barcode into one bill.
- **REQ-036:** The system must prevent selling a phone whose status is not In Stock.
- **REQ-037:** The bill must support quantity, unit price, per-item discount, overall discount, tax (optional) and grand total calculation automatically.
- **REQ-038:** The system must accept payment methods: Cash, Bank Transfer, Card, EasyPaisa/JazzCash (recorded as method name) and mixed payment.
- **REQ-039:** On completing a sale, phone status must become Sold, accessory quantity must decrease, and an invoice number must be generated automatically.
- **REQ-040:** The system must print a sale invoice/receipt (A4 and thermal 80mm format) with shop name, invoice no, date, customer, items, IMEI, amounts and warranty note.
- **REQ-041:** The system must support sale return/exchange within a configurable period, restoring stock and recording refund/exchange difference.
- **REQ-042:** The system must allow holding a bill and resuming it later.
- **REQ-043:** Every sale must record the salesman who made it for commission/reporting.

## 3.7 Customers

- **REQ-044:** The system must maintain customer records: name, phone, CNIC (optional), address, city and notes.
- **REQ-045:** The system must prevent duplicate customer phone numbers or warn and offer to open the existing record.
- **REQ-046:** The system must show complete customer history: purchases, repairs, installments and warranty claims.
- **REQ-047:** The system must search customers by name, phone and CNIC.

## 3.8 Repairs and Service

- **REQ-048:** The system must create a repair job with customer, phone brand/model, IMEI (optional), fault description, accessories received, estimated cost, advance paid and promised delivery date.
- **REQ-049:** Each repair job must get a unique job number and a printable job receipt for the customer.
- **REQ-050:** Repair status must move through: Received, In Diagnosis, Waiting for Part, In Repair, Ready, Delivered, Cancelled.
- **REQ-051:** The system must record parts used in a repair and deduct them from accessory/parts stock where applicable.
- **REQ-052:** On delivery, the system must record final cost, amount paid, balance and repair warranty days.
- **REQ-053:** The system must list pending/overdue repairs and search jobs by job no, customer phone and IMEI.
- **REQ-054:** The system must record technician assigned to each job.

## 3.9 Warranty Management

- **REQ-055:** Every phone sale must record warranty type (Company/Shop/None), warranty start date and expiry date.
- **REQ-056:** The system must check warranty status by IMEI and show remaining days.
- **REQ-057:** The system must create a warranty claim linked to the original sale, with fault, claim date, sent-to company/shop handling and resolution.
- **REQ-058:** The system must list phones whose warranty expires within the next 30 days.
- **REQ-059:** Repair jobs must carry their own service warranty period shown on the delivery receipt.

## 3.10 Installments (Qist) Management

- **REQ-060:** The system must sell a phone on installments with total price, advance/down payment, number of installments, installment amount and due dates schedule.
- **REQ-061:** The system must generate the full installment schedule automatically and print an installment agreement/ledger for the customer.
- **REQ-062:** The system must record each installment payment with date, amount, method and receiver, updating remaining balance.
- **REQ-063:** The system must list due today, overdue and upcoming installments with customer contact numbers.
- **REQ-064:** The system must calculate late fee only if enabled in settings, with the rule shown on the agreement.
- **REQ-065:** An installment phone must be marked Sold-Installment and must not be sellable again.
- **REQ-066:** The system must show installment collection report by month and defaulter list.

## 3.11 Expenses and Cash Book

- **REQ-067:** The system must record shop expenses by category (rent, electricity, salary, transport, misc) with date, amount, paid to and notes.
- **REQ-068:** The system must maintain a daily cash book: opening cash, cash sales, installment collections, purchases paid, expenses and closing cash.
- **REQ-069:** The system must show expense report by category and month.

## 3.12 Reports and Analytics

- **REQ-070:** The system must generate daily, weekly, monthly and custom date-range sales reports with quantity, revenue, cost and profit.
- **REQ-071:** The system must generate stock report (phones by brand/model/status, accessories quantity and value).
- **REQ-072:** The system must generate purchase report, supplier balance report and customer balance/installment report.
- **REQ-073:** The system must generate repair report (jobs received, delivered, pending, repair income).
- **REQ-074:** The system must generate profit and loss summary: sales profit + repair income + installment income - expenses.
- **REQ-075:** Every report must be printable and exportable to PDF and Excel/CSV.
- **REQ-076:** Reports must be filterable by date range, brand, salesman and payment method where applicable.

## 3.13 Search, Filter and Notifications

- **REQ-077:** Global search must find phones (IMEI/model), customers (name/phone), suppliers, repair jobs and invoices from one search box.
- **REQ-078:** List screens must support sorting, filtering and pagination/search within the list.
- **REQ-079:** The system must show in-app alerts for low stock, overdue installments, overdue repairs and expiring warranties.

## 3.14 Backup, Restore and Data Safety

- **REQ-080:** The system must create a one-click backup of the complete database to a chosen folder/USB.
- **REQ-081:** The system must support scheduled automatic daily backup with date-stamped files.
- **REQ-082:** Restore must require Admin login and confirmation, and must warn that current data will be replaced.
- **REQ-083:** The system must keep an audit log of create/edit/delete actions with user, time, record and old/new values for critical records.

## 3.15 Settings

- **REQ-084:** Admin must be able to set shop name, address, phone, logo and invoice footer text used on all printouts.
- **REQ-085:** Settings must include low-stock threshold, return period days, default warranty days, tax on/off and rate, currency (PKR) and date format.
- **REQ-086:** Settings changes must apply immediately without restarting the system.

Full document with interfaces, NFRs, data, business rules, use cases and traceability: see PDF/DOCX.