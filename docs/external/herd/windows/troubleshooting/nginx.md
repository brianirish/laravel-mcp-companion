Source: https://herd.laravel.com/docs/windows/troubleshooting/nginx.md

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

# Nginx Troubleshooting

## Nginx does not start

The most common problem why Nginx does not start is that different applications such as the IIS web server or Apache are
already using port 80 or 443 on your machine.

You can check that with the following terminal commands:

```ps1 theme={null}
netstat -aon | findstr :80
netstat -aon | findstr :443
```

These command should display an output that looks similar to this:

```ps1 theme={null}
  TCP    127.0.0.1:80           0.0.0.0:0              LISTENING       9920
  TCP    127.0.0.1:80           0.0.0.0:0              LISTENING       8752
  TCP    127.0.0.1:80           0.0.0.0:0              LISTENING       10064
  TCP    127.0.0.1:80           0.0.0.0:0              LISTENING       10228
```

If there are other applications using these ports and it's not pointing to 127.0.0.1, you can identify them by looking up the PID (the last number in the
output) in the Task Manager.
