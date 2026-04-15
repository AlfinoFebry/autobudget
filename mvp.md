# AutoBudget — MVP Feature List

**Version:** 1.0  
**Last Updated:** 2026-04-14  
**Target Platform:** Android (Flutter)  
**Estimated MVP Timeline:** 6–8 weeks

---

## MVP Delivery Summary

| Priority | Feature Count | Estimated Effort |
|----------|--------------|-----------------|
| P0 — Must Have | 5 | ~70% of total effort |
| P1 — Should Have | 3 | ~25% of total effort |
| P2 — Nice to Have | 2 | ~5% of total effort |

### Priority Definitions

- **P0 (Must Have):** The app cannot ship without this feature. It is core to the value proposition or required for basic functionality.
- **P1 (Should Have):** Strongly expected by users and significantly improves the experience, but the app is technically usable without it.
- **P2 (Nice to Have):** Enhances polish or addresses edge cases. Can be deferred to a fast-follow release without impacting launch.

---

## Feature 1: Permission Onboarding Flow

### Feature Description

A guided, first-time-use experience that explains why AutoBudget needs Android Notification Access permission, walks the user through granting it, collects their initial daily budget, and pre-selects common banking/e-wallet apps to monitor.

### User Story

> As a new user, I want a clear and trustworthy explanation of why the app needs to read my notifications, so that I feel confident granting the permission and understand the privacy implications.

### Acceptance Criteria

- [ ] On first launch, the app displays a welcome screen before any permission request.
- [ ] A dedicated screen explains Notification Access in plain language (what data is read, what is ignored, and that nothing leaves the device).
- [ ] Tapping "Grant Access" navigates the user to the Android system Notification Access settings page.
- [ ] When the user returns to the app, the permission status is re-checked automatically.
- [ ] If permission is granted, the user proceeds to the daily budget setup screen.
- [ ] If permission is denied, the user sees a clear warning that only manual entry will be available, with an option to retry or skip.
- [ ] The daily budget screen requires a positive numeric value and does not allow zero.
- [ ] The app whitelist screen shows predefined banking/e-wallet apps with toggles.
- [ ] Completing onboarding lands the user on the dashboard.
- [ ] Onboarding is shown only once; subsequent launches go directly to the dashboard.

### Priority

**P0 — Must Have**

### Dependencies

- Android `BIND_NOTIFICATION_LISTENER_SERVICE` permission declaration in `AndroidManifest.xml`.
- Platform channel or package to detect permission status from Dart.
- Predefined app list with package names and display names seeded in the database.

### Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| Users bounce at the permission screen due to fear or confusion. | Focus on empathetic copywriting. Use a "see how it works" preview or animation before showing the system dialog. Offer a skip option so users can explore the app first. |
| The user grants permission but the system settings screen varies across OEMs. | Test on Samsung, Xiaomi, Huawei, and Pixel. Provide fallback instructions if the deep-link fails. |

### ROI / Impact

**Critical.** The entire auto-capture value proposition depends on permission being granted. A well-designed onboarding directly determines the conversion rate from install to active user. Poor onboarding = dead app.

### Notes

- Consider showing a short animation or diagram illustrating: "Notification → AutoBudget reads amount → Budget updated" to build understanding before asking for permission.
- Battery optimization guidance (manufacturer-specific) should ideally be integrated here but can be deferred to a P1 enhancement.

---

## Feature 2: Background Notification Listener Service

### Feature Description

A persistent Android background service that intercepts push notifications from the user's whitelisted apps, extracts the notification text and metadata, and forwards it to the regex parsing engine. The service must survive app closure and device reboot.

### User Story

> As a user, I want the app to automatically detect my banking notifications even when I'm not actively using it, so that my spending is tracked without any effort on my part.

### Acceptance Criteria

