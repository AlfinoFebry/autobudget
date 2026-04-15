"""
AutoBudget — Manual QA Test Case Generator
Generates test-cases.xlsx from the template test-case-template-03.xlsx
"""
import copy
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

# ─── Load template ─────────────────────────────────────────────────
wb = load_workbook("test-case-template-03.xlsx")
template_ws = wb["Sample Test Case"]

# ─── Capture template formatting from the sample data rows ─────────
# We'll capture row 9 (header) and row 10 (first data row) styles
header_styles = {}
for col in range(1, 12):  # A-K
    cell = template_ws.cell(row=9, column=col)
    header_styles[col] = {
        "font": copy.copy(cell.font),
        "fill": copy.copy(cell.fill),
        "border": copy.copy(cell.border),
        "alignment": copy.copy(cell.alignment),
    }

data_styles = {}
for col in range(1, 12):
    cell = template_ws.cell(row=10, column=col)
    data_styles[col] = {
        "font": copy.copy(cell.font),
        "fill": copy.copy(cell.fill),
        "border": copy.copy(cell.border),
        "alignment": copy.copy(cell.alignment),
    }

# Capture metadata row styles (rows 2-7)
meta_styles = {}
for row in range(2, 8):
    meta_styles[row] = {}
    for col in range(1, 12):
        cell = template_ws.cell(row=row, column=col)
        meta_styles[row][col] = {
            "font": copy.copy(cell.font),
            "fill": copy.copy(cell.fill),
            "border": copy.copy(cell.border),
            "alignment": copy.copy(cell.alignment),
        }

# Capture column widths
col_widths = {}
for col_letter in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K"]:
    if col_letter in template_ws.column_dimensions:
        col_widths[col_letter] = template_ws.column_dimensions[col_letter].width

# Capture row heights for header and metadata
row_heights = {}
for r in range(1, 22):
    if template_ws.row_dimensions[r].height:
        row_heights[r] = template_ws.row_dimensions[r].height

# ─── Define all test case modules ──────────────────────────────────
# Structure: each test case is a dict with keys matching the columns.
# "steps" is a list of (step_text, test_data) tuples.
# Each test case occupies 3 rows (with merged cells for case-level fields).

ROWS_PER_CASE = 3

# Thin border style for data cells
thin_border = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)

modules = []

# ═══════════════════════════════════════════════════════════════════
# MODULE 1: ONBOARDING (F1) — P0
# ═══════════════════════════════════════════════════════════════════
modules.append({
    "sheet_name": "Onboarding",
    "module_name": "Permission Onboarding Flow (F1)",
    "test_cases": [
        {
            "id": "TC_OB_001",
            "scenario": "First-Time App Launch",
            "test_case": "Verify Welcome screen is displayed on first launch",
            "precondition": "1. App is freshly installed\n2. Onboarding not completed",
            "steps": [
                ("1. Install AutoBudget on Android device", ""),
                ("2. Launch the app for the first time", ""),
                ("3. Observe the Welcome screen", ""),
            ],
            "expected": "Welcome screen is displayed with app name \"AutoBudget\", brief description, and a \"Get Started\" button",
            "postcondition": "User is on the Welcome screen",
        },
        {
            "id": "TC_OB_002",
            "scenario": "First-Time App Launch",
            "test_case": "Navigate from Welcome to Notification Access screen",
            "precondition": "1. App is on the Welcome screen",
            "steps": [
                ("1. On Welcome screen, tap \"Get Started\" button", ""),
                ("2. Observe the next screen", ""),
                ("", ""),
            ],
            "expected": "Notification Access explanation screen is displayed with clear, non-technical explanation of why permission is needed and what data will be read",
            "postcondition": "User is on the Notification Access screen",
        },
        {
            "id": "TC_OB_003",
            "scenario": "Notification Permission Grant",
            "test_case": "Grant Notification Access permission successfully",
            "precondition": "1. User is on the Notification Access screen\n2. Permission not yet granted",
            "steps": [
                ("1. On Notification Access screen, tap \"Grant Access\"", ""),
                ("2. System Notification Access settings page opens", ""),
                ("3. Enable AutoBudget toggle, return to app", ""),
            ],
            "expected": "App auto-detects permission is granted. User proceeds to the \"Set Daily Budget\" screen",
            "postcondition": "Permission granted. User is on Set Daily Budget screen",
        },
        {
            "id": "TC_OB_004",
            "scenario": "Notification Permission Denial",
            "test_case": "Deny Notification Access permission — skip flow",
            "precondition": "1. User is on the Notification Access screen",
            "steps": [
                ("1. On Notification Access screen, tap \"Skip\" or press Back", ""),
                ("2. Observe the warning message displayed", ""),
                ("3. Observe available options (Retry / Continue)", ""),
            ],
            "expected": "Warning message displayed: only manual entry will be available. Options to \"Retry\" or \"Skip\" are shown",
            "postcondition": "User sees limited-mode warning",
        },
        {
            "id": "TC_OB_005",
            "scenario": "Notification Permission Denial",
            "test_case": "Retry permission after initial denial",
            "precondition": "1. User denied permission and sees the warning screen",
            "steps": [
                ("1. After denial, tap \"Retry\" button", ""),
                ("2. Grant permission in system settings", ""),
                ("3. Return to the app", ""),
            ],
            "expected": "Permission is re-checked automatically. If granted, user proceeds to Set Daily Budget screen",
            "postcondition": "Permission granted. User on Set Daily Budget screen",
        },
        {
            "id": "TC_OB_006",
            "scenario": "Daily Budget Setup",
            "test_case": "Set daily budget with a valid positive amount",
            "precondition": "1. User is on Set Daily Budget screen",
            "steps": [
                ("1. Enter a valid budget amount in the input field", "Rp 100.000"),
                ("2. Tap \"Continue\" or \"Set Budget\" button", ""),
                ("3. Observe navigation to next screen", ""),
            ],
            "expected": "Budget amount is saved successfully. User proceeds to the Monitor Apps screen",
            "postcondition": "Daily budget is set to Rp100.000. User on Monitor Apps screen",
        },
        {
            "id": "TC_OB_007",
            "scenario": "Daily Budget Setup — Validation",
            "test_case": "Reject zero value for daily budget",
            "precondition": "1. User is on Set Daily Budget screen",
            "steps": [
                ("1. Enter \"0\" in the budget input field", "0"),
                ("2. Tap \"Continue\" button", ""),
                ("3. Observe validation feedback", ""),
            ],
            "expected": "Inline validation error is shown. Zero is not allowed as a daily budget. User remains on the same screen",
            "postcondition": "Budget is not saved. User stays on Set Daily Budget screen",
        },
        {
            "id": "TC_OB_008",
            "scenario": "Daily Budget Setup — Validation",
            "test_case": "Reject negative value for daily budget",
            "precondition": "1. User is on Set Daily Budget screen",
            "steps": [
                ("1. Enter a negative number in budget field", "-50000"),
                ("2. Tap \"Continue\" button", ""),
                ("3. Observe validation feedback", ""),
            ],
            "expected": "Inline validation error is shown. Negative values are not allowed. User remains on the same screen",
            "postcondition": "Budget is not saved",
        },
        {
            "id": "TC_OB_009",
            "scenario": "Daily Budget Setup — Validation",
            "test_case": "Reject non-numeric input for daily budget",
            "precondition": "1. User is on Set Daily Budget screen",
            "steps": [
                ("1. Enter non-numeric text in budget field", "abc"),
                ("2. Tap \"Continue\" button", ""),
                ("3. Observe validation feedback", ""),
            ],
            "expected": "Inline validation error is shown. Only numeric values are accepted",
            "postcondition": "Budget is not saved",
        },
        {
            "id": "TC_OB_010",
            "scenario": "Daily Budget Setup — Validation",
            "test_case": "Reject empty budget field",
            "precondition": "1. User is on Set Daily Budget screen",
            "steps": [
                ("1. Leave the budget input field empty", ""),
                ("2. Tap \"Continue\" button", ""),
                ("3. Observe validation feedback", ""),
            ],
            "expected": "Inline validation error: \"Budget amount is required.\" User cannot proceed",
            "postcondition": "Budget is not saved",
        },
        {
            "id": "TC_OB_011",
            "scenario": "Daily Budget Setup — Validation",
            "test_case": "Accept IDR formatted amount (Rp1.500.000)",
            "precondition": "1. User is on Set Daily Budget screen",
            "steps": [
                ("1. Enter amount with IDR period separators", "1.500.000"),
                ("2. Tap \"Continue\" button", ""),
                ("3. Verify budget is saved correctly", ""),
            ],
            "expected": "Amount parsed correctly as Rp1,500,000 and saved. User proceeds to Monitor Apps screen",
            "postcondition": "Budget saved as Rp1,500,000",
        },
        {
            "id": "TC_OB_012",
            "scenario": "Monitor Apps Selection",
            "test_case": "Predefined banking/e-wallet apps are displayed with toggles",
            "precondition": "1. User is on Monitor Apps screen during onboarding",
            "steps": [
                ("1. Observe the list of predefined apps", ""),
                ("2. Verify at least 5 apps are shown", "GoPay, OVO, Dana, BCA, Mandiri"),
                ("3. Verify each app has a toggle switch", ""),
            ],
            "expected": "Predefined apps (GoPay, OVO, Dana, BCA, Mandiri) are displayed with ON/OFF toggles",
            "postcondition": "Apps list is visible with toggles",
        },
        {
            "id": "TC_OB_013",
            "scenario": "Monitor Apps Selection",
            "test_case": "Toggle predefined apps on and off",
            "precondition": "1. User is on Monitor Apps screen",
            "steps": [
                ("1. Tap toggle for GoPay to turn it OFF", ""),
                ("2. Tap toggle for OVO to turn it ON", ""),
                ("3. Observe toggle state changes visually", ""),
            ],
            "expected": "Toggle states change visually. Selections are saved for each app",
            "postcondition": "App whitelist updated with user selections",
        },
        {
            "id": "TC_OB_014",
            "scenario": "Onboarding Completion",
            "test_case": "Completing onboarding navigates to Home Dashboard",
            "precondition": "1. User has completed all onboarding steps (Welcome → Permission → Budget → Apps)",
            "steps": [
                ("1. On Monitor Apps screen, tap \"Finish\" or \"Done\"", ""),
                ("2. Observe the destination screen", ""),
                ("3. Verify the Home Dashboard is displayed", ""),
            ],
            "expected": "User lands on the Home Dashboard with budget metrics and empty transaction list",
            "postcondition": "Onboarding marked as complete. User on Dashboard",
        },
        {
            "id": "TC_OB_015",
            "scenario": "Onboarding Completion",
            "test_case": "Onboarding is not shown on subsequent app launches",
            "precondition": "1. User has previously completed onboarding",
            "steps": [
                ("1. Close the AutoBudget app completely", ""),
                ("2. Relaunch the app", ""),
                ("3. Observe which screen appears first", ""),
            ],
            "expected": "App opens directly to the Home Dashboard. Welcome/onboarding screens are not shown",
            "postcondition": "Dashboard displayed on launch",
        },
    ],
})

