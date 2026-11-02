"""
Real sample data for the demo.

* Books: real titles and real ISBN-13s. Each one was checked against Open Library
  (openlibrary.org), and the cover image is that edition's cover from the
  Open Library Covers API: https://covers.openlibrary.org/b/id/<cover_id>-L.jpg
* Other items: freely licensed photos from Wikimedia Commons (public domain,
  CC0, CC BY or CC BY-SA). Attribution is shown on the /credits/ page.

Book covers are shown only to identify the exact edition a student is selling,
the same way any used-book marketplace does.
"""

# ---------------------------------------------------------------- students
# username, first, last, email, program, password, bio
STUDENTS = [
    ("priya_s", "Priya", "Sharma", "priya.sharma@student.college.ca", "CP", "Priya#Swap26", "2nd-year Computer Programming. On campus Mon–Thu; happy to meet at the library."),
    ("arjun_p", "Arjun", "Patel", "arjun.patel@student.college.ca", "CP", "Arjun#Swap26", "Final-year CP student, clearing out my shelf before graduation."),
    ("emily_c", "Emily", "Chen", "emily.chen@student.college.ca", "CP", "Emily#Swap26", "1st-year programming student. Looking for cheap COMP 2052 books!"),
    ("marcus_t", "Marcus", "Thompson", "marcus.t@student.college.ca", "BUS", "Marcus#Swap26", "Business Admin, year 2. Selling everything from first year."),
    ("olivia_w", "Olivia", "Wong", "olivia.wong@student.college.ca", "BUS", "Olivia#Swap26", "Accounting major. Books are clean – I use sticky notes, not highlighters."),
    ("aisha_k", "Aisha", "Khan", "aisha.khan@student.college.ca", "HLTH", "Aisha#Swap26", "Pre-nursing. Usually around the Health Sciences building."),
    ("daniel_n", "Daniel", "Nguyen", "daniel.nguyen@student.college.ca", "HLTH", "Daniel#Swap26", "Paramedic program. Fast replies, can meet before 9 am classes."),
    ("liam_o", "Liam", "O'Connor", "liam.oconnor@student.college.ca", "ENG", "Liam#Swap26", "Engineering tech. Find me in the maker lab."),
    ("mei_l", "Mei", "Lin", "mei.lin@student.college.ca", "ENG", "Mei#Swap26", "Electrical engineering tech, 3rd year."),
    ("sofia_r", "Sofia", "Rossi", "sofia.rossi@student.college.ca", "DES", "Sofia#Swap26", "Graphic design student – also selling some dorm stuff."),
    ("noah_b", "Noah", "Brown", "noah.brown@student.college.ca", "DES", "Noah#Swap26", "UX design. Big fan of trading books instead of buying new."),
    ("zara_h", "Zara", "Hussain", "zara.hussain@student.college.ca", "GAS", "Zara#Swap26", "General Arts & Science, transferring next year."),
]

ADMIN = ("admin", "admin@campusswap.local", "Admin#Swap26")
MODERATOR = ("mod_jordan", "Jordan", "Lee", "jordan.lee@campusswap.local", "Mod#Swap26")

COURSES = [
    ("COMP 1030", "Introduction to Programming (Python)", "CP"),
    ("COMP 1045", "Web Development Fundamentals", "CP"),
    ("COMP 2052", "Database Design & SQL", "CP"),
    ("COMP 2130", "Web Application Development (Django)", "CP"),
    ("MATH 1185", "Discrete Mathematics", "CP"),
    ("ACCT 1001", "Financial Accounting I", "BUS"),
    ("MKTG 1003", "Principles of Marketing", "BUS"),
    ("ECON 1002", "Microeconomics", "BUS"),
    ("BIOL 1101", "Anatomy & Physiology I", "HLTH"),
    ("CHEM 1105", "General Chemistry", "HLTH"),
    ("ENGR 1201", "Engineering Graphics", "ENG"),
    ("PHYS 1110", "Physics for Technology", "ENG"),
    ("DSGN 1010", "Design Principles", "DES"),
    ("COMM 1007", "College Communications", "GAS"),
]