- [ ] The service starts automatically after Notification Access is granted.
- [ ] The service runs as a foreground service with a persistent (low-priority) notification on Android 8+.
- [ ] Incoming notifications are filtered: only whitelisted package names are processed.
- [ ] Non-whitelisted notifications are discarded immediately — no data is stored or logged.
- [ ] The notification text, title, package name, and timestamp are forwarded to the Dart layer via platform channel.
- [ ] The service restarts after device reboot (via `RECEIVE_BOOT_COMPLETED` broadcast receiver).
- [ ] The service restarts if killed by the OS, within the limits of Android's process management.
- [ ] Service status (active/inactive) is visible in Settings.
- [ ] The service does not cause > 2% additional daily battery drain under normal usage (≤ 50 notifications/day).

### Priority

**P0 — Must Have**

### Dependencies

- Notification Access permission granted by user (Feature 1).
- `flutter_notification_listener` package or custom Kotlin platform channel implementation.
- `AndroidManifest.xml` declarations: `BIND_NOTIFICATION_LISTENER_SERVICE`, `FOREGROUND_SERVICE`, `RECEIVE_BOOT_COMPLETED`.

### Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| Aggressive battery optimization on OEM skins (Xiaomi MIUI, Huawei EMUI, Samsung One UI) kills the service. | Use foreground service with notification. Include manufacturer-specific battery optimization instructions (link to dontkillmyapp.com). Test on the top 3 OEM devices. |
| `flutter_notification_listener` package becomes unmaintained or has critical bugs. | Abstract the native bridge behind a Dart interface. If the package fails, swap in a custom Kotlin `NotificationListenerService` with method channel — business logic is unaffected. |
| Android future releases restrict `BIND_NOTIFICATION_LISTENER_SERVICE`. | Monitor Android developer previews. Ensure the manual-entry fallback is always functional so the app degrades gracefully. |

### ROI / Impact

**Critical.** This is the technical engine behind AutoBudget's core value proposition. Without a reliable listener, the app is just another manual expense tracker.

### Notes

- Battery impact testing must be performed on physical devices, not emulators.
- The foreground notification should be minimal and non-intrusive (e.g., "AutoBudget is tracking your spending").
- Consider `WorkManager` as an additional restart mechanism if the foreground service approach is insufficient on certain devices.

---

## Feature 3: Regex Parsing Engine

### Feature Description

A configurable pattern-matching engine that processes raw notification text and extracts structured transaction data: amount (required), merchant/description (optional), and date/time (optional). Ships with predefined profiles for common Indonesian banking and e-wallet apps.

### User Story

> As a user, I want the app to correctly identify the transaction amount and merchant from my bank notifications, so that my spending is logged accurately without me typing anything.

### Acceptance Criteria

- [ ] The engine receives raw notification text and a source package name.
- [ ] It looks up active regex rules for the source package, ordered by priority.
- [ ] The first matching rule extracts at minimum the transaction amount.
- [ ] Extracted amounts handle Indonesian locale formatting (e.g., `Rp1.500.000`, `Rp 25.000`, `IDR 100,000`).
- [ ] If merchant/description is captured, it is trimmed and stored.
- [ ] If no rule matches, the notification is logged as unmatched in the notification log.
- [ ] The engine ships with ≥ 5 working predefined profiles (GoPay, OVO, Dana, BCA, Mandiri).
- [ ] Predefined profiles are tested against ≥ 3 real notification samples each.
- [ ] Users can add custom regex rules from Settings (see Feature 7).
- [ ] Parsing completes in < 50ms per notification.

### Priority

**P0 — Must Have**

### Dependencies

- Notification Listener Service (Feature 2) delivers raw text.
- Dart `RegExp` (standard library — no external dependency).
- Whitelisted app and regex rule data in local database.

### Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| Banks change notification text format without warning. | Log all unmatched notifications. Surface an in-app alert when the unmatched rate for a whitelisted app exceeds a threshold (e.g., > 30% over 7 days). Allow users to create custom rules. |
| Promotional/marketing notifications from e-wallets contain currency amounts and trigger false positives. | Include negative match patterns (exclude text containing "promo", "cashback", "voucher", "diskon"). All auto-captures are Unverified regardless, so the user can delete false positives. |
| Locale-specific number parsing fails on edge cases. | Build a dedicated `parseAmount()` utility with comprehensive unit tests covering: `Rp1.500.000`, `Rp 25,000`, `IDR100000`, `+Rp50.000`, `-Rp50.000`, `Rp1.500.000,00`. |

### ROI / Impact

**High.** Parsing accuracy directly determines user trust. If ≥ 90% of transactions are parsed correctly out-of-the-box, users will rely on the app. Below 70%, they'll stop trusting it and churn.

### Notes

- Consider a "Test Your Regex" screen in Settings where the user can paste a notification and see extracted results in real-time. This could be P1 or post-MVP.
- Maintain a `regex_profiles.json` or equivalent seed data file shipped with the app, making it easy to update rules via app updates.

---

## Feature 4: Auto-Logged Unverified Transactions

### Feature Description

When the regex engine successfully extracts data from a notification, the app automatically creates a new transaction record with status "Unverified." Users can later review, confirm, edit, or delete these transactions.

### User Story

> As a user, I want auto-captured transactions to be clearly marked as unverified, so that I can review and correct any mistakes before trusting my budget numbers.

### Acceptance Criteria

- [ ] A successfully parsed notification creates a `TRANSACTION` record with `source = "auto"` and `status = "unverified"`.
- [ ] The transaction stores: amount, merchant (if extracted), date/time, source package name, and the original notification text.
- [ ] The dashboard updates reactively within 3 seconds of the transaction being saved.
- [ ] Unverified transactions are visually distinct in any transaction list (e.g., icon, badge, text style, or color accent).
- [ ] Tapping an unverified transaction opens a detail view showing extracted data alongside the raw notification text.
- [ ] The detail view offers three actions: **Confirm** (→ Verified), **Edit** (modify fields, then → Verified), **Delete**.
- [ ] Duplicate detection: if a new transaction has the same amount from any whitelisted app within a 60-second window of an existing transaction, the new one is flagged with a duplicate warning badge rather than silently inserted.
- [ ] Confirmed/edited transactions update the remaining balance immediately.
- [ ] Deleted transactions are removed and the balance is recalculated.

### Priority

**P0 — Must Have**

### Dependencies

- Regex Parsing Engine (Feature 3) provides extracted data.
- Local database schema with `TRANSACTION` and `NOTIFICATION_LOG` tables.
- Riverpod state management for reactive UI updates.

### Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| Users ignore unverified transactions and never review them, leading to inaccurate budgets. | Show unverified count as a badge on the dashboard. Consider a daily reminder nudge (P2). Ensure the UX for bulk-confirming is efficient. |
| Duplicate detection is too aggressive, suppressing legitimate same-amount transactions. | Only flag, never auto-suppress. The user always has the final say. Use a narrow time window (60 seconds) and same-source-app constraint to limit false duplicate flags. |

### ROI / Impact

**High.** This feature bridges the gap between "automated but potentially inaccurate" and "user-trusted." The Unverified status is a core business rule that builds user confidence in the system.

### Notes

- Consider batch-confirm functionality: "Confirm all today's transactions" for power users. Can be P1 or post-MVP.
- The raw notification text stored per transaction is essential for debugging regex issues and building user trust ("here's exactly what we read").

---

## Feature 5: Home Dashboard

### Feature Description

The primary screen of the app, showing the user's daily budget status at a glance: budget limit, total spent, remaining balance, and a chronological list of today's transactions. The dashboard updates in real-time as new transactions are captured.

### User Story

> As a user, I want to see my daily budget status at a glance every time I open the app, so that I immediately know how much I can still spend today.

### Acceptance Criteria

