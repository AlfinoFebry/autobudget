# AutoBudget — Product Requirements Document

**Version:** 1.0  
**Last Updated:** 2026-04-14  
**Status:** Draft  
**Author:** Product & Engineering

---

## 1. Overview

AutoBudget is a local-first personal finance mobile application built with Flutter. It eliminates the friction of manual expense tracking by passively listening to Android system notifications from banking and e-wallet apps, extracting transaction data via regex, and automatically updating the user's daily budget. The app prioritizes speed, privacy, and zero-configuration operation — all data stays on-device with no cloud dependency.

### 1.1 Problem Statement

Most budgeting apps fail because they demand consistent manual data entry. Users forget, procrastinate, or abandon the habit within weeks. Meanwhile, every digital transaction already generates a push notification containing all the data needed to track spending. AutoBudget closes this gap by turning passive notification streams into structured financial records — automatically.

### 1.2 Vision

Become the fastest path from "I spent money" to "I know where I stand today" — with zero user effort.

---

## 2. Goals

| # | Goal | Success Metric |
|---|------|---------------|
| G1 | Eliminate manual data entry for ≥80% of daily digital transactions | ≥80% of logged transactions originate from auto-capture |
| G2 | Provide real-time daily budget awareness | Dashboard updates within 3 seconds of notification receipt |
| G3 | Maintain complete data privacy (no cloud, no accounts) | Zero network calls for core functionality |
| G4 | Achieve high retention through low-friction UX | Day-7 retention ≥ 50% (measured via local analytics) |
| G5 | Support the most common Indonesian e-wallet and banking apps at launch | ≥5 predefined app regex profiles ship with the MVP |

## 3. Non-Goals

- **iOS auto-capture.** iOS does not expose notification content to third-party apps. The MVP is Android-only for the core feature; iOS will only support manual entry if ported later.
- **Bank API / Open Banking integrations.** No Plaid, no screen-scraping, no OAuth flows. The notification approach is strictly passive.
- **Cloud sync or multi-device support.** All data lives in a single local database.
- **Investment tracking, multi-currency, or advanced analytics.** The MVP focuses exclusively on daily spend-vs-budget visibility.
- **Shared/family budgets or multi-user accounts.** Single-user only.
- **Automatic categorization via ML.** Transactions are uncategorized in the MVP; manual tagging may be added post-MVP.

---

## 4. User Roles

| Role | Description |
|------|------------|
| **End-User** | The sole user of the app on their personal Android device. Manages their own daily budget, views transactions, and configures notification capture rules. |

There is no admin, moderator, or multi-role hierarchy. Authentication is not required — the device itself is the trust boundary.

---

## 5. Scope

### 5.1 MVP Scope (v1.0)

1. **Onboarding flow** — Guided permission request for Android Notification Access with clear privacy explanation.
2. **Background notification listener** — Persistent service intercepting pushes from whitelisted package names.
3. **Regex parsing engine** — Configurable patterns extracting amount, merchant, and date from notification text.
4. **Auto-logged "Unverified" transactions** — Every captured transaction is flagged until the user confirms it.
5. **Home dashboard** — Daily budget limit, remaining balance (with negative-state styling), and recent transaction list.
6. **Manual transaction entry** — Fallback form for cash or missed transactions.
7. **Settings** — Daily budget limit configuration, whitelisted app management, and regex rule editor.

### 5.2 Out of Scope (Post-MVP)

- iOS notification capture
- Direct bank API integrations (Plaid, Open Banking)
- Cloud synchronization & multi-device support
- Multi-currency support
- Investment or savings goal tracking
- AI/ML-based transaction categorization
- Recurring transaction detection
- Export to CSV/PDF
- Widgets (Android home screen)

---

## 6. User Flows

### 6.1 First-Time Onboarding

```mermaid
flowchart TD
    A[App Launch — First Time] --> B[Welcome Screen]
    B --> C[Explain Notification Access]
    C --> D{User grants permission?}
    D -- Yes --> E[Permission Granted Confirmation]
    D -- No --> F[Show Limited-Mode Warning]
    F --> G[Allow Retry or Skip]
    G -- Retry --> C
    G -- Skip --> H[Manual-Only Mode]
    E --> I[Set Daily Budget Limit]
    H --> I
    I --> J[Select Predefined Bank/E-Wallet Apps]
    J --> K[Dashboard — Ready]
```

### 6.2 Automatic Transaction Capture

