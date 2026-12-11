Source: https://nightwatch.laravel.com/docs/subscriptions.md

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

# Subscriptions

> Learn about Nightwatch subscription plans and how to manage your subscription

## Subscriptions


### Starting a subscription

Subscriptions in Nightwatch are managed per organization. When setting up a new organization, you’ll choose a plan to begin your billing cycle, which renews on the same date each month.

> 💡 **Anniversary Billing**\
> For example, if you subscribe on **August 10**, your next bill will be on **September 10**, and so on.

To get started, [create a new organization →](https://nightwatch.laravel.com/docs/start-guide.md)

### Upgrading a subscription

You can upgrade your plan at any time from your billing settings. Upgrades take effect immediately, and any unused time from your current plan will be automatically credited toward the new one.

> 📘 If you're halfway through your billing cycle and upgrade to a higher plan, we'll apply a prorated credit for the remaining time on your previous plan.

### Downgrading a subscription

If you choose to downgrade, the change will take effect at the end of your current billing period. This ensures you retain full access to the features of your current plan until the cycle completes.

#### Canceling a pending downgrade

Changed your mind? You can cancel a scheduled downgrade at any time before it takes effect. This gives you full control and flexibility over your subscription.

***

## Tax

Sales tax and VAT are **automatically calculated based on your organization's billing address** and applied according to your jurisdiction to each invoice.

### Updating Billing Address

You can update your organization's billing address at any time from the billing settings page.

### Updating Tax ID

To include your tax ID on invoices:

1. Go to the **billing page** for your organization.
2. Enter your **Tax ID**.
3. Set the organization **type** to **Company**.
4. Save your changes.

Your tax ID will now appear on all future invoices.

### Tax Exemptions

If your organization qualifies for a tax exemption, please contact us through our [support channels](https://nightwatch.laravel.com/docs/support.md). Our team will help you submit a valid exemption certificate and apply it to future invoices.
