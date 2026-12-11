Source: https://laravel.com/forge/docs/organizations.md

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

# Organizations

> Learn how to create and manage organizations in Laravel Forge.

## Introduction

After registering with Laravel Forge, you will be assigned to an organization. For new registrations, this will be a brand-new organization created for you; however, if you are invited by another Laravel Forge user, you will be added to the existing organization you were invited to.

In Laravel Forge, the organization is the top-level entity that owns all server provider credentials, servers, sites, and other resources.

Each organization’s member and billing plan configuration is unique, so each organization may configure its own payment method details and preferred pricing plan.

## Organization members

As an owner or admin of an organization on the Business plan, you are able to manage organization members via the Members tab in your organization's settings. Users can be assigned a default role, or you may create a custom role with specific permissions.

Organization members will always be able to view resources. To limit access to resources you should add members to [teams](https://forge.laravel.com/docs/teams.md).

### Roles

Laravel Forge offers five default roles for organization members:

* **Owner** - Full access to all organization settings, servers, and team members.
* **Admin** - Full access to the organization, except managing or assigning owner roles.
* **Manager** - Manages servers and teams but not billing or organization settings.
* **Developer** - Full access to servers and sites, but can't create new servers.
* **Viewer** - View all servers, sites, and sensitive data without making changes.

You may also create custom roles with specific permissions tailored to your organization's needs. Roles can be assigned to members on an organization or team level.

### Inviting new members

To invite someone to an organization, navigate to the organization's dashboard and click Settings > Members. Then, enter the email of the new user, select their role, and click “Send invite”. The invited user will receive an email and notification that will allow them to accept the invitation to join the organization.

### Canceling invitations

To cancel an invitation, an admin can navigate to your Organization dashboard and click Settings > Members. Pending invitations are listed under “Invited members”. Click the three dots next to the pending invitation you wish to cancel, then click “Cancel invite”.

### Removing members

To remove a member from an organization, an admin can navigate to your Organization dashboard and click Settings > Members. Current members are listed under “Organization members”. Click the three dots next to the member you wish to remove, then click “Remove from organization”.

## Organization billing

Each organization's billing plan configuration is unique, so each organization may configure its own payment method details and preferred pricing plan.

### Changing plans

Every Laravel Forge organization must have an active subscription. To upgrade or downgrade your plan, an admin can navigate to your Organization dashboard and click Settings > Billing.

From the billing page, you can view your current plan, change your plan, and update your payment method. For upgrades, you will be billed pro rata for the higher plan immediately. For downgrades, your plan will be changed at the end of your current billing cycle.

> [!WARNING]
>
> Downgrading plans will result in the loss of access to some features like teams, database backups and monitoring. Make sure your applications do not depend on these features before downgrading.

### Canceling subscriptions

If you wish to stop using Laravel Forge, you can cancel an organization's subscription at any time.

To cancel an organization's subscription, an admin can navigate to your Organization dashboard and click Settings > Billing. From the billing page, click the "Cancel plan" button.

## Organization settings

### Renaming organizations

To rename an organization, navigate to the organization’s dashboard and click Settings. On the General tab, edit the Organization Name field. After updating the name, click Save.

### Deleting organizations

To delete an organization, navigate to the organization’s dashboard and click Settings. Then, on the General tab, click the Delete Organization button.

> [!WARNING]
>
> Deleting an organization is permanently destructive and cannot be undone. All organization member, server, and resource data will be terminated immediately.
