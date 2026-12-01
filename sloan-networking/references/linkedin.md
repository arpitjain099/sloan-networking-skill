# LinkedIn: finding people and sending connection requests

Contents:

1. Limits and why they exist
2. Counting today's invitations
3. Finding the right profile
4. Sending one invitation
5. When to stop

## 1. Limits and why they exist

| Limit | Value | Source |
|---|---|---|
| Invitations per calendar day | **25, hard** | This skill. Counts every invitation sent today, by any means. |
| Invitations per rolling 7 days | 100 | Roughly LinkedIn's own weekly ceiling. Going past it gets accounts warned or restricted. |
| Note length | 200 characters | Free accounts. Premium allows 300, but write for 200. |
| Personalized notes | A few per month on free accounts | LinkedIn changes this number. When the note box is blocked, the quota is gone. |

LinkedIn's User Agreement restricts automated activity. Working slowly, one person at a time, only after the user approves each batch, and staying far below LinkedIn's limits keeps this close to how a person would do it by hand. The cap is not a target. Ten well-chosen invitations beat twenty-five loose ones.

## 2. Counting today's invitations

Today's count is the **highest** of:

- **Ledger**: `python3 scripts/ledger.py status` (only if you can run commands). Shows `ledger_today`, `last_7_days` and `can_send`.
- **LinkedIn**: the sum of
  - pending invitations sent in the last 24 hours, from https://www.linkedin.com/mynetwork/invitation-manager/sent/ (stamps like "Sent 3 hours ago"; "Sent yesterday" and older don't count), and
  - connections made today, from https://www.linkedin.com/mynetwork/invite-connect/connections/ (stamps like "Connected on December 1, 2026"). Accepted invitations disappear from the Sent list, so they have to be counted here.
  
  With a page JavaScript tool, run the contents of `scripts/linkedin_today.js` with the call appended in the same snippet: `await countSentLast24h()` on the first page, `await countConnectedToday()` on the second. Without one, read the stamps from the page text yourself. Both lists are newest first; scroll until you see an older stamp.
- **This conversation**: invitations you have already sent here.

Remaining today = 25 minus that highest number. Pass the LinkedIn figure to the ledger as `--linkedin-today N` so it applies the same rule.

"Today" is deliberately loose in the safe direction: the Sent page is counted over the last 24 hours (so a request sent at 11pm still counts at 9am), and the Connections page by today's date. Both can only over-count, never under-count.

**The weekly ceiling without a ledger.** On the Sent page, `await countSentLast7Days()` counts pending invitations from the last 7 days ("Sent 3 days ago" and newer). Add connections dated in the last 7 days from the Connections page. If the total is near 100, stop for the week.

Both counting scripts only scroll; they never click anything on LinkedIn.

These stamps assume LinkedIn's interface is in English. In another language the scripts find nothing; read the dates on the page yourself instead.

If the counting scripts report `complete: false`, the page didn't load far enough to see an older stamp. Treat the count as at least what was found, scroll further, and count again.

## 3. Finding the right profile

1. If the directory profile lists a LinkedIn URL under Web Sites, use it.
2. Otherwise search LinkedIn people for the person's full name plus "MIT", using the search box or `https://www.linkedin.com/search/results/people/?keywords=First%20Last%20MIT`. Use the name only, never the email address.
3. Confirm the match before acting. Search results show a summary line such as "MBA from MIT Sloan School of Management ... currently ... at ...". Look for at least two of:
   - MIT or Sloan in their education, with a matching program or years;
   - the company or title from the directory;
   - a matching location.
4. If two profiles could fit, or none clearly does, don't guess. Put the person on the "check by hand" list with the search link.

Skip people who are already connected (the result shows "1st" and a Message button) or who already have a pending invitation (the button reads "Pending").

## 4. Sending one invitation

On the person's profile or search result:

1. Find **Connect**. Its accessible label reads "Invite <name> to connect". On some profiles it sits under the **More** menu, because the main button is Follow or Message.
2. A dialog asks whether to add a note. Click **Add a note**, paste the note (200 characters or fewer), and check the text in the box before sending.
3. Click **Send**. Confirm the button now reads "Pending" or a toast says the invitation was sent.
4. Record it: ledger `claim` before step 3 (and `unclaim` if the send failed), or keep the running count in the conversation.
5. Wait 10 to 30 seconds before the next person.

Dialogs you may meet:

- **"You've used all your personalized invitations"** or a Premium upsell in the note box: the free note quota is gone. Ask the user once whether to send the rest without notes or stop. Don't buy anything or start a trial.
- **"How do you know this person?"** or a request for their email address: ask the user before filling it in.
- **Send without a note** is fine when the user agreed to that. Follow up by email, which carries the context.

## 5. When to stop

Stop immediately, and tell the user what you saw, if:

- the day's count reaches 25, or the 7-day count reaches 100;
- LinkedIn shows any warning about invitation limits, unusual activity, or account restrictions;
- a CAPTCHA, security check, or login prompt appears (the user handles these, never you);
- a page looks different from what this guide describes and you aren't sure what a button does.

When you stop early, give the user the remaining people as a list with search links and notes, so they can continue another day.
