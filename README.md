# CampusSwap

**Buy and sell used textbooks and campus stuff with other students.**

CampusSwap is a marketplace just for students at our college. Got a textbook you're done with? Post it in a minute. Need the book for `COMP 1030` this term? Search the course code and see who's selling it, cheapest first. Then message the seller and meet somewhere on campus.

![CampusSwap home page](docs/screenshots/home.png)

---

## What you can do

- **Find books for your courses.** Search by course code, book title or ISBN.
- **Sell your old stuff.** Textbooks, calculators, lab coats, lamps, chairs, anything useful to another student.
- **Message sellers.** Ask questions or make an offer. You don't have to share your phone number.
- **Save favourites.** Tap the heart to keep a shortlist of things you need.
- **Check who you're dealing with.** Every seller has a profile with their program and a star rating from past buyers.
- **Stay safe.** Only students can join, and anyone can report a listing that looks wrong.

---

## Just looking? You don't need an account

You can look around as a guest. Search, filter, open any listing and see the photos and seller ratings without signing up.

To post, message, save favourites or leave a review, you need a free student account. A yellow bar at the top reminds you that you're browsing as a guest, and anything that needs an account has a small lock on it.

![Guest vs member](docs/screenshots/guest-vs-member.png)

| | Guest | Student account |
|---|:---:|:---:|
| Search and browse listings | ✓ | ✓ |
| Course Finder | ✓ | ✓ |
| See photos, details and seller ratings | ✓ | ✓ |
| Post items for sale | | ✓ |
| Message sellers | | ✓ |
| Save favourites | | ✓ |
| Rate sellers and report listings | | ✓ |

---

## Finding what you need

### Search

Type a course code, a title or an ISBN into the search bar. You don't have to type the course code perfectly: `comp1030`, `COMP-1030` and `COMP 1030` all work.

Use the filters on the left to narrow it down by category, condition (New, Good, Fair) or price, and sort by newest or cheapest. The site remembers your sort order for next time.

![Search results for comp1030](docs/screenshots/search.png)

### Course Finder

At the start of term, open **Course Finder**, pick your program, then pick a course. You'll see every book listed for it in one place, sorted cheapest first.

![Course Finder](docs/screenshots/course-finder.png)

### Looking at a listing

Each listing shows the photos, price, condition, which course it's for, the ISBN, and the seller with their rating. If you're not logged in, you'll see a box asking you to sign up before you can contact the seller. After you sign up you land right back on the same item.

![A listing as seen by a guest](docs/screenshots/listing.png)

---

## Creating an account

Click **Sign up free** and fill in your name, **your college email**, a username, your program and a password.

You have to use your school email (one that ends in `.ca` or `.edu`). Personal emails like Gmail won't work. That's what keeps CampusSwap students-only.

![Sign-up with a non-student email](docs/screenshots/signup.png)

After that you can log in with either your username or your email. Forgot your password? Use **Forgot password?** on the login page to get a reset link.

---

## Selling something

