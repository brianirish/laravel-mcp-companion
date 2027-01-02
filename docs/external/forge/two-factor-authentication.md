Source: https://laravel.com/forge/docs/two-factor-authentication.md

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

# Two-factor authentication

> Learn how to enable two-factor authentication and regain access to your account if you lose your device.

## Introduction

Two-factor authentication protects your Laravel Forge account by asking for a code from your authenticator app when you log in. It belongs to your user account, not to an organization.

## Enabling two-factor authentication

To enable two-factor authentication, click your avatar in the top-right corner of the dashboard, then click Account > Security. Turn on "Enable two-factor authentication", scan the QR code with your authenticator app, and enter the 6-digit code from the app.

Laravel Forge will then show your recovery codes. Store them somewhere you can reach without your device, such as a password manager. To view them again, click "Show recovery codes" on the same page.

## Regaining access to your account

### Using a recovery code

If you lose your device, log in with your email and password, then click "Use a recovery code instead" and enter one of your recovery codes. Each code can only be used once.

### Setting up a new device

Once you are logged in, click your avatar, then click Account > Security. Turn "Enable two-factor authentication" off, then on again, and scan the new QR code. You do not need your old device, and your old recovery codes will be replaced.

### If you lose your device and recovery codes

If you no longer have your device or your recovery codes, [contact support](https://forge.laravel.com/docs/support.md) and include the email address on your Laravel Forge account. For security purposes, the support team will need to verify your identity before they can assist you.

Organization owners and admins cannot disable two-factor authentication for a member. Removing and reinviting the member does not reset it either, so the member needs to contact support.
