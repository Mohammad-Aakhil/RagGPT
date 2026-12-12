"""Source text for the evaluation corpus. `build_corpus.py` renders each document to a PDF.

The documents are written so that facts inside one document share vocabulary (every handbook
section talks about "employees", "days", "leave"...), which is what makes lexical retrieval hard
and paraphrased questions a real test. Keep text latin-1 safe (no curly quotes or euro sign).
"""

DOCUMENTS = {
    "northwind_handbook.pdf": {
        "title": "Northwind Analytics - Employee Handbook (2026 edition)",
        "sections": [
            ("Working Hours",
             "Our standard working week is 40 hours. Core collaboration hours run from 10:00 to 15:00 local time, "
             "Monday to Thursday; outside those hours staff may arrange their schedule freely with their manager's "
             "agreement. Fridays are meeting-free so that teams can focus on deep work."),
            ("Overtime",
             "Overtime beyond 45 hours in a week must be approved by your manager in advance. Approved overtime is compensated with time off in lieu at a rate of 1.5 hours for every extra hour worked, and must be taken within three months."),
            ("Public Holidays",
             "The company observes the national public holidays of the country in which you are employed. If a public holiday falls on a weekend, no replacement day is granted. The office is also closed between 24 December and 1 January."),
            ("Remote Work",
             "Employees may work from home up to three days per week after completing their probation period of 90 "
             "days. Fully remote arrangements require written approval from a department director. Staff working "
             "remotely must be reachable on the company chat tool during core hours. A one-time home office "
             "allowance of 400 euros is paid with the first salary after remote work is approved, to be spent on a "
             "chair, desk or monitor."),
            ("Paid Time Off",
             "Full-time employees accrue 2.08 days of paid annual leave for every month worked, which amounts to 25 "
             "days per year. Up to five unused days can be carried over into the next calendar year; any remaining "
             "balance above five days expires on 31 March. Leave requests longer than two weeks must be submitted at "
             "least six weeks in advance."),
            ("Sick Leave",
             "If you are unwell, notify your manager before 09:30 on the first day of absence. A doctor's "
             "certificate is required from the fourth consecutive day of illness. Sick days do not reduce your "
             "annual leave balance."),
            ("Health Benefits",
             "All permanent staff are covered by private health insurance that includes their spouse and children. An annual health check with the company doctor is free of charge and can be booked during working time."),
            ("Parental Leave",
             "Birth parents receive 20 weeks of fully paid parental leave. Non-birth parents, including adoptive "
             "parents, receive 12 weeks of fully paid leave, which can be taken in up to three separate blocks "
             "within the child's first year."),
            ("Travel and Expenses",
             "Business travel must be booked through the company travel portal. Economy class is standard for "
             "flights under six hours; for longer flights premium economy may be booked. Meal expenses during travel "
             "are reimbursed up to 45 euros per day. Receipts must be uploaded within 30 days, otherwise the claim "
             "cannot be reimbursed."),
            ("Equipment and Security",
             "Every new hire receives a laptop, which is refreshed every three years. Passwords must be at least 14 "
             "characters long, and multi-factor authentication is mandatory for email and all internal systems. Lost "
             "or stolen devices must be reported to the IT service desk within 24 hours so that the device can be "
             "wiped remotely."),
            ("Gifts and Conduct",
             "Gifts or hospitality from suppliers worth more than 50 euros must be declared to the compliance team within five working days. Employees may not accept cash or vouchers from clients under any circumstances."),
            ("Onboarding",
             "Every new hire is assigned an onboarding buddy for the first three months. During the first week, new employees complete security training and meet the leaders of each department."),
            ("Performance and Learning",
             "Performance reviews take place twice a year, in June and December. Each employee has an annual "
             "learning budget of 1,200 euros for courses, conferences and books, plus two paid study days per year."),
            ("Leaving the Company",
             "The notice period is one month during probation and three months thereafter. Departing employees must "
             "return all company equipment on or before their last working day."),
        ],
    },
    "plant_biology_primer.pdf": {
        "title": "A Short Primer on Plant Biology",
        "sections": [
            ("Photosynthesis",
             "Photosynthesis converts light energy into chemical energy stored in sugar. Plants take in carbon "
             "dioxide from the air and water from the soil, and release oxygen as a by-product. The overall process "
             "takes place inside chloroplasts, organelles found mostly in the cells of the leaf."),
            ("Leaf Structure",
             "A leaf is covered by a waxy cuticle that reduces water loss through the surface. Beneath the upper epidermis lies the palisade mesophyll, a layer of tightly packed cells rich in chloroplasts, and below it the spongy mesophyll, whose air spaces let gases circulate."),
            ("The Light-Dependent Reactions",
             "In the light-dependent reactions, which happen in the thylakoid membranes, chlorophyll absorbs photons "
             "and uses their energy to split water molecules. This splitting of water is the source of the oxygen "
             "that plants release. The energy captured is stored temporarily in the carrier molecules ATP and NADPH."),
            ("The Calvin Cycle",
             "The Calvin cycle takes place in the stroma and does not need light directly. The enzyme RuBisCO fixes "
             "carbon dioxide onto a five-carbon sugar, and ATP and NADPH from the light reactions power the "
             "conversion of the product into glucose. RuBisCO is thought to be the most abundant protein on Earth."),
            ("Pigments",
             "Chlorophyll a and chlorophyll b absorb mainly blue and red wavelengths and reflect green light, which "
             "is why leaves look green. Accessory pigments called carotenoids absorb blue-green light and protect "
             "the leaf from damage caused by excess light."),
            ("Roots",
             "Roots anchor the plant and absorb water and dissolved minerals from the soil. Thousands of fine root hairs greatly increase the surface area available for absorption. Many plants also form partnerships with mycorrhizal fungi, which extend far into the soil and trade phosphorus for sugars."),
            ("Plant Hormones",
             "Auxin collects on the shaded side of a stem and makes those cells elongate, so the shoot bends toward the light. Gibberellins promote stem growth and seed germination, and the gas ethylene triggers fruit ripening, which is why a ripe banana speeds up the ripening of nearby fruit."),
            ("Autumn Colours",
             "In autumn, deciduous trees stop producing chlorophyll and break down the existing pigment to recover "
             "its nitrogen. As the green fades, the yellow and orange carotenoids that were present all along become "
             "visible. Red colours come from anthocyanins, which some species produce fresh in the autumn."),
            ("Stomata and Gas Exchange",
             "Leaves exchange gases with the air through small pores called stomata, usually concentrated on the "
             "underside of the leaf. Two guard cells surround each pore and swell to open it or shrink to close it. "
             "During drought, the hormone abscisic acid triggers stomata to close, which conserves water but also "
             "slows photosynthesis."),
            ("C4 and CAM Plants",
             "Hot, dry climates favour special pathways. C4 plants such as maize and sugarcane first capture carbon "
             "dioxide into a four-carbon compound, concentrating it around RuBisCO and reducing wasteful "
             "photorespiration. CAM plants such as cacti and pineapples open their stomata only at night, storing "
             "carbon dioxide as an acid and using it during the day while the pores stay shut."),
            ("Water and Sugar Transport",
             "Water travels from the roots to the leaves through xylem vessels. The main driving force is "
             "transpiration: as water evaporates from the leaves, it pulls a continuous column of water upward "
             "thanks to the cohesion between water molecules. Sugars made in the leaves are distributed to roots, "
             "fruits and growing tips through a separate tissue, the phloem."),
            ("Seeds and Germination",
             "A seed contains an embryo and a store of food, protected by a seed coat. Many seeds stay dormant until conditions are right: germination requires water, oxygen and a suitable temperature, and some seeds also need a period of cold or exposure to light."),
            ("Pollination",
             "Flowers are pollinated when pollen is carried from the male anthers to the female stigma. Brightly coloured, scented flowers attract bees, butterflies and birds, while grasses and many trees release huge amounts of light pollen and rely on the wind."),
            ("Nitrogen Fixation",
             "Although air is 78 percent nitrogen, plants cannot use nitrogen gas directly. Legumes such as peas, "
             "beans and clover host rhizobia bacteria in root nodules, and these bacteria convert atmospheric "
             "nitrogen into ammonia that the plant can absorb. This is why farmers rotate legumes with cereal crops "
             "to restore soil fertility."),
        ],
    },
    "personal_finance_basics.pdf": {
        "title": "Personal Finance Basics: A Practical Guide",
        "sections": [
            ("Budgeting",
             "A simple starting point is the 50/30/20 rule: spend about 50 percent of after-tax income on needs such "
             "as rent, groceries and utilities, 30 percent on wants, and put 20 percent toward savings and paying "
             "off debt. Tracking every expense for one month usually reveals where money leaks away."),
            ("Emergency Fund",
             "Before investing, build an emergency fund that covers three to six months of essential living "
             "expenses. Keep it in a separate, easily accessible savings account so that a job loss or an unexpected "
             "repair does not force you into high-interest borrowing."),
            ("Savings Accounts",
             "A high-yield savings account pays considerably more interest than a standard current account while keeping your money available at any time. Deposits are usually protected by a government guarantee up to a fixed limit per bank."),
            ("Compound Interest",
             "Compound interest means you earn returns not only on your original deposit but also on the returns "
             "already earned. At 7 percent a year, an investment roughly doubles every ten years, which is why "
             "starting early matters more than investing large amounts later."),
            ("Index Funds",
             "An index fund holds every company in a market index, such as the 500 largest listed companies, instead "
             "of trying to pick winners. Because no team of analysts is needed, the annual fee, known as the expense "
             "ratio, is often below 0.2 percent. Owning hundreds of companies at once spreads risk: one company "
             "failing has little effect on the whole portfolio."),
            ("Bonds",
             "A bond is a loan to a government or company that pays fixed interest until it matures. Bonds are generally less volatile than shares. When market interest rates rise, the price of existing bonds falls, and when rates fall, bond prices rise."),
            ("Taxes on Investments",
             "Profits from selling investments are usually subject to capital gains tax. Holding investments inside a tax-advantaged retirement account can defer or remove this tax, and in many countries gains on assets held for longer than a year are taxed at a lower rate."),
            ("Investing Regularly",
             "Investing a fixed amount every month regardless of market conditions is called dollar-cost averaging. "
             "You automatically buy more shares when prices are low and fewer when prices are high, and you avoid "
             "the temptation of trying to time the market."),
            ("Credit Scores",
             "Lenders use credit scores to judge how risky you are as a borrower. Payment history is the largest "
             "factor, accounting for about 35 percent of a typical score, followed by credit utilisation, the share "
             "of your available credit you are currently using. Keeping utilisation below 30 percent helps your "
             "score."),
            ("Paying Off Debt",
             "There are two popular strategies for paying off several debts. The avalanche method directs extra "
             "payments to the debt with the highest interest rate first, which minimises total interest paid. The "
             "snowball method pays off the smallest balance first, which gives quick wins and helps some people stay "
             "motivated."),
            ("Credit Cards",
             "Credit cards often charge annual interest above 20 percent on any balance that is not repaid. Paying the full statement balance every month avoids interest entirely, and setting up an automatic payment ensures you never miss a due date."),
            ("Insurance",
             "Insurance transfers the cost of rare but expensive events to an insurer. Choosing a higher deductible lowers your premium but means paying more yourself when you claim. Term life insurance is usually the cheapest way to protect dependants who rely on your income."),
            ("Inflation",
             "Inflation reduces the purchasing power of money over time. With 3 percent annual inflation, cash kept "
             "under the mattress loses roughly a quarter of its real value in ten years, so long-term savings should "
             "be invested rather than held as cash."),
            ("Retirement Accounts",
             "If your employer offers to match contributions to a retirement plan, contribute at least enough to "
             "receive the full match. An employer match is effectively an instant 100 percent or 50 percent return "
             "on that money, depending on the plan."),
            ("Buying a Home",
             "Lenders typically ask for a down payment of 10 to 20 percent of the purchase price. A down payment of at least 20 percent often avoids the extra cost of mortgage insurance. Remember to budget for closing costs, maintenance and property taxes as well as the monthly mortgage payment."),
        ],
    },
}