# ═══════════════════════════════════════════════════════════════════
# MODULE 2: NOTIFICATION LISTENER SERVICE (F2) — P0
# ═══════════════════════════════════════════════════════════════════
modules.append({
    "sheet_name": "Notification Listener",
    "module_name": "Background Notification Listener Service (F2)",
    "test_cases": [
        {
            "id": "TC_NLS_001",
            "scenario": "Service Activation",
            "test_case": "Verify service starts automatically after permission is granted",
            "precondition": "1. Notification Access permission just granted\n2. App installed and onboarding in progress",
            "steps": [
                ("1. Grant Notification Access permission", ""),
                ("2. Complete onboarding flow", ""),
                ("3. Check service status in Settings", ""),
            ],
            "expected": "Background service status shows \"Active\" in Settings screen",
            "postcondition": "Notification Listener Service is running",
        },
        {
            "id": "TC_NLS_002",
            "scenario": "Notification Processing",
            "test_case": "Service intercepts whitelisted app notification",
            "precondition": "1. Service is active\n2. GoPay is whitelisted and enabled",
            "steps": [
                ("1. Trigger a GoPay payment notification on the device", "GoPay payment of Rp50.000"),
                ("2. Wait up to 3 seconds", ""),
                ("3. Check the dashboard for new transaction", ""),
            ],
            "expected": "Notification is intercepted. A new unverified transaction for Rp50.000 appears on the dashboard",
            "postcondition": "Transaction created in database",
        },
        {
            "id": "TC_NLS_003",
            "scenario": "Notification Filtering",
            "test_case": "Service silently ignores non-whitelisted app notifications",
            "precondition": "1. Service is active\n2. WhatsApp is NOT whitelisted",
            "steps": [
                ("1. Trigger a WhatsApp notification", "WhatsApp message"),
                ("2. Wait 5 seconds", ""),
                ("3. Check dashboard and notification log", ""),
            ],
            "expected": "No transaction is created. No entry appears in notification log. Notification is silently discarded (BR-03)",
            "postcondition": "No data stored from non-whitelisted app",
        },
        {
            "id": "TC_NLS_004",
            "scenario": "Foreground Service",
            "test_case": "Persistent notification displayed for foreground service (Android 8+)",
            "precondition": "1. Service is active\n2. Android 8.0+ device",
            "steps": [
                ("1. Pull down the Android notification panel", ""),
                ("2. Look for AutoBudget persistent notification", ""),
                ("3. Verify notification text", ""),
            ],
            "expected": "Low-priority persistent notification is visible: \"AutoBudget is tracking your spending\"",
            "postcondition": "Foreground notification present",
        },
        {
            "id": "TC_NLS_005",
            "scenario": "Service Reliability",
            "test_case": "Service continues capturing after app is closed",
            "precondition": "1. Service is active\n2. A banking app is whitelisted",
            "steps": [
                ("1. Close the AutoBudget app (swipe away from recent apps)", ""),
                ("2. Trigger a whitelisted banking notification", "BCA debit Rp25.000"),
                ("3. Reopen AutoBudget and check dashboard", ""),
            ],
            "expected": "Transaction for Rp25.000 was captured while app was closed and appears on the dashboard",
            "postcondition": "Service survived app closure",
        },
        {
            "id": "TC_NLS_006",
            "scenario": "Service Reliability",
            "test_case": "Service restarts after device reboot",
            "precondition": "1. Service was active before reboot\n2. BOOT_COMPLETED receiver configured",
            "steps": [
                ("1. Reboot the Android device", ""),
                ("2. Wait for device to fully boot", ""),
                ("3. Trigger a whitelisted notification and check dashboard", ""),
            ],
            "expected": "Service restarts automatically (via BOOT_COMPLETED). Notifications are captured after reboot",
            "postcondition": "Service auto-restarted",
        },
        {
            "id": "TC_NLS_007",
            "scenario": "Service Status",
            "test_case": "Service status displayed as Active in Settings",
            "precondition": "1. Permission is granted\n2. Service is running",
            "steps": [
                ("1. Open the AutoBudget app", ""),
                ("2. Navigate to Settings screen", ""),
                ("3. Locate service status indicator", ""),
            ],
            "expected": "Service status shows \"Active\" with a visual indicator (green dot or text)",
            "postcondition": "Status accurately reflects service state",
        },
        {
            "id": "TC_NLS_008",
            "scenario": "Service Status",
            "test_case": "Service shows Inactive when permission is revoked",
            "precondition": "1. Permission was previously granted",
            "steps": [
                ("1. Go to Android Settings → Notification Access", ""),
                ("2. Revoke AutoBudget permission", ""),
                ("3. Return to app and check Settings", ""),
            ],
            "expected": "Service status shows \"Inactive\". Notifications are no longer captured",
            "postcondition": "Service inactive. Manual-only mode active",
        },
    ],
})

