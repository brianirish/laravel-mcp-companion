Source: https://laravel.com/cloud/docs/knowledge-base/private-go-modules.md

# Using private Go modules from GitHub

Deploy Go applications that depend on modules in private GitHub repositories to Laravel Cloud.

Laravel Cloud downloads your Go modules during the build. If a module lives in a private GitHub repository, the build fails with this error unless you provide credentials:

```text theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
fatal: could not read Username for 'https://github.com': terminal prompts disabled
```

## Provide a GitHub token

Create a [fine-grained personal access token](https://docs.github.com/en/authentication/keeping-your-account-secure/managing-your-personal-access-tokens#creating-a-fine-grained-personal-access-token) with read-only **Contents** access to your module repositories. Then add these [environment variables](https://laravel.com/cloud/docs/environments#environment-variables), replacing `your-org` and `YOUR_TOKEN`, and redeploy:

```bash theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
GOPRIVATE=github.com/your-org/*
GIT_CONFIG_COUNT=1
GIT_CONFIG_KEY_0=url.https://x-access-token:YOUR_TOKEN@github.com/.insteadOf
GIT_CONFIG_VALUE_0=https://github.com/
```

## Commit your dependencies

If you would rather not store a token, vendor your modules and commit them. Cloud then builds from the `vendor` directory without downloading anything:

```bash theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
go mod vendor
git add vendor
git commit -m "Vendor Go modules"
```

If your build still fails after you add the token, use this approach instead.
