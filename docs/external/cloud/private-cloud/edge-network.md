Source: https://laravel.com/cloud/docs/private-cloud/edge-network.md

# Dedicated edge network

An isolated edge zone with custom rules, rate limit rules, cache rules, and traffic visibility.

## Introduction

A dedicated edge network gives your organization its own isolated edge zone with full control over caching, custom rules, rate limiting, and traffic visibility. To manage it, open the **Network** tab in your organization, select **Private network**, and click your edge network's domain. On an environment's canvas, the shield icon next to the **Network** heading also links to it.

A dedicated edge network includes everything in the [shared Cloud edge network](https://laravel.com/cloud/docs/network), plus:

* **Rule builder**: Create custom rules, rate limit rules, and cache rules with execution ordering inside each rule type, or write their conditions as [custom expressions](#custom-expressions).
* **Custom rules**: Match requests on conditions like path, IP, country, or headers, and apply a challenge, block, or IP access action.
* **Rate limit rules**: Limit how many matching requests a visitor, network, user agent, or header value can make in a time window.
* **Cache rules**: Override default caching with per-path control over cache eligibility, edge TTL, browser TTL, stale-while-revalidate, and ETag handling.
* **Traffic visibility**: Review the top IP addresses and paths hitting your edge over the last 24 hours, 7 days, or 30 days.
* **Rule event counts**: See how many requests matched each custom rule and rate limit rule in the last 24 hours.

> [!NOTE]
>
> Dedicated edge networks are available as an add-on to the [Business plan](https://laravel.com/cloud/docs/pricing) for an additional fee. [Private Cloud](https://laravel.com/cloud/docs/private-cloud) includes one dedicated edge network. [Contact Sales](https://laravel.com/enterprise) to request one.

## Custom rules

Custom rules let you define request-matching conditions and apply an action to anything that matches. Use them to block known-bad traffic, allow specific clients, challenge suspicious requests, or restrict access by IP.

Each custom rule has:

* **Conditions**: Request properties to match against, including path, hostname, IP, country, user agent, headers, and query parameters.
* **Action**: What happens to a matching request. Available actions are challenge, block, and IP access (allow or block specific addresses or ranges).
* **Name**: A human-readable label for the rule.

Rules execute in order within the custom rules section, and the first matching rule wins. You can reorder rules by dragging them.

To create a custom rule, open your dedicated edge network, click **New rule**, and select **Custom rule**.

## Rate limit rules

Rate limit rules count matching requests over a time window and act on traffic that goes over your threshold. Unlike [rate limiting](https://laravel.com/cloud/docs/network#rate-limiting) in the **Firewall** tab, which counts each IP address separately, rate limit rules let you choose which requests to count, the threshold, and which requests share a limit.

Each rate limit rule has:

* **Conditions**: The requests the rule counts. Rate limit rules use the same conditions as custom rules, or a [custom expression](#custom-expressions).
* **Requests** and **Interval**: How many matching requests are allowed in each interval, from 10 seconds to 1 hour.
* **Count by**: Which requests share one limit:
  * **Visitor**: Each visitor gets their own limit.
  * **Network (ASN)**: Every address in the same network shares one limit.
  * **User agent**: Every request with the same user agent shares one limit.
  * **Header value**: Every request with the same value for the header you name shares one limit. Requests without the header share one count.
* **Response**: What happens once the limit is exceeded. Choose **Block**, **Managed challenge**, or **JS challenge**, then choose whether the response applies to all matching requests that share the limit for a selected duration, or only to the requests above the limit (**Throttle only excess requests**).

Requests are counted separately in each Cloudflare data center, so traffic spread across many locations can go over your threshold in total before the rule acts.

Rules execute in order within the rate limit rules section. You can reorder rules by dragging them.

> [!TIP]
>
> A per-visitor limit does not catch traffic spread across thousands of addresses. To limit a flood that comes from one provider's network, count by **Network (ASN)**, set the threshold well above your normal traffic from any one network, and choose **Throttle only excess requests** so that traffic under the limit keeps reaching your application.

To create a rate limit rule, open your dedicated edge network, click **New rule**, and select **Rate limiting**.

## Cache rules

Cache rules give you per-path control over how the edge caches content. They override the default extension-based caching behavior described in the [Cloud edge network](https://laravel.com/cloud/docs/network) documentation.

Each cache rule applies to requests matching its conditions and lets you configure:

* **Cache eligibility**: Whether matching responses are eligible for caching at all.
* **Edge TTL**: How long the response stays in the edge cache.
* **Browser TTL**: The cache lifetime served to the client browser.
* **Serve stale while revalidating**: Serve a stale response while the edge fetches a fresh copy in the background.
* **Respect strong ETags**: Honor strong ETag validators on origin responses.

Cache rules execute in order within the cache rules section, independent of custom rules. You can reorder them by dragging.

> [!NOTE]
>
> Cache rules do not display per-rule hit counts. Use the traffic cards on the network overview to understand cache performance instead.

## Custom expressions

When the rule builder does not offer the condition you need, you may write the rule's conditions as an expression in [Cloudflare's Rules language](https://developers.cloudflare.com/ruleset-engine/rules-language/) instead. Custom rules, cache rules, and rate limit rules all accept expressions.

To write an expression, open the rule and select **Expression** next to **Conditions**. Cloud starts the editor with the expression your builder conditions produce. For example, the following expression matches requests to `/admin` paths from outside your office network:

```text theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
starts_with(http.request.uri.path, "/admin") and not ip.src in {203.0.113.0/24}
```

An expression replaces the builder conditions, so clear it to return to the builder. Cloudflare validates the expression when you save the rule.

## Traffic visibility

The network overview displays cards with the top IP addresses and top paths hitting your dedicated edge network. Use the time filter to switch between the last 24 hours (the default), 7 days, or 30 days.

Click a row in the traffic cards to open a new custom rule pre-filled with that IP or path as a condition. You can then block or challenge that traffic.

## Rule event counts

Custom rules and rate limit rules display an inline event count next to each rule. The count shows how many requests matched in the last 24 hours. Cache rules do not display this count.

## Nameserver monitoring

A dedicated edge network works only while your domain's NS records point to the nameservers that Laravel Cloud assigned to it. If someone removes or changes those records at your domain registrar, every application on the edge network stops receiving traffic.

Cloud checks the nameservers of each dedicated edge network every hour. If the nameservers no longer point to Cloud, Cloud marks the edge network as inactive and notifies your organization by email and Slack. The alert lists the nameservers to restore. After you restore them at your registrar, the edge network becomes active again. DNS changes can take up to 48 hours to propagate.

Cloud also runs [domain health](https://laravel.com/cloud/docs/domains#domain-health) checks on the custom domains that use the edge network.