# ---------------------------------------------------------------- real books
# key, course, title, author(s), ISBN-13, Open Library cover id, OL edition, seller, price, condition, description
BOOKS = [
    ("pcc", "COMP 1030", "Python Crash Course, 2nd Edition", "Eric Matthes", "9781593279288", 8800209, "OL27335668M", "priya_s", 28, "GOOD", "No Starch Press, 2019. A few pencil notes in the projects section. Great for COMP 1030 labs."),
    ("atbs", "COMP 1030", "Automate the Boring Stuff with Python, 2nd Ed.", "Al Sweigart", "9781593279929", 13806465, "OL47304019M", "arjun_p", 25, "NEW", "Bought it, read two chapters, and the free online version was enough. Like new."),
    ("thinkpy", "COMP 1030", "Think Python, 2nd Edition", "Allen B. Downey", "9781491939369", 8183667, "OL26455778M", "emily_c", 18, "GOOD", "O'Reilly, 2015. Clean pages, slightly bent cover corner."),
    ("gaddis", "COMP 1030", "Starting Out with Python", "Tony Gaddis", "9780321537119", 9808413, "OL18893041M", "priya_s", 22, "FAIR", "Older edition, but the chapters line up with our course outline. Highlighting in chapters 2–5."),
    ("lutz", "COMP 1030", "Learning Python", "Mark Lutz", "9781098171308", 15227378, "OL57549797M", "arjun_p", 55, "NEW", "Latest O'Reilly edition, huge and thorough. Not needed now that I've graduated."),
    ("htmlcss", "COMP 1045", "HTML & CSS: Design and Build Websites", "Jon Duckett", "9781118871645", 12398906, "OL27160315M", "priya_s", 20, "GOOD", "Beautiful full-colour book – the best intro to HTML/CSS."),
    ("jsjq", "COMP 1045", "JavaScript and jQuery: Interactive Front-End Web Development", "Jon Duckett", "9781118871652", 9012736, "OL27557326M", "emily_c", 24, "GOOD", "Companion to the Duckett HTML & CSS book. Can sell both for $40."),
    ("eloquent", "COMP 1045", "Eloquent JavaScript, 3rd Edition", "Marijn Haverbeke", "9781593279509", 8508178, "OL26832992M", "arjun_p", 20, "GOOD", "No Starch Press, 2018."),
    ("dbconcepts", "COMP 2052", "Database System Concepts, 7th Edition", "Abraham Silberschatz, Henry F. Korth, S. Sudarshan", "9780078022159", 10385525, "OL29316583M", "arjun_p", 70, "GOOD", "McGraw-Hill, 2019. Required for COMP 2052. Light highlighting."),
    ("elmasri", "COMP 2052", "Fundamentals of Database Systems, 7th Edition", "Ramez Elmasri, Shamkant B. Navathe", "9780133970777", 9405794, "OL28023849M", "priya_s", 60, "FAIR", "Pearson, 2015. Cover is worn, all pages intact."),
    ("learnsql", "COMP 2052", "Learning SQL, 3rd Edition", "Alan Beaulieu", "9781492057611", 14649501, "OL29473560M", "mei_l", 30, "NEW", "Never opened – the prof posted free notes instead."),
    ("clrs", "COMP 2052", "Introduction to Algorithms, 4th Edition", "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein", "9780262046305", 13768952, "OL34192801M", "arjun_p", 85, "GOOD", "MIT Press, 2022 hardcover. Heavy but in great shape."),
    ("twoscoops", "COMP 2130", "Two Scoops of Django", "Daniel Greenfeld, Audrey Roy Greenfeld", "9781481879705", 11385173, "OL32758226M", "emily_c", 15, "FAIR", "Older Django version, but the best-practice advice still applies."),
    ("cleancode", "COMP 2130", "Clean Code: A Handbook of Agile Software Craftsmanship", "Robert C. Martin", "9780132350884", 15126503, "OL26222911M", "priya_s", 30, "GOOD", "Prentice Hall. Every developer should read this once."),
    ("pragprog", "COMP 2130", "The Pragmatic Programmer, 20th Anniversary Edition", "David Thomas, Andrew Hunt", "9780135957059", 10143650, "OL27533114M", "arjun_p", 35, "NEW", "Hardcover, 2019. Gift I already owned."),
    ("rosen", "MATH 1185", "Discrete Mathematics and Its Applications, 8th Edition", "Kenneth H. Rosen", "9781259676512", 10375823, "OL29127437M", "liam_o", 65, "FAIR", "McGraw-Hill, 2018. Cover worn; solutions to odd problems in the back."),
    ("stewart", "MATH 1185", "Calculus: Early Transcendentals, 8th Edition", "James Stewart", "9781305616691", 10354170, "OL28740606M", "mei_l", 75, "GOOD", "Cengage, 2016. Some pencil work in chapter 3 – erasable."),
    ("weygandt", "ACCT 1001", "Accounting Principles, 8th Edition", "Jerry J. Weygandt, Paul D. Kimmel, Donald E. Kieso", "9780470081969", 9688821, "OL22678346M", "olivia_w", 45, "GOOD", "Wiley. Sticky-note tabs only, no writing."),
    ("kotler", "MKTG 1003", "Principles of Marketing, 16th Edition", "Philip Kotler, Gary Armstrong", "9780133795028", 10111574, "OL28173791M", "marcus_t", 50, "GOOD", "Pearson, 2015. Matches the MKTG 1003 reading list."),
    ("mankiw", "ECON 1002", "Principles of Economics, 3rd Edition", "N. Gregory Mankiw", "9780324269383", 5063076, "OL10484747M", "olivia_w", 20, "FAIR", "Older edition, but the micro chapters are the same. Highlighted."),
    ("freak", "ECON 1002", "Freakonomics", "Steven D. Levitt, Stephen J. Dubner", "9780060731328", 11172914, "OL7280507M", "zara_h", 8, "GOOD", "Recommended reading for ECON 1002 – a fun one."),
    ("tortora", "BIOL 1101", "Principles of Anatomy and Physiology, 16th Edition", "Gerard J. Tortora, Bryan H. Derrickson", "9781119662792", 14638812, "OL34928217M", "aisha_k", 95, "GOOD", "Wiley, 2020. The big one for BIOL 1101. Barely highlighted."),
    ("grays", "BIOL 1101", "Gray's Anatomy for Students", "Richard L. Drake, Wayne Vogl, Adam W. M. Mitchell", "9780443066122", 284849, "OL7528858M", "daniel_n", 40, "FAIR", "Older edition, great illustrations. Spine slightly cracked."),
    ("brownchem", "CHEM 1105", "Chemistry: The Central Science (Global Edition, SI Units)", "Theodore L. Brown, H. Eugene LeMay, Bruce E. Bursten", "9781292408767", 15234374, "OL33942149M", "daniel_n", 80, "NEW", "Pearson, 2021. Bought for the course, ended up using the e-text."),
    ("giesecke", "ENGR 1201", "Technical Drawing with Engineering Graphics, 15th Edition", "Frederick E. Giesecke, Henry C. Spencer", "9780134306414", 8258978, "OL26501899M", "liam_o", 55, "GOOD", "Prentice Hall, 2016. Required for ENGR 1201."),
    ("halliday", "PHYS 1110", "Fundamentals of Physics, 9th Edition", "David Halliday, Robert Resnick, Jearl Walker", "9780470547915", 9757073, "OL23697040M", "mei_l", 45, "FAIR", "Wiley, 2011. Older edition, same problem sets the prof uses."),
    ("serway", "PHYS 1110", "Physics for Scientists and Engineers, 7th Edition", "Raymond A. Serway, John W. Jewett", "9780495112433", 10231643, "OL23140761M", "liam_o", 35, "FAIR", "Thomson Brooks/Cole. Good backup reference."),
    ("doet", "DSGN 1010", "The Design of Everyday Things (Revised Edition)", "Don Norman", "9780262525671", 8749094, "OL27255111M", "sofia_r", 15, "GOOD", "MIT Press. A must-read for design students."),
    ("lupton", "DSGN 1010", "Thinking with Type, 2nd Edition", "Ellen Lupton", "9781568989693", 15222395, "OL24080483M", "noah_b", 22, "NEW", "Princeton Architectural Press. Like new."),
    ("krug", "DSGN 1010", "Don't Make Me Think, Revisited", "Steve Krug", "9780321965516", 7320872, "OL25650499M", "noah_b", 18, "GOOD", "Third edition – the classic web usability book."),
    ("strunk", "COMM 1007", "The Elements of Style (Illustrated)", "William Strunk Jr., E. B. White", "9780910301961", 13164629, "OL46529013M", "zara_h", 0, "GOOD", "Free to a good home – I have two copies!"),
    ("theysay", "COMM 1007", "They Say / I Say: The Moves That Matter in Academic Writing", "Gerald Graff, Cathy Birkenstein", "9780393924091", 14826752, "OL7454835M", "zara_h", 12, "FAIR", "W. W. Norton. Some notes in the margins (helpful ones!)."),
]