- [ ] The dashboard displays three key metrics prominently: **Daily Budget Limit**, **Total Spent Today**, **Remaining Balance**.
- [ ] Remaining Balance = Daily Budget Limit − Total Spent Today.
- [ ] When Remaining Balance < 0, the value displays in red with a negative sign and clear visual emphasis (e.g., red background tint, warning icon).
- [ ] When Remaining Balance > 0 but < 20% of budget, display an amber/yellow warning state.
- [ ] A budget utilization indicator (progress bar or ring) shows the percentage of budget consumed.
- [ ] Below the summary, a scrollable list shows today's transactions in reverse chronological order.
- [ ] Each transaction row shows: amount, merchant/description (or "Unknown"), time, and verification status icon.
- [ ] Unverified transactions are visually distinct (see Feature 4).
- [ ] A floating action button (FAB) or equivalent allows quick access to manual transaction entry.
- [ ] The dashboard loads in < 500ms (warm start) and renders ≤ 100 items at 60fps.
- [ ] Data updates reactively — a new auto-captured transaction appears without pull-to-refresh.

### Priority

**P0 — Must Have**

### Dependencies

- Transaction data in local database (Features 3, 4, 6).
- User settings (daily budget limit) configured (Feature 1 or 7).
- Riverpod providers for reactive state.

### Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| Dashboard becomes cluttered for users with many daily transactions. | Use a concise list item design. Collapse older transactions. Show only today's transactions on the dashboard; full history is a post-MVP feature. |
| Budget amount display feels irrelevant to users who don't set a realistic budget. | Provide guided budget-setting during onboarding (Feature 1). Consider smart defaults based on locale. |

### ROI / Impact

**Critical.** The dashboard is the app's face. Users should feel informed and in control within 2 seconds of opening the app. This screen is the #1 driver of daily active usage and retention.

### Notes

- Visual design should prioritize the remaining balance as the largest / most prominent element — it's the single most important number.
- Consider a "so far today" summary animation on first open (e.g., counter animating from 0 to current spend). Adds delight but is cosmetic — P2.
- Dark mode support is P1 but the color system should be designed for it from day one.

---

## Feature 6: Manual Transaction Entry

### Feature Description

A form-based fallback that allows users to manually log a transaction when auto-capture misses one, or for cash purchases that have no notification.

### User Story

> As a user, I want to manually add a transaction for cash purchases or missed notifications, so that my daily budget remains accurate even when auto-capture doesn't cover everything.

### Acceptance Criteria

- [ ] The entry form is accessible via FAB on the dashboard.
- [ ] Required field: **Amount** (positive number, IDR formatting accepted).
- [ ] Optional fields: **Merchant/Description** (free text), **Date** (defaults to today, date picker available), **Category** (optional, free text or simple dropdown if categories are predefined).
- [ ] Validation: amount must be > 0 and numeric. Show inline error messages for invalid input.
- [ ] On submission, the transaction is saved with `source = "manual"` and `status = "verified"`.
- [ ] The dashboard updates immediately after submission.
- [ ] The form clears after successful submission, ready for another entry.
- [ ] An undo snackbar appears for 5 seconds after submission, allowing quick reversal.

### Priority

**P1 — Should Have**

### Dependencies

- Local database schema with `TRANSACTION` table.
- Dashboard (Feature 5) for displaying the new transaction.

### Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| Users rely on manual entry instead of fixing their notification setup, undermining the app's value prop. | Track the ratio of auto vs. manual transactions locally. If manual > 50% over 7 days, prompt the user to check their notification settings or regex rules. |
| Form is too cumbersome, discouraging users from logging cash transactions. | Minimize required fields (amount only). Pre-fill date. Make the UX as fast as possible (< 3 taps to submit). |

### ROI / Impact

**High.** No auto-capture system is 100% reliable. Manual entry ensures the user always has a way to maintain budget accuracy, which preserves trust and retention.

### Notes

- A "quick amount" keypad (instead of a full form) could be a high-impact polish item (P2). The user taps "+" → types amount → submits. 2 taps, done.
- Categories are intentionally kept simple for MVP. A full category management system is post-MVP.

---

## Feature 7: Settings — Budget & App Management

### Feature Description

