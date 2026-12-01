# MySloan People Directory

URL: https://mysloan.mit.edu/v2/directories/people

The user must be logged in with their MIT account (Touchstone). If you land on a login page, ask the user to log in and tell you when they're done. Never type credentials yourself.

Contents of this file:

1. What's in the directory
2. Search fields and how they combine
3. Fast path: `scripts/directory_search.js`
4. UI path: using the search form
5. Profile pages
6. Filter ID tables (constituency, program, function, industry, cohort, certificate)
7. Recipes for common goals

## 1. What's in the directory

Rough sizes as of December 2026: about 40,900 alumni, 2,200 current students, plus faculty, staff and affiliate alumni. Most alumni list a program and year; many also list a current title, company, industries, functions and an email (often a `@sloan.mit.edu` email-for-life address). Fewer list a location.

## 2. Search fields and how they combine

Advanced Search fields, with the parameter name the search uses:

| Field | Parameter | Notes |
|---|---|---|
| Constituency | `ConstituencyTypeIDs` | Alumni, Student, Faculty, Staff, Affiliate Alumni (IDs in section 6) |
| Academic Program | `AcademicProgramAffiliationIDs` | MBA, SDM, LGO, MFin, MBAn, Sloan Fellows, EMBA... |
| Program Year(s) | `ProgramStartYear`, `ProgramEndYear` | One year alone means exactly that year. Both give a range. For students this is the class year. |
| Previous Employer | `PreviousEmployer` | Free text. Case-insensitive substring match over every employer in the person's history, current one included. "Google" matches "Google Ireland Ltd."; "Security" matches any employer with Security in its name. |
| Previous Institution | `PreviousInstitution` | Free text, substring match on prior schools. |
| Functions | `FunctionTypeIDs` | Job function (Finance: Venture Capital, Marketing: Brand/Product Management...) |
| Industries | `IndustryTypeIDs` | Industry (Venture Capital, Software/E-Commerce...) |
| Cohort | `CohortAffiliationIDs` | MBA ocean cohorts, EMBA and MFin cohorts |
| Certificates | `CertificateAffiliationIDs` | Product Management, E&I, Finance, Sustainability... |
| City | `City` | Free text |
| States | `StateIDs` | Two-letter code, e.g. `MA`, `CA`, `NY` |
| Countries | `CountryIDs` | Three-letter code, e.g. `USA`, `IND`, `GBR`, `SGP` |
| First / Last Name, Email | | Use the form if you need to look up one person |

How filters combine (verified against live counts):

- Several values in **one** filter are OR. Industries "Venture Capital" + "Venture Capital & Private Equity" gives more people than either alone.
- **Different** filters are AND. Industry "Venture Capital" + Function "Finance: Venture Capital" gives fewer people than either alone.

**No field searches job titles.** The free-form box only matches names, departments and programs, and Previous Employer only matches employer names. So "people with security in their title" or "PMs at Microsoft working on security" can't be searched directly. Search by function, industry or employer, then filter the titles yourself (the `keep` option of the fast path does this in the page).

Results come back about 250 per page.

## 3. Fast path: `scripts/directory_search.js`