# ═══════════════════════════════════════════════════════════════════
# MODULE 3: REGEX PARSING ENGINE (F3) — P0
# ═══════════════════════════════════════════════════════════════════
modules.append({
    "sheet_name": "Regex Engine",
    "module_name": "Regex Parsing Engine (F3)",
    "test_cases": [
        {
            "id": "TC_RE_001",
            "scenario": "Predefined Profile Parsing",
            "test_case": "Parse GoPay transaction notification correctly",
            "precondition": "1. GoPay is whitelisted\n2. Service is active\n3. GoPay regex profile loaded",
            "steps": [
                ("1. Receive a GoPay payment notification", "\"Pembayaran Rp50.000 ke Starbucks berhasil\""),
                ("2. Wait for parsing to complete", ""),
                ("3. Check transaction on dashboard", ""),
            ],
            "expected": "Amount Rp50.000 extracted correctly. Merchant \"Starbucks\" captured. Transaction created as Unverified",
            "postcondition": "Transaction saved with source=auto, status=unverified",
        },
        {
            "id": "TC_RE_002",
            "scenario": "Predefined Profile Parsing",
            "test_case": "Parse OVO transaction notification correctly",
            "precondition": "1. OVO is whitelisted\n2. OVO regex profile loaded",
            "steps": [
                ("1. Receive an OVO payment notification", "\"OVO Cash -Rp25.000 Pembayaran di Alfamart\""),
                ("2. Wait for parsing", ""),
                ("3. Check transaction on dashboard", ""),
            ],
            "expected": "Amount Rp25.000 and merchant \"Alfamart\" extracted correctly",
            "postcondition": "Unverified transaction created",
        },
        {
            "id": "TC_RE_003",
            "scenario": "Predefined Profile Parsing",
            "test_case": "Parse BCA debit alert notification",
            "precondition": "1. BCA is whitelisted\n2. BCA regex profile loaded",
            "steps": [
                ("1. Receive a BCA debit alert", "\"DR IDR 100,000 dari rek 1234567890\""),
                ("2. Wait for parsing", ""),
                ("3. Check transaction on dashboard", ""),
            ],
            "expected": "Amount IDR 100,000 parsed correctly as 100000. Transaction created",
            "postcondition": "Unverified transaction created",
        },
        {
            "id": "TC_RE_004",
            "scenario": "Locale Number Parsing",
            "test_case": "Parse amount with format Rp1.500.000 (period as thousands separator)",
            "precondition": "1. A whitelisted app is active\n2. Regex rule supports IDR locale",
            "steps": [
                ("1. Receive notification with amount \"Rp1.500.000\"", "Rp1.500.000"),
                ("2. Verify parsed amount in transaction detail", ""),
                ("3. Check balance calculation uses correct amount", ""),
            ],
            "expected": "Amount parsed as 1,500,000 (not 1.5). Remaining balance correctly reflects this amount (FR-26)",
            "postcondition": "Correct numeric value stored in database",
        },
        {
            "id": "TC_RE_005",
            "scenario": "Locale Number Parsing",
            "test_case": "Parse amount with format \"Rp 25.000\" (space after Rp)",
            "precondition": "1. A whitelisted app is active",
            "steps": [
                ("1. Receive notification with \"Rp 25.000\"", "Rp 25.000"),
                ("2. Verify parsed amount", ""),
                ("3. Check transaction detail", ""),
            ],
            "expected": "Amount correctly parsed as 25,000",
            "postcondition": "Correct amount stored",
        },
        {
            "id": "TC_RE_006",
            "scenario": "Locale Number Parsing",
            "test_case": "Parse amount with format \"IDR 100,000\" (comma as thousands separator)",
            "precondition": "1. A whitelisted app is active",
            "steps": [
                ("1. Receive notification with \"IDR 100,000\"", "IDR 100,000"),
                ("2. Verify parsed amount", ""),
                ("3. Check transaction detail", ""),
            ],
            "expected": "Amount correctly parsed as 100,000",
            "postcondition": "Correct amount stored",
        },
        {
            "id": "TC_RE_007",
            "scenario": "Unmatched Notification",
            "test_case": "Unrecognized notification format is logged as unmatched",
            "precondition": "1. Whitelisted app sends a notification\n2. Notification text doesn't match any regex rule",
            "steps": [
                ("1. Receive a notification with unexpected format", "\"Your account has been updated\""),
                ("2. Check dashboard for new transaction", ""),
                ("3. Check Notification History in Settings", ""),
            ],
            "expected": "No transaction is created. Notification is logged in NOTIFICATION_LOG with parsed=false (FR-25)",
            "postcondition": "Raw notification text stored in log for debugging",
        },
        {
            "id": "TC_RE_008",
            "scenario": "Promotional Notification Filtering",
            "test_case": "Promotional notification with currency amount is not parsed as transaction",
            "precondition": "1. A whitelisted e-wallet app is active\n2. Regex includes negative match patterns",
            "steps": [
                ("1. Receive promotional notification", "\"Cashback Rp10.000! Pakai OVO di merchant favorit\""),
                ("2. Check if transaction was created", ""),
                ("3. Check notification log", ""),
            ],
            "expected": "No transaction is created (negative pattern matches \"cashback\"/\"promo\"). Notification may be logged as unmatched (EC-04)",
            "postcondition": "No false-positive transaction",
        },
        {
            "id": "TC_RE_009",
            "scenario": "Predefined Profiles Count",
            "test_case": "Verify at least 5 predefined regex profiles ship with the app",
            "precondition": "1. App is freshly installed",
            "steps": [
                ("1. Navigate to Settings → App Whitelist", ""),
                ("2. Count the number of predefined apps with regex rules", ""),
                ("3. Verify each has at least one active regex rule", "GoPay, OVO, Dana, BCA, Mandiri"),
            ],
            "expected": "≥5 predefined profiles are available (GoPay, OVO, Dana, BCA, Mandiri). Each has active regex rules (FR-23)",
            "postcondition": "Profiles verified",
        },
        {
            "id": "TC_RE_010",
            "scenario": "Parsing Performance",
            "test_case": "Notification parsing completes within acceptable time",
            "precondition": "1. Service active\n2. Whitelisted app set up",
            "steps": [
                ("1. Trigger a whitelisted app notification", ""),
                ("2. Measure time until transaction appears on dashboard", ""),
                ("3. Verify appearance within 3 seconds of receipt", ""),
            ],
            "expected": "Transaction appears on dashboard within 3 seconds of notification receipt (parsing < 50ms per notification)",
            "postcondition": "Performance within acceptable threshold",
        },
    ],
})

# ═══════════════════════════════════════════════════════════════════
# MODULE 4: TRANSACTION MANAGEMENT (F4) — P0
# ═══════════════════════════════════════════════════════════════════
modules.append({
    "sheet_name": "Transaction Mgmt",
    "module_name": "Auto-Logged Unverified Transactions (F4)",
    "test_cases": [
        {
            "id": "TC_TXN_001",
            "scenario": "Auto-Captured Transaction",
            "test_case": "Auto-captured transaction is marked as Unverified (BR-01)",
            "precondition": "1. Service active\n2. Whitelisted app configured",
            "steps": [
                ("1. Trigger a whitelisted banking notification", "GoPay Rp50.000"),
                ("2. Open the dashboard", ""),
                ("3. Check the status of the new transaction", ""),
            ],
            "expected": "Transaction is saved with source=\"auto\" and status=\"unverified\" (FR-30)",
            "postcondition": "Unverified transaction in database",
        },
        {
            "id": "TC_TXN_002",
            "scenario": "Unverified Transaction UI",
            "test_case": "Unverified transactions are visually distinct in transaction list",
            "precondition": "1. At least one unverified transaction exists",
            "steps": [
                ("1. Open the Home Dashboard", ""),
                ("2. Observe the transaction list", ""),
                ("3. Compare unverified vs. verified transaction styling", ""),
            ],
            "expected": "Unverified transactions show a distinct visual indicator (icon, badge, or color accent) differentiating them from verified ones (FR-43)",
            "postcondition": "Visual distinction confirmed",
        },
        {
            "id": "TC_TXN_003",
            "scenario": "Transaction Detail View",
            "test_case": "View unverified transaction detail with raw notification text",
            "precondition": "1. Auto-captured (unverified) transaction exists",
            "steps": [
                ("1. Tap on an unverified transaction in the list", ""),
                ("2. Observe the Transaction Detail screen", ""),
                ("3. Verify both extracted and raw data are shown", ""),
            ],
            "expected": "Detail view shows: extracted amount, merchant, date/time, AND the original raw notification text. Three actions visible: Confirm, Edit, Delete",
            "postcondition": "Transaction Detail screen displayed",
        },
        {
            "id": "TC_TXN_004",
            "scenario": "Transaction Verification",
            "test_case": "Confirm an unverified transaction → status becomes Verified",
            "precondition": "1. Unverified transaction exists\n2. User is on Transaction Detail screen",
            "steps": [
                ("1. Open an unverified transaction detail", ""),
                ("2. Tap \"Confirm\" button", ""),
                ("3. Check transaction status and balance on dashboard", ""),
            ],
            "expected": "Transaction status changes to \"Verified\" (FR-33). Remaining balance is updated immediately",
            "postcondition": "Transaction is now Verified",
        },
        {
            "id": "TC_TXN_005",
            "scenario": "Transaction Editing",
            "test_case": "Edit an unverified transaction (modify amount/merchant), then confirm",
            "precondition": "1. Unverified transaction exists",
            "steps": [
                ("1. Open unverified transaction detail", ""),
                ("2. Tap \"Edit\", change amount to Rp75.000", "New amount: Rp75.000"),
                ("3. Save changes and verify dashboard updates", ""),
            ],
            "expected": "Transaction updated with new values. Status changes to \"Verified\". Balance recalculated with the corrected amount",
            "postcondition": "Transaction updated and verified",
        },
        {
            "id": "TC_TXN_006",
            "scenario": "Transaction Deletion",
            "test_case": "Delete an unverified transaction and verify balance recalculation",
            "precondition": "1. Unverified transaction exists\n2. Current balance is known",
            "steps": [
                ("1. Open unverified transaction detail", ""),
                ("2. Tap \"Delete\" button", ""),
                ("3. Confirm deletion if prompted. Check balance", ""),
            ],
            "expected": "Transaction is removed. Remaining daily balance is recalculated immediately (BR-06). Transaction disappears from list",
            "postcondition": "Transaction deleted. Balance restored",
        },
        {
            "id": "TC_TXN_007",
            "scenario": "Reactive Dashboard Update",
            "test_case": "Dashboard updates reactively within 3 seconds of auto-capture",
            "precondition": "1. App is open on dashboard\n2. Service active",
            "steps": [
                ("1. Keep dashboard open and visible", ""),
                ("2. Trigger a whitelisted notification from another device/app", "Rp30.000 payment"),
                ("3. Observe the dashboard without pull-to-refresh", ""),
            ],
            "expected": "New transaction appears on the dashboard within 3 seconds of notification receipt. No manual refresh needed (FR-44)",
            "postcondition": "Dashboard is up-to-date",
        },
        {
            "id": "TC_TXN_008",
            "scenario": "Transaction Data Integrity",
            "test_case": "Auto-captured transaction stores all required fields (FR-34)",
            "precondition": "1. Auto-captured transaction exists",
            "steps": [
                ("1. Open an auto-captured transaction detail", ""),
                ("2. Verify all fields: amount, merchant, date/time", ""),
                ("3. Verify: source, status, raw notification text, source package", ""),
            ],
            "expected": "Transaction record contains: amount, merchant/description, date/time, source (auto), status (unverified), original notification text, and source package name",
            "postcondition": "All mandatory fields stored",
        },
    ],
})

