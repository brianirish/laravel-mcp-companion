Source: https://laravel.com/forge/docs/servers/the-basics.md

---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://forge.laravel.com/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://forge.laravel.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Creating and Managing Servers

> Learn how to create and manage your servers in Laravel Forge.

## Introduction

Laravel Forge can provision new servers for you in seconds, allowing you to quickly deploy web applications built in PHP or other stacks. We also offer you the ability to provision multiple server types (e.g., web servers, database servers, load balancers) with the option of having a variety of services configured for you to hit the ground running.

## Creating servers

To create a new server, navigate to your organization's overview or "Servers" tab and click "New server". Provide a name for your server and choose the provider to create the server with, then click "Continue". Next, you need to configure the [type of server](https://forge.laravel.com/docs/servers/types.md) you want to create, which region to create the server in, and the size of the server.

When creating a custom VPS, you must provide additional information including the server's IP address and the SSH port to connect to.

### Laravel VPS

There are a couple of important differences when creating a Laravel VPS server:

1. Only servers created in the "Laravel managed" private network are available for instant provisioning. Private networks can be created, but may take longer to provision.
2. Only servers in the Small, Medium, Large, and X Large sizes are available for instant provisioning. Other sizes can be selected, but may take longer to provision.

## Server settings

The server's Settings tab can be used to update important details of a server, including its name, SSH connection details, timezone, and tags.

### IP addresses

If your server's IP address changes, you should inform Laravel Forge so that it can remain connected and continue to manage your server. To update the IP address of a server, navigate to the Settings tab and update the IP Address field under the Server Settings section.

### Moving or recreating a server at your provider

If you move a server to another project or account at your provider:

1. [Connect the new project or account](https://forge.laravel.com/docs/server-providers.md#connecting-server-providers) to Laravel Forge.
2. In the server's Settings tab, select it under Provider Credential and click Save.

If you recreate a server, such as from a snapshot, it gets a new provider ID. Forge uses this ID for actions such as rebooting or deleting the server, so they may stop working once it changes. Update its [IP address](#ip-addresses) and Provider Credential if they changed, then [contact support](https://forge.laravel.com/docs/support.md) with the server's name or Forge dashboard URL, and its new provider ID.

### Resizing Laravel VPS servers

Laravel VPS servers can be resized to a different specification. To resize a Laravel VPS server, navigate to your server's settings page. Then, select a new server size from the "Size" dropdown. Click "Save" to save the new settings. When resizing a server, you will be prompted to confirm the action. Once confirmed, the server will be resized, which may take a few minutes to complete.

You cannot downsize Laravel VPS servers to a smaller specification. You can only resize to a larger server size.

> [!WARNING]
>
> When resizing a Laravel VPS server, the server will be temporarily unavailable during the resize process.

### Timezone

By default, all Laravel Forge servers are provisioned and configured to use the UTC timezone. If you need to change the timezone used by the server, you can do so by selecting one of the timezones from the list. Forge uses the `timedatectl` command to modify the system's timezone.

## Managing servers

### Archiving servers

Archiving a server will remove Laravel Forge's access to the server while retaining all sites, configurations, and resources. You will still be charged for the server by your provider.

To archive a server, navigate to the server's overview and click the Settings tab. Locate the Danger zone and click Archive server. Enter the name of the server and click confirm.

> [!NOTE]
>
> Archiving a server will not delete your server from the server provider and will not cause any data loss on your server.

> [!WARNING]
>
> Laravel VPS servers cannot be archived.

### Unarchiving servers

To archive a server, navigate to the server's overview. Click the Unarchive button to generate the unique reconnection script. Once you have executed the script on your server, click Unarchive.

### Transferring servers

Servers may be transferred between organizations that you are part of. If the organizations belong to different user accounts, one of them must be on the Business plan to [invite the other user as a member](https://forge.laravel.com/docs/organizations.md#inviting-new-members). Either the receiving organization invites the server's owner, or the sending organization invites the receiving organization's owner. The invited user then transfers the server.

The receiving organization must also have a [server provider](https://forge.laravel.com/docs/server-providers.md) configured for the server you are transferring. You must have the `server:transfer` permission in both organizations to transfer a server, which the default Owner and Admin roles include. Laravel VPS servers cannot currently be transferred between organizations.

To transfer a server, navigate to the server's overview and click the Settings tab. Locate the Danger zone and click Transfer server. Confirm the organization you wish to transfer the server to. Server transfers are immediate.

> [!NOTE]
>
> You may only transfer servers to a Laravel Forge organization with an active subscription that have not reached their server quota.

> [!WARNING]
>
> Laravel Forge will not transfer a server on a server-provider level. You must do this manually.

### Deleting servers

To delete a server, navigate to the server and click the Settings tab. Locate the Danger zone and click Delete server. Enter the name of the server and click confirm.

> [!CAUTION]
>
> By default, deleting a server will permanently destroy the server from the connected provider, resulting in data loss that cannot be undone by the Laravel Forge team.

#### Preserving servers at the provider

When deleting a server, you can choose to preserve the server at your server provider by enabling the "Preserve this server at \[provider]" option in the deletion confirmation dialog. When this option is enabled, the server will only be removed from Laravel Forge and will not be deleted from your server provider's infrastructure.

This is useful in scenarios where:

* You no longer have access to the server provider credentials
* You want to remove the server from Forge management but keep it running
* You're transferring server management to another tool or team

> [!NOTE]
>
> This option is not available for custom servers or Laravel VPS servers. Custom servers are not managed by Forge at the provider level, and Laravel VPS servers are always deleted from the underlying infrastructure when removed from Forge.
