// MySloan People Directory helpers. Read-only.
//
// Run this whole file inside a logged-in https://mysloan.mit.edu tab. It defines:
//
//   sloanSearch(params, opts)  search, same GET request as the page's Search button
//   sloanLines(people, start, count)  compact text lines for reading results in slices
//   sloanProfile(url)          the useful parts of one profile, without home address,
//                              phone numbers or personal emails, and a Deceased flag
//   sloanShow(text)            put long text into the page, to read with a page-text tool
//
// Example:
//   await sloanSearch({ ConstituencyTypeIDs: 4, IndustryTypeIDs: [40, 55], FunctionTypeIDs: 19 }, { summary: true })
//   sloanLines(null, 0, 6)          // first 6 rows of the last search
//   await sloanProfile(window.sloanLast.people[0].profile)
//
// sloanSearch options:
//   maxPages  1 (default) or 2. At most about 500 rows per call, on purpose:
//             narrow the filters instead of paging through the whole directory.
//   keep      regular expression (string or RegExp), case-insensitive, tested
//             against title + company + employers. Job titles can't be searched
//             on the server, so this is how to filter by title.
//   summary   true to return only counts (the rows stay in window.sloanLast).
//
// Page JavaScript tools often cut output after about 1,000 characters and time
// out after about 45 seconds, so read results in small slices and run at most
// three searches or five profiles per call.
//
// Parameter names and IDs are listed in references/directory.md.

async function sloanSearch(params, opts) {
  opts = opts || {};
  if (location.hostname !== 'mysloan.mit.edu') {
    throw new Error('Open https://mysloan.mit.edu/v2/directories/people first, then run sloanSearch there.');
  }
  const maxPages = Math.max(1, Math.min(Number(opts.maxPages) || 1, 2));
  const columns = ['ProgramYear', 'Constituencies', 'CompanyName', 'PreviousEmployer',
    'PreviousInstitution', 'BusinessLocation', 'EmailAddress'];

  const qs = new URLSearchParams({ SearchType: 'Advanced', ResultsFormat: 'grid', format: 'html' });
  columns.forEach(c => qs.append('Columns', c));
  for (const [key, value] of Object.entries(params || {})) {
    [].concat(value).forEach(v => {
      if (v !== undefined && v !== null && String(v).trim() !== '') qs.append(key, String(v).trim());
    });
  }

  const tidy = s => (s || '').replace(/\s+/g, ' ').trim();
  const cellText = td => [...td.childNodes].map(n => tidy(n.textContent)).filter(Boolean).join('; ');

  const people = [];
  let total = 0;
  let pages = 1;
  for (let page = 0; page < Math.min(pages, maxPages); page++) {
    qs.set('PageIndex', String(page));
    const res = await fetch('/v2/_api/directory/people?' + qs.toString(), { credentials: 'same-origin' });
    if (res.redirected || !res.ok) {
      throw new Error('Directory request failed (HTTP ' + res.status + '). Is the user still logged in?');
    }
    const ct = res.headers.get('content-type') || '';
    if (!ct.includes('json')) {
      throw new Error('Directory returned a non-JSON page. The session has probably expired; ask the user to log in again.');
    }
    const data = await res.json();
    total = data.ResultCount || 0;
    pages = data.TotalPages || 0;

    const doc = new DOMParser().parseFromString(data.Html || '', 'text/html');
    const heads = [...doc.querySelectorAll('thead th')].map(th => tidy(th.textContent));
    const col = (tds, name) => {
      const i = heads.indexOf(name);
      return i >= 0 && tds[i] ? cellText(tds[i]) : '';
    };

    for (const tr of doc.querySelectorAll('tbody tr')) {
      const tds = [...tr.children];
      if (!tds.length) continue;
      const link = tds[0].querySelector('a[href*="/people/view/"]');
      const titleEl = [...tds[0].querySelectorAll('i')].find(i => !i.classList.contains('fa'));
      const mail = tr.querySelector('a[href^="mailto:"]');
      const href = link ? link.getAttribute('href') : '';
      people.push({
        name: tidy(link ? link.textContent : tds[0].textContent),
        title: tidy(titleEl ? titleEl.textContent : ''),
        profile: href ? location.origin + new URL(href, location.origin).pathname : '',
        program: col(tds, 'Program / Year'),
        constituency: col(tds, 'Constituencies'),
        company: col(tds, 'Company'),
        employers: col(tds, 'Prev. Employer'),
        institutions: col(tds, 'Prev. Institution'),
        location: col(tds, 'Business Location'),
        email: mail ? decodeURIComponent(mail.getAttribute('href').slice(7)) : ''
      });
    }
  }
  let kept = people;
  if (opts.keep) {
    const re = opts.keep instanceof RegExp ? opts.keep : new RegExp(String(opts.keep), 'i');
    kept = people.filter(p => re.test([p.title, p.company, p.employers].join(' ')));
  }
  const result = { total, pages, returned: people.length, kept: kept.length, people: kept };
  if (typeof window !== 'undefined') window.sloanLast = result;
  if (opts.summary) return { total, pages, returned: people.length, kept: kept.length };
  return result;
}