```mermaid
sequenceDiagram
    participant OS as Android OS
    participant SVC as Notification Listener
    participant Parser as Regex Engine
    participant DB as Local Database
    participant UI as Dashboard

    OS->>SVC: Push notification received
    SVC->>SVC: Check package name against whitelist
    alt Whitelisted app
        SVC->>Parser: Forward notification text
        Parser->>Parser: Apply regex rules
        alt Match found
            Parser->>DB: Insert transaction (status: Unverified)
            DB->>UI: Notify data change
            UI->>UI: Update remaining balance & list
        else No match
            Parser->>DB: Log raw notification for debugging
        end
    else Not whitelisted
        SVC->>SVC: Silently ignore
    end
```

### 6.3 Manual Transaction Entry

1. User taps "+" button on the dashboard.
2. Form appears with fields: amount (required), merchant/description (optional), date (defaults to today), category (optional).
3. User fills and submits.
4. Transaction is saved as "Verified" (manual entries are trusted by default).
5. Dashboard updates immediately.

### 6.4 Transaction Verification

1. User views transaction list on the dashboard.
2. Unverified transactions are visually distinguished (badge/icon).
3. User taps an unverified transaction.
4. Detail view shows extracted data alongside the original notification text.
5. User can **Confirm** (mark as Verified), **Edit** (correct amount/merchant, then confirm), or **Delete** (false positive).

### 6.5 Budget Exceeded

1. A new transaction causes the remaining balance to go negative.
2. The remaining balance text turns red and shows a negative value.
3. No blocking mechanism — the user can still add transactions.
4. Optional: a subtle in-app notification or visual cue warns the user.

---

## 7. Functional Requirements

### 7.1 Onboarding

| ID | Requirement |
|----|------------|
| FR-01 | The app MUST detect whether Notification Access permission is granted on launch. |
| FR-02 | The app MUST display a clear, non-technical explanation of why Notification Access is needed and what data will be read. |
| FR-03 | The app MUST deep-link the user to the Android Notification Access settings screen. |
| FR-04 | If the user denies permission, the app MUST degrade gracefully to manual-entry-only mode and allow re-prompting from Settings. |
| FR-05 | The onboarding flow MUST collect the user's initial daily budget limit. |
| FR-06 | The onboarding flow SHOULD allow the user to select from a list of predefined banking/e-wallet apps to whitelist. |

### 7.2 Notification Listener Service

| ID | Requirement |
|----|------------|
| FR-10 | The app MUST register a persistent background service using `BIND_NOTIFICATION_LISTENER_SERVICE`. |
| FR-11 | The service MUST filter incoming notifications by package name against the user-managed whitelist. |
| FR-12 | Non-whitelisted notifications MUST be silently ignored (no processing, no logging). |
| FR-13 | The service MUST survive app process death and restart automatically where Android OS permits. |
| FR-14 | The service MUST implement a foreground notification (if required by Android version) to reduce the chance of being killed by the OS. |
| FR-15 | The service MUST handle scenarios where the OS kills it by re-registering on next app open or device boot (via `BOOT_COMPLETED` receiver). |

### 7.3 Regex Parsing Engine

| ID | Requirement |
|----|------------|
| FR-20 | The engine MUST support configurable regex patterns per whitelisted app. |
| FR-21 | Each pattern MUST extract at minimum: transaction amount (numeric). |
| FR-22 | Each pattern SHOULD extract: merchant/description and transaction date/time. |
| FR-23 | The engine MUST ship with ≥5 predefined regex profiles for common Indonesian banks and e-wallets (e.g., GoPay, OVO, Dana, BCA, Mandiri). |
| FR-24 | Users MUST be able to add, edit, and delete custom regex rules from Settings. |
| FR-25 | If no regex pattern matches a whitelisted notification, the raw text MUST be logged for later review (aiding user-created patterns). |
| FR-26 | The engine MUST handle locale-specific number formats (e.g., `Rp1.500.000` with period as thousands separator). |

### 7.4 Transaction Management

| ID | Requirement |
|----|------------|
| FR-30 | Auto-captured transactions MUST be stored with status `Unverified`. |
| FR-31 | Manually entered transactions MUST be stored with status `Verified`. |
| FR-32 | Users MUST be able to confirm, edit, or delete any transaction. |
| FR-33 | Confirming an unverified transaction changes its status to `Verified`. |
| FR-34 | Each transaction record MUST store: amount, merchant/description, date/time, source (auto/manual), status (verified/unverified), and original notification text (if auto-captured). |
| FR-35 | The app MUST support viewing transactions filtered by date (at minimum, today). |