# ═══════════════════════════════════════════════════════════════════
# MODULE 5: HOME DASHBOARD (F5) — P0
# ═══════════════════════════════════════════════════════════════════
modules.append({
    "sheet_name": "Home Dashboard",
    "module_name": "Home Dashboard (F5)",
    "test_cases": [
        {
            "id": "TC_DASH_001",
            "scenario": "Dashboard Key Metrics",
            "test_case": "Dashboard displays Daily Budget, Total Spent, and Remaining Balance (FR-40)",
            "precondition": "1. Onboarding completed\n2. Daily budget is set",
            "steps": [
                ("1. Open the AutoBudget app", ""),
                ("2. Observe the dashboard summary area", ""),
                ("3. Verify three key metrics are prominently displayed", ""),
            ],
            "expected": "Dashboard shows: \"Daily Budget Limit\", \"Total Spent Today\", and \"Remaining Balance\" as prominent metrics",
            "postcondition": "Dashboard displays all key metrics",
        },
        {
            "id": "TC_DASH_002",
            "scenario": "Balance Calculation",
            "test_case": "Remaining Balance = Daily Budget - Total Spent Today",
            "precondition": "1. Budget set to Rp100.000\n2. One transaction of Rp30.000 exists",
            "steps": [
                ("1. Set daily budget to Rp100.000", "Budget: Rp100.000"),
                ("2. Add/verify a transaction of Rp30.000", "Transaction: Rp30.000"),
                ("3. Check Remaining Balance on dashboard", ""),
            ],
            "expected": "Remaining Balance = Rp100.000 - Rp30.000 = Rp70.000",
            "postcondition": "Balance correctly calculated",
        },
        {
            "id": "TC_DASH_003",
            "scenario": "Negative Balance State",
            "test_case": "Remaining balance turns red when budget is exceeded (FR-41, BR-02)",
            "precondition": "1. Budget set to Rp100.000",
            "steps": [
                ("1. Add transactions totaling Rp120.000", "Total spent: Rp120.000"),
                ("2. Observe Remaining Balance display", ""),
                ("3. Verify negative visual emphasis", ""),
            ],
            "expected": "Remaining Balance shows \"-Rp20.000\" in red with a negative sign and clear visual emphasis (red background tint or warning icon)",
            "postcondition": "Negative balance state displayed",
        },
        {
            "id": "TC_DASH_004",
            "scenario": "Amber Warning State",
            "test_case": "Amber/yellow warning when Remaining Balance < 20% of budget",
            "precondition": "1. Budget set to Rp100.000",
            "steps": [
                ("1. Add transactions totaling Rp85.000", "Total spent: Rp85.000"),
                ("2. Remaining is Rp15.000 (15% of budget)", ""),
                ("3. Observe the Remaining Balance styling", ""),
            ],
            "expected": "Remaining Balance displays in amber/yellow warning state since 15% < 20% threshold",
            "postcondition": "Warning state visible",
        },
        {
            "id": "TC_DASH_005",
            "scenario": "Budget Progress Indicator",
            "test_case": "Budget utilization progress bar/ring shows correct percentage (FR-45)",
            "precondition": "1. Budget set to Rp100.000\n2. Spent Rp60.000 today",
            "steps": [
                ("1. View the budget progress indicator on dashboard", ""),
                ("2. Verify it reflects 60% consumption", "Budget: Rp100K, Spent: Rp60K"),
                ("3. Add another Rp20.000 and verify update to 80%", ""),
            ],
            "expected": "Progress bar/ring shows approximately 60% consumed. Updates to 80% after additional transaction",
            "postcondition": "Progress indicator accurate",
        },
        {
            "id": "TC_DASH_006",
            "scenario": "Transaction List Display",
            "test_case": "Today's transactions shown in reverse chronological order (FR-42)",
            "precondition": "1. Multiple transactions exist for today",
            "steps": [
                ("1. Open the dashboard", ""),
                ("2. Scroll through the transaction list", ""),
                ("3. Verify ordering: newest first, oldest last", ""),
            ],
            "expected": "Scrollable list shows today's transactions in reverse chronological order (newest at top)",
            "postcondition": "Transaction list correctly ordered",
        },
        {
            "id": "TC_DASH_007",
            "scenario": "Transaction Row Information",
            "test_case": "Each transaction row shows amount, merchant, time, and status icon",
            "precondition": "1. At least one transaction exists",
            "steps": [
                ("1. View a transaction row in the dashboard list", ""),
                ("2. Verify displayed information fields", ""),
                ("3. Verify verification status icon is present", ""),
            ],
            "expected": "Each row shows: amount, merchant/description (or \"Unknown\"), time, and verification status icon (verified/unverified)",
            "postcondition": "Transaction row fully informative",
        },
        {
            "id": "TC_DASH_008",
            "scenario": "Manual Entry Access",
            "test_case": "FAB button opens manual transaction entry form",
            "precondition": "1. User is on the dashboard",
            "steps": [
                ("1. Locate the \"+\" FAB (floating action button)", ""),
                ("2. Tap the FAB", ""),
                ("3. Observe the screen that opens", ""),
            ],
            "expected": "Add Transaction form opens with fields: Amount (required), Merchant/Description (optional), Date (defaults to today)",
            "postcondition": "User on Add Transaction Form screen",
        },
        {
            "id": "TC_DASH_009",
            "scenario": "Empty State",
            "test_case": "Dashboard shows empty state when no transactions exist today",
            "precondition": "1. No transactions for today\n2. Budget is configured",
            "steps": [
                ("1. Open the dashboard on a day with no transactions", ""),
                ("2. Observe the transaction list area", ""),
                ("3. Verify empty state message", ""),
            ],
            "expected": "Dashboard shows full budget as remaining. Transaction list area shows an empty state message (e.g., \"No transactions today\")",
            "postcondition": "Empty state correctly displayed",
        },
        {
            "id": "TC_DASH_010",
            "scenario": "Budget Exceeded — No Block",
            "test_case": "Budget exceeded does NOT block further transaction logging (BR-02)",
            "precondition": "1. Budget exceeded (negative balance)",
            "steps": [
                ("1. Verify balance is negative", "Balance: -Rp20.000"),
                ("2. Add another manual transaction of Rp15.000", "Rp15.000"),
                ("3. Observe the outcome", ""),
            ],
            "expected": "Transaction is logged successfully. Remaining balance goes further negative (e.g., -Rp35.000). No blocking mechanism",
            "postcondition": "Transaction logged despite exceeded budget",
        },
        {
            "id": "TC_DASH_011",
            "scenario": "Daily Budget Reset",
            "test_case": "Budget resets at midnight local time (BR-04)",
            "precondition": "1. Previous day had transactions and spent balance",
            "steps": [
                ("1. Note remaining balance at 23:59", ""),
                ("2. Wait until after midnight (00:00)", ""),
                ("3. Open dashboard and check remaining balance", ""),
            ],
            "expected": "Remaining Balance resets to the full daily budget limit. Previous day's transactions are not shown in today's list",
            "postcondition": "New day's budget cycle started",
        },
        {
            "id": "TC_DASH_012",
            "scenario": "Bottom Navigation",
            "test_case": "Bottom navigation bar provides access to all main sections",
            "precondition": "1. App is open",
            "steps": [
                ("1. Observe the bottom navigation bar", ""),
                ("2. Verify presence of navigation items", ""),
                ("3. Tap each item and verify navigation", ""),
            ],
            "expected": "Bottom navigation includes: Home (Dashboard), Transactions (History), Budget (Overview), Settings. Each navigates to the correct screen",
            "postcondition": "All navigation items functional",
        },
    ],
})

