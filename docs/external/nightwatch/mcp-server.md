Source: https://nightwatch.laravel.com/docs/mcp-server.md

---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://nightwatch.laravel.com/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://nightwatch.laravel.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# MCP

> Connect AI assistants to Nightwatch using the Model Context Protocol

Nightwatch provides a [Model Context Protocol](https://modelcontextprotocol.io/) (MCP) server that lets AI assistants investigate issues and HTTP requests, inspect execution timelines, and update issues.

## Getting started

Nightwatch uses OAuth to securely connect AI assistants to your account. When you first connect, your AI assistant will open a browser window for you to authorize access.

### Automatic setup via Boost

If your application uses [Laravel Boost](https://github.com/laravel/boost), the Nightwatch MCP server can be automatically configured during installation. Boost detects the `laravel/nightwatch` package and offers to set up the MCP server for your AI assistant:

```bash theme={null}
php artisan boost:install
```

### Manual setup

> [tab] Claude Code
>
> Run in your terminal:
>
> ```bash theme={null}
> claude mcp add --transport http nightwatch https://nightwatch.laravel.com/mcp
> ```
>
> Then run `/mcp` in a Claude Code session to complete the authentication flow.

> [tab] Codex
>
> Run in your terminal:
>
> ```bash theme={null}
> codex mcp add nightwatch --url https://nightwatch.laravel.com/mcp
> ```

> [tab] Cursor
>
> Add to `.cursor/mcp.json`:
>
> ```json theme={null}
> {
>   "mcpServers": {
>     "nightwatch": {
>       "command": "npx",
>       "args": ["-y", "mcp-remote", "https://nightwatch.laravel.com/mcp"]
>     }
>   }
> }
> ```

> [tab] Gemini
>
> Add to `.gemini/settings.json`:
>
> ```json theme={null}
> {
>   "mcpServers": {
>     "nightwatch": {
>       "command": "npx",
>       "args": ["-y", "mcp-remote", "https://nightwatch.laravel.com/mcp"]
>     }
>   }
> }
> ```

> [tab] Junie
>
> Add to `.junie/mcp/mcp.json`:
>
> ```json theme={null}
> {
>   "mcpServers": {
>     "nightwatch": {
>       "command": "npx",
>       "args": ["-y", "mcp-remote", "https://nightwatch.laravel.com/mcp"]
>     }
>   }
> }
> ```

> [tab] OpenCode
>
> Run `opencode mcp add`, select **remote** when prompted, and enter `https://nightwatch.laravel.com/mcp` as the URL. Then authenticate:
>
> ```bash theme={null}
> opencode mcp auth nightwatch
> ```

> [tab] VS Code
>
> Open the Command Palette (`Cmd/Ctrl + Shift + P`), select **MCP: Add Server**, and enter:
>
> ```
> https://nightwatch.laravel.com/mcp
> ```

> [tab] Other
>
> For other MCP-compatible tools, use the server URL:
>
> ```
> https://nightwatch.laravel.com/mcp
> ```
>
> If your client doesn't support remote servers natively, use [mcp-remote](https://github.com/geelen/mcp-remote):
>
> ```bash theme={null}
> npx -y mcp-remote https://nightwatch.laravel.com/mcp
> ```

## Example workflows

Once connected, try these example workflows.

| Workflow | Example prompt |
| - | - |
| Explore | What can you do for me with Nightwatch MCP? |
| Triage issues | Which of our recent open issues should I look at first? Consider their priority, how often they happen, and how many users they affect. |
| Investigating issues | What’s the most recent open exception issue? Drill into the details and work on a fix. Find an open performance issue, quantify how slow it is, and suggest ways to improve. |
| Requests | How healthy were our requests over the last 24 hours? Find the routes with the most 5xx responses and the slowest routes. Compare a couple of request timelines to see what failed or took the most time, including database queries. |
| Queries | Which database queries took the most time in total? Pick a slow call for the top query and trace it back. |
| Jobs | Which jobs failed most often? Pick one and compare the logs from a failed and a successful attempt. Check a slow attempt's timeline to see what took the most time. |
| Scheduled tasks | Which scheduled tasks took longest on average? Pick a slow run and check how much time it spent on database queries and outgoing requests. |
| Commands | Which Artisan commands failed most often? Compare the exit codes and logs from two failed runs of the top command. |
| Outgoing requests | Which external hosts return the most 5xx responses? Pick two failed calls and trace them back. |
| Cache | Which cache keys missed most often in the last 24 hours? How does the overall hit rate compare with the previous 24 hours? |
| Mail | Are we having problems sending emails? If so, pick an example and trace it back. |
| Notifications | Which notifications took longest to send? Pick two slow sends and show me which channels they used and what sent them. |
| Exceptions | Which exceptions affected the most users? Pick a recent occurrence from the top group and show me its stack trace. |

## Security

* **Authentication:** The MCP server uses OAuth to securely connect to your account.
* **Authorization:** You can only access applications and issues within organizations you belong to.
* **Audit Trail:** All actions are logged in the issue activity history with attribution to your user account and the AI agent used.