### 7.5 Dashboard

| ID | Requirement |
|----|------------|
| FR-40 | The dashboard MUST display: daily budget limit, total spent today, and remaining balance. |
| FR-41 | The remaining balance MUST turn red (or equivalent negative visual state) when the budget is exceeded. |
| FR-42 | The dashboard MUST display a chronological list of today's transactions. |
| FR-43 | Unverified transactions MUST be visually distinguishable from verified ones in the list. |
| FR-44 | The dashboard MUST update reactively when new transactions are captured in the background. |
| FR-45 | The dashboard SHOULD display a simple progress indicator (e.g., progress bar) showing budget utilization. |

### 7.6 Manual Entry

| ID | Requirement |
|----|------------|
| FR-50 | The app MUST provide a form to manually add a transaction with fields: amount (required), merchant/description (optional), date (default: today). |
| FR-51 | The manual entry form MUST validate that the amount is a positive number. |
| FR-52 | On submission, the transaction is immediately reflected in the dashboard. |

### 7.7 Settings

| ID | Requirement |
|----|------------|
| FR-60 | Users MUST be able to set and update their daily budget limit. |
| FR-61 | Users MUST be able to view, add, and remove whitelisted app package names. |
| FR-62 | Users MUST be able to view, add, edit, and delete regex parsing rules per whitelisted app. |
| FR-63 | Settings SHOULD include a link to re-request Notification Access permission if previously denied. |
| FR-64 | Settings SHOULD display the notification listener service status (active/inactive). |

---

## 8. Business Rules

| ID | Rule |
|----|------|
| BR-01 | Every auto-captured transaction MUST be flagged as "Unverified" until explicitly confirmed or edited by the user. |
| BR-02 | Exceeding the daily budget MUST NOT block further transaction logging. The UI reflects a negative balance state visually. |
| BR-03 | The background service MUST strictly ignore notifications from non-whitelisted apps. No data from non-whitelisted sources may be stored or processed. |
| BR-04 | The daily budget resets at midnight local time each day. |
| BR-05 | If a duplicate transaction is detected (same amount, same source app, within a 60-second window), the app SHOULD flag the second entry and prompt the user rather than auto-inserting it. |
| BR-06 | Deleting a transaction MUST immediately recalculate the remaining daily balance. |

> **Assumption (BR-04):** The budget period is strictly daily. Weekly/monthly budget periods are post-MVP.

---

## 9. Non-Functional Requirements

| Category | Requirement |
|----------|------------|
| **Performance** | Dashboard MUST load in < 500ms from app launch (warm start). Transaction list MUST render ≤ 100 items without perceptible jank (60fps). |
| **Latency** | Auto-captured transactions MUST appear on the dashboard within 3 seconds of notification receipt. |
| **Storage** | The app MUST function with ≤ 50MB of storage for the database, accommodating ≥ 1 year of transactions (~30/day). |
| **Battery** | The background service MUST not cause > 2% additional daily battery drain under normal notification volume (≤ 50 notifications/day). |
| **Offline** | The app MUST be fully functional without any network connectivity — 100% offline-capable. |
| **Reliability** | The notification listener MUST auto-recover after being killed by the OS within 60 seconds or on next user interaction. |
| **Accessibility** | The app SHOULD support dynamic text scaling (Android font size settings). Touch targets MUST be ≥ 48dp. |
| **Localization** | MVP targets Indonesian locale (IDR currency formatting: `Rp`, period as thousands separator). English UI strings as the default with Indonesian as a secondary option. |

---

## 10. Architecture

### 10.1 High-Level Architecture

```mermaid
graph TB
    subgraph Android OS
        NLS[Notification Listener Service<br/>Native Android / Platform Channel]
    end

    subgraph Flutter App
        UI[Presentation Layer<br/>Flutter Widgets + Riverpod]
        BL[Business Logic<br/>Use Cases / Controllers]
        RE[Regex Engine<br/>Pattern Matching]
        REPO[Repository Layer<br/>Data Abstraction]
    end

    subgraph Local Storage
        DB[(SQLite / Isar)]
    end

    NLS -- Platform Channel --> BL
    BL --> RE
    BL --> REPO
    REPO --> DB
    UI --> BL
    BL --> UI
```