# ═══════════════════════════════════════════════════════════════════
# MODULE 6: MANUAL TRANSACTION ENTRY (F6) — P1
# ═══════════════════════════════════════════════════════════════════
modules.append({
    "sheet_name": "Manual Entry",
    "module_name": "Manual Transaction Entry (F6)",
    "test_cases": [
        {
            "id": "TC_MAN_001",
            "scenario": "Manual Entry Form",
            "test_case": "Open Add Transaction form via FAB and verify fields",
            "precondition": "1. User is on the Home Dashboard",
            "steps": [
                ("1. Tap the \"+\" FAB on the dashboard", ""),
                ("2. Observe the Add Transaction form", ""),
                ("3. Verify all form fields and their states", ""),
            ],
            "expected": "Form displays: Amount (required), Merchant/Description (optional), Date (defaults to today with date picker), Category (optional)",
            "postcondition": "Add Transaction Form is open",
        },
        {
            "id": "TC_MAN_002",
            "scenario": "Successful Submission",
            "test_case": "Submit a valid manual transaction",
            "precondition": "1. User is on the Add Transaction form\n2. Initial remaining balance is known",
            "steps": [
                ("1. Enter amount in the Amount field", "50000"),
                ("2. Enter merchant name", "Coffee Shop"),
                ("3. Tap \"Save\" button", ""),
            ],
            "expected": "Transaction saved with source=\"manual\" and status=\"verified\" (FR-31). Dashboard updates immediately with new transaction. Balance reduced by Rp50.000",
            "postcondition": "Manual transaction saved. Dashboard updated",
        },
        {
            "id": "TC_MAN_003",
            "scenario": "Field Validation — Amount",
            "test_case": "Reject empty amount field — required validation",
            "precondition": "1. User is on the Add Transaction form",
            "steps": [
                ("1. Leave the Amount field empty", ""),
                ("2. Tap \"Save\" button", ""),
                ("3. Observe validation feedback", ""),
            ],
            "expected": "Inline validation error displayed: \"Amount is required.\" Form is not submitted (FR-51)",
            "postcondition": "User remains on the form",
        },
        {
            "id": "TC_MAN_004",
            "scenario": "Field Validation — Amount",
            "test_case": "Reject negative amount value",
            "precondition": "1. User is on the Add Transaction form",
            "steps": [
                ("1. Enter a negative number in Amount field", "-10000"),
                ("2. Tap \"Save\" button", ""),
                ("3. Observe validation feedback", ""),
            ],
            "expected": "Inline validation error: amount must be a positive number. Form is not submitted",
            "postcondition": "User remains on the form",
        },
        {
            "id": "TC_MAN_005",
            "scenario": "Field Validation — Amount",
            "test_case": "Reject zero as amount value",
            "precondition": "1. User is on the Add Transaction form",
            "steps": [
                ("1. Enter \"0\" in Amount field", "0"),
                ("2. Tap \"Save\" button", ""),
                ("3. Observe validation feedback", ""),
            ],
            "expected": "Inline validation error: amount must be greater than 0. Form is not submitted",
            "postcondition": "User remains on the form",
        },
        {
            "id": "TC_MAN_006",
            "scenario": "Field Validation — Amount",
            "test_case": "Reject non-numeric input for amount",
            "precondition": "1. User is on the Add Transaction form",
            "steps": [
                ("1. Enter non-numeric text in Amount field", "abc"),
                ("2. Tap \"Save\" button", ""),
                ("3. Observe validation feedback", ""),
            ],
            "expected": "Inline validation error: amount must be numeric. Form is not submitted",
            "postcondition": "User remains on the form",
        },
        {
            "id": "TC_MAN_007",
            "scenario": "Date Field Behavior",
            "test_case": "Date field defaults to today's date",
            "precondition": "1. User opens the Add Transaction form",
            "steps": [
                ("1. Open the Add Transaction form", ""),
                ("2. Observe the Date field value", ""),
                ("3. Verify it matches today's date", ""),
            ],
            "expected": "Date field is pre-filled with today's date (FR-50)",
            "postcondition": "Date field correctly defaulted",
        },
        {
            "id": "TC_MAN_008",
            "scenario": "Date Field Behavior",
            "test_case": "Date picker allows selecting a different date",
            "precondition": "1. User is on the Add Transaction form",
            "steps": [
                ("1. Tap the Date field", ""),
                ("2. Date picker opens", ""),
                ("3. Select a different date and confirm", "Yesterday's date"),
            ],
            "expected": "Date picker opens. User can select a different date. The selected date is applied to the form",
            "postcondition": "Date field updated with selected date",
        },
        {
            "id": "TC_MAN_009",
            "scenario": "Post-Submission Behavior",
            "test_case": "Form clears after successful submission",
            "precondition": "1. User just submitted a valid transaction",
            "steps": [
                ("1. Submit a valid transaction (amount: 25000)", "25000"),
                ("2. Open the form again via FAB", ""),
                ("3. Observe all field values", ""),
            ],
            "expected": "All form fields are cleared/reset. Amount is empty. Date defaults to today. Ready for another entry",
            "postcondition": "Form is clean for new entry",
        },
        {
            "id": "TC_MAN_010",
            "scenario": "Undo Functionality",
            "test_case": "Undo snackbar appears for 5 seconds after submission",
            "precondition": "1. Transaction just submitted successfully",
            "steps": [
                ("1. Submit a valid transaction", "Amount: Rp25.000"),
                ("2. Observe the bottom of the screen", ""),
                ("3. Wait 5 seconds and observe snackbar disappearance", ""),
            ],
            "expected": "An undo snackbar appears at the bottom with message and \"Undo\" action. Snackbar disappears after 5 seconds",
            "postcondition": "Snackbar lifecycle correct",
        },
        {
            "id": "TC_MAN_011",
            "scenario": "Undo Functionality",
            "test_case": "Tap \"Undo\" to reverse the last submitted transaction",
            "precondition": "1. Transaction just submitted\n2. Undo snackbar is visible",
            "steps": [
                ("1. Submit a transaction of Rp25.000", "Rp25.000"),
                ("2. Tap \"Undo\" on the snackbar within 5 seconds", ""),
                ("3. Check dashboard balance and transaction list", ""),
            ],
            "expected": "Transaction is removed. Remaining balance is restored. Transaction disappears from the list",
            "postcondition": "Transaction reversed. Balance restored",
        },
        {
            "id": "TC_MAN_012",
            "scenario": "IDR Formatting",
            "test_case": "Accept IDR-formatted amount input (e.g., 1.500.000)",
            "precondition": "1. User is on the Add Transaction form",
            "steps": [
                ("1. Enter amount with IDR period formatting", "1.500.000"),
                ("2. Tap \"Save\" button", ""),
                ("3. Verify saved transaction amount on dashboard", ""),
            ],
            "expected": "Amount is correctly parsed as Rp1,500,000 and saved. Dashboard balance reflects the correct amount",
            "postcondition": "Amount Rp1,500,000 saved correctly",
        },
    ],
})