1. Click **Sell** in the top menu.
2. Add a title, category, price (put `0` if you're giving it away) and condition.
3. If it's for a course, type the course code. Suggestions pop up as you type.
4. Add the ISBN if it's a book, and a short description (highlighting? missing pages? where can you meet?).
5. Drag in up to 5 photos. The first one becomes the cover.
6. Click **Publish listing**.

![Posting a listing](docs/screenshots/sell.png)

Big phone photos are shrunk in the background after you post, so your listing loads quickly for everyone.

Once it sells, open the listing and click **Mark as sold**. It disappears from search but stays in your history. You can also edit it, relist it or delete it. All your items are under **My listings** in the menu, where **Email me a CSV** sends you a spreadsheet of everything you've listed.

![A listing marked as sold](docs/screenshots/sold.png)

---

## Messaging

On any listing, write a message and click **Contact seller**. Every conversation is about one specific item, so sellers know exactly what you're asking about.

Messages arrive live. If someone writes to you while you're on another page, a small pop-up appears in the corner and the chat icon's number goes up, with no need to refresh. If you have the conversation open, the reply just appears.

You also get an email when someone messages you.

![A new message popping up while browsing](docs/screenshots/live-message.png)

![Inbox](docs/screenshots/inbox.png)

![A conversation](docs/screenshots/messages.png)

---

## Your profile and ratings

Your profile shows your name, program, a short bio, what you're selling and your average star rating.

After you've messaged a seller about an item, you can leave them a 1 to 5 star rating with a short comment. You can only review once per item, and you can't review yourself, so the ratings stay honest.

![Profile page](docs/screenshots/profile.png)

---

## Keeping it safe

- **Students only.** You need a college email to sign up.
- **Report button.** If a listing looks like a scam or isn't allowed, click **Report this listing**. If three different students report it, it's hidden automatically until a moderator checks it.
- **Moderators** review reports and can hide listings or suspend accounts.
- **Meet smart.** Meet in a busy, public spot on campus and check the item before you pay.

![Moderators reviewing reports](docs/screenshots/admin.png)

---

## Works on your phone

<img src="docs/screenshots/mobile.png" width="280" alt="CampusSwap on a phone">

The whole site works on mobile. The menu folds up and filters slide in from the side.

---

## Questions

**Does it cost anything?**
No. CampusSwap is free for students.

**How do I pay?**
In person when you meet the seller. CampusSwap doesn't handle payments.

**Can I give stuff away for free?**
Yes, set the price to `0` and it shows as **Free**.

**Someone's not replying. What now?**
Save the item to your favourites and check back, or look for another copy of the same book with Course Finder.

**I saw something sketchy.**
Click **Report this listing** on that item. A moderator will take a look.

---

## Also on the site

- **News** (`/news/`): campus guides and term-start book lists, written by staff in the admin.
- **Dark mode**: the moon button in the top bar. Your choice is remembered.
- **Quick search**: start typing in the Browse search box and the top matches pop up instantly.
- **About this book**: textbook listings show extra details (pages, publisher, first published) pulled live from Open Library.
- **Moderator dashboard** (`/dashboard/`): totals, today's activity, open reports and site activity counts, for moderators only.

## For developers

You need Python 3.10 or newer.

```bash
git clone https://github.com/Sindhupadmaja/CampusSwap.git
cd CampusSwap
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell
# source .venv/bin/activate         # macOS / Linux
pip install -r requirements.txt
copy .env.example .env              # macOS / Linux: cp .env.example .env
python manage.py migrate
python manage.py seed_demo          # adds sample users and listings (real images included)
python manage.py runserver
```

Then open http://127.0.0.1:8000. Sample logins are in [DEMO_ACCOUNTS.md](DEMO_ACCOUNTS.md), for example `priya_s` / `Priya#Swap26`.

| What | How |
|---|---|
| Run the tests | `python manage.py test` |
| Run fully async with Uvicorn | `uvicorn campusswap_site.asgi:application --reload` |
| REST API | http://127.0.0.1:8000/api/v1/ (browsable in the browser) |
| GraphQL | http://127.0.0.1:8000/graphql/ (GraphiQL editor) |
| Background worker | `celery -A campusswap_site worker -l info` (needs `CELERY_BROKER_URL`; without it jobs run straight away) |
| Event consumer | `python manage.py consume_events` (reads Kafka if `KAFKA_BOOTSTRAP_SERVERS` is set, otherwise a local table) |
| Full stack, 3 web servers | `docker compose up --build --scale web=3`, then http://localhost:8080 (nginx, Postgres, Redis, RabbitMQ, Kafka) |
| Source code | https://github.com/Sindhupadmaja/CampusSwap |

Settings like the secret key and debug mode come from `.env` (see `.env.example`), never from the code. GitHub Actions runs the tests on every push (`.github/workflows/ci.yml`).

Built with Django 5, Django Channels, Celery, Kafka, Django REST Framework, Graphene, SQLite/Postgres and Bootstrap 5. `runserver` alone is enough for development: live chat, background jobs and events all fall back to simple built-in versions when Redis, RabbitMQ or Kafka aren't running.

## The team

Made by Group 7:

- **Uday Kumar Reddy Yarradoddi:** models and search, Course Finder, listings, messaging, reviews and reports, moderator dashboard, REST API, async book info, caching, background jobs (Celery)
- **Sindhu Padmaja Dudekula:** design and page layouts, guest experience, favourites, admin moderation, dark mode, News section, live search, live chat (Channels), event stream (Kafka)
- **Tanu Sree Reddy Gavinnolla:** sign-up and login, profiles, forms and photo uploads, roles and permissions, GraphQL, duplicate-safe posting, sample data, Docker, scaling with nginx, CI and deployment

## Credits

Sample book titles and covers come from [Open Library](https://openlibrary.org). Covers belong to their publishers. Photos of other items are from [Wikimedia Commons](https://commons.wikimedia.org) under free licences, and each one is credited on the **Image credits** page in the site footer. The sample students and conversations are made up.