### 10.2 Key Architectural Decisions

| Decision | Rationale |
|----------|-----------|
| **Local-first (no backend)** | Privacy, zero-latency, simplicity. No server costs. |
| **SQLite via `drift` or Isar** | Mature, well-supported in Flutter. Drift offers type-safe queries; Isar offers zero-config NoSQL with excellent performance. Either is acceptable. |
| **Riverpod for state management** | Compile-safe, testable, and supports async providers natively — good fit for reactive DB-to-UI flows. |
| **Platform channels for notification listener** | Flutter packages for notification listening (e.g., `flutter_notification_listener`) wrap native Android APIs. If stability issues arise, a custom Kotlin platform channel is the fallback. |
| **Regex over ML for parsing** | Deterministic, inspectable, user-editable, and zero-latency. ML adds complexity without clear benefit for structured notification text. |

### 10.3 Project Structure (Proposed)

```
lib/
├── core/
│   ├── constants/
│   ├── theme/
│   └── utils/           # Number parsing, date helpers
├── data/
│   ├── database/        # Schema, migrations, DAOs
│   ├── models/          # Data classes
│   └── repositories/    # Repository implementations
├── domain/
│   ├── entities/
│   └── usecases/        # Transaction capture, budget calc
├── presentation/
│   ├── onboarding/
│   ├── dashboard/
│   ├── transaction/
│   └── settings/
├── services/
│   ├── notification/    # Listener bridge, parser orchestration
│   └── regex/           # Pattern registry, matching engine
└── main.dart
```

---

## 11. Data Model

### 11.1 Entity-Relationship Diagram

```mermaid
erDiagram
    TRANSACTION {
        int id PK
        double amount
        string merchant
        datetime transactionDate
        string source "auto | manual"
        string status "unverified | verified"
        string rawNotificationText "nullable"
        string sourcePackageName "nullable"
        datetime createdAt
        datetime updatedAt
    }

    WHITELISTED_APP {
        int id PK
        string packageName "unique"
        string displayName
        bool isActive
        datetime createdAt
    }

    REGEX_RULE {
        int id PK
        int whitelistedAppId FK
        string pattern
        string description
        int priority "ordering"
        bool isActive
        datetime createdAt
        datetime updatedAt
    }

    USER_SETTINGS {
        int id PK "singleton row"
        double dailyBudgetLimit
        bool onboardingCompleted
        string locale
        datetime createdAt
        datetime updatedAt
    }

    NOTIFICATION_LOG {
        int id PK
        string packageName
        string title
        string text
        datetime receivedAt
        bool parsed "whether regex matched"
        int transactionId FK "nullable"
    }

    WHITELISTED_APP ||--o{ REGEX_RULE : "has"
    NOTIFICATION_LOG }o--|| TRANSACTION : "may create"
```

### 11.2 Key Notes

- `NOTIFICATION_LOG` stores all incoming whitelisted notifications for debugging and rule refinement, regardless of whether parsing succeeded.
- `USER_SETTINGS` is a singleton table (single row). If additional settings are needed, columns are added rather than rows.
- `REGEX_RULE.priority` determines the order in which patterns are tried for a given app. First match wins.

---

## 12. Integrations

| Integration | Type | Description |
|-------------|------|-------------|
| Android Notification Listener Service | Native OS API | Reads notification content from whitelisted apps via `BIND_NOTIFICATION_LISTENER_SERVICE` permission. |
| Flutter Platform Channel | Internal bridge | Connects the native Kotlin/Java notification listener to the Dart/Flutter layer. |
| `flutter_notification_listener` (or equivalent) | Flutter package | Community package wrapping the native API. Fallback: custom platform channel. |
| `RECEIVE_BOOT_COMPLETED` | Android broadcast | Restarts the listener service after device reboot. |

No third-party cloud services, APIs, or analytics platforms are required for the MVP.

---

## 13. Analytics & Observability

Since the app is fully offline and local-first, traditional cloud analytics are not applicable. However, the following local observability mechanisms are recommended:

| Metric | Storage | Purpose |
|--------|---------|---------|
| Notification capture success rate | Derived from `NOTIFICATION_LOG` | Measures regex effectiveness; surfaces when patterns need updating. |
| Daily transaction count (auto vs. manual) | Derived from `TRANSACTION` | Tracks whether the core automation value prop is delivering. |
| Service uptime / restart count | Local counter in shared preferences | Monitors background service reliability. |
| Unverified → Verified conversion rate | Derived from `TRANSACTION` | Measures user trust in auto-captured data. |

