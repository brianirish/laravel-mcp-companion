Source: https://laravel.com/cloud/docs/mcp-server.md

# Laravel Cloud MCP

Connect Claude Code, Cursor, Codex, and other AI agents to Laravel Cloud MCP. Let them deploy, debug, and scale your apps with OAuth sign-in.

## Introduction

Laravel Cloud provides a remote [Model Context Protocol](https://modelcontextprotocol.io) (MCP) server that allows AI agents to manage your applications and infrastructure.

Once connected, your agent operates with the same permissions as your Cloud user account, scoped to the organizations and access levels you authorize. Changes your agent makes affect real applications, and Cloud bills your organization for any resources it creates.

## Connecting your agent

Cloud uses OAuth to securely authenticate your AI agent. Add the MCP server to your client, then follow its steps to start the authorization flow.

> [tab] Claude Code
>
> From your project directory, run the following command in your terminal:
>
> ```bash theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> claude mcp add --transport http laravel-cloud https://laravel.com/mcp
> ```
>
> Then, run `/mcp` in a Claude Code session in the same directory and select **laravel-cloud** to complete the authorization flow.

> [tab] Claude web and desktop
>
> On Claude.ai or in the Claude desktop app, open **Customize > Connectors** and add a custom connector with the following details:
>
> * **Name:** `Laravel Cloud`
> * **URL:** `https://laravel.com/mcp`
>
> Follow the prompts to add the connector and authorize access. On Team and Enterprise plans, an organization owner or someone with permission to manage connectors must add the connector before members can connect. For more information, see [Claude's custom connector setup guide](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).

> [tab] Codex CLI
>
> Run the following command in your terminal:
>
> ```bash theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> codex mcp add laravel-cloud --url https://laravel.com/mcp
> ```
>
> Codex detects that the server uses OAuth and opens your browser to complete the authorization flow. If you need to authenticate separately, run `codex mcp login laravel-cloud`.

> [tab] Cursor
>
> Add the following configuration to `~/.cursor/mcp.json`:
>
> ```json theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> {
>   "mcpServers": {
>     "laravel-cloud": {
>       "url": "https://laravel.com/mcp"
>     }
>   }
> }
> ```
>
> Cursor displays a **Needs login** prompt next to the server. Click it to complete the authorization flow.

> [tab] Amp CLI
>
> Run the following command in your terminal:
>
> ```bash theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> amp mcp add laravel-cloud https://laravel.com/mcp
> ```
>
> The next time you start the Amp CLI, it opens your browser to complete the authorization flow. If you need to authenticate again, run `amp mcp oauth logout laravel-cloud` and restart the CLI.

> [tab] Antigravity
>
> Add the following configuration to `~/.gemini/config/mcp_config.json`:
>
> ```json theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> {
>   "mcpServers": {
>     "laravel-cloud": {
>       "serverUrl": "https://laravel.com/mcp"
>     }
>   }
> }
> ```
>
> Then, open the customization settings in Antigravity, refresh the list of MCP servers, and click **Authenticate** next to **laravel-cloud** to complete the authorization flow.

> [tab] Other
>
> Any MCP client that supports remote servers using Streamable HTTP and OAuth can connect to Cloud. Follow your client's instructions for adding a remote MCP server, and use the following URL:
>
> ```text theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> https://laravel.com/mcp
> ```
>
> If your client doesn't support remote servers or OAuth, you may use [`mcp-remote`](https://github.com/geelen/mcp-remote) to bridge the connection. Follow your client's instructions for adding a local MCP server, using the following command:
>
> ```bash theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> npx -y mcp-remote https://laravel.com/mcp
> ```

## Authorizing access

Cloud uses your existing browser session to authorize the connection and lets you choose an access level for each organization.

| Access level | What your agent can do |
| - | - |
| **Full access** | Do anything your permissions allow, including making purchases and deleting applications, environments, and resources |
| **Read and write** | Do anything your permissions allow, including making purchases, but not deleting applications, environments, or resources |
| **Read only** | View everything in this organization, without making changes |
| **No access** | Hide this organization and its data from the connection |


After choosing your access levels, click **Authorize** to return to your agent.

The role your Cloud account has in the organization still applies on top of the access level you choose. For example, if your role doesn't allow you to edit environment variables, your agent won't be able to edit them either, even with **Full access**. For more information, see [Roles and permissions](https://laravel.com/cloud/docs/rbac).

## Managing connections

The **Authorized applications** section of your [account's security settings](https://laravel.com/profile/security) lists each agent you've connected, the organizations it can access, and when it was last used. From this section you can:

* Change a connection's access level for each organization by clicking **Edit**
* Disconnect an agent by clicking **Edit**, then **Revoke access to all**, which immediately invalidates its tokens


Some agents register using a new client ID each time they connect, so authorizing the same agent again may add a second entry instead of updating the existing one. You can revoke any entries you no longer use.

### Enforcing read-only connections

To limit every MCP connection to an organization to **Read only** access, navigate to the organization's dashboard, click **Settings > API and MCP**, and enable **Read-only connections**.

Enabling the setting switches existing connections to **Read only**, and members may only choose **Read only** or **No access** for the organization. Disabling it doesn't restore previous access levels, so members must edit their connections to raise them again.

## What your agent can do

The MCP server exposes tools covering most actions available in the Cloud dashboard. The server marks each tool as either read-only or able to make changes. MCP clients may use these annotations to decide which tool calls need your approval.

| Area | Capabilities |
| - | - |
| **Applications and environments** | Create, update, start, stop, and delete applications and environments, and configure [preview environments](https://laravel.com/cloud/docs/preview-environments) |
| **Deployments** | Trigger deployments and read deployment status and build logs |
| **Compute** | Manage [compute clusters](https://laravel.com/cloud/docs/compute), their sizes, and background processes |
| **Environment variables and secrets** | Set and delete environment variables, and manage and link [secrets](https://laravel.com/cloud/docs/secrets) |
| **Databases** | Create databases and schemas, take snapshots, and restore backups into a new cluster |
| **Caches, object storage, and WebSockets** | Create, update, attach, and detach [caches](https://laravel.com/cloud/docs/resources/caches/valkey), [buckets](https://laravel.com/cloud/docs/resources/object-storage), and [WebSocket](https://laravel.com/cloud/docs/resources/websockets) clusters |
| **Domains and network** | Add and verify custom domains and purge the [edge cache](https://laravel.com/cloud/docs/network) |
| **Queues** | Pause queues, purge jobs, and retry or delete failed jobs |
| **Commands** | Run commands, such as database migrations, on an environment and read their output |
| **Observability** | Read environment logs, metrics, issues, and usage |
| **Organizations** | Invite and remove members, and manage roles |

### Deleting resources

Your agent can delete applications, environments, and resources, such as databases, caches, and buckets, only in organizations you granted **Full access**. These deletions take effect immediately and can't be undone, so Cloud instructs your agent to confirm with you before running one. With **Read and write** access, your agent can still make smaller deletions, such as removing environment variables or failed jobs, but can't delete applications, environments, or resources.

> [!WARNING]
>
> Stopping an environment or detaching a resource doesn't remove it from your account. Cloud continues to bill for resources that remain provisioned.

### Agent skills

The MCP server also provides a set of [agent skills](https://agentskills.io), which are Cloud-specific guides for common tasks. Your agent retrieves these skills through the `get-skill` tool, and the server's instructions direct your agent to consult them before starting related tasks.

The following skills cover deploying and running applications:

| Skill | Covers |
| - | - |
| `deploy-application` | Setting up and deploying applications, finding out why a deployment failed, and rolling back a release |
| `debug-running-application` | Diagnosing live errors, slow requests, stuck jobs, and scheduled tasks that didn't run |
| `add-environment` | Adding another environment or [preview environments](https://laravel.com/cloud/docs/preview-environments) to an application, with the right amount of isolation between them |
| `add-custom-domain` | Connecting custom domains with a safe DNS cutover and certificates that renew |
| `environment-variables` | Which variables take precedence, exports from build scripts, and sealed [secrets](https://laravel.com/cloud/docs/secrets) across environments |
| `manage-database` | Restoring database backups, switching to the restored data, and setting up external or pooled connections |
| `scale-and-reduce-costs` | Choosing compute capacity and hibernation settings, and finding resource spend you can avoid |

The following skills prepare an application for Cloud, one for each stack:

| Skill | Covers |
| - | - |
| `prepare-laravel-application` | Works out from the repository what a Laravel application needs from Cloud |
| `prepare-symfony-application` | Symfony applications, including Messenger queues and scheduled tasks |
| `prepare-javascript-application` | Node.js, Bun, and Deno applications, including Next.js and Nuxt |
| `prepare-python-application` | Django, FastAPI, Flask, and other Python applications |
| `prepare-ruby-application` | Rails and other Ruby applications, including credentials and Solid databases |
| `prepare-go-application` | Go binaries, listeners, and background processes |
| `prepare-rust-application` | Rust toolchains, binaries, and listeners |

## Security

Connecting an agent to Cloud gives it access to your infrastructure. Follow these practices:

* **Grant only the access you need.** Choose **Full access** only for organizations where your agent should be able to delete applications, environments, and resources, **Read only** for organizations your agent only needs to inspect, and **No access** for organizations it doesn't need at all. To guarantee read-only access across a whole organization, [enforce read-only connections](#enforcing-read-only-connections).
* **Watch for prompt injection.** Content your agent reads, such as logs, issues, or web pages, may contain instructions written to manipulate it. Be cautious when using the Cloud MCP server alongside other tools that read untrusted content.
* **Verify the server URL.** Only connect to `https://laravel.com/mcp`, and double-check the URL when installing the server from a third-party directory.
* **Check the client name.** Cloud is unable to verify the client name shown on the authorization screen. Only authorize requests you started yourself.

Cloud masks sensitive data, such as database passwords and environment variable values, unless your agent specifically requests it and your permissions allow you to view it.

[Secrets](https://laravel.com/cloud/docs/secrets) work differently. Neither the dashboard nor the MCP server can read a secret's value after you save it.