Use this when you have a tool that runs JavaScript in the page (for example Claude in Chrome's javascript tool).

1. Open a tab on `https://mysloan.mit.edu/v2/directories/people` and make sure the user is logged in.
2. Read `scripts/directory_search.js` and run its full contents in that tab, with your call appended at the end of the same snippet (some tools start each run in a fresh scope; the script also saves itself as `window.sloanSearch`, which lasts until the page navigates):

```js
await sloanSearch({ ConstituencyTypeIDs: 4, IndustryTypeIDs: [40, 55], FunctionTypeIDs: 19 }, { maxPages: 1 })
```

It sends the same read-only request the Search button sends and returns:

```json
{ "total": 239, "pages": 1, "returned": 239, "people": [
  { "name": "...", "title": "...", "profile": "https://mysloan.mit.edu/v2/directories/people/view/12345",
    "program": "MBA (2019)", "constituency": "Alumni", "company": "...",
    "employers": "...; ...", "institutions": "...", "location": "...", "email": "...@sloan.mit.edu" } ] }
```

`maxPages` defaults to 1 and is capped at 2. If `total` is in the thousands, tighten the filters rather than paging further.

**Reading results without overflowing the tool.** Page JavaScript tools often cut their output after roughly 1,000 to 2,000 characters, which is fewer than 10 full rows. So don't return `people` directly. Instead:

- Filter in the page with `keep`, a regular expression tested against title, company and employers:
  `await sloanSearch({ ConstituencyTypeIDs: 4, FunctionTypeIDs: 24, IndustryTypeIDs: [30, 15] }, { keep: '\\bsecurity\\b|cyber|identity|threat' })`
- Read rows in slices with `sloanLines`, which prints one compact line per person. Every result is also kept in `window.sloanLast`, so later calls can page through it without searching again:
  `sloanLines(window.sloanLast.people, 0, 8)`, then `sloanLines(window.sloanLast.people, 8, 8)`, and so on. If a slice still gets cut off, use a smaller count.
- `sloanSearch` itself returns a short summary (`total`, `returned`, `kept`) when called with `{ summary: true }`.
- When you need to read a lot at once, `sloanShow(text)` puts the text at the top of the page so a page-text tool (which isn't cut off) can read it. Use it in your own tab only.

Tools also time out after about 45 seconds, so run at most three searches or five profile lookups per call.

**Profiles: `sloanProfile(url)`.** Returns the parts of a profile worth reading before outreach, as about 750 characters of text: programs, degrees, business info, employment history, fun facts, web sites (full URLs, including LinkedIn) and MIT email addresses. It flags `** DECEASED: do not contact **` and leaves out telephone numbers, home and remote addresses, and non-MIT email addresses. Use it instead of opening profile pages and reading their full text, which shows those private details. `sloanProfile(url, { full: true })` returns the same as an object.

**Searches that return more than about 500 people** (two pages) can't be read in one go. Split them by class year (`ProgramStartYear` / `ProgramEndYear`, e.g. 2000 to 2012, then 2013 to 2026) or by program, and run each with `keep` so you only read the matches. Scanning a big group this way is fine as long as you only read, show and keep the rows that match the user's goal.

## 4. UI path: using the search form

Works in any browser agent, with or without page JavaScript.

1. Click **Advanced Search** to expand it. Free-form Search collapses.
2. Fill fields. Multi-select fields (Constituency, Academic Program, Functions, Industries, Cohort, Certificates, States, Countries) open a checkbox dropdown when clicked; tick options, then click elsewhere to close. The small x button next to a dropdown clears it.
3. **Columns to Show**: open it and tick Program / Year, Prev. Employer, Constituencies, Company, Business Location, Email. Untick Area, Group, Campus Address.
4. Click **Grid** (next to Cards) for a compact table, then **Search**.
5. Read "Total Results: N" and the table. Each name links to the profile. The envelope button in the Email column is a `mailto:` link holding the address.
6. Pagination (Previous, 1, 2, Next) sits above the results.

The browser Back button returns to the previous results with the filters intact.

## 5. Profile pages

`https://mysloan.mit.edu/v2/directories/people/view/<id>` shows, when the person has filled them in:

- Academic Programs and Degrees
- Business Info: title, company, location
- Industries and Functions
- Email Addresses (Sloan email for life, sometimes personal)
- Web Sites (sometimes a LinkedIn URL; use it if present)
- Employment history with dates

Open the profile of everyone you shortlist before you present or contact them, with `sloanProfile(url)` if you can run page JavaScript (it skips the private sections), or by visiting the page. Search results leave out things that matter:

- **Deceased.** Some alumni profiles are marked "Deceased" on the profile page only; the search results don't show it. Drop them, and never draft a message to them.
- **Stale details.** The title and company on the search row are usually fresher than the employment history, which many people stop updating, but neither is dated. Flag a profile as possibly out of date only when the title and company are blank, or clearly contradict each other. A quick look at LinkedIn settles it.
- **The specific detail** for the message usually comes from here.

**Which email to use.** Prefer the `@sloan.mit.edu` (or other MIT) address. Some search rows show a personal address instead; that is the address the person chose to list for the community, so it is fine for a one-to-one note, but use the MIT address when the profile has one.

**What not to copy out.** Profiles can include home addresses, personal phone numbers and personal email addresses. Use the Sloan email-for-life (or a work email) for outreach. Leave home addresses, phone numbers and personal emails out of your replies and files unless the user asks for one specific person's and has a good reason.

## 6. Filter ID tables

### Constituency (`ConstituencyTypeIDs`)

4 Alumni · 3 Student · 1 Faculty · 2 Staff · 7 Affiliate Alumni

### Academic Program (`AcademicProgramAffiliationIDs`)

| ID | Program | ID | Program |
|---|---|---|---|
| 6 | MBA | 10 | System Design and Management (SDM) |
| 142 | Executive MBA (EMBA) | 1021 | SDM Certificate |
| 2 | Leaders for Global Operations (LGO) | 3 | Leaders for Manufacturing (LFM) |
| 1131 | Master of Business Analytics (MBAn) | 7 | Master of Finance (MFin) |
| 12 | Sloan Fellows (SF) | 5 | Management of Technology (MOT) |
| 9 | PhD | 4 | Master of Science in Management Studies (MSMS) |
| 247 | MS in Management Research (MSMR) | 1160 | Integrated Design and Management (IDM) |
| 13 | Technology and Policy Program (TPP) | 8 | Operations Research Management |
| 11 | Senior Executives | 15 | Visiting Fellows |
| 144 | MBA Exchange Student | 143 | Non-Institute Visitor |
| 14 | Undergraduate | 1459 | Undergrad: Management (15.1) |
| 1460 | Undergrad: Business Analytics (15.2) | 1461 | Undergrad: Finance (15.3) |
| 1297 | RISD | | |

### Functions (`FunctionTypeIDs`)

| ID | Function | ID | Function |
|---|---|---|---|
| 29 | Business Development | 32 | General Management / Leadership Development Programs |
| 1 | Consulting | 2 | Consulting: Strategic Management |
| 3 | Consulting: Technology | 4 | Consulting: Other |
| 30 | Engineer | 31 | Entrepreneur / Small Business Owner |
| 5 | Finance | 6 | Finance: Accounting / Controller |
| 7 | Finance: Commercial Banking / Lending | 8 | Finance: Corporate Finance (non-bank) |
| 9 | Finance: Financial Analyst | 10 | Finance: Hedge Funds |
| 11 | Finance: Investment Banking | 12 | Finance: Investment Management |
| 13 | Finance: Mergers & Acquisitions | 14 | Finance: Private Client Services |
| 15 | Finance: Private Equity | 16 | Finance: Research |
| 17 | Finance: Sales & Trading | 18 | Finance: Treasury |
| 19 | Finance: Venture Capital | 20 | Finance: Other |
| 33 | Human Resources | 34 | IT Management |
| 35 | Lawyer / Legal Services | 36 | Doctor / Medical Services |
| 21 | Marketing | 22 | Marketing: Account Executive / Advertising |
| 24 | Marketing: Brand / Product Management | 23 | Marketing: Communications / PR |
| 25 | Marketing: Merchandising / Retail | 26 | Marketing: Research / Analytics |
| 27 | Marketing: Sales | 28 | Marketing: Other |
| 37 | Operations / Project Management | 38 | Strategic Planning |
| 39 | Real Estate | 40 | Real Estate: Finance / Development |
| 41 | Real Estate: Asset / Property Management | 42 | Other |

Note: "Product Management" lives under function 24 (Marketing: Brand / Product Management).

### Industries (`IndustryTypeIDs`)

The directory has two generations of industry tags. Older profiles use the "MI:" and "SI:" groups; newer ones use the flat list. When searching an industry, include both versions.

| ID | Industry | ID | Industry |
|---|---|---|---|
| 40 | Venture Capital | 55 | Venture Capital & Private Equity |
| 17 | SI: Venture Capital | 28 | Investment Management |
| 14 | SI: Investment Management | 29 | Investment Banking / Brokerage |
| 13 | SI: Investment Banking / Brokerage | 27 | Commercial Banking |
| 11 | SI: Diversified Financial Services | 43 | Other Financial Services |
| 51 | Insurance | 30 | Software / E-Commerce |
| 15 | SI: Software / Information Technology | 26 | Information Technology Services |
| 31 | Computers / Electronics | 2 | MI: Computers / Electronics |
| 48 | Telecommunications | 3 | MI: Telecommunications |
| 23 | Consulting | 10 | SI: Consulting |
| 34 | Healthcare | 45 | Biotechnology / Medical Devices |
| 22 | Pharmaceuticals / Healthcare Products | 4 | MI: Pharmaceutical / Healthcare / Biotechnology |
| 41 | Oil & Gas / Energy | 7 | MI: Oil and Energy |
| 24 | Consumer Goods | 6 | MI: Consumer Packaged Goods |
| 50 | Household / Personal Products | 49 | Food & Beverage and/or Lodging |
| 16 | SI: Retail | 38 | Textiles / Clothing |
| 37 | Entertainment / Media | 12 | SI: Entertainment / Media |
| 53 | Advertising / Marketing Services | 46 | Printing / Publishing |
| 36 | Real Estate | 18 | SI: Real Estate |
| 47 | Transportation Equipment | 5 | MI: Automotive / Aerospace |
| 42 | Transportation Services | 52 | Industrial Machinery |
| 44 | Instruments & Related Products | 32 | Chemicals |
| 56 | Mining | 35 | Other Manufacturing |
| 33 | Government / Military | 39 | Not for Profit |
| 20 | Non-Profit / Government | 21 | Management Development Program |
| 25 | Other Services | 54 | Other |
| 1 | MI (Manufacturing Industries) | 9 | SI (Service Industries) |
| 8 | MI: Other | 19 | SI: Other |

### Cohort (`CohortAffiliationIDs`)

1305 Amazon · 124 Atlantic · 125 Baltic · 126 Caribbean · 127 Indian · 128 Mediterranean · 1306 Nile · 129 Pacific · 1307 Yangtze · 1190 EMBA Cohort A · 1191 EMBA Cohort B · 1027 MFin Bulls · 1028 MFin Bears

### Certificates (`CertificateAffiliationIDs`)

1334 Product Management · 118 Entrepreneurship & Innovation · 117 Finance · 96 Financial Technology Option · 1185 Business Analytics · 245 Enterprise Management · 1023 Healthcare · 140 Sustainability · 120 BEP · 122 LFM Engineering

## 7. Recipes for common goals

These were run against the live directory in December 2026; counts drift over time.

- **Venture capital alumni** (any stage): `ConstituencyTypeIDs: 4, IndustryTypeIDs: [40, 55, 17], FunctionTypeIDs: 19`. Drop the function filter for a broader list that includes platform and operating roles at funds.
- **Cybersecurity**: no industry tag exists, and titles aren't searchable, so combine three passes and merge:
  1. Employer keywords: `ConstituencyTypeIDs: 4, PreviousEmployer: 'Security'` (about 80 alumni) and `'Cyber'` (about 30). These also catch "Social Security", "Homeland Security", "US Cyber Command" and companies like CyberOptics, so read each row. Keep security companies and people whose current title or company is about security; treat national-security government roles as relevant only if the user wants the public-sector side.
  2. Named vendors, one at a time: `'CrowdStrike'`, `'Palo Alto Networks'`, `'Okta'`, `'Zscaler'`, `'Proofpoint'`, `'Snyk'`, `'Symantec'`, `'Rapid7'`, `'Fortinet'`, `'Cloudflare'`, `'Mandiant'`, `'CyberArk'`. Very short names are useless: `'Wiz'` returned only "Wizard..."-style false matches in December 2026.
  3. Security people at big companies (Microsoft, Google, Amazon, banks), found only by title: run a function and industry search, e.g. `FunctionTypeIDs: [24, 38, 3], IndustryTypeIDs: [30, 15, 26]` (about 800 alumni, so split it by class year as described in section 3), with `keep: '\\bsecurity\\b|cyber|identity|threat|zero trust|fraud'`. Use word boundaries: a bare `secur` also matches "Securities" and a bare `trust` matches bank names like Northern Trust. Add `AcademicProgramAffiliationIDs` for "people from my program".
  4. Several shortlisted people at one company? Suggest contacting one per company first; two cold notes landing in the same team's inboxes on the same day looks like a campaign.

- **Product managers in tech**: `ConstituencyTypeIDs: 4, FunctionTypeIDs: 24, IndustryTypeIDs: [30, 15]`.
- **Management consulting**: `FunctionTypeIDs: [1, 2]` or `IndustryTypeIDs: [23, 10]`, plus `PreviousEmployer: 'McKinsey'` (or Bain, BCG) for a specific firm.
- **Current classmates who worked at a company**: `ConstituencyTypeIDs: 3, PreviousEmployer: 'Google'`.
- **Your own program, recent years**: `AcademicProgramAffiliationIDs: 10, ProgramStartYear: 2020, ProgramEndYear: 2026` (SDM shown; swap the ID).
- **Alumni in a city**: add `City: 'San Francisco'` or `StateIDs: 'CA'` or `CountryIDs: 'SGP'`. These filters work even though the Business Location column in results is usually empty; the city is often only visible on the profile. They can also match a home address rather than a work address, so confirm on the profile before saying someone works in that city. Expect to miss people who never filled in an address, and say so to the user.
- **Climate and energy**: the energy industry tags (`IndustryTypeIDs: [41, 7]`) mostly return oil majors and utilities, so treat them as a starting point only. Climate startups are found better by `PreviousEmployer` keywords ('Climate', 'Solar', 'Carbon', 'Battery', 'Hydrogen', 'Fusion', 'Grid', 'Renewable') and by naming companies you know are in the space, one search each, the same way as the cybersecurity recipe. The Sustainability certificate (140) is mostly current students; it returns almost no alumni.

**Generally:** when a sector's industry tag is too coarse, brainstorm 10 to 15 well-known companies in that sector and search each by `PreviousEmployer`. That beats paging through a broad tag.
