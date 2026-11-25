# CampusSwap: Final Demo Guide and Q&A Prep

## 1. Guest vs registered member: the short answer

> **A guest can *look*. A member can *interact*.**
> Anyone can browse CampusSwap without an account. Anything that affects another student needs a free account tied to a student email: selling, messaging, saving, reviewing and reporting.

| | Guest (no account) | Registered member |
|---|---|---|
| Browse, search, filter, sort | ✅ | ✅ |
| Course Book Finder | ✅ | ✅ |
| View item details, photos, seller rating, profiles | ✅ | ✅ |
| Recently viewed strip (stored in the session) | ✅ | ✅ |
| Post / edit / mark sold / delete listings | 🔒 | ✅ |
| Message sellers and inbox | 🔒 | ✅ |
| Save favourites | 🔒 | ✅ |
| Rate and review sellers | 🔒 | ✅ |
| Report a listing | 🔒 | ✅ |
| "Picked for you" listings for their program | — | ✅ |

**How it looks in the app:**

* **Guest:** a yellow "You're browsing as a guest" banner and a **GUEST** pill in the navbar. The home page has a "Two ways to use CampusSwap" card. Locked buttons show a 🔒. Clicking one gives a friendly "Members only: log in or create a free student account to ___" message, and after login or sign-up you land **back on the same page** (`?next=`).
* **Member:** no banner. The navbar shows inbox and favourites badges and an avatar menu, and the home page says "Welcome back, Priya" with quick actions.
* Full comparison page: **/guest-vs-member/**

**Why gate it?** Student-only trust (college email), accountability (every message and review has a real profile behind it), spam prevention, and moderation (reports come only from verified students).

**How registration works:**

1. The form asks for name, **student email**, username, program and password (×2), plus agreement to the community guidelines.
2. Validation: the email must end in an allowed college domain, the email and username must be unique (case-insensitive), and the password must pass Django's validators (length, common, numeric, similarity). A live strength meter shows as you type.
3. On success, a `User` and a `Profile` (program) are created in one transaction, the student is logged in automatically, and they are sent back to where they started.
4. Afterwards they can log in with their username **or** email, and reset a forgotten password by email.

## 2. Pre-demo checklist (do this 30 minutes before)

- [ ] **The day before, with internet:** `python manage.py fetch_seed_images` caches all 45 real images
- [ ] `python manage.py seed_demo --reset` gives clean, predictable data
- [ ] `python manage.py test` must end with **`OK`** (84 tests)
- [ ] `python manage.py runserver` and open http://127.0.0.1:8000
- [ ] Open **two browser windows**: a normal one (member) and a **private/incognito** one (guest)
- [ ] Log into `/admin/` as `admin` in a third tab
- [ ] Zoom the browser to 110–125% so the room can read it
- [ ] Have a photo file ready on the desktop for the upload demo
- [ ] No Wi-Fi needed: Bootstrap and the icons are bundled locally

**If something goes wrong live:** run `seed_demo --reset` again (10 seconds) and refresh. Logins are in `DEMO_ACCOUNTS.md` (for example `priya_s` / `Priya#Swap26`, `admin` / `Admin#Swap26`).

## 3. Live demo script (about 4 minutes)

| # | Window | Action | Say |
|---|---|---|---|
| 1 | Guest (incognito) | Home page: point to the banner, the GUEST pill and the "Two ways" card | "A first-time visitor is a guest. They can explore everything without signing up." |
| 2 | Guest | Search `comp1030` (no space) | "Course codes are normalised, so `comp1030`, `COMP-1030` and `COMP 1030` all match. That's a `Q`-object query." |
| 3 | Guest | Apply filter Condition = Good and sort by price | "GET-form filters, pagination, and the sort order is remembered in the session." |
| 4 | Guest | Open *Python Crash Course, 2nd Edition* | "Photos, condition, course, ISBN and the seller's average rating from the `Avg()` aggregate." |
| 5 | Guest | Click **Sign up to contact seller** | "Interacting needs an account. Watch: it'll bring me right back here." |
| 6 | Guest | Type a **gmail.com** email and submit | "Student-only: a non-college email is rejected with a clear message." |
| 7 | Guest | Fix it to `you@student.college.ca` and submit | "Logged in automatically, and back on the same listing. Now the Contact form appears." |
| 8 | New member | Click the heart, then send a message | "Favourites update without a reload (AJAX). Messages go to a per-item conversation." |
| 9 | Member | **Sell** → fill in the form, course `math1185`, drag in a photo, publish | "ModelForm with validation, multi-photo upload checked by Pillow, max 5." |
| 10 | Member | **Mark as sold** | "Sold items leave search results but keep their history." |
| 11 | Normal window | Log in as `priya_s` (password `Priya#Swap26`) → inbox badge (1) → open Aisha's reply about the Tortora book | "Unread count comes from a context processor, and opening the thread marks it read." |
| 12 | Admin tab | Reports → select the two Frigidaire Refrigerator reports → *Resolve: hide listing* | "Customised Django Admin with moderation actions. Three reports auto-hide a listing." |
| 13 | Any | Resize to phone width | "Bootstrap 5 responsive layout: hamburger menu and an off-canvas filter panel." |

## 4. Testing: how we know it won't break

* **84 automated tests** (`python manage.py test`) cover:
  * Guest vs member access: every member page redirects with `?next=`, guest POSTs do nothing, and AJAX returns 401.
  * Registration: student-email rule, duplicate email/username, weak or mismatched passwords, unsafe `next` URLs ignored.
  * Login by username or email, inactive users blocked, logout only by POST, password-reset email.
  * Listings: create with photos, 6 photos rejected, a fake image rejected, bad price or ISBN, editing or deleting someone else's listing gives a 404.
  * Search: course code in any format, ISBN with or without dashes, **garbage input** (`min_price=abc`, `page=999`, SQL-looking strings) never crashes.
  * Messaging permissions (a third party can't read a thread), reviews (must have messaged, one per item, rating 1–5), reports (no duplicates, auto-hide at 3).
  * Admin moderation actions.
* **End-to-end browser test (Playwright):** the full guest → sign-up → favourite → message → sell → sold → logout flow plus the mobile menu, with **zero JavaScript console errors and zero server errors**.
* Friendly custom **404 / 403 / 500** pages, so even a wrong URL looks intentional.

## 5. Likely questions and answers

### Product and scope

**Q: What's the difference between a guest and a registered user?**
A guest can browse, search, use the Course Finder and view details and profiles. A registered student can also post, message, favourite, review and report. We let people look first to lower the barrier, and require an account for interaction so every action is tied to a verified student.

**Q: How do you make sure only students join?**
Sign-up requires an email from an allowed college domain (configurable in `settings.STUDENT_EMAIL_DOMAINS`, for example `georgebrown.ca`), and emails must be unique. Phase 2 would add email verification links: Django can send a signed token link the same way password reset already works.

**Q: Why not just use Facebook Marketplace?**
It isn't student-only, can't be searched by course code or ISBN, and has no idea which books a course requires. Our Course Finder shows every book for COMP 1030 in one place, cheapest first.

**Q: How do you prevent scams?**
Student-only accounts, seller ratings, and reviews limited to buyers who actually messaged the seller (no fake reviews). There is a report button, and 3 independent reports auto-hide a listing until an admin reviews it. Admins can suspend users. Safety tips also appear on every listing and chat.

**Q: Can someone leave a fake review?**
Not easily. You can only review a listing after you've messaged its seller, you can't review your own listing, and a database `UniqueConstraint` allows one review per buyer per listing. A `CheckConstraint` keeps the rating between 1 and 5 even if someone bypasses the form.

**Q: How do buyers pay?**
In person, on campus, for now. That avoids handling money and payment data in a course project. Stripe in-app payments is our Phase 2.

### Technical

**Q: Walk us through the request/response cycle for viewing a listing.**
The browser requests `/listings/5/`. `urls.py` routes it to `listing_detail(request, pk=5)`. The view uses `get_object_or_404` with `select_related` / `prefetch_related`, bumps the view count with an `F()` expression, adds the ID to the session's recently-viewed list, and renders `listing_detail.html` with Bootstrap.

**Q: Why six models? What are ListingPhoto and Favourite?**
The six core models are Profile, Course, Listing, Message, Review and Report. ListingPhoto and Favourite are small supporting tables. A listing can have up to 5 photos, which is a one-to-many relationship, so they can't be a single column. Favourite is the user ↔ listing many-to-many with a timestamp.

**Q: Why extend User with a Profile instead of a custom user model?**
A one-to-one Profile keeps Django's built-in, well-tested `User` and auth system untouched while adding program, photo and bio. A `post_save` signal guarantees every user (even a `createsuperuser`) gets a profile.

**Q: How does search work?**
It combines `Q` objects (OR across title, description, course name, course code and ISBN) with the filters, uses a `Paginator` at 12 per page, and validates every input with a Django `Form`. Course codes are normalised with a regex, so any format matches.

**Q: Why SQLite?**
It's built into Python, needs zero setup, and handles a campus-scale demo easily. Because we only use the Django ORM, switching to PostgreSQL for production is a one-line change in `DATABASES`.

**Q: How are passwords stored?**
They are never stored in plain text. Django hashes them with PBKDF2-SHA256 plus a salt and many iterations. We also enforce Django's password validators.

**Q: What security protections are there?**
* CSRF tokens on every form.
* The ORM uses parameterised queries, preventing SQL injection.
* Template auto-escaping protects against XSS.
* Every state change (delete, mark sold, favourite, logout) is POST-only.
* Ownership checks return a 404 when you try to edit someone else's listing, so it isn't revealed.
* `?next=` redirects are checked against our host to prevent open redirects.
* Uploaded images are verified by Pillow, with size and count limits.

**Q: How do favourites work without a page reload?**
A small JavaScript `fetch()` POSTs to the toggle view with the CSRF token, and the view returns JSON. Without JavaScript, the same form does a normal POST and redirect. Guests get a 401 JSON response and are sent to login.

**Q: Where are sessions and cookies used?**
Recently viewed items (works for guests too), the remembered sort order, the "back to results" link, and of course login sessions.

**Q: How does the unread message count appear on every page?**
A context processor (`market/context_processors.py`) adds `unread_count` and `fav_count` to every template.

**Q: How did you customise the Django Admin?**
List displays with an "open reports" count, filters, search, inline photo previews and reports, editable "hidden" toggles, and custom actions: hide/unhide listings, resolve-and-hide or dismiss-and-restore reports, and suspend/reactivate users.

**Q: How did you test it?**
84 Django `TestCase` tests plus a Playwright browser run of the full user journey. See section 4.

**Q: How would you deploy it?**
Set `DEBUG=0`, a secret key and allowed hosts via environment variables, switch to PostgreSQL, run `collectstatic`, serve with Gunicorn behind Nginx, and store photos on S3-compatible storage.

**Q: Does it work on phones?**
Yes. It uses Bootstrap 5's responsive grid, a hamburger menu, an off-canvas filter panel, 2-column cards and no horizontal scroll at 390px. Phase 2 is a PWA with offline support.

**Q: Is it accessible?**
Semantic headings and landmarks, a skip-to-content link, labels on every input, `aria-live` for messages, visible amber focus rings, a reduced-motion setting respected, and colour contrast suited to the navy/amber palette.

### Process and team

**Q: How did you split the work?**
Uday did the backend: models, views, search and the seed data. Tanu did forms, accounts and uploads: sign-up, login, profile and listing forms, photo uploads. Sindhu did templates, UI and the Admin: Bootstrap styling, favourites and recently viewed, report moderation. All three of us shared testing and documentation. We used Git/GitHub with feature branches.

**Q: What was the hardest part?**
Uploading multiple photos in one form. Django's `ImageField` handles one file, so we wrote a `MultipleImageField` that validates each image with Pillow and enforces the 5-photo limit, counting photos the listing already has when you edit it.

**Q: What would you add next?**
Stripe payments, email notifications for new messages and price drops, email verification on sign-up, a PWA with offline support, and recommendations based on a student's courses. A simple version of that last one already exists as "Picked for you" on the member home page.

**Q: Is the sample data real?**
Yes. The 32 textbooks are real titles with real ISBN-13s (checked on Open Library, and our tests verify every ISBN check digit), shown with their Open Library covers. The other items use freely licensed Wikimedia Commons photos. Every source and licence is on the /credits/ page. The students, prices and conversations are made up for the demo.

### About the statistics slide

**Q: Where do your numbers come from?**
* NACS Student Watch: average spending on course materials, and renting vs buying.
* U.S. PIRG textbook research: students skipping required books and worrying about grades.
* The Chronicle of Higher Education / BestColleges: textbook costs relative to community-college tuition.

*(Tip: have the exact report names and years from your References slide open in case they ask for the year.)*


## 6. Week 12 features: live chat, background jobs, events, scaling

**Live chat (2 minutes).** Log in as `priya_s` in a normal window and `emily_c` in a private window, side by side. Emily opens one of Priya's listings (e.g. Clean Code) and sends a message. Priya's window shows a pop-up and the chat badge goes up without a reload. Open the conversation; when Emily replies, it appears instantly and the footer shows a green *Live* dot.

**Background jobs.** As Priya, My listings → **Email me a CSV**. The page answers at once; the email with the CSV attachment prints in the `runserver` terminal. Every new message also prints a "New message" email there.

**Event stream.** After posting a listing or marking one sold, run `python manage.py consume_events --once` in a second terminal, then log in as `mod_jordan` → Dashboard → **Event stream**.

**Scaling.** Show `docker-compose.yml` and `deploy/nginx.conf`: `docker compose up --build --scale web=3` runs three web servers behind nginx.

### Likely questions

**Why WebSockets instead of refreshing the inbox?** HTTP only answers when the browser asks. A WebSocket stays open, so the server can push a message the moment it's saved.

**What happens to a WebSocket if the server restarts?** The browser reconnects automatically, waiting a little longer each time (1s, 2s, 4s, up to 15s). The footer shows *Reconnecting…* meanwhile.

**Why use Celery for an email?** Sending email can take seconds or fail. The request only queues the job, so the student never waits, and a failed job doesn't crash the page.

**Why `transaction.on_commit`?** If we queued the job before the database saved the listing, the worker could look for a listing that doesn't exist yet.

**Why Kafka and not just a database table?** Kafka keeps an ordered log that many consumers can read at their own pace, so we can add more analytics programs later without changing the website. Locally we use a table with the same consumer command because Kafka isn't installed on our laptops.

**How do several servers share chat?** Redis is the channel layer. A message saved on server 2 is published to Redis, and server 1 delivers it to the student connected there. We tested this with two servers.

**Do I need Redis, RabbitMQ and Kafka to run the demo?** No. Without them: chat uses memory (one server), Celery runs tasks immediately, and events go to a table.