# ═══════════════════════════════════════════════════════════════════
# MODULE 7: SETTINGS (F7) — P1
# ═══════════════════════════════════════════════════════════════════
modules.append({
    "sheet_name": "Settings",
    "module_name": "Settings — Budget & App Management (F7)",
    "test_cases": [
        {
            "id": "TC_SET_001",
            "scenario": "Settings Screen Layout",
            "test_case": "Verify Settings screen displays all sections",
            "precondition": "1. App is open\n2. Onboarding completed",
            "steps": [
                ("1. Navigate to Settings via bottom navigation", ""),
                ("2. Observe the Settings screen sections", ""),
                ("3. Verify sections: Budget, Notification Capture, General", ""),
            ],
            "expected": "Settings screen displays organized sections including: Budget settings, App whitelist, Regex rules, Permission status, and Service status",
            "postcondition": "Settings screen loaded",
        },
        {
            "id": "TC_SET_002",
            "scenario": "Budget Management",
            "test_case": "View current daily budget limit in Settings",
            "precondition": "1. Budget set to Rp100.000 during onboarding",
            "steps": [
                ("1. Open Settings", ""),
                ("2. Navigate to Budget section", ""),
                ("3. Verify displayed budget value", ""),
            ],
            "expected": "Current daily budget limit (Rp100.000) is displayed correctly",
            "postcondition": "Budget value visible in Settings",
        },
        {
            "id": "TC_SET_003",
            "scenario": "Budget Management",
            "test_case": "Update daily budget and verify immediate recalculation (EC-07)",
            "precondition": "1. Current budget: Rp100.000\n2. Spent today: Rp60.000\n3. Remaining: Rp40.000",
            "steps": [
                ("1. Change budget from Rp100.000 to Rp200.000", "New budget: Rp200.000"),
                ("2. Save the change", ""),
                ("3. Return to dashboard and check Remaining Balance", ""),
            ],
            "expected": "Budget updated to Rp200.000. Remaining Balance immediately recalculated: Rp200.000 - Rp60.000 = Rp140.000 (FR-60). Toast: \"Budget updated.\"",
            "postcondition": "Budget updated. Balance recalculated",
        },
        {
            "id": "TC_SET_004",
            "scenario": "Budget Validation",
            "test_case": "Reject non-positive budget value in Settings",
            "precondition": "1. User is editing budget in Settings",
            "steps": [
                ("1. Enter \"0\" as the new budget value", "0"),
                ("2. Tap Save", ""),
                ("3. Observe validation feedback", ""),
            ],
            "expected": "Validation error: budget must be a positive number. Budget is not saved",
            "postcondition": "Previous budget value retained",
        },
        {
            "id": "TC_SET_005",
            "scenario": "App Whitelist Management",
            "test_case": "View app whitelist with ON/OFF toggles",
            "precondition": "1. Settings screen is open",
            "steps": [
                ("1. Navigate to App Whitelist section in Settings", ""),
                ("2. Observe the list of configured apps", ""),
                ("3. Verify each app has a toggle switch", ""),
            ],
            "expected": "All configured apps (predefined + custom) are displayed with ON/OFF toggles (FR-61)",
            "postcondition": "Whitelist visible",
        },
        {
            "id": "TC_SET_006",
            "scenario": "App Whitelist Management",
            "test_case": "Toggle a predefined app OFF — stops processing its notifications",
            "precondition": "1. GoPay is ON in whitelist\n2. Service is active",
            "steps": [
                ("1. Toggle GoPay to OFF in whitelist", ""),
                ("2. Trigger a GoPay notification", "GoPay Rp10.000"),
                ("3. Check if transaction was created", ""),
            ],
            "expected": "GoPay notifications are no longer processed. No transaction created from the GoPay notification. Changes take effect immediately",
            "postcondition": "GoPay disabled in whitelist",
        },
        {
            "id": "TC_SET_007",
            "scenario": "App Whitelist Management",
            "test_case": "Add a custom app to the whitelist",
            "precondition": "1. User is in App Whitelist settings",
            "steps": [
                ("1. Tap \"Add App\" button", ""),
                ("2. Enter package name and display name", "com.example.bank / Example Bank"),
                ("3. Save the new app", ""),
            ],
            "expected": "Custom app \"Example Bank\" appears in the whitelist with toggle ON. Ready to receive notifications (FR-61)",
            "postcondition": "Custom app added to whitelist",
        },
        {
            "id": "TC_SET_008",
            "scenario": "App Whitelist Management",
            "test_case": "Remove a custom app from the whitelist",
            "precondition": "1. A custom app exists in the whitelist",
            "steps": [
                ("1. Locate the custom app in the whitelist", "Example Bank"),
                ("2. Tap \"Remove\" or swipe to delete", ""),
                ("3. Confirm removal if prompted", ""),
            ],
            "expected": "Custom app is removed from the whitelist. It no longer appears in the list",
            "postcondition": "Custom app removed",
        },
        {
            "id": "TC_SET_009",
            "scenario": "App Whitelist Management",
            "test_case": "Predefined apps can be toggled but cannot be deleted",
            "precondition": "1. User is in App Whitelist settings",
            "steps": [
                ("1. Locate a predefined app (e.g., GoPay)", ""),
                ("2. Verify toggle switch is available", ""),
                ("3. Verify no \"Delete\" option exists for predefined apps", ""),
            ],
            "expected": "Predefined apps (GoPay, OVO, etc.) have toggle switches but no delete option. They can only be toggled ON/OFF",
            "postcondition": "Predefined apps protected from deletion",
        },
        {
            "id": "TC_SET_010",
            "scenario": "Regex Rule Management",
            "test_case": "View regex rules for a whitelisted app (FR-62)",
            "precondition": "1. A whitelisted app with regex rules exists",
            "steps": [
                ("1. In Settings, tap on a whitelisted app (e.g., GoPay)", ""),
                ("2. Observe the list of regex rules", ""),
                ("3. Verify rule details: pattern, description, priority", ""),
            ],
            "expected": "List of associated regex rules is displayed for the selected app, showing pattern, description, and priority",
            "postcondition": "Regex rules visible",
        },
        {
            "id": "TC_SET_011",
            "scenario": "Regex Rule Management",
            "test_case": "Add a custom regex rule (FR-24)",
            "precondition": "1. User is viewing regex rules for an app",
            "steps": [
                ("1. Tap \"Add Rule\" button", ""),
                ("2. Enter pattern, description, and priority", "Pattern: Rp([\\d.]+) / Desc: Amount / Priority: 1"),
                ("3. Save the new rule", ""),
            ],
            "expected": "New rule is added to the list. Changes take effect immediately for subsequent notifications",
            "postcondition": "Custom rule saved and active",
        },
        {
            "id": "TC_SET_012",
            "scenario": "Regex Rule Management",
            "test_case": "Edit an existing regex rule",
            "precondition": "1. At least one regex rule exists for an app",
            "steps": [
                ("1. Tap on an existing regex rule", ""),
                ("2. Modify the pattern or description", "Updated pattern"),
                ("3. Save changes", ""),
            ],
            "expected": "Rule is updated. Changes take effect immediately for subsequent notifications",
            "postcondition": "Rule updated",
        },
        {
            "id": "TC_SET_013",
            "scenario": "Regex Rule Management",
            "test_case": "Delete a regex rule",
            "precondition": "1. A regex rule exists for an app",
            "steps": [
                ("1. Select a regex rule", ""),
                ("2. Tap \"Delete\" or swipe to delete", ""),
                ("3. Confirm deletion if prompted", ""),
            ],
            "expected": "Rule is removed. Changes take effect immediately. Subsequent notifications no longer matched by this rule",
            "postcondition": "Rule deleted",
        },
        {
            "id": "TC_SET_014",
            "scenario": "Regex Validation",
            "test_case": "Reject invalid regex syntax on save",
            "precondition": "1. User is adding/editing a regex rule",
            "steps": [
                ("1. Enter an invalid regex pattern", "([unclosed"),
                ("2. Tap Save", ""),
                ("3. Observe validation feedback", ""),
            ],
            "expected": "Validation error: invalid regex syntax. Rule is not saved",
            "postcondition": "Invalid rule rejected",
        },
        {
            "id": "TC_SET_015",
            "scenario": "Permission & Service Status",
            "test_case": "Notification Access permission status displayed in Settings (FR-64)",
            "precondition": "1. Settings screen is open",
            "steps": [
                ("1. Open Settings", ""),
                ("2. Locate permission status indicator", ""),
                ("3. Verify it shows current state", ""),
            ],
            "expected": "Permission status clearly shows \"Granted\" or \"Not Granted\" (FR-63)",
            "postcondition": "Status displayed correctly",
        },
        {
            "id": "TC_SET_016",
            "scenario": "Permission & Service Status",
            "test_case": "Re-grant permission link navigates to system settings (FR-63)",
            "precondition": "1. Permission has been revoked",
            "steps": [
                ("1. In Settings, tap \"Re-grant Permission\" link", ""),
                ("2. Observe system settings page", ""),
                ("3. Grant permission and return to app", ""),
            ],
            "expected": "System Notification Access settings page opens. After granting, app detects permission change",
            "postcondition": "Permission re-granted",
        },
        {
            "id": "TC_SET_017",
            "scenario": "Permission & Service Status",
            "test_case": "Background service status displayed in Settings (FR-64)",
            "precondition": "1. Settings screen is open",
            "steps": [
                ("1. Open Settings", ""),
                ("2. Locate service status indicator", ""),
                ("3. Verify it shows Active/Inactive correctly", ""),
            ],
            "expected": "Background listener service status clearly shows \"Active\" or \"Inactive\"",
            "postcondition": "Service status accurately displayed",
        },
    ],
})