> **Post-MVP consideration:** Optional, opt-in anonymous usage analytics (e.g., Firebase Analytics) for understanding retention and feature usage if the user consents.

---

## 14. Edge Cases & Mitigations

| # | Edge Case | Impact | Mitigation |
|---|-----------|--------|-----------|
| EC-01 | **Duplicate notifications** — User receives both an SMS and an app push for the same transaction. | Double-counted spend, inaccurate balance. | Implement deduplication: if a new auto-captured transaction has the same amount from any whitelisted source within a 60-second window, flag for user review instead of auto-inserting (see BR-05). |
| EC-02 | **Bank changes notification format** — Regex no longer matches. | Transactions are missed; user loses trust in automation. | Log all unmatched notifications from whitelisted apps (`NOTIFICATION_LOG` with `parsed = false`). Surface a Settings-level alert ("X unmatched notifications from [App] this week — review your rules"). |
| EC-03 | **OS kills background service** — Aggressive battery optimization (Xiaomi, Huawei, Samsung). | Notifications are missed while the service is dead. | Use foreground service with persistent notification. Guide user to disable battery optimization for AutoBudget during onboarding. Implement `BOOT_COMPLETED` receiver for restart. |
| EC-04 | **Promotional notifications** — E-wallet sends marketing pushes containing currency amounts. | False-positive transactions pollute the budget. | Regex rules should include negative patterns (e.g., exclude notifications containing "promo", "cashback reward", "voucher"). All auto-captures are Unverified, so the user can delete false positives. |
| EC-05 | **Rapid successive notifications** — Burst of notifications in < 1 second. | Race conditions in DB writes or UI updates. | Queue notification processing with a serial executor. Each notification is processed sequentially. |
| EC-06 | **Very large transaction amounts** — Amounts exceeding standard `double` precision. | Rounding errors. | Use `int` (cents/smallest currency unit) internally. Display formatted output. IDR has no decimal subdivision, so this is low-risk for the initial market. |
| EC-07 | **User changes daily budget mid-day** — Retroactive effect unclear. | User confusion about remaining balance. | Apply the new budget limit immediately. Remaining balance = new limit − today's total spend. Display a brief toast: "Budget updated. Remaining balance recalculated." |

---

## 15. Security & Privacy

| Concern | Mitigation |
|---------|-----------|
| **Notification content is sensitive** | All data stays on-device. No network transmission. No cloud storage. No analytics containing transaction data. |
| **Notification Access permission is broad** | The app filters by whitelist and discards all non-whitelisted data immediately. Clear onboarding messaging explains this. |
| **Local database access** | SQLite/Isar databases are stored in the app's private internal storage directory, inaccessible to other apps without root. |
| **Device theft / physical access** | Post-MVP: optional app-level PIN/biometric lock. For the MVP, the OS-level device lock is the primary barrier. |
| **Data export / backup** | Not in MVP scope, but when implemented, ensure data is exported in a user-controlled, non-auto-synced format. |

---

## 16. Assumptions

| # | Assumption |
|---|-----------|
| A-01 | The user's Android device supports Notification Listener Service (Android 4.3+ / API 18+, effectively all modern devices). |
| A-02 | Target banking and e-wallet apps deliver transaction details in push notification text (not just a generic "You have a new notification" teaser). |
| A-03 | The user is willing to grant Notification Access permission after understanding the privacy implications. |
| A-04 | The daily budget model (as opposed to weekly/monthly) is sufficient for the MVP target audience. |
| A-05 | Indonesian Rupiah (IDR) is the primary currency for the MVP. No currency conversion is needed. |
| A-06 | The user has ≤ 50 transaction-generating notifications per day under normal usage. |
| A-07 | Flutter's platform channel mechanism is stable enough for reliable notification forwarding. If not, a custom Kotlin service with method channels is a viable fallback. |

---

## 17. Dependencies

