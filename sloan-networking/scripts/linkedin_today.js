// Count today's LinkedIn invitations, for the 25-per-day cap.
//
// Read-only. Run each function on its own page, in a tab where the user is
// logged in to LinkedIn:
//
//   1. https://www.linkedin.com/mynetwork/invitation-manager/sent/
//        await countSentLast24h()
//      Pending invitations sent in the last 24 hours ("Sent 3 hours ago").
//
//   2. https://www.linkedin.com/mynetwork/invite-connect/connections/
//        await countConnectedToday()
//      Connections made today ("Connected on December 1, 2026"). Accepted
//      invitations leave the Sent list, so they have to be counted here.
//      This also counts invitations the user accepted from others, which
//      over-counts slightly. That is the safe direction for a hard cap.
//
// linkedinToday = countSentLast24h().count + countConnectedToday().count

const _sleep = ms => new Promise(r => setTimeout(r, ms));

async function _loadMore(isDone, maxRounds) {
  for (let i = 0; i < maxRounds && !isDone(); i++) {
    const more = [...document.querySelectorAll('button')]
      .find(b => /^(show|load|see) more/i.test((b.innerText || '').trim()));
    if (more) more.click();
    window.scrollTo(0, document.body.scrollHeight);
    const main = document.querySelector('main');
    if (main) main.scrollTop = main.scrollHeight;
    await _sleep(1500);
  }
}

async function countSentLast24h() {
  if (!/invitation-manager\/sent/.test(location.pathname)) {
    throw new Error('Open https://www.linkedin.com/mynetwork/invitation-manager/sent/ first.');
  }
  const recent = /^Sent (just now|today|\d+\s*(second|minute|hour|sec|min|hr|s|m|h)s?\b)/i;
  const stamps = () => (document.body.innerText.match(/^Sent .*$/gim) || []).map(s => s.trim());
  // The list is newest first. Keep loading until an older stamp shows up.
  await _loadMore(() => stamps().some(s => !recent.test(s)), 8);
  const all = stamps();
  const count = all.filter(s => recent.test(s)).length;
  const complete = all.length === 0 || all.some(s => !recent.test(s));
  return { count, complete, checked: all.length };
}

async function countConnectedToday() {
  if (!/invite-connect\/connections/.test(location.pathname)) {
    throw new Error('Open https://www.linkedin.com/mynetwork/invite-connect/connections/ first.');
  }
  const today = new Date().toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' });
  const stamps = () => (document.body.innerText.match(/^Connected on .*$/gim) || []).map(s => s.trim());
  // Sorted by "Recently added" by default. Keep loading until an older date shows up.
  await _loadMore(() => stamps().some(s => !s.includes(today)), 8);
  const all = stamps();
  const count = all.filter(s => s.includes(today)).length;
  const complete = all.length === 0 || all.some(s => !s.includes(today));
  return { count, complete, checked: all.length, today };
}

// Keep the helpers available to later calls on the same page.
if (typeof window !== 'undefined') {
  window.countSentLast24h = countSentLast24h;
  window.countConnectedToday = countConnectedToday;
}
