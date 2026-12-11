Source: https://herd.laravel.com/docs/macos/sites/herd-yaml.md

---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://herd.laravel.com/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://herd.laravel.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Herd.yml

# Sharing project configurations

When working in a team, it's important to ensure that everyone uses the same PHP version, certificate settings, and service versions. You can use the `herd.yml` file to manage these configurations within your repository.

## Creating the `herd.yml` file

The easiest way to create the `herd.yml` file is by running the `herd init` command in your project directory.

```bash theme={null}
herd init
```

This command starts a wizard to guide you through the setup process of the `herd.yml` file. If you run `herd init` in a project that already has this file, it configures your site accordingly. Re-running the command after a change, applies all additional configurations but does not remove existing ones.

The setup allows you to configure the following settings:

* Project Name
* Aliases (aka multiple domains)
* PHP Version
* TLS/SSL Certificates

[Herd Pro](https://herd.laravel.com/checkout) users can also specify [services](https://herd.laravel.com/docs/macos/herd-pro-services/service-versions.md) in their `herd.yml` and to install them automatically. By default, Herd preselects the services that are present in your `.env` file, but you can add more if needed.

The list contains the latest versions of these services and if you need other versions, check the section about [editing the `herd.yml` file](#editing-the-codeherdymlcode-file).

```bash theme={null}
 ~ herd-website  (main)
› herd init --fresh

 ┌ What is the name of your project? ───────────────────────────┐
 │ herd-website                                                 │
 └──────────────────────────────────────────────────────────────┘

...

 ┌ Do you want to add additional services? ─────────────────────┐
 │ › ◻ Meilisearch (1.6.2)                                    ┃ │
 │   ◻ MinIO (RELEASE.2024-03-05)                             │ │
 │   ◼ MySQL (8.0.36)                                         │ │
 │   ◻ PostgreSQL (16)                                        │ │
 │   ◼ Redis (7.0.0)                                          │ │
 └────────────────────────────────────────────────── 2 selected ┘
  Use the space bar to select options.
```

After running the wizard, a `herd.yml` file will be created in your project root. To overwrite an existing file, you can use the `herd init --fresh` command and generate a new file.

## Setting up a project via `herd.yml`

If a `herd.yml` file exists in your project, Herd can automatically apply the necessary configuration via the `herd init` command.

```bash theme={null}
herd init
```

Running `herd init` checks for the presence of an `.env` file and if not, asks if the `.env.example` file should be copied. After that, this command applies the configurations, including installing and isolating the specific PHP version, aliases, services and more:

```bash theme={null}
 ~ herd-website  (main)
› herd init

   INFO  Setting up your project…

   INFO  PHP 8.3 is installed.

   INFO  Site is secured.

   INFO  Mysql is running on port 3346

   INFO  Installing service Redis
   INFO  Redis is running on port 6379

   DONE  Your application is ready to go!
```

If the `herd.yml` file contains a service that isn't available on your machine, Herd skips this service with a warning and continues with the setup. Run `herd services:available` to see which services Herd supports.

## Editing the `herd.yml` file

Here is an example of a `herd.yml` file using all possible customizations:

```yaml theme={null}
name: herd-website
php: '8.3'
secured: true
aliases:
    - herd-laravel
services:
    mysql:
        version: 8.0.36
        port: '${DB_PORT}'
    redis:
        version: 7.0.0
        port: '${REDIS_PORT}'
```

Instead of referencing your applications' `.env` file with the placeholder (e.g. `${REDIS_PORT}`) you can set a fixed port as well - just keep in mind that your team members may use these ports already.

You can check out a list of available services and versions [here](https://herd.laravel.com/docs/macos/herd-pro-services/service-versions.md).

## Configuring workspaces

The `workspaces` section of the `herd.yml` file configures how Herd sets up [workspaces](https://herd.laravel.com/docs/macos/sites/workspaces.md) for your project. You can define the default database mode, files that Herd copies into every workspace, environment variables and hooks that run after creating or before deleting a workspace.

```yaml theme={null}
workspaces:
  database: clone
  copy:
    - storage/app/public
  env:
    MAIL_FROM_NAME: "{{branch}}"
  hooks:
    after_create:
      - composer install
      - npm run build
```

See [Configuring workspaces in herd.yml](https://herd.laravel.com/docs/macos/sites/workspaces.md#configuring-workspaces-in-herdyml) for all options.

## Configuring app servers

Herd serves [Laravel Rust](https://herd.laravel.com/docs/macos/guides/laravel-rust.md) and [Laravel Go](https://herd.laravel.com/docs/macos/guides/laravel-go.md) applications with a process of their own instead of PHP. It detects these applications automatically, but you can use the `app_server` section of the `herd.yml` file to tell Herd where your application lives and how to start it. This works like a [custom driver](https://herd.laravel.com/docs/macos/extending-herd/custom-drivers.md) for a PHP site.

```yaml theme={null}
app_server:
  path: backend
  command: cargo run -p web
  env:
    LISTEN_ON: "127.0.0.1:{{port}}"
```

Every key is optional:

* `path`: the folder of your application, relative to the site's folder. Herd runs the command in this folder. Defaults to the site's folder.
* `command`: the command that starts your application. Herd runs it with `/bin/sh` and finds the programs that are available in your terminal. Defaults to `laravel dev`, or to `cargo run` for Laravel Rust and `go run .` for Laravel Go applications without a `dev` script.
* `env`: environment variables for your application.

Your application has to listen on the port that Herd picks on `127.0.0.1`. Herd passes it in the `PORT` environment variable, and replaces `{{port}}` in the command and in `env` with it.

The `app_server` section takes precedence over the contents of the folder. With an `app_server` section, Herd serves the site with an app server even if it contains a PHP front controller like `public/index.php`, and it also serves Rust applications that don't use the `laravel-rust` crate and Go applications that don't use the `go.laravel.com` module. For a folder that Herd doesn't know how to start, set the `command`. If you only want Herd to treat a site as an app server and keep the defaults, add the key without any values:

```yaml theme={null}
app_server: true
```

When you change the `app_server` section, Herd stops the running application within 30 seconds and starts it with the new configuration on the next request. If Herd can't use the section, the browser shows what's wrong with it.