# ---------------------------------------------------------------- other items (Wikimedia Commons)
# key, commons file, category, course or None, title, seller, price, condition, description, license, author, license url
ITEMS = [
    ("ti84", "TI-84 Plus Silver Edition.JPG", "ELEC", "MATH 1185", "TI-84 Plus Silver Edition Graphing Calculator", "liam_o", 70, "GOOD", "Works perfectly, fresh batteries, slide cover included. Allowed in exams.", "Public domain", "", ""),
    ("casio", "Casio fx-991ES Calculator New.jpg", "ELEC", "CHEM 1105", "Casio fx-991ES Scientific Calculator", "aisha_k", 15, "GOOD", "Approved for chemistry and physics exams.", "CC BY-SA 3.0", "Stefan-Xp", "https://creativecommons.org/licenses/by-sa/3.0/"),
    ("keyboard", "Rii RT-MWK01 mini wireless keyboard HS1.jpg", "ELEC", None, "Rii Mini Wireless Keyboard with Touchpad", "emily_c", 18, "NEW", "Great for a laptop stand setup or a media PC. USB receiver included.", "CC BY 4.0", "Hayden Schiff", "https://creativecommons.org/licenses/by/4.0"),
    ("headphones", "Sony WH-CH510 Bluetooth Over-Ear Headphone.jpg", "ELEC", None, "Sony WH-CH510 Bluetooth Headphones", "noah_b", 30, "GOOD", "35-hour battery, perfect for the library. Charging cable included.", "CC BY-SA 4.0", "RPSkokie", "https://creativecommons.org/licenses/by-sa/4.0"),
    ("labcoat", "Lab coats.jpg", "SUPP", "CHEM 1105", "Lab Coats (size M) – required for chem labs", "daniel_n", 15, "GOOD", "Two coats available, washed and ready.", "CC BY 2.0", "Pi. from Leiden, Holland", "https://creativecommons.org/licenses/by/2.0"),
    ("stetho", "Stethoscope-ja-2019.jpg", "SUPP", "BIOL 1101", "Dual-Head Stethoscope", "aisha_k", 25, "GOOD", "Used for one term of clinical skills. Cleaned.", "CC BY-SA 4.0", "melvil", "https://creativecommons.org/licenses/by-sa/4.0"),
    ("compass", "Compass (drawing tool).jpg", "SUPP", "ENGR 1201", "Drafting Compass", "mei_l", 10, "GOOD", "Precise and sturdy – needed for ENGR 1201 hand drawings.", "CC BY-SA 4.0", "Dmitry Makeev", "https://creativecommons.org/licenses/by-sa/4.0"),
    ("lamp", "Battery powered LED desk lamp-7420.jpg", "FURN", None, "Rechargeable LED Desk Lamp", "sofia_r", 12, "GOOD", "USB rechargeable, 3 brightness levels. Moving out, must go by end of month.", "CC BY-SA 4.0", "Raimond Spekking", "https://creativecommons.org/licenses/by-sa/4.0"),
    ("chair", "Buerostuhl (fcm).jpg", "FURN", None, "Ergonomic Office Chair", "marcus_t", 45, "GOOD", "Adjustable height and armrests. Pickup only, near residence.", "CC BY-SA 4.0", "Frank C. Müller, Baden-Baden", "https://creativecommons.org/licenses/by-sa/4.0"),
    ("fridge", "US Domestic Refrigerator - Frigidaire.jpg", "FURN", None, "Frigidaire Refrigerator (shared house)", "olivia_w", 150, "FAIR", "Runs fine, small dent on the side. Needs 2 people to move.", "CC BY-SA 4.0", "Infrogmation of New Orleans", "https://creativecommons.org/licenses/by-sa/4.0"),
    ("kettle", "Rival Kettle.jpg", "FURN", None, "Electric Kettle", "zara_h", 8, "GOOD", "Boils fast – essential for residence life.", "CC BY-SA 4.0", "Jugo Yokomizo", "https://creativecommons.org/licenses/by-sa/4.0"),
    ("hoodie", "Hoodie m7agar.jpg", "CLTH", None, "Pullover Hoodie (L)", "sofia_r", 15, "NEW", "Wrong size, tags still on.", "CC0", "YoussefTahoun", "https://creativecommons.org/publicdomain/zero/1.0/"),
    ("helmet", "Bicycle white helmet from ABUS.jpg", "OTHR", None, "ABUS Bike Helmet (M)", "noah_b", 25, "GOOD", "Never crashed in it. Great for biking to campus.", "CC BY-SA 4.0", "Afifa Afrin", "https://creativecommons.org/licenses/by-sa/4.0"),
]