// One compact line per person, for reading results in small slices.
function sloanLines(people, start, count) {
  start = start || 0;
  count = count || 6;
  const list = people || (window.sloanLast && window.sloanLast.people) || [];
  const cut = (v, n) => { v = v || ''; return v.length > n ? v.slice(0, n - 1) + '~' : v; };
  return list.slice(start, start + count).map((p, i) => [
    String(start + i + 1) + '.',
    p.name,
    p.program,
    cut(p.title, 60) || '-',
    cut(p.company, 40) || '-',
    'emp: ' + (cut(p.employers, 80) || '-'),
    p.location ? cut(p.location, 30) : '',
    p.email || '-',
    p.profile.replace(/.*\/view\//, 'id ')
  ].filter(Boolean).join(' | ')).join('\n') + '\n(' + Math.min(start + count, list.length) + ' of ' + list.length + ')';
}

// The parts of a profile worth reading before outreach. Leaves out home and
// remote addresses, telephone numbers and non-MIT email addresses.
async function sloanProfile(url, opts) {
  opts = opts || {};
  if (location.hostname !== 'mysloan.mit.edu') {
    throw new Error('Run sloanProfile in a mysloan.mit.edu tab.');
  }
  const path = new URL(url, location.origin).pathname;
  if (!/\/directories\/people\/view\/\d+\/?$/.test(path)) {
    throw new Error('Not a directory profile URL: ' + url);
  }
  const res = await fetch(path, { credentials: 'same-origin' });
  if (res.redirected || !res.ok) {
    throw new Error('Profile request failed (HTTP ' + res.status + '). Is the user still logged in?');
  }
  const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
  const main = doc.querySelector('main') || doc.body;
  const tidy = t => (t || '').replace(/\s+/g, ' ').trim();
  const noPhones = t => t.replace(/\+?\d[\d\s().\-]{7,}\d/g, '[number removed]');

  const h1 = main.querySelector('h1');
  const headerArea = h1 ? (h1.closest('.d-sm-flex') || h1.parentElement) : null;
  const deceased = /\bDeceased\b/i.test(headerArea ? headerArea.textContent : '');
  const name = tidy(h1 ? h1.textContent : '').replace(/\bDeceased\b/i, '').trim();

  const keep = ['Academic Programs', 'Programs & Certificates', 'Degrees', 'Business Info',
    'Employment', 'Web Sites', 'Fun Facts'];
  const limits = { 'Employment': 350, 'Business Info': 220, 'Fun Facts': 120, 'Degrees': 150 };
  const sections = {};
  const left_out = [];
  let emails = [];
  let otherEmails = 0;
  let sites = [];

  for (const card of main.querySelectorAll('.card')) {
    const h = card.querySelector('.card-header h2, .card-header');
    if (!h) continue;
    const title = tidy(h.textContent);
    const body = card.querySelector('.card-body') || card;
    if (title === 'Email Addresses') {
      const found = [...new Set((body.textContent.match(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g) || []))];
      emails = found.filter(e => /(^|\.)mit\.edu$/i.test(e.split('@')[1]));
      otherEmails = found.length - emails.length;
      continue;
    }
    if (!keep.includes(title)) { left_out.push(title); continue; }
    if (title === 'Web Sites') {
      sites = [...body.querySelectorAll('a[href]')].map(a => a.getAttribute('href')).filter(h => /^https?:/i.test(h));
      sections[title] = sites.join(' ; ');
      continue;
    }
    const items = [...body.querySelectorAll('li')].map(li => tidy(li.textContent)).filter(Boolean);
    const text = noPhones(items.length ? items.join(' / ') : tidy(body.textContent));
    const max = limits[title] || 160;
    sections[title] = text.length > max ? text.slice(0, max - 1) + '~' : text;
  }

  const profile = {
    name,
    deceased,
    profile: location.origin + path,
    linkedin: sites.find(h => /linkedin\.com\/(in|pub)\//i.test(h)) || '',
    emails,
    sections,
    left_out: left_out.concat(otherEmails ? [otherEmails + ' non-MIT email(s)'] : [])
  };
  window.sloanProfiles = window.sloanProfiles || {};
  window.sloanProfiles[path] = profile;
  if (opts.full) return profile;

  const lines = [name + (deceased ? '  ** DECEASED: do not contact **' : '')];
  for (const [k, v] of Object.entries(sections)) lines.push(k + ': ' + v);
  if (profile.linkedin) lines.push('LinkedIn: ' + profile.linkedin);
  if (emails.length) lines.push('Email: ' + emails.join(', '));
  if (profile.left_out.length) lines.push('(left out: ' + profile.left_out.join(', ') + ')');
  return lines.join('\n');
}

// Put long text at the top of the page so a page-text tool can read all of it.
function sloanShow(text) {
  let pre = document.getElementById('sloan-networking-output');
  if (!pre) {
    pre = document.createElement('pre');
    pre.id = 'sloan-networking-output';
    pre.style.cssText = 'white-space:pre-wrap;font:12px/1.4 monospace;padding:8px;border:1px solid #999;';
    (document.querySelector('main') || document.body).prepend(pre);
  }
  pre.textContent = typeof text === 'string' ? text : JSON.stringify(text, null, 1);
  return 'Shown ' + pre.textContent.length + ' characters at the top of the page.';
}

// Keep the helpers available to later calls on the same page.
if (typeof window !== 'undefined') {
  window.sloanSearch = sloanSearch;
  window.sloanLines = sloanLines;
  window.sloanProfile = sloanProfile;
  window.sloanShow = sloanShow;
}
