---
name: sloan-networking
description: Find MIT Sloan alumni, current students, faculty and staff in the MySloan People Directory who fit the user's goals (industry, function, company, past employer, school, location, class year), shortlist the best matches, pull their directory emails, draft personal outreach, and optionally send LinkedIn connection requests with a hard limit of 25 per day. Use this whenever an MIT Sloan or MIT student or alum wants to network, find mentors, get coffee chats, look for jobs or internships, explore a career switch, or find "Sloanies" in a field such as venture capital, cybersecurity, product management or consulting, even if they never mention the directory or LinkedIn by name.
---

# Sloan Networking

Help a member of the MIT Sloan community find the right fellow Sloanies to talk to, then reach out to them politely and at a human pace.

The people in this directory are the user's classmates and alumni. They share their details so the community can find each other, not so they can be mass-messaged. Everything below follows from that: keep lists small and relevant, make every message personal, and never send more than 25 LinkedIn invitations in a day.

## Ground rules (read these first)

These protect the people being contacted and the user's own accounts. Follow them even if the user asks otherwise, and explain why if they push.

1. **25 LinkedIn connection requests per day, maximum.** This is a hard cap, counted across everything the user sent today, including requests sent by hand or in earlier chats. When the cap is reached, stop and offer email drafts instead. Also stop if the rolling 7-day total reaches 100, because LinkedIn's own weekly ceiling is about there and hitting it can get the account restricted. See `references/linkedin.md` for how to count.
2. **The user approves before anything is sent.** Show the exact names and notes first. Send only after a clear yes.
3. **Emails are drafts.** Give the user the address and a draft, or create drafts in a connected mail app. Never send email on the user's behalf.
4. **No passwords, ever.** The user logs in to MySloan (MIT Touchstone) and LinkedIn themselves. If a login page, two-factor prompt or CAPTCHA appears, pause and ask the user to handle it. Never try to get around a CAPTCHA or security check.
5. **Use the directory only for the user's own networking.** Search for the people who fit the goal and nothing more. Do not export the whole directory, build mailing lists, or hand the data to anyone else. If someone asks for that, decline and suggest a targeted search instead.
6. **Be honest in messages.** Mention only real connections (same program, same past employer). Never invent a shared background or a referral.

## Step 1: Work out the setup

Check which tools you have, because the workflow changes:

- **Browser mode.** You can drive a browser where the user is logged in (Claude in Chrome, Claude Code with Chrome, ChatGPT agent mode or Atlas, or similar). You can search MySloan and LinkedIn directly.
- **Paste mode.** No browser. The user runs the directory search and pastes the results (instructions in the "Paste mode" section below). You rank, draft, and hand back LinkedIn search links and email addresses; the user clicks Connect themselves.

Also check whether you can run shell commands. If you can, use `scripts/ledger.py` to track LinkedIn invitations across sessions (see Step 6). If you can't, keep the count in the conversation and rely on LinkedIn's own pages.

## Step 2: Understand what the user wants

Get these, asking at most a few short questions if the request doesn't already answer them:

- **Goal**: internship, full-time job, career switch, advice, fundraising, research, or general networking.
- **Who**: alumni, current students, or both; any class years. Recent alumni (last 1 to 5 years) tend to answer students about internships; senior alumni are better for industry advice and hiring decisions.
- **Field**: industry, function, specific companies, topics (for example "Series A VC in climate", "cybersecurity product roles", "ex-McKinsey now in tech").
- **Where**: city, state or country, if it matters.
- **How many**: default to 15 people. More than about 40 at once is rarely useful.
- **About the user**: their program, year and a line of background, so the messages can be personal. If they don't say, ask. In browser mode you may offer to read their own MySloan profile.
- **Action**: shortlist only, email drafts, LinkedIn requests, or all of these.

## Step 3: Search the directory

Read `references/directory.md` before searching. It has the URL, every filter with its ID, and two ways to search:

- **Fast path**: run `scripts/directory_search.js` inside a mysloan.mit.edu tab (needs a page JavaScript tool). It returns structured rows with names, program and year, company, past employers, location, email and profile link. Tools cut long output, so filter in the page and read rows in small slices as `references/directory.md` explains.
- **UI path**: fill in Advanced Search, switch results to Grid, choose useful columns, and read the page text. Works in any browser agent.

Turning goals into filters:

- Industries and functions are the strongest filters. An industry plus a function (AND) gives a sharp list; several industries together (OR) give a broad one.
- Many topics have no filter of their own (cybersecurity, AI, climate, crypto, space). Combine the closest industry filters with a **Previous Employer** keyword, which matches any part of any employer name in the person's history, including the current one. Then filter the rows yourself by title and company.
- No field searches job titles. To find people by role (security PMs at big tech, "Head of Strategy"), search by function, industry or employer and filter titles yourself.
- For "people who used to work at X", use Previous Employer with the company name.
- For "current students", use Constituency = Student, plus program and year if given.
- Keep each search to two pages (about 500 rows) at most. If a search returns thousands of people, add filters instead of reading more pages.

## Step 4: Rank and shortlist

Score each candidate on what matters for the goal:

