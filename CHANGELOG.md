# Changelog
## 1.0.1 - 2026-12-26
Adversarial attack-test pass over v1.0 (30 new regression tests, 50/50 total).
Fixed: cross-slot duplicate IMEI; empty IMEI/brand; negative prices/quantities
(negative-qty sale/repair-part inflated stock); empty bill; discount > bill total
(negative invoice); ghost customer/supplier/accessory/plan/repair references;
purchase partial-commit (now validated first, single transaction); supplier
overpayment; qist payment on completed/ghost plan; repair backwards transitions
and Delivered/Cancelled resurrection; negative repair costs; warranty claim on
unsold/expired phone and duplicate pending claims; password reset below minimum
length; deactivating self/last Admin; case-variant duplicate username;
deactivated session retaining access; logged-out and wrong-role mutations;
restore validating the backup before touching live data (+ pre-restore safety
copy, session re-validation); sample seed only on a completely fresh database;
search LIKE wildcards treated literally; settings numeric validation;
POS duplicate-scan guard + remove-last-item; payment switch resetting customer;
dashboard 7-day chart now real sales instead of hard-coded bars;
RUN-Mobile-Shop.bat falls back to the py launcher.
## 1.0.0 - 2026-12-26
Initial release matching Figma + SRS.
