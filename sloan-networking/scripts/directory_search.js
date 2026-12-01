// sloanSearch: read-only search of the MySloan People Directory.
//
// Run this inside a logged-in https://mysloan.mit.edu tab. It sends the same
// GET request the page's own Search button sends and parses the result table.
//
//   await sloanSearch({ ConstituencyTypeIDs: 4, IndustryTypeIDs: [40, 55], FunctionTypeIDs: 19 }, { summary: true })
//   sloanLines(window.sloanLast.people, 0, 8)
//
// Options:
//   maxPages  1 (default) or 2. At most about 500 rows per call, on purpose:
//             narrow the filters instead of paging through the whole directory.
//   keep      regular expression (string or RegExp), case-insensitive, tested
//             against title + company + employers. Job titles can't be searched
//             on the server, so this is how to filter by title.
//   summary   true to return only counts (the rows stay in window.sloanLast).
//
// Page JavaScript tools often cut long output, so read rows in slices with
// sloanLines() instead of returning the whole result.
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
  count = count || 8;
  const list = people || (window.sloanLast && window.sloanLast.people) || [];
  return list.slice(start, start + count).map((p, i) => [
    String(start + i + 1) + '.',
    p.name,
    p.title || '-',
    p.company || '-',
    p.program,
    p.location || '-',
    p.email || '-',
    p.profile.replace(/.*\/view\//, 'id ')
  ].join(' | ')).join('\n') + '\n(' + Math.min(start + count, list.length) + ' of ' + list.length + ')';
}

// Keep the helpers available to later calls on the same page.
if (typeof window !== 'undefined') {
  window.sloanSearch = sloanSearch;
  window.sloanLines = sloanLines;
}
