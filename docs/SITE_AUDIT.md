# Local site audit

Run the offline checks from the portfolio directory:

```powershell
python scripts/audit_site.py
python scripts/audit_site.py --report .preview/site-audit.json
python -m unittest discover -s scripts -p "test_site_audit.py"
```

The default command sends no network requests and changes no site files. It returns exit code `1` when an actual error is found, otherwise `0`. A report is written only when `--report` is supplied. `--root PATH` supports another checkout or a temporary fixture.

The audit checks:

- Every root HTML page: local `href`, `src`, `srcset`, image-viewer source and poster destinations; HTML/SVG fragment IDs; duplicate IDs; and image `alt` attributes. Empty `alt=""` is accepted for decorative images. Same-site absolute URLs are checked against local files.
- The six current DOI-bearing canonical publications: citation JSON text, all generated BibTeX fields and downloadable `.bib` text. The source registry must cover those six records; additional known publications are allowed. Source title, DOI and publication year must match canonical data.
- Search index identities, kinds, counts, titles and update date against canonical publications, projects and Related Materials. Indexed local destinations and fragments must exist.
- Each paper cover: expected HTML and the SHA-256 of that HTML plus the current source-image bytes, compared with the prepared cover manifest and rendered input-hash manifest. Prepared HTML must match the current specification. PNGs must exist, decode successfully and measure 1200 × 630.

`build_share_cards.expected_cover(record, root=ROOT)` is a pure helper returning `(html, spec)`. It shares the existing builder's exact HTML and hash contract. The audit calls this helper without regenerating HTML, manifests or PNGs, so stale canonical cover copy is detectable even when both cache manifests still agree with each other.

Opt into public HTTP reachability checks explicitly:

```powershell
python scripts/audit_site.py --external --max-links 50 --report .preview/site-audit-external.json
```

The external pass deduplicates public HTTP(S) references in root HTML, strips fragments and checks at most the requested number in a stable order. Pure `preconnect` and `dns-prefetch` links are connection hints and are excluded; stylesheet and font file destinations are still checked. It uses up to six workers and a 15-second timeout per request. It tries `HEAD`, then `GET` when the server rejects `HEAD`; response bodies are not downloaded in full. No credentials, cookies or authenticated browser session are used. Gmail, Google Drive/Docs, local/private literal IPs and API endpoints are excluded, including redirects to those endpoints. There is no persistent response cache; each requested check is fresh.

The JSON report uses `{kind, status, url, basis}` records, with extra HTTP status or hash details when relevant:

| Status | Meaning | Fails the command? |
| --- | --- | --- |
| `pass` | Local integrity check completed successfully | No |
| `error` | Local inconsistency or externally confirmed HTTP 404/410 after GET fallback | Yes |
| `verified` | Public endpoint returned HTTP 2xx/3xx | No |
| `unverified` | Authentication, robots/access restriction, HTTP 401/403/429, server error, timeout, TLS/DNS/network problem, or excluded redirect | No |

External reachability does not verify publication content, citation correctness, a DOI's authority or a rendered page's accessibility. An unverified link remains available for manual review; it is not labeled broken. The current HTML and source registry may include publisher endpoints that restrict automated clients.

This is a static integrity audit. Browser interaction, keyboard/focus behavior, responsive layout, CSS asset references, JavaScript-created destinations and remote fragment IDs require separate checks. Cover freshness follows the renderer's input-hash contract and validates PNG integrity/dimensions; the renderer does not maintain a separate checksum of the final PNG bytes.
