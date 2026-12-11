Source: https://docs.envoyer.io/projects/management.md

---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://docs.envoyer.io/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://docs.envoyer.io/llms.txt
> Use this file to discover all available pages before exploring further.

# Management

> How to manage your Envoyer projects.

## Overview

Within Envoyer, your application is represented by a "project". Projects can be deployed to one or more servers at the same time.

## Creating a Project

To create a project, click the **Add Project** button at the top of the Envoyer dashboard. You will be presented with a modal that asks you to provide a few details about the project.

If you don't see the Source Control provider that you need, make sure that you've linked it in your account settings.

Once you've provided the details regarding your project, click **Save Project**.

> [!NOTE]
>
> To create new projects, you must be subscribed to one of Envoyer's paid subscriptions.

## Project Settings

To make changes to your project settings, click the **Settings** button at the top of the project's dashboard.

From here, you can change the project settings, source control settings, and delete the project. In addition, you can edit the project's name, type, health check URL, and how many deployments to retain for the project

### Health Checks

When your site has finished deploying, Envoyer can ping it to ensure that it is still available. Health checks are performed from three locations:

* Ohio
* London
* Singapore

If you have configured notifications on your project, Envoyer will notify these channels of the result of the health check.

> [!TIP]
>
> The configured URL must return a `2xx` status code. All other status codes will be considered a failure.

#### Health Check IP Addresses

If your application firewall requires you to allow access from the health check monitors by IP address, you should allow the following IP addresses so that Envoyer can ping your URL:

**Ohio**

```txt theme={null}
3.135.136.57     3.149.61.67      3.20.110.34      18.220.252.20
3.140.62.214     3.139.253.68     18.190.230.163   18.227.57.42
3.130.42.149     3.132.6.13       3.133.255.106    3.138.161.51
3.138.252.4      3.18.143.74      3.20.135.79      3.21.14.86
2600:1f16:e0:8500::/56
```

**London**

```txt theme={null}
18.134.215.1     13.43.41.184     35.178.113.65    35.177.172.66
13.43.150.217    35.176.240.172   13.134.211.205   13.135.101.112
13.135.255.197   13.135.58.13     13.42.204.232    13.43.79.206
16.61.207.91     18.135.31.117    3.9.6.209        35.176.192.32
2a05:d01c:243:e500::/56
```

**Singapore**

```txt theme={null}
18.142.79.21     52.77.163.176    18.140.149.49
18.143.6.95      18.136.215.55    13.251.137.223
2406:da18:a1e:c100::/56
```

Envoyer runs health checks on [Laravel Cloud](https://cloud.laravel.com) and sends them from Cloud's public IP addresses. These addresses can change. For the current list, see the [Laravel Cloud network documentation](https://cloud.laravel.com/docs/network#ip-addresses).

To automate your firewall configuration, use `https://cloud.laravel.com/api/ip`. This endpoint returns addresses by AWS region: `us-east-2` (Ohio), `eu-west-2` (London), and `ap-southeast-1` (Singapore).

> [!NOTE]
>
> Envoyer changed its health check IP addresses on December 10, 2026. Remove the previous addresses from your allow list: `198.199.84.22`, `167.71.140.19`, and `167.71.208.72`.

### Source Control

You can manage how the project is deployed via the project's source control settings. Specifically, you may configure from which source control provider the project is deployed, the branch that is deployed, and you may also choose whether to install the project's Composer dependencies.

You may also enable the project's **Deploy When Code Is Pushed** setting. Enabling this setting will add a webhook to your source control provider. When code is pushed to the selected branch, Envoyer will automatically trigger a new deployment.

### Transfer Project

Projects may be transferred to other Envoyer accounts from the project's Settings panel. To transfer the project, you must provide the email address of the Envoyer account you wish to transfer the project to. The Envoyer account that is receiving the project will receive an email asking them to confirm the transfer request.

You may only transfer projects to Envoyer accounts with an active subscription.

### Delete Project

If you no longer need the project, you may delete it via the project settings dashboard. After confirming the name of the project, click the **Delete Project** button.

> [!WARNING]
>
> Deleting your project is an irreversible action, and we will be unable to recover the project's settings for you.