A settings screen where users can adjust their daily budget limit, manage the whitelist of monitored apps, and configure regex parsing rules.

### User Story

> As a user, I want to adjust my daily budget and control which apps are monitored, so that the app adapts to my financial situation and banking app usage.

### Acceptance Criteria

**Budget Settings:**
- [ ] The user can view and update their daily budget limit.
- [ ] Changing the budget limit immediately recalculates the remaining balance for today.
- [ ] Input validation: budget must be a positive number.

**App Whitelist Management:**
- [ ] The user sees a list of all configured apps (predefined + custom) with on/off toggles.
- [ ] The user can add a new app by entering its package name and a display name.
- [ ] The user can remove custom apps (predefined apps can be toggled off but not deleted).
- [ ] Changes take effect immediately — the notification listener uses the updated whitelist.

**Regex Rule Management:**
- [ ] For each whitelisted app, the user can view associated regex rules.
- [ ] The user can add a new regex rule with: pattern string, description, and priority.
- [ ] The user can edit or delete existing rules (including predefined ones).
- [ ] Basic regex validation on save (check for valid syntax).
- [ ] Changes take effect immediately for subsequent notifications.

**General:**
- [ ] Notification Access permission status is displayed (granted / not granted).
- [ ] A "Re-grant Permission" link navigates to the system settings if permission was revoked.
- [ ] Background service status is displayed (active / inactive).

### Priority

**P1 — Should Have**

### Dependencies

- Local database: `WHITELISTED_APP`, `REGEX_RULE`, `USER_SETTINGS` tables.
- Notification Listener Service (Feature 2) reads the whitelist dynamically.
- Regex Engine (Feature 3) reads rules dynamically.

### Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| Regex editing is too technical for non-developer users. | Provide clear examples and descriptions for predefined rules. Post-MVP: add a "string template" mode that abstracts regex into fill-in-the-blank patterns. |
| User accidentally deletes a predefined regex rule. | Predefined rules can be reset to default via a "Restore defaults" button per app. |

### ROI / Impact

**Medium–High.** Budget adjustment is essential for ongoing use. Whitelist and regex management enable advanced users to extend the app beyond the predefined profiles, significantly widening the addressable user base.

### Notes

- The regex editor is the most technically challenging UX in the app. For MVP, prioritize functionality over polish. A `TextFormField` with a "Test this pattern" button against sample notification text is sufficient.
- Consider grouping settings into sections: "Budget", "Notification Capture", "About".

---

## Feature 8: Notification Log & Diagnostics

### Feature Description

A diagnostic screen (accessible from Settings) that shows recent notifications received from whitelisted apps, indicating whether each was successfully parsed or not. This helps users debug regex failures and build confidence in the system.

### User Story

> As a user, I want to see what notifications the app received and whether they were parsed correctly, so that I can troubleshoot when a transaction is missed.

### Acceptance Criteria

- [ ] A "Notification History" screen is accessible from Settings.
- [ ] The list shows the last 100 notifications from whitelisted apps, newest first.
- [ ] Each entry shows: app name, timestamp, notification preview text (truncated), and parsed/unmatched status icon.
- [ ] Tapping an entry expands to show the full notification text.
- [ ] Unmatched notifications are highlighted (e.g., yellow/amber background).
- [ ] If a notification was successfully parsed, the linked transaction is shown (tappable to navigate to transaction detail).
- [ ] A count badge on the Settings menu item shows the number of unmatched notifications in the last 7 days (if > 0).

### Priority

**P1 — Should Have**

### Dependencies

- `NOTIFICATION_LOG` table in local database.
- Notification Listener Service (Feature 2) populates the log.
- Regex Parsing Engine (Feature 3) writes `parsed` status.

### Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| The log grows unbounded and consumes storage. | Auto-prune entries older than 30 days. Cap at 1,000 records, FIFO. |
| Users are confused by raw notification text. | Highlight the extracted portions (amount, merchant) in matched notifications. For unmatched ones, guide the user toward creating a regex rule. |

