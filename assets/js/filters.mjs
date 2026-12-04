/** Selected constraints apply together; searches ignore case and surrounding space. */
export function matchesFilters(record, filters) {
  for (const field of ['category', 'status', 'year']) {
    const expected = filters[field];
    if (expected && expected !== 'all' && String(record[field]) !== String(expected)) return false;
  }
  const terms = String(filters.search || '').trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
  const text = String(record.search || record.title || '').toLocaleLowerCase();
  return terms.every(term => text.includes(term));
}
