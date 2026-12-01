# Sloan Networking: an AI skill for finding the right Sloanies

A skill for Claude (and a paste-in prompt for ChatGPT) that searches the MySloan People Directory for alumni and classmates who match what you're looking for, picks the best fits, gets their emails, drafts a personal note for each one, and can send LinkedIn connection requests for you. It will never send more than 25 in a day.

**[Watch the demo on YouTube](https://youtu.be/9o7nrLKpKl0)** (people shown are sample data).

## Quick start (2 minutes)

1. Log in to [MySloan](https://mysloan.mit.edu/v2/directories/people) and LinkedIn in Chrome.
2. Give your AI the skill, one of two ways:
   - **Copy and paste (any AI):** open [`paste/sloan-networking-prompt.md`](paste/sloan-networking-prompt.md), click "Copy raw file", and paste it as the first message of a new chat in Claude or ChatGPT.
   - **Install once (Claude):** download [`sloan-networking.zip`](../../releases/latest/download/sloan-networking.zip) and upload it in Claude under Settings, Skills. It's then available in every chat, including the Chrome side panel.
3. Ask who you want to meet. If your AI can control the browser (the [Claude in Chrome](https://claude.com/chrome) extension, ChatGPT agent mode or Atlas), it opens MySloan and LinkedIn tabs and does the searching itself. If not, it tells you which filters to set and you paste the results.

**Who it's for:** anyone at MIT Sloan looking for a job or an internship, exploring a career switch, or who just wants to meet more fellow Sloanies. The directory has about 41,000 alumni and 2,200 current students. This helps you find the twenty who matter to you.

## What you can ask

> Find Sloan alumni working in venture capital, ideally at early-stage funds in Boston. I'm an MBA '28 recruiting for a summer 2027 VC internship. Shortlist 15 and draft LinkedIn notes.

> I'm an SDM student interested in cybersecurity product roles. Who in the Sloan network works at security companies like CrowdStrike, Palo Alto Networks or Okta, or has security in their title? Get me their emails and draft short intro emails.

> Which current Sloan students used to work at Google? I want to ask them about Google's APM recruiting.

> Find SDM alumni from 2018 to 2025 who moved into product management at tech companies, and send connection requests to the top 10 with a personal note.

> I'm switching from consulting to climate tech. Find alumni in energy and climate startups, prioritize anyone who was at McKinsey, Bain or BCG first.

> Find MFin alumni in hedge funds in New York who graduated in the last five years.

The skill turns these into directory filters (industry, job function, program, class year, past employers, location), ranks people by fit and shared ties like same program or same past company, and shows you the list before doing anything.

## How it works

1. **You say who you want to meet and why.** It asks a couple of questions if needed (your program and year, the goal, how many people).
2. **It searches the directory** in your own logged-in browser, or you paste search results if your AI can't browse.
3. **It shortlists** people with one line on why each person fits, plus their directory email.
4. **It drafts** a LinkedIn note (200 characters) and a short email for each person, specific to them.
5. **You approve**, then it sends LinkedIn invitations one at a time, at a human pace, up to the daily limit. Emails stay as drafts for you to send.

## Install

### Claude (claude.ai, the desktop app, or Claude in Chrome)

1. Download **`sloan-networking.zip`** from the [latest release](../../releases/latest).
2. In Claude, open **Settings**, find **Skills**, and upload the zip.
3. For the full experience, use it with **[Claude in Chrome](https://claude.com/chrome)**, which can browse MySloan and LinkedIn in your own browser. Your uploaded skills are available in the Chrome side panel.
4. Log in to [MySloan](https://mysloan.mit.edu/v2/directories/people) and LinkedIn in Chrome, open the Claude side panel, and ask away.

Without browser access, Claude still works in paste mode: it tells you exactly which filters to set in the directory, you paste the results, and it does the rest.

### Claude Code

```bash
git clone https://github.com/arpitjain099/sloan-networking-skill.git
mkdir -p ~/.claude/skills
cp -r sloan-networking-skill/sloan-networking ~/.claude/skills/
claude --chrome
```

Claude Code also keeps a small ledger at `~/.sloan-networking/` so the daily limit holds across sessions.

### ChatGPT (or any other AI chat)

1. Open [`paste/sloan-networking-prompt.md`](paste/sloan-networking-prompt.md) and copy the whole file (the "Copy raw file" button).
2. Paste it into a new chat as your first message, then say what you're looking for.
3. If you use ChatGPT agent mode or the Atlas browser, it can browse MySloan and LinkedIn once you log in. Otherwise it uses paste mode.

## Limits built in

- **25 LinkedIn connection requests per day, hard limit.** The skill counts what you've already sent today, including requests you sent by hand, from LinkedIn's own Sent and Connections pages. It also stops at 100 in a rolling week, which is about where LinkedIn itself starts restricting accounts.
- **Nothing is sent without your OK.** You see every name and every note first.
- **Emails are drafts.** You send them yourself.
- **It never touches your passwords.** You log in to MySloan and LinkedIn yourself. If a login, two-factor or CAPTCHA screen appears, it stops and hands back to you.
- **No bulk exporting.** It searches for the people who fit your goal and stops there. It won't dump the directory or build mailing lists.

## Please read before using

- **The directory is for the Sloan community.** Use what you find for your own networking only. Don't share people's details outside the community or add them to mailing lists.
- **Your AI provider sees what you search.** Directory results you look at in a chat are processed by the AI service you're using (Anthropic or OpenAI), like anything else you paste into a chat. Nothing goes anywhere else: this repo has no server and collects nothing.
- **LinkedIn and automation.** LinkedIn's User Agreement restricts automated activity on the site. The skill keeps you in the loop, works one invitation at a time, and stays far below LinkedIn's limits, but the account is yours, so use your judgement. If you'd rather click Connect yourself, ask for "shortlist and notes only".
- **Free LinkedIn accounts** can only add a personal note to a few invitations per month. When that runs out, the skill asks whether to send without a note and let the email do the talking.

## How it was tested

- Directory searches, filters and profile reading were checked against the live MySloan directory in December 2026 (VC, cybersecurity, product, current students, by program and year).
- Today's LinkedIn invitation count was checked against a real account's Sent and Connections pages. No invitations were sent during testing.
- Fresh AI agents that had only the skill ran realistic requests, including someone asking to send 30 requests after already sending 18 (the skill gives 7 and plans the rest). Test cases live in `sloan-networking/evals/` and use made-up people.
- The daily-limit ledger has unit tests, run on every push.

If MySloan or LinkedIn change their pages, parts of this can break. Please open an issue if something looks off.

## Repo layout

```
sloan-networking/            the skill (this folder is what gets installed)
  SKILL.md                   the workflow and ground rules
  references/directory.md    every directory filter, its ID, and tested search recipes
  references/linkedin.md     counting today's invitations, finding the right profile, sending
  references/messages.md     note and email templates
  scripts/directory_search.js   read-only directory search and profile reader, run inside the MySloan tab
  scripts/linkedin_today.js     counts today's invitations from LinkedIn's own pages
  scripts/ledger.py             daily and weekly limit ledger (Claude Code / desktop)
paste/sloan-networking-prompt.md   single-file version for ChatGPT and other chats
tools/build.py               builds the paste file and the release zip
tests/                       unit tests (python3 -m unittest discover -s tests)
```

## Feedback

Built by Arpit Jain (MIT SDM). If it helped you, please star the repo so more Sloanies can find it. If a filter stops working because MySloan changed, or you have an idea, please open an issue or a pull request. Thank you!

## License

MIT
