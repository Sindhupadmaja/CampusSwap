# CampusSwap: Demo Accounts

These accounts are created by `python manage.py seed_demo --reset`. Each one has its own password.
You can log in with either the **username** or the **email**.

> These are demo-only passwords for a local classroom project. Never reuse them anywhere real.

## Students

| Username | Password | Name | Program | Email | Good for demoing |
|---|---|---|---|---|---|
| `priya_s` | `Priya#Swap26` | Priya Sharma | Computer Programming | priya.sharma@student.college.ca | **Main demo user.** Sells Python Crash Course, Clean Code and HTML & CSS. Has 1 unread message from Aisha, 4 favourites and a 5★ rating. |
| `arjun_p` | `Arjun#Swap26` | Arjun Patel | Computer Programming | arjun.patel@student.college.ca | Graduating seller with the most listings (CLRS, Database System Concepts, Pragmatic Programmer). Has 1 unread message from Emily. |
| `emily_c` | `Emily#Swap26` | Emily Chen | Computer Programming | emily.chen@student.college.ca | **Buyer view.** Messaging Arjun about COMP 2052 books, has favourites, left a review. |
| `marcus_t` | `Marcus#Swap26` | Marcus Thompson | Business Administration | marcus.t@student.college.ca | Bought Python Crash Course from Priya and left a review. Sells an office chair (1 unread message from Liam). |
| `olivia_w` | `Olivia#Swap26` | Olivia Wong | Business Administration | olivia.wong@student.college.ca | Sells Accounting Principles and a refrigerator that has 2 open reports. |
| `aisha_k` | `Aisha#Swap26` | Aisha Khan | Health Sciences | aisha.khan@student.college.ca | Sells Tortora's A&P, a stethoscope and a Casio calculator. Filed a report. |
| `daniel_n` | `Daniel#Swap26` | Daniel Nguyen | Health Sciences | daniel.nguyen@student.college.ca | Sells Chemistry: The Central Science, Gray's Anatomy and lab coats. |
| `liam_o` | `Liam#Swap26` | Liam O'Connor | Engineering Technology | liam.oconnor@student.college.ca | Sells the TI-84, Rosen's Discrete Math and Giesecke's Technical Drawing. 5★ rating. |
| `mei_l` | `Mei#Swap26` | Mei Lin | Engineering Technology | mei.lin@student.college.ca | Sells Stewart's Calculus, Learning SQL and a drafting compass. |
| `sofia_r` | `Sofia#Swap26` | Sofia Rossi | Graphic Design | sofia.rossi@student.college.ca | Sells The Design of Everyday Things, a desk lamp and a hoodie. |
| `noah_b` | `Noah#Swap26` | Noah Brown | Graphic Design | noah.brown@student.college.ca | Sells Thinking with Type, Don't Make Me Think, headphones and a bike helmet. |
| `zara_h` | `Zara#Swap26` | Zara Hussain | General Arts & Science | zara.hussain@student.college.ca | Has a **free** listing (The Elements of Style, $0) and a sold kettle. |

## Staff

| Username | Password | Role | What they can do |
|---|---|---|---|
| `admin` | `Admin#Swap26` | Superuser | Everything in `/admin/`: users, courses, listings, reports. |
| `mod_jordan` | `Mod#Swap26` | Moderator (staff, in the **Moderators** group) | Sees the **Dashboard** link and the **Moderator tools** box on listings, can hide listings, handle reports, delete reviews and write News in `/admin/`. Can't manage users. |

## What's in the demo data

* **14 courses** across 6 programs (COMP 1030, COMP 2052, BIOL 1101, ACCT 1001, …)
* **45 listings:**
  * **32 real textbooks** with real ISBN-13s and Open Library covers.
  * **13 campus items** with Wikimedia Commons photos.
  * 4 of the listings are already **sold**.
* **11 conversations** (27 messages, 3 unread), **7 reviews** (each from a buyer who messaged the seller first), **18 favourites**, **2 open reports** on the refrigerator.

## Create your own account live

On the **Sign up** page, use any email ending in `.ca` or `.edu`, for example `yourname@student.college.ca`. A `gmail.com` address is rejected on purpose, which shows the student-only rule.
