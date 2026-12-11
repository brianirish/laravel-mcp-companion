Source: https://herd.laravel.com/docs/windows/troubleshooting/invalid-https.md

---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://herd.laravel.com/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://herd.laravel.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Certificate Date issues (HTTPS)

# Resolving Issues with HTTPS Connections

## NET::ERR\_CERT\_DATE\_INVALID

Herd creates a self-signed root certificate when you secure your first site locally. Unfortunately, this root certificate
expires after one year and if you are reading this help article, this likely just happened on your machine. You
can fix this by deleting the expired certificate, it's at:

```
C:\Users\{USERNAME}\.config\herd\config\valet\CA
```

After deleting this file, you need to secure your sites again by either running `herd unsecure` and `herd secure` in their
folders or go to "Sites > Select a Site > Uncheck HTTPS > Check HTTPS".

We're working on a solution to automatically renew the certificate in the future, but for now, you need to do this manually.
