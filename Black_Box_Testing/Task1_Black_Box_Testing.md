# Task 1 – Test Scenarios and Black-Box Testing

**Application under test:** Campus Records (Flask + SQLite) – features: Registration, Login/Logout, Student CRUD, Search.

## 1. Test scenarios and technique mapping

| ID | Test scenario | Feature | Technique | Why this feature suits the technique |
|---|---|---|---|---|
| TS1 | Register a new account | `/register` | Equivalence Partitioning | Username/password accept ranges of values (valid, too short, duplicate) that fall into clear classes |
| TS2 | Register with length-limit inputs | `/register` | Boundary Value Analysis | Rule `len(username) >= 3` and `len(password) >= 4` has exact numeric boundaries |
| TS3 | Log in with combinations of username/password validity | `/login` | Decision Table | Outcome depends on a combination of two conditions (user exists, password correct) |
| TS4 | Access protected pages while logged out / logged in / after logout | session on `/students`, `/logout` | State Transition | The app has two states (Logged Out, Logged In) changed by events |
| TS5 | Full student record lifecycle (add, search, edit, delete) | `/students*` | Scenario-Based | A realistic user journey through several features |
| TS6 | Unusual / malicious input on forms | `/students/add`, search | Error Guessing | Free-text fields are where developers most often miss validation (blank, script, bad format) |

## 2. Derivation

### 2.1 Equivalence Partitioning (TS1)
Rule from code: username (trimmed) ≥ 3 chars, password ≥ 4 chars, username unique.

| Input | Valid partition | Invalid partitions |
|---|---|---|
| Username | V1: ≥3 chars and not already used | I1: <3 chars; I2: already registered |
| Password | V2: ≥4 chars | I3: <4 chars |

One test per partition: V1+V2 → TC01, I2 → TC02. (I1 and I3 are covered at their edges by BVA, TC03/TC05.)

### 2.2 Boundary Value Analysis (TS2)
| Field | Min valid | Values tested (min-1, min, min+1) |
|---|---|---|
| Username length | 3 | **2** (invalid), **3** (valid), 4 |
| Password length | 4 | **3** (invalid), **4** (valid), 5 |

Selected: username 2 → TC03, username 3 (with password 4) → TC04, password 3 → TC05.

### 2.3 Decision Table (TS3)
Conditions: C1 = username is registered; C2 = password matches that user.

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| C1 Username registered? | Y | Y | N | N |
| C2 Password correct? | Y | N | Y* | N |
| **Action** | Login, redirect to /students | Error "Invalid username or password." | Error (same) | Error (same) |
| Test case | TC06 | TC07 | TC08 | TC09 |

\*For R3 use a password that belongs to another registered user.

### 2.4 State Transition (TS4)
![State diagram](state_transition.png)

| From | Event | To | Test |
|---|---|---|---|
| Logged Out | GET /students | Logged Out (redirect /login) | TC10 |
| Logged Out | Valid login | Logged In | TC06 |
| Logged In | Logout | Logged Out | TC11 |
| Logged Out (after logout) | Browser back / GET /students | Logged Out (redirect /login) | TC11 |

### 2.5 Scenario-Based (TS5)
Main flow: Register → Add student → Search it → Edit it → Delete it (confirm dialog) → Verify gone → TC12.

### 2.6 Error Guessing (TS6)
Guessed weak spots: whitespace-only required field (TC13), script injection in a text field (TC14), invalid email format when the browser's HTML5 check is bypassed (TC15). Extra ideas if you want more: SQL injection in login (`' OR '1'='1`), `%` in search, very long username.

## 3. Test cases

| TC ID | Technique | Scenario | Test data / steps | Expected result |
|---|---|---|---|---|
| TC01 | EP | TS1 | Register: username `student01`, password `pass1234` | Account created; redirected to /students; "Welcome back, student01" shown |
| TC02 | EP | TS1 | Register again with username `student01`, password `pass1234` (log out first) | Stays on register page; flash "Username already exists." |
| TC03 | BVA | TS2 | Register: username `ab` (2 chars), password `abcd` | Rejected; flash "Username must be at least 3 characters and password at least 4." (note: browser `minlength` may block first – see tip) |
| TC04 | BVA | TS2 | Register: username `abc` (3 chars), password `abcd` (4 chars) | Account created; redirected to /students |
| TC05 | BVA | TS2 | Register: username `abcde`, password `abc` (3 chars) | Rejected with the same length error message |
| TC06 | Decision Table R1 | TS3 | Login: `student01` / `pass1234` | Redirected to /students, username shown in header |
| TC07 | Decision Table R2 | TS3 | Login: `student01` / `wrongpass` | Stays on login; "Invalid username or password." |
| TC08 | Decision Table R3 | TS3 | Login: `nouser` / `pass1234` | "Invalid username or password." |
| TC09 | Decision Table R4 | TS3 | Login: `nouser` / `wrongpass` | "Invalid username or password." |
| TC10 | State Transition | TS4 | While logged out open `/students` | Redirected to /login |
| TC11 | State Transition | TS4 | Logged in → click "Log out" → press browser Back / open `/students` | Redirected to /login; student list not shown |
| TC12 | Scenario | TS5 | Add student (`2026-CS-001`, `Ayesha Khan`, `ayesha@example.com`, `Computer Science`) → search `Ayesha` → edit department to `Software Engineering` → delete and accept confirm | "Student added successfully."; search shows 1 record; edit shows "Student updated." with new department; delete shows "Student deleted."; record no longer listed |
| TC13 | Error Guessing | TS6 | Add student with name = 3 spaces, other fields valid | Rejected: "All student fields are required." (browser may accept spaces, server must reject) |
| TC14 | Error Guessing | TS6 | Add student with name `<script>alert(1)</script>` | Saved, but shown as plain text; no alert popup (output escaped) |
| TC15 | Error Guessing | TS6 | Add student with email `notanemail` bypassing HTML5 validation (POST directly, or remove `type="email"` in DevTools) | Expected: rejected as invalid email. **Observed in my run: accepted (201/saved) → defect candidate** |

**Tip for TC03/TC05 (and TC15):** the HTML inputs have `minlength`/`type=email`, so the browser stops the form before the server sees it. To test server-side rules, either remove the attribute in DevTools or send the POST with curl/Postman. Say which you did in your report.

## 4. Pre-checked results (from running the app locally – re-run in your own environment for your screenshots)
I checked these by sending the requests to the running app (not through a browser). The registration, login, logout/redirect, search and XSS-escaping cases behaved as expected; the add/edit/delete flash messages in TC12/TC13 follow the code but you should confirm them in the browser. TC15: server accepted `notanemail`. Also noticed: the `%` search term returns all records (wildcard not escaped) and a 4-space password is accepted – both optional extra defects.
