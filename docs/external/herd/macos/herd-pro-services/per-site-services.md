Source: https://herd.laravel.com/docs/macos/herd-pro-services/per-site-services.md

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

# Per-Site Services

# Per-Site Services

Herd Pro lets you choose which services a Laravel application uses right from the Applications window. Instead of looking up hosts, ports and credentials and editing your `.env` file by hand, you select a service from a dropdown and Herd updates the configuration for you.

## Switching services

Select a site in the [Applications window](https://herd.laravel.com/docs/macos/sites/managing-sites.md). The "Services" section of the inspector shows one dropdown for each of these categories:

| Category | Built-in options | Herd services |
| - | - | - |
| Database | SQLite | MySQL, MariaDB, PostgreSQL, MongoDB |
| Queue | Sync, Database | Redis, Valkey |
| Cache | Array, Database, File | Redis, Valkey |
| Broadcasting | Log, None | Laravel Reverb |

Each dropdown lists the built-in Laravel options, the matching [services](https://herd.laravel.com/docs/macos/herd-pro-services/services.md) that you already installed and services that you can install. When you select a service that isn't installed yet, Herd installs and starts it, and applies it to your application afterwards.


When you switch to MySQL, MariaDB or PostgreSQL, Herd asks which database the application should use. You can pick an existing database or create a new one. To use a different database on the same server later, click "Change…" below the database name.

> [!NOTE]
>
> Per-site services are available for Laravel PHP, [Laravel Rust](#laravel-rust) and [Laravel Go](#laravel-go) applications. For other applications, use the [services settings](https://herd.laravel.com/docs/macos/herd-pro-services/services.md) and configure the connection yourself.

## What Herd changes in your `.env` file

Herd detects the current configuration from your `.env` file and only changes the keys of the category that you switch:

| Category | Keys |
| - | - |
| Database | `DB_CONNECTION`, `DB_HOST`, `DB_PORT`, `DB_USERNAME`, `DB_PASSWORD`, `DB_URI` |
| Queue | `QUEUE_CONNECTION` and `REDIS_*` |
| Cache | `CACHE_STORE`, `CACHE_DRIVER` and `REDIS_*` |
| Broadcasting | `BROADCAST_CONNECTION`, `BROADCAST_DRIVER` and `REVERB_*` |

Herd keeps your `DB_DATABASE` value when you switch database servers, unless you select or create a different database. When you switch to SQLite, Herd sets `DB_DATABASE` to `database/database.sqlite` and creates the file if it doesn't exist.

Before Herd changes a category for the first time, it saves the original values to a `.env.herd-services.bak` file next to your `.env` file. Select "Not managed by Herd" in the dropdown to restore these values.

## Laravel Rust

[Laravel Rust](https://herd.laravel.com/docs/macos/guides/laravel-rust.md) applications read their services from different `.env` keys than PHP applications. Herd detects these applications by the `laravel-rust` crate in their `Cargo.toml` and writes the keys that they read, in the Applications window, in Herd Studio and via the CLI:

| Category | Built-in options | Herd services | Keys |
| - | - | - | - |
| Database | SQLite | MySQL, MariaDB, PostgreSQL | `DB_CONNECTION`, `DATABASE_URL` |
| Queue | Sync, Database | Redis, Valkey | `QUEUE_CONNECTION`, `REDIS_URL` |
| Cache | Memory, Database, None | Redis, Valkey | `CACHE_STORE`, `REDIS_URL` |
| Broadcasting | Log, None | Laravel Reverb | `BROADCAST_CONNECTION` and `REVERB_*` |

A database connection is a single URL, for example `DATABASE_URL=mysql://root@127.0.0.1:3306/shop`. Herd keeps the database name in the URL when you switch database servers. When you switch to SQLite, Herd sets `DATABASE_URL` to `sqlite://storage/app/database.sqlite?mode=rwc` and creates the folder if it doesn't exist. Laravel Rust has no driver for MongoDB, so Herd doesn't offer it.

Laravel Rust only compiles the drivers that you enable as Cargo features of the `laravel-rust` crate, for example `database-postgres` or `redis`. See [Services](https://herd.laravel.com/docs/macos/guides/laravel-rust.md#services) in the Laravel Rust guide for the feature of every service.

## Laravel Go

[Laravel Go](https://herd.laravel.com/docs/macos/guides/laravel-go.md) applications use the same built-in options and keys as Laravel Rust applications. Herd detects these applications by the `go.laravel.com` module in their `go.mod`:

| Category | Built-in options | Herd services | Keys |
| - | - | - | - |
| Database | SQLite | MySQL, MariaDB, PostgreSQL | `DATABASE_URL` |
| Queue | Sync, Database | Redis, Valkey | `QUEUE_CONNECTION`, `REDIS_URL` |
| Cache | Memory, Database, None | Redis, Valkey | `CACHE_STORE`, `REDIS_URL` |
| Broadcasting | Log, None | Laravel Reverb | `BROADCAST_CONNECTION` and `REVERB_*` |

Herd only changes `DATABASE_URL` for the database and leaves `DB_CONNECTION` alone, because it names one of the application's own connections in Laravel Go. The URL's scheme picks the driver, for example `DATABASE_URL=postgres://root@127.0.0.1:5432/shop`. When you switch to SQLite, Herd sets `DATABASE_URL` to `sqlite:storage/database.sqlite` and creates the folder if it doesn't exist. Laravel Go has no driver for MongoDB, so Herd doesn't offer it.

Laravel Go only connects to the databases whose driver the application lists in its `bootstrap/app.go`, for example `postgres.Driver` from `go.laravel.com/db/postgres`. Herd doesn't change your code. See [Services](https://herd.laravel.com/docs/macos/guides/laravel-go.md#services) in the Laravel Go guide for the driver of every database.

## Via the CLI

You can view and change the services of a site with the `herd site:services` command. Without arguments, it lists all categories with their current value and all options.

```bash theme={null}
# Show all categories and options
herd site:services

# Use the installed Redis service for the queue
herd site:services queue redis

# Use SQLite as database
herd site:services database sqlite

# Restore the values that Herd replaced
herd site:services cache unmanaged
```

You can pass a built-in option like `sqlite`, `sync`, `database`, `array`, `file`, `log` or `null`, or the name, type or ID of an installed service. Laravel Rust and Laravel Go applications use `memory` and `discard` instead of `array`, `file` and `null`.