### ROI / Impact

**Medium.** This feature is the primary tool for users to self-diagnose and fix parsing issues. Without it, a missed transaction is a black box — the user has no idea why it wasn't captured, leading to frustration and churn. With it, the user can see exactly what happened and take corrective action.

### Notes

- This is also invaluable during beta testing. The development team can ask testers to share unmatched notification logs to improve predefined regex profiles for future updates.

---

## Feature 9: Duplicate Transaction Detection

### Feature Description

A lightweight detection mechanism that flags potentially duplicate auto-captured transactions when the same amount appears from any whitelisted app within a 60-second window.

### User Story

> As a user, I want the app to warn me if it captures what might be a duplicate transaction (e.g., from both an SMS and an app push), so that my spending isn't double-counted.

### Acceptance Criteria

- [ ] When a new auto-captured transaction is being saved, the engine checks for existing transactions with the same amount created within the last 60 seconds.
- [ ] If a potential duplicate is found, the new transaction is saved but flagged with a "Possible Duplicate" badge.
- [ ] On the dashboard, duplicate-flagged transactions display an additional warning icon or banner.
- [ ] The user can dismiss the duplicate flag (confirming it's a separate transaction) or delete the duplicate.
- [ ] The detection does NOT auto-suppress or auto-delete — the user always decides.

### Priority

**P2 — Nice to Have**

### Dependencies

- Auto-logged transactions (Feature 4) — detection runs at insert time.
- Local database query capability.

### Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| False duplicate flags on legitimate same-amount transactions (e.g., two coffees in one hour). | Narrow the window (60 seconds) and require same amount as the only condition. The flag is advisory only — never auto-deletes. |
| Over-alerting annoys the user. | Only flag if the time window and amount conditions are both met. Don't flag manual entries. |

### ROI / Impact

**Low–Medium.** Prevents a specific but impactful data quality issue. Users who frequently receive both SMS and app push for the same transaction will especially benefit. The implementation cost is low (a single DB query before insert).

### Notes

- Post-MVP enhancement: allow the user to configure the duplicate detection window or disable it entirely.
- If a transaction is flagged as a possible duplicate AND unverified, the UI should make the combined state clear (e.g., "Unverified • Possible duplicate").

---

## Feature 10: Battery Optimization Guidance

### Feature Description

In-app guidance that helps users disable aggressive battery optimization for AutoBudget on their specific device manufacturer, ensuring the background service is not killed.

### User Story

> As a user on a Xiaomi/Samsung/Huawei phone, I want the app to guide me through the manufacturer-specific settings to keep the background service alive, so that my notifications are captured reliably.

### Acceptance Criteria

- [ ] During onboarding (or on first detection of service interruption), display manufacturer-specific instructions.
- [ ] Detect the device manufacturer at runtime and show relevant guidance (e.g., Xiaomi → "Go to Battery → App battery saver → AutoBudget → No restrictions").
- [ ] Provide a direct deep-link to battery optimization settings where Android APIs allow.
- [ ] Include a "Learn more" link to [dontkillmyapp.com](https://dontkillmyapp.com/) for detailed instructions.
- [ ] The guidance can be re-accessed from Settings at any time.

### Priority

**P2 — Nice to Have**

### Dependencies

- Notification Listener Service (Feature 2) — this feature supports its reliability.
- Device manufacturer detection (`android.os.Build.MANUFACTURER`).

### Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| Manufacturer UIs change between OS versions, making instructions stale. | Link to dontkillmyapp.com as the authoritative external source. Keep in-app instructions generic ("Look for battery optimization settings") with manufacturer-specific tips as best-effort. |
| Users find the instructions too technical or lengthy. | Use screenshots or simple step-by-step carousels. Keep the text concise and action-oriented. |

### ROI / Impact

**Medium.** This indirectly protects the most critical feature (notification capture). On affected devices (Xiaomi, Huawei, Samsung — together representing the majority of the Android market in Southeast Asia), this guidance can be the difference between the app working and the app being perceived as broken.

### Notes

- Prioritize guidance for the top 3 OEMs by market share in the target region (Indonesia): Samsung, Xiaomi (Redmi), and Oppo/Realme.
- Can be deferred from the initial MVP binary if time is tight, but should ship within the first update.

---

## Delivery Readiness Checklist

| Feature | Design Ready | Schema Ready | Dev Estimate | Test Plan | Ship Confidence |
|---------|:---:|:---:|:---:|:---:|:---:|
| F1 — Permission Onboarding | 🟡 Needs wireframes | ✅ | 3–4 days | Manual QA on 3+ devices | 🟢 High |
| F2 — Notification Listener | N/A (background) | ✅ | 5–7 days | Device matrix soak test | 🟡 Medium (OEM variance) |
| F3 — Regex Engine | N/A (logic) | ✅ | 3–4 days | Unit tests + real samples | 🟢 High |
| F4 — Unverified Transactions | 🟡 Needs list item design | ✅ | 2–3 days | Integration test | 🟢 High |
| F5 — Dashboard | 🟡 Needs visual design | ✅ | 4–5 days | Manual QA + perf test | 🟢 High |
| F6 — Manual Entry | 🟡 Needs form design | ✅ | 2–3 days | Form validation tests | 🟢 High |
| F7 — Settings | 🟡 Needs wireframes | ✅ | 3–4 days | Manual QA | 🟢 High |
| F8 — Notification Log | 🟡 Needs list design | ✅ | 2–3 days | Manual QA | 🟢 High |
| F9 — Duplicate Detection | N/A (logic + badge) | ✅ | 1 day | Unit test | 🟢 High |
| F10 — Battery Guidance | 🟡 Needs copy + screenshots | N/A | 1–2 days | Manual QA per OEM | 🟢 High |

**Total estimated development effort:** ~26–35 days (1 developer)

---

## Feature Dependency Graph

```mermaid
graph LR
    F1[F1: Onboarding] --> F2[F2: Notification Listener]
    F2 --> F3[F3: Regex Engine]
    F3 --> F4[F4: Unverified Transactions]
    F4 --> F5[F5: Dashboard]
    F1 --> F5
    F5 --> F6[F6: Manual Entry]
    F2 --> F7[F7: Settings]
    F3 --> F7
    F2 --> F8[F8: Notification Log]
    F3 --> F8
    F4 --> F9[F9: Duplicate Detection]
    F2 --> F10[F10: Battery Guidance]

    style F1 fill:#4CAF50,color:#fff
    style F2 fill:#4CAF50,color:#fff
    style F3 fill:#4CAF50,color:#fff
    style F4 fill:#4CAF50,color:#fff
    style F5 fill:#4CAF50,color:#fff
    style F6 fill:#FFC107,color:#333
    style F7 fill:#FFC107,color:#333
    style F8 fill:#FFC107,color:#333
    style F9 fill:#90CAF9,color:#333
    style F10 fill:#90CAF9,color:#333
```

> 🟢 Green = P0 &nbsp; 🟡 Amber = P1 &nbsp; 🔵 Blue = P2

---

## Recommended Build Order

| Sprint | Duration | Features | Focus |
|--------|----------|----------|-------|
| **Sprint 1** | Week 1–2 | F2 (Listener), F3 (Regex) | Core engine — get notification capture working end-to-end on a test device. |
| **Sprint 2** | Week 3–4 | F4 (Transactions), F5 (Dashboard), F1 (Onboarding) | User-facing MVP — onboarding flow + data display. Testable by beta users at sprint end. |
| **Sprint 3** | Week 5–6 | F6 (Manual Entry), F7 (Settings), F8 (Notification Log) | Complete the P1 feature set. Polish and bug fixes. |
| **Sprint 4** | Week 7–8 | F9 (Duplicates), F10 (Battery), QA & launch prep | P2 features, device testing matrix, Play Store submission. |
