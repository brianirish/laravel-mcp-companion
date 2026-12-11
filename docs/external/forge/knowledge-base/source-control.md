Source: https://laravel.com/forge/docs/knowledge-base/source-control.md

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

# Source Control - Knowledge Base

> Fix Laravel Forge Git repository access errors for GitHub, GitLab, or Bitbucket.

## Laravel Forge is unable to access Git repository

There are several reasons Laravel Forge may not be able to access your GitHub, GitLab, or Bitbucket repository. First, you should try refreshing the source control API token that is linked to Forge via your account profile's "Source Control" tab.

Laravel Forge attempts to access your repository using your source control provider's API. The API credentials that will be used are the credentials tied to the account of the person who **owns** the Forge server. If a Forge server is shared with you via a team, it will use the team **owner's** API credentials. You should ensure this person has full access to the repository on GitHub.

### GitHub organization repositories

Sometimes, if the repository is an organization repository, you will need to grant Laravel Forge access to that organization. You may do that using the following link: [https://github.com/settings/connections/applications/fdb28071bd05daebc122](https://github.com/settings/connections/applications/fdb28071bd05daebc122)