def cover_url(cover_id, size="L"):
    return f"https://covers.openlibrary.org/b/id/{cover_id}-{size}.jpg"


def commons_url(filename, width=900):
    from urllib.parse import quote

    return f"https://commons.wikimedia.org/wiki/Special:FilePath/{quote(filename)}?width={width}"


def commons_page(filename):
    from urllib.parse import quote

    return "https://commons.wikimedia.org/wiki/File:" + quote(filename.replace(" ", "_"))


# ---------------------------------------------------------------- news (mini-CMS)
# title, summary, body, related course codes, published?
ARTICLES = [
    (
        "Winter term book list: what to buy used",
        "The most-requested textbooks for Computer Programming courses this winter, and what a fair used price looks like.",
        "Every January the same few books sell out in the first week. Here is what students in Computer Programming are looking for.\n\n"
        "COMP 1030 uses Python Crash Course or Think Python. Either edition from the last five years is fine. A fair used price is $20–$30.\n\n"
        "COMP 2052 needs Database System Concepts. Check the edition on your course outline before you buy – older editions have different exercise numbers.\n\n"
        "Tip: search by course code on CampusSwap (for example COMP 2052) to see every copy for sale, cheapest first.",
        ["COMP 1030", "COMP 2052"],
        True,
    ),
    (
        "Five safe places to meet on campus",
        "Busy, well-lit spots where buyers and sellers can meet without worry.",
        "When you meet another student to buy or sell, choose a public place with people around.\n\n"
        "1. The library entrance on the main floor.\n2. The student centre food court.\n3. Outside the campus bookstore.\n"
        "4. The Health Sciences building lobby.\n5. The main cafeteria during lunch hours.\n\n"
        "Always check the item before paying, and never send money in advance. If something feels wrong, use the Report button on the listing.",
        [],
        True,
    ),
    (
        "How we keep CampusSwap student-only",
        "Why sign-up needs a college email, and what happens when a listing is reported.",
        "Only students with a college email address can create an account. That way everyone you trade with is part of your campus.\n\n"
        "Every listing has a Report button. When three different students report the same listing, it is hidden automatically until a moderator reviews it. "
        "Moderators can then hide the listing for good or restore it if the report was a mistake.",
        [],
        True,
    ),
    (
        "Lab gear checklist for BIOL 1101 and CHEM 1105",
        "Lab coats, goggles and calculators you can buy from students who just finished the course.",
        "Health Sciences labs need a lab coat, safety goggles and an approved scientific calculator from week one.\n\n"
        "These items are almost always in good condition when students finish the course, so buying used saves a lot. "
        "Search the Lab & School Supplies category or the BIOL 1101 and CHEM 1105 course pages.",
        ["BIOL 1101", "CHEM 1105"],
        True,
    ),
    (
        "DRAFT: Spring book buyback event",
        "Planning notes – not published yet.",
        "We're planning a book swap day in the student centre at the end of term. Details to follow.",
        [],
        False,
    ),
]