- **Fit**: current title and company match the target role or field.
- **Shared ties**: same program (SDM, MBA, LGO and so on), same past employer, same prior school, same city. Shared ties roughly double reply rates, so weight them heavily.
- **Seniority for the ask**: recent alumni for internship and recruiting process questions; senior people for strategy, hiring, or investing advice.
- **Freshness**: a profile with a current title and company beats an empty one.

Open the profile of everyone you shortlist (up to about twice the number you need) before presenting them. With page JavaScript, use `sloanProfile(url)` from the search script; it returns the useful parts and leaves out phone numbers and home addresses. Then:

- Drop anyone marked **Deceased**. Search results don't show it; only the profile does.
- Flag the details as possibly stale only when the title and company are blank or contradict each other.
- If several picks work at the same company, suggest contacting one of them first.
- Look under "Web Sites" for a LinkedIn URL, which saves a search later.
- Use the Sloan or work email. Leave home addresses, personal phone numbers and personal emails out of everything you show or save.

Present the shortlist as a table:

| # | Name | Program / Year | Current role | Location | Why them | Email |
|---|------|----------------|--------------|----------|----------|-------|

Keep "Why them" to one specific line, for example "SDM '19, ex-Google, now Principal at a cybersecurity VC fund". Ask the user to drop anyone they don't want before you draft or send.

## Step 5: Draft the outreach

Read `references/messages.md` for templates and the style rules. In short:

- **LinkedIn note**: 200 characters or fewer (the free-account limit). Name the shared tie, give the reason, and ask politely.
- **Email**: a short subject and under 120 words. Who the user is, why this person, one small ask (a 15 to 20 minute chat) phrased with "please", and a thank you.
- Every message must be specific to the person. If you can't say why this person in particular, they probably don't belong on the list.
- Sign with the name the user gives. If they haven't said, use the name shown on their MySloan account and mention that they can change it.
- If you don't know the user's background and can't ask, leave a clearly marked placeholder such as `[one line about your background]` rather than inventing one, and point it out.

## Step 6: LinkedIn connection requests (browser mode)

Read `references/linkedin.md` before sending anything. The sequence:

1. **Count today's invitations** from every source you have:
   - the ledger (`python3 scripts/ledger.py status`) if you can run commands;
   - LinkedIn's Sent invitations page (requests sent in the last 24 hours) plus the Connections page (people connected today), using `scripts/linkedin_today.js` or by reading the pages;
   - anything sent earlier in this conversation.
   Take the highest number as today's count. Remaining = 25 minus that. If it's zero or less, stop here and offer emails instead.
2. **Confirm the batch.** Show the user up to the remaining number of people, with the exact note for each, and wait for approval.
3. **For each approved person, one at a time:**
   - Find the right profile (directory link, or LinkedIn search for their name plus "MIT"). Confirm it's the same person: MIT or Sloan in education and a matching company or title. If you're not sure, skip them and list them for the user to check by hand. Inviting the wrong person is worse than skipping.
   - Skip anyone already connected or with a pending invitation.
   - If you have the ledger, claim a slot first: `python3 scripts/ledger.py claim --name "..." --url "..." --linkedin-today N`. If it refuses, stop; the cap is reached.
   - Click Connect, add the note if LinkedIn allows, and send. If the send fails, release the slot with `python3 scripts/ledger.py unclaim --url "..."`.
   - Wait 10 to 30 seconds before the next one. Never open several invitations in parallel.
4. **Stop at once** if LinkedIn shows a weekly limit warning, a security check, a CAPTCHA, or asks for something unexpected. Tell the user what you saw.

If the free personalized-note quota runs out, ask the user once whether to send the rest without notes (the email can carry the context) or to stop.

## Step 7: Wrap up

Finish with:

- the final table, with a status column (invited, emailed draft ready, skipped and why);
- the email drafts, each with its address;
- how many LinkedIn invitations were used today and how many remain;
- if you can write files, offer to save a `sloan-outreach-YYYY-MM-DD.csv` tracker with name, email, LinkedIn URL, status and date, so the user can follow up in a week.

Suggest a polite follow-up after 7 to 10 days for anyone who hasn't replied, and only one.

## Paste mode

When you can't use a browser, walk the user through this:

1. Open https://mysloan.mit.edu/v2/directories/people and log in.
2. Open **Advanced Search** and set the filters you recommend (give them the exact field names and options from `references/directory.md`).
3. Under **Columns to Show**, select Program / Year, Prev. Employer, Constituencies, Company, Business Location and Email.
4. Click **Grid**, then **Search**.
5. Select the results table (click and drag, or Cmd/Ctrl+A) and paste it here. Screenshots also work.

Then rank, shortlist and draft as above. Remind the user to open each person's profile before writing, because the search results don't show whether a profile is out of date or marked deceased. For LinkedIn, give each person a search link built from their name, like `https://www.linkedin.com/search/results/people/?keywords=First%20Last%20MIT`, plus the note to paste. Remind the user that the daily cap still applies when they click Connect themselves: list no more than 25 people for LinkedIn per day, fewer if they've already sent some today.