# ═══════════════════════════════════════════════════════════════════
# MODULE 8: NOTIFICATION LOG (F8) — P1
# ═══════════════════════════════════════════════════════════════════
modules.append({
    "sheet_name": "Notification Log",
    "module_name": "Notification Log & Diagnostics (F8)",
    "test_cases": [
        {
            "id": "TC_NL_001",
            "scenario": "Notification History Access",
            "test_case": "Access Notification History screen from Settings",
            "precondition": "1. App is open\n2. Onboarding completed",
            "steps": [
                ("1. Navigate to Settings", ""),
                ("2. Tap \"Notification History\" menu item", ""),
                ("3. Observe the screen that opens", ""),
            ],
            "expected": "Notification History screen opens showing a list of recent notifications from whitelisted apps",
            "postcondition": "User is on Notification History screen",
        },
        {
            "id": "TC_NL_002",
            "scenario": "Notification List Display",
            "test_case": "Last 100 notifications displayed, newest first",
            "precondition": "1. Multiple whitelisted notifications have been received",
            "steps": [
                ("1. Open Notification History screen", ""),
                ("2. Observe the list ordering", ""),
                ("3. Scroll to verify up to 100 entries", ""),
            ],
            "expected": "List shows up to the last 100 notifications from whitelisted apps in reverse chronological order (newest first)",
            "postcondition": "List correctly populated",
        },
        {
            "id": "TC_NL_003",
            "scenario": "Notification Entry Information",
            "test_case": "Each entry shows app name, timestamp, preview, and parsed status",
            "precondition": "1. At least one notification exists in the log",
            "steps": [
                ("1. View a notification entry in the list", ""),
                ("2. Verify all displayed fields", ""),
                ("3. Verify parsed/unmatched status icon", ""),
            ],
            "expected": "Each entry shows: app name, timestamp, truncated notification text preview, and parsed/unmatched status icon",
            "postcondition": "Entry information complete",
        },
        {
            "id": "TC_NL_004",
            "scenario": "Notification Detail Expansion",
            "test_case": "Tap notification entry to see full text",
            "precondition": "1. Notification entries exist in the log",
            "steps": [
                ("1. Tap on a notification entry", ""),
                ("2. Observe the expanded view", ""),
                ("3. Verify full notification text is shown", ""),
            ],
            "expected": "Full notification text is displayed when entry is tapped/expanded",
            "postcondition": "Full text visible",
        },
        {
            "id": "TC_NL_005",
            "scenario": "Unmatched Notification Highlighting",
            "test_case": "Unmatched notifications are highlighted with amber/yellow",
            "precondition": "1. Both parsed and unmatched notifications exist",
            "steps": [
                ("1. Open Notification History", ""),
                ("2. Identify unmatched notification entries", ""),
                ("3. Verify visual highlighting", ""),
            ],
            "expected": "Unmatched notifications are highlighted (e.g., yellow/amber background) clearly distinguishing them from successfully parsed ones",
            "postcondition": "Highlighting correct",
        },
        {
            "id": "TC_NL_006",
            "scenario": "Parsed Notification Link",
            "test_case": "Parsed notification links to the created transaction",
            "precondition": "1. A successfully parsed notification exists",
            "steps": [
                ("1. Tap on a parsed notification entry", ""),
                ("2. In the expanded view, locate the linked transaction", ""),
                ("3. Tap the transaction link", ""),
            ],
            "expected": "Linked transaction is shown and tappable. Tapping navigates to the transaction detail screen",
            "postcondition": "Navigation to transaction detail works",
        },
        {
            "id": "TC_NL_007",
            "scenario": "Unmatched Count Badge",
            "test_case": "Unmatched count badge appears in Settings menu",
            "precondition": "1. Unmatched notifications exist in the last 7 days",
            "steps": [
                ("1. Open the Settings screen", ""),
                ("2. Locate the \"Notification History\" menu item", ""),
                ("3. Observe badge/count indicator", ""),
            ],
            "expected": "A count badge is displayed on the Notification History menu item showing the number of unmatched notifications in the last 7 days",
            "postcondition": "Badge correctly reflects unmatched count",
        },
        {
            "id": "TC_NL_008",
            "scenario": "Empty State",
            "test_case": "Empty state when no notifications have been logged",
            "precondition": "1. No whitelisted notifications have been received yet",
            "steps": [
                ("1. Open Notification History", ""),
                ("2. Observe the empty list", ""),
                ("3. Verify empty state message", ""),
            ],
            "expected": "Empty state message is displayed (e.g., \"No notifications logged yet\")",
            "postcondition": "Empty state correctly shown",
        },
    ],
})

# ═══════════════════════════════════════════════════════════════════
# MODULE 9: DUPLICATE DETECTION (F9) — P2
# ═══════════════════════════════════════════════════════════════════
modules.append({
    "sheet_name": "Duplicate Detection",
    "module_name": "Duplicate Transaction Detection (F9)",
    "test_cases": [
        {
            "id": "TC_DUP_001",
            "scenario": "Duplicate Flag",
            "test_case": "Second same-amount transaction within 60s is flagged as possible duplicate (BR-05)",
            "precondition": "1. Service active\n2. Whitelisted app configured",
            "steps": [
                ("1. Trigger a whitelisted notification for Rp50.000", "Rp50.000 from GoPay"),
                ("2. Within 60 seconds, trigger another notification for Rp50.000", "Rp50.000 from BCA"),
                ("3. Check the second transaction on dashboard", ""),
            ],
            "expected": "Second transaction is saved but flagged with a \"Possible Duplicate\" badge. User is not blocked from keeping it (EC-01)",
            "postcondition": "Duplicate flag applied to second transaction",
        },
        {
            "id": "TC_DUP_002",
            "scenario": "Duplicate Badge on Dashboard",
            "test_case": "Duplicate-flagged transaction shows warning icon/banner",
            "precondition": "1. A duplicate-flagged transaction exists",
            "steps": [
                ("1. Open the Home Dashboard", ""),
                ("2. Locate the duplicate-flagged transaction in the list", ""),
                ("3. Verify the visual warning indicator", ""),
            ],
            "expected": "Duplicate-flagged transaction displays an additional warning icon or banner (e.g., \"Possible Duplicate\"). Combined state visible if also unverified (\"Unverified • Possible duplicate\")",
            "postcondition": "Warning indicator visible",
        },
        {
            "id": "TC_DUP_003",
            "scenario": "Dismiss Duplicate Flag",
            "test_case": "User dismisses duplicate flag — confirms it's a separate transaction",
            "precondition": "1. Duplicate-flagged transaction detail is open",
            "steps": [
                ("1. Open the duplicate-flagged transaction", ""),
                ("2. Tap \"Dismiss\" or \"Not a duplicate\" action", ""),
                ("3. Verify flag is removed", ""),
            ],
            "expected": "Duplicate flag is removed. Transaction remains as a separate, normal entry",
            "postcondition": "Flag dismissed. Transaction retained",
        },
        {
            "id": "TC_DUP_004",
            "scenario": "Delete Duplicate",
            "test_case": "User deletes a duplicate transaction",
            "precondition": "1. Duplicate-flagged transaction exists",
            "steps": [
                ("1. Open the duplicate-flagged transaction", ""),
                ("2. Tap \"Delete\" action", ""),
                ("3. Verify transaction is removed and balance recalculated", ""),
            ],
            "expected": "Transaction is deleted. Remaining balance is recalculated. Duplicate flag concept resolved",
            "postcondition": "Duplicate removed. Balance corrected",
        },
        {
            "id": "TC_DUP_005",
            "scenario": "No Auto-Suppression",
            "test_case": "Duplicate detection never auto-deletes — user always decides",
            "precondition": "1. Two same-amount transactions within 60s",
            "steps": [
                ("1. Trigger two notifications with same Rp25.000 within 60s", "2x Rp25.000"),
                ("2. Verify both transactions exist on dashboard", ""),
                ("3. Confirm neither was auto-deleted", ""),
            ],
            "expected": "Both transactions are saved. The second is flagged but NOT auto-suppressed or auto-deleted. User decides the outcome",
            "postcondition": "Both transactions present",
        },
        {
            "id": "TC_DUP_006",
            "scenario": "Manual Entry Exemption",
            "test_case": "Manual transactions are not flagged as duplicates",
            "precondition": "1. Auto-captured transaction for Rp50.000 exists",
            "steps": [
                ("1. Manually enter a transaction for Rp50.000 within 60s", "Rp50.000"),
                ("2. Save the manual transaction", ""),
                ("3. Check for duplicate flag on manual entry", ""),
            ],
            "expected": "Manual transaction is NOT flagged as a duplicate. Duplicate detection only applies to auto-captured transactions",
            "postcondition": "No false flag on manual entry",
        },
    ],
})