| Dependency | Type | Risk Level | Notes |
|-----------|------|-----------|-------|
| `flutter_notification_listener` (or similar) | Flutter package | **High** | Core feature dependency. If unmaintained or unstable, requires custom native implementation. |
| `drift` or `isar` | Flutter package | **Low** | Mature, well-maintained. Either is acceptable. |
| `riverpod` | Flutter package | **Low** | Stable, actively maintained state management. |
| Android `BIND_NOTIFICATION_LISTENER_SERVICE` API | OS API | **Medium** | Google has not signaled deprecation, but policy changes are possible. |
| Android `RECEIVE_BOOT_COMPLETED` permission | OS API | **Low** | Longstanding, stable API. |
| Dart `RegExp` | Language built-in | **Negligible** | Standard library. |

---

## 18. Risks & Mitigations

| # | Risk | Likelihood | Impact | Mitigation |
|---|------|-----------|--------|-----------|
| R-01 | Android OS policy restricts Notification Listener access in a future version | Low | Critical | Monitor Android developer blogs and beta releases. The manual-entry fallback ensures the app remains functional. |
| R-02 | Users refuse to grant Notification Access due to privacy concerns | Medium | High | Invest in clear, trustworthy onboarding UX. Emphasize local-only processing. Provide a "try without permission" mode. |
| R-03 | Battery optimization kills the background service on OEM Android skins | High | High | Implement foreground service + persistent notification. Provide manufacturer-specific battery optimization instructions (dontkillmyapp.com). Test on Xiaomi, Samsung, Huawei devices. |
| R-04 | Banks change notification formats frequently, breaking regex rules | Medium | Medium | Ship a curated rule set. Build a notification log + unmatched alert system so users can adapt quickly. Post-MVP: community-contributed rule sets. |
| R-05 | Core Flutter notification listener package becomes unmaintained | Low | High | Abstract the native bridge behind an interface. If the package dies, swap in a custom Kotlin implementation without refactoring business logic. |
| R-06 | False-positive promotional notifications pollute budget data | Medium | Medium | Negative regex patterns + Unverified status + easy delete/bulk-dismiss UI. |

---

## 19. Rollout Plan

### Phase 1: Internal Alpha (Week 1–2)

- Build core features on a single test device.
- Validate notification capture for ≥ 3 banking/e-wallet apps.
- Manual QA for all user flows.

### Phase 2: Closed Beta (Week 3–4)

- Distribute via Firebase App Distribution or direct APK to 10–20 testers.
- Collect feedback on:
  - Permission onboarding clarity
  - Regex accuracy across different bank apps
  - Background service reliability across device manufacturers
- Iterate on regex rules and edge case handling.

### Phase 3: Open Beta / Soft Launch (Week 5–6)

- Publish to Google Play as an open beta or early access.
- Monitor crash reports (via Firebase Crashlytics or Sentry, if opted in).
- Expand predefined regex profiles based on user feedback.

### Phase 4: Production Launch (Week 7–8)

- Graduate from beta to full production listing.
- Publish Play Store listing with clear privacy policy.
- Begin post-MVP feature planning based on user feedback and analytics.

### Release Criteria

- [ ] All FR requirements implemented and tested.
- [ ] Background service survives 24-hour soak test on ≥ 3 device manufacturers.
- [ ] Regex accuracy ≥ 90% on predefined app profiles.
- [ ] No P0/P1 bugs open.
- [ ] Privacy policy published and linked in Play Store listing.
- [ ] Battery impact validated at < 2% daily drain.

---

## Appendix A: Predefined App Profiles (Initial)

| App | Package Name | Notes |
|-----|-------------|-------|
| GoPay (Gojek) | `com.gojek.app` | Transaction notifications include amount and merchant |
| OVO | `ovo.id` | Payment confirmation pushes |
| Dana | `id.dana` | Transfer and payment notifications |
| BCA Mobile | `com.bca` | Typically sends debit alerts |
| Mandiri Online | `id.co.mandiri.online` | Transaction alerts via push |
| ShopeePay | `com.shopee.id` | In-app purchase confirmations |

> **Note:** Exact package names must be verified against current Play Store builds. Regex patterns are maintained in a separate configuration document.

## Appendix B: Glossary

| Term | Definition |
|------|-----------|
| **Auto-capture** | The process of intercepting a system notification and extracting transaction data without user action. |
| **Unverified** | A transaction status indicating the record was auto-captured and has not been reviewed by the user. |
| **Verified** | A transaction status indicating the user has confirmed the record's accuracy. |
| **Whitelist** | The user-managed list of app package names whose notifications should be processed. |
| **Regex rule** | A regular expression pattern associated with a whitelisted app, used to extract structured data from notification text. |
| **Daily budget** | The user-defined maximum spend target for a single calendar day. |
