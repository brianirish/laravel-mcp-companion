Source: https://laravel.com/cloud/docs/domain-registration.md

# Domain Registration

Buy a domain in Laravel Cloud, and understand billing, renewal, expiry, and transfers.

## Introduction

Laravel Cloud lets you search for and buy domains without leaving the dashboard, and renews them for you automatically. A domain registered through Cloud is hosted on Laravel Cloud's DNS from the moment you buy it, so attaching it to an environment writes the required records and issues an SSL certificate for you.

Registered domains belong to your organization, not to a single environment. You can buy a domain before you have an application ready for it, then attach it (or any of its subdomains) to an environment whenever you're ready.

## Before you buy

Buying a domain requires an active subscription in good standing and a payment method on file. Only members whose [role](https://laravel.com/cloud/docs/rbac) can edit billing, such as Admins and Finance members, can buy domains or change a domain's automatic renewal.

Laravel Cloud registers the domain using your organization's [billing details](https://laravel.com/cloud/docs/organizations#billing-details) as the registrant contact. Before you buy, make sure your organization's billing name, email address, and address are complete in **Organization > Settings > Billing**. Cloud copies these details when you buy the domain, so later changes to your billing details do not update a registered domain. To change a domain's registrant details, [contact support](https://laravel.com/cloud/docs/support).

### Free domain with your plan

Growth, Business, and Enterprise plans include one free domain registration per organization. The free registration covers a one-year term on selected top-level domains, such as `.app`, `.dev`, `.co`, and `.cloud`, and search results mark the names that qualify. The domain renews at the regular renewal price. Your organization must have a payment method on file and no outstanding failed payments to claim the free domain.

## Buy a domain

**1. Search for a domain**

Open **Network > Domains** in your organization, select **New domain**, then select **Buy domain**. Enter the name you want, and Laravel Cloud shows which domains are available, along with the registration price and the renewal price for each one. Prices are for the shortest term the top-level domain allows, which is one year for most domains. Some top-level domains, such as `.ai`, are only sold in two-year terms, so their prices cover two years. You can also buy a domain from your environment's network settings.

**2. Choose a registration period**

Select a registration period. Most top-level domains can be registered for one to ten years, but some have a longer minimum term, and Laravel Cloud only offers the periods the top-level domain allows. Then choose whether the domain should renew automatically. **Automatic renewal** is on by default, and we recommend keeping it on for any domain that serves a live application. WHOIS privacy is included at no extra cost.

**3. Review and pay**

Confirm the registrant contact details and payment method. Laravel Cloud charges your payment method immediately and registers the domain once the payment succeeds. If your bank asks you to confirm the payment, complete the confirmation within an hour, or Cloud cancels the purchase.

Once registered, the domain appears on your organization's **Domains** page. From there, you can [attach it to an environment](https://laravel.com/cloud/docs/dns-management#attach-a-domain-to-an-environment) and [manage its DNS records](https://laravel.com/cloud/docs/dns-management#manage-dns-records).

After registration, the registrar may send a verification email to the registrant email address. Follow the link in that email, because the registrar can suspend a domain whose contact details are not verified.

## Billing

Laravel Cloud bills domain purchases and renewals separately from your monthly usage invoice. Each purchase or renewal is charged to your payment method when it happens and appears on its own invoice. Credits never apply to domain charges. This includes your plan's monthly usage credits, free trial credits, and any promotional credits. Prices are shown before tax, and Cloud adds any applicable [taxes](https://laravel.com/cloud/docs/taxes) to the invoice.

## Renewal

When automatic renewal is enabled, Laravel Cloud charges your payment method 30 days before the domain expires and renews the domain for the shortest term its top-level domain allows. That is one year for most domains, and two years for top-level domains such as `.ai`. This applies even if you first registered the domain for several years. Cloud charges the renewal price shown when you bought the domain. After each renewal, Cloud sets the price for the next one, so any price change only applies from the following renewal. When automatic renewal is on, the domain's details on the **Domains** page show its renewal price next to **Auto-renewal**.

If the renewal payment fails, Cloud emails your organization's billing email address and retries the payment about every seven days until the domain expires. The **Domains** page flags any domain that expires within 30 days. A failed domain renewal only affects that domain. It does not restrict your organization or suspend your applications.

If automatic renewal is disabled, the domain expires at the end of its term. To renew it, open the domain on the **Domains** page and select **Enable auto renewal** from its options menu. Cloud then bills the renewal on its next daily run once the domain is within 30 days of expiry.

## Expiry

If a domain is not renewed by its expiry date, it expires and stops resolving. Your application and any email that uses the domain will be unreachable. Laravel Cloud keeps the domain's DNS records until you delete the expired domain from the **Domains** page.

To recover an expired domain, [contact support](https://laravel.com/cloud/docs/support) as soon as possible. Most top-level domains allow recovery for a limited time after expiry, and a redemption fee may apply later in that period. Once the recovery period ends, the domain is released and anyone can register it.

## Transferring a domain out

To move a domain registered through Laravel Cloud to another registrar, [contact support](https://laravel.com/cloud/docs/support) and we will provide the domain's transfer authorization code. Registry rules prevent most domains from being transferred in the first 60 days after registration.

If you only want to manage DNS somewhere else, you do not need to transfer the domain. Open the domain on the **Domains** page and replace its nameservers in the **Nameservers** section. Read [moving DNS away from Laravel Cloud](https://laravel.com/cloud/docs/dns-management#moving-dns-away-from-laravel-cloud) before you do.

## Canceling your subscription

Canceling your Laravel Cloud subscription does not delete your registered domains. Each domain stays registered until the end of its term, but domains do not renew without an active subscription. Resubscribing does not turn automatic renewal back on, so re-enable it for each domain you want to keep, or transfer the domain before it expires.

## Limitations

Domain registration does not currently support:

* Transferring a registration to Laravel Cloud from another registrar
* Email hosting or forwarding
* Premium or aftermarket domains
* Top-level domains whose registries require registrant details beyond your billing details, such as `.fr`, `.us`, and `.it`. These don't appear in search results.

If the domain you want isn't available in Laravel Cloud, register it with another registrar and [connect it to an environment](https://laravel.com/cloud/docs/domains#custom-domains). You can also [delegate its nameservers](https://laravel.com/cloud/docs/dns-management#delegate-nameservers-to-laravel-cloud) to Laravel Cloud to manage its DNS here. You can add MX records to any domain whose DNS is hosted by Laravel Cloud, so you can keep using your existing email provider.