# ═══════════════════════════════════════════════════════════════════
# MODULE 10: BATTERY OPTIMIZATION GUIDANCE (F10) — P2
# ═══════════════════════════════════════════════════════════════════
modules.append({
    "sheet_name": "Battery Guidance",
    "module_name": "Battery Optimization Guidance (F10)",
    "test_cases": [
        {
            "id": "TC_BAT_001",
            "scenario": "Battery Guidance Display",
            "test_case": "Manufacturer-specific battery guidance is shown on supported device",
            "precondition": "1. Device is Xiaomi/Samsung/Huawei\n2. App is installed",
            "steps": [
                ("1. During onboarding or on first service interruption, observe guidance", ""),
                ("2. Verify instructions are specific to the device manufacturer", ""),
                ("3. Verify instructions are clear and actionable", ""),
            ],
            "expected": "Manufacturer-specific instructions are displayed (e.g., Xiaomi: \"Go to Battery → App battery saver → AutoBudget → No restrictions\")",
            "postcondition": "Guidance displayed",
        },
        {
            "id": "TC_BAT_002",
            "scenario": "Manufacturer Detection",
            "test_case": "App detects device manufacturer and shows relevant guidance",
            "precondition": "1. App is running on a Samsung device",
            "steps": [
                ("1. Open battery guidance screen", ""),
                ("2. Verify detected manufacturer is \"Samsung\"", ""),
                ("3. Verify Samsung-specific instructions are shown", ""),
            ],
            "expected": "Device manufacturer is detected at runtime. Samsung-specific battery optimization steps are shown",
            "postcondition": "Correct manufacturer detected",
        },
        {
            "id": "TC_BAT_003",
            "scenario": "Deep Link to Settings",
            "test_case": "Deep link navigates to battery optimization settings",
            "precondition": "1. Battery guidance is displayed",
            "steps": [
                ("1. Tap the deep link / \"Open Settings\" button", ""),
                ("2. Observe the system settings page that opens", ""),
                ("3. Verify it is the battery optimization page", ""),
            ],
            "expected": "Device navigates to battery optimization settings page (where Android APIs allow)",
            "postcondition": "System settings page opened",
        },
        {
            "id": "TC_BAT_004",
            "scenario": "Learn More Link",
            "test_case": "\"Learn more\" link opens dontkillmyapp.com",
            "precondition": "1. Battery guidance screen is visible",
            "steps": [
                ("1. Locate the \"Learn more\" link", ""),
                ("2. Tap the link", ""),
                ("3. Verify the URL opened in browser", ""),
            ],
            "expected": "dontkillmyapp.com opens in the device browser with relevant device-specific instructions",
            "postcondition": "External link opened successfully",
        },
        {
            "id": "TC_BAT_005",
            "scenario": "Re-access from Settings",
            "test_case": "Battery guidance is re-accessible from Settings at any time",
            "precondition": "1. Onboarding completed\n2. App is running",
            "steps": [
                ("1. Navigate to Settings", ""),
                ("2. Locate battery optimization guidance option", ""),
                ("3. Tap to open the guidance", ""),
            ],
            "expected": "Battery optimization guidance screen opens from Settings. Same manufacturer-specific instructions are available",
            "postcondition": "Guidance accessible post-onboarding",
        },
    ],
})


# ═══════════════════════════════════════════════════════════════════
# BUILD THE WORKBOOK
# ═══════════════════════════════════════════════════════════════════

def apply_cell_style(cell, style_dict):
    """Apply a captured style dictionary to a cell."""
    cell.font = copy.copy(style_dict.get("font", Font()))
    cell.fill = copy.copy(style_dict.get("fill", PatternFill()))
    cell.border = copy.copy(style_dict.get("border", Border()))
    cell.alignment = copy.copy(style_dict.get("alignment", Alignment()))


def create_module_sheet(wb, template_ws, module, meta_styles, header_styles, data_styles, col_widths):
    """Create a new sheet for a module based on the template."""
    sheet_name = module["sheet_name"]
    # Create new sheet
    ws = wb.create_sheet(title=sheet_name)

    # ── Copy column widths ──
    for col_letter, width in col_widths.items():
        ws.column_dimensions[col_letter].width = width

    # ── Set row 1 height ──
    ws.row_dimensions[1].height = 15

    # ── Build metadata rows (2-7) ──
    # Row 2: Project Name
    ws.merge_cells("B2:C2")
    ws.merge_cells("D2:G2")
    ws.merge_cells("H2:K7")
    ws["B2"] = "Project Name: "
    ws["D2"] = "AutoBudget"

    # Row 3: Module Name
    ws.merge_cells("B3:C3")
    ws.merge_cells("D3:G3")
    ws["B3"] = "Module Name:"
    ws["D3"] = module["module_name"]

    # Row 4: Reference Document
    ws.merge_cells("B4:C4")
    ws.merge_cells("D4:G4")
    ws["B4"] = "Reference Document:"
    ws["D4"] = "PRD v1.0, MVP v1.0, Stitch Design (AutoBudget)"

    # Row 5: Created by
    ws.merge_cells("B5:C5")
    ws.merge_cells("D5:G5")
    ws["B5"] = "Created by:"
    ws["D5"] = "QA Team (Auto-generated)"

    # Row 6: Date of creation
    ws.merge_cells("B6:C6")
    ws.merge_cells("D6:G6")
    ws["B6"] = "Date of creation:"
    ws["D6"] = "2026-04-14"

    # Row 7: Date of review
    ws.merge_cells("B7:C7")
    ws.merge_cells("D7:G7")
    ws["B7"] = "Date of review:"
    ws["D7"] = ""

    # Apply metadata styles
    for row in range(2, 8):
        ws.row_dimensions[row].height = 20
        for col in range(1, 12):
            cell = ws.cell(row=row, column=col)
            if row in meta_styles and col in meta_styles[row]:
                apply_cell_style(cell, meta_styles[row][col])

    # ── H2:K7 merged cell text ──
    ws["H2"] = ""  # Empty merged area (company logo area in template)

    # ── Row 8: spacer ──
    ws.row_dimensions[8].height = 8

    # ── Row 9: Header ──
    headers = [None, "TEST CASE ID", "TEST SCENARIO", "TEST CASE", "PRE-CONDITION",
               "TEST STEPS", "TEST DATA", "EXPECTED \nRESULT", "POST\nCONDITION",
               "ACTUAL \nRESULT", "STATUS \n(PASS/FAIL)"]
    ws.row_dimensions[9].height = 35
    for col_idx, hdr in enumerate(headers):
        if col_idx == 0:
            continue
        cell = ws.cell(row=9, column=col_idx + 1 if col_idx == 0 else col_idx + 1)
        # Headers go in columns B(2) through K(11)
    
    for col in range(2, 12):
        cell = ws.cell(row=9, column=col)
        cell.value = headers[col - 1]
        if col in header_styles:
            apply_cell_style(cell, header_styles[col])
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # ── Write test case data ──
    current_row = 10
    test_cases = module["test_cases"]
    
    for tc in test_cases:
        start_row = current_row
        end_row = current_row + ROWS_PER_CASE - 1

        # Set row heights
        for r in range(start_row, end_row + 1):
            ws.row_dimensions[r].height = 45

        # Write merged cell-level fields (first row of the block only)
        # B: TEST CASE ID
        ws.cell(row=start_row, column=2, value=tc["id"])
        # C: TEST SCENARIO
        ws.cell(row=start_row, column=3, value=tc["scenario"])
        # D: TEST CASE
        ws.cell(row=start_row, column=4, value=tc["test_case"])
        # E: PRE-CONDITION
        ws.cell(row=start_row, column=5, value=tc["precondition"])
        # H: EXPECTED RESULT
        ws.cell(row=start_row, column=8, value=tc["expected"])
        # I: POST CONDITION
        ws.cell(row=start_row, column=9, value=tc["postcondition"])
        # J: ACTUAL RESULT (blank)
        ws.cell(row=start_row, column=10, value="")
        # K: STATUS (blank)
        ws.cell(row=start_row, column=11, value="")

        # Write step-by-step data (F and G columns, one per row)
        for step_idx, (step_text, test_data) in enumerate(tc["steps"]):
            row = start_row + step_idx
            ws.cell(row=row, column=6, value=step_text)  # F: TEST STEPS
            ws.cell(row=row, column=7, value=test_data)   # G: TEST DATA

        # Apply merges for case-level columns
        # Columns to merge: B, C, D, E, H, I, J, K
        merge_cols = [2, 3, 4, 5, 8, 9, 10, 11]
        for col in merge_cols:
            start_cell = f"{get_column_letter(col)}{start_row}"
            end_cell = f"{get_column_letter(col)}{end_row}"
            ws.merge_cells(f"{start_cell}:{end_cell}")

        # Apply data styles to all cells in the block
        for r in range(start_row, end_row + 1):
            for col in range(1, 12):
                cell = ws.cell(row=r, column=col)
                if col in data_styles:
                    apply_cell_style(cell, data_styles[col])
                # Override alignment for data cells
                cell.alignment = Alignment(
                    horizontal="left" if col not in [2, 10, 11] else "center",
                    vertical="top",
                    wrap_text=True
                )
                cell.border = thin_border

        current_row = end_row + 1

    return ws


# ─── Create all module sheets ────────────────────────────────────
for module in modules:
    create_module_sheet(wb, template_ws, module, meta_styles, header_styles, data_styles, col_widths)

# ─── Remove the original template sheet ──────────────────────────
del wb["Sample Test Case"]

# ─── Save the workbook ───────────────────────────────────────────
output_path = "test-cases.xlsx"
wb.save(output_path)

# ─── Summary ──────────────────────────────────────────────────────
total_cases = sum(len(m["test_cases"]) for m in modules)
print(f"\n[OK] Test cases workbook generated: {output_path}")
print(f"   Total modules: {len(modules)}")
print(f"   Total test cases: {total_cases}")
print(f"   Sheets created:")
for m in modules:
    print(f"     - {m['sheet_name']}: {len(m['test_cases'])} test cases ({m['module_name']})")
