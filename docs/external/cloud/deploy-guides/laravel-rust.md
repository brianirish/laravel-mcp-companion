Source: https://laravel.com/cloud/docs/deploy-guides/laravel-rust.md

# Laravel Rust deploy guide

Configure your Laravel Rust application for production on Laravel Cloud.

The [Laravel Rust quickstart](https://laravel.com/cloud/docs/quickstart#laravel-rust) walks you through your first deployment to Laravel Cloud. Once your application is up and running, this guide helps you get it ready for production. We'll cover how Cloud builds and runs your application, and how to connect databases, caches, queues, and the other resources your application uses.

Laravel Rust is the Rust implementation of the Laravel framework. Cloud recognizes Laravel Rust applications and configures them for you, so you don't need the port, shutdown, or logging code described in the [Rust deploy guide](https://laravel.com/cloud/docs/deploy-guides/rust).

## Build your application

### Detection

Cloud detects a Laravel Rust application from the `laravel-rust` dependency in the `Cargo.toml` file at the root of your repository. Cloud builds with a recent stable Rust release, or with the toolchain pinned in your `rust-toolchain.toml` file. Laravel Rust requires Rust 1.99 or later.

### Build commands

Cloud pre-fills your environment's [build commands](https://laravel.com/cloud/docs/environments#build-commands) to compile your frontend assets, then your application:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
npm ci --audit false
npm run build

cargo build --release
```

Cloud copies the executables from your release output into `/var/www/bin` and adds that directory to your `PATH`. Your application's binary is named after the `name` in your `Cargo.toml` file, so an application created with `laravel new example-app` builds an `example-app` binary.

Cloud caches your downloaded crates and compiled dependencies between builds of the same environment, so later builds can recompile only what changed. Commit your `Cargo.lock` file to make the most of the cache. Build commands must complete within 15 minutes.

### Cargo features

Laravel Rust compiles drivers for databases, caches, and queues only when you enable the matching Cargo feature. Before a deployment builds, Cloud checks that your `laravel-rust` dependency enables a feature for each resource attached to your environment:

| Resource | Cargo feature |
| - | - |
| [Laravel MySQL](https://laravel.com/cloud/docs/resources/databases/laravel-mysql) or Amazon RDS for MySQL | `database-mysql` |
| [Serverless Postgres](https://laravel.com/cloud/docs/resources/databases/postgres) or Amazon RDS for PostgreSQL | `database-postgres` |
| [Laravel Valkey](https://laravel.com/cloud/docs/resources/caches/valkey) or another cache | `redis` |
| [Managed queue](https://laravel.com/cloud/docs/queues) | `sqs` |

If a feature is missing, the deployment fails and names the features to add. New applications enable `database-postgres`, `redis`, and `sqs`. To attach a MySQL database, change `database-postgres` to `database-mysql`:

```toml theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
[dependencies]
laravel-rust = { version = "0.1", features = ["database-mysql", "redis", "sqs"] }
```

## Run your application

Cloud sets your environment's start command to run your application's binary, such as `/var/www/bin/example-app`. Running the binary without arguments serves your application.

On Cloud, Laravel Rust listens on the IPv6 wildcard address and the port Cloud provides through the `PORT` environment variable, so there is nothing to configure. When Cloud stops an instance, the server stops accepting new connections and waits up to 20 seconds for running requests to finish. To change that wait, set the `SERVER_SHUTDOWN_TIMEOUT` environment variable.

### Application key

Cloud generates an `APP_KEY` for each environment when you create it, and sets `APP_ENV=production`, `APP_DEBUG=false`, and `APP_URL` on every deployment. Keep each environment's key secret, and don't copy your local `.env` file's key to Cloud.

### Health checks

New Laravel Rust applications serve a health route at `/up`, registered with `.health("/up")` in `src/app.rs`. The route responds once your application has started. When you create an environment, Laravel Cloud reads this path and points the environment's startup and readiness [health checks](https://laravel.com/cloud/docs/health-checks) at it, so a deployment goes live only once your application can serve requests.

## Run commands

Laravel Rust compiles its console commands into your application's binary, so there is no `artisan` file. Run a command by passing it to your binary. Because `/var/www/bin` is on your `PATH`, you may use the binary's name:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
example-app migrate:status
```

You may run commands from your environment's [**Commands** tab](https://laravel.com/cloud/docs/environments#commands), or use them in your deploy commands and [background processes](https://laravel.com/cloud/docs/workers).

### Run migrations

New environments include a commented-out [deploy command](https://laravel.com/cloud/docs/environments#deploy-commands) that runs your migrations:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
# /var/www/bin/example-app migrate --force
```

When you attach a database, Cloud uncomments this command so your migrations run on every deployment. If you have changed your deploy commands, add the command yourself. The `--force` option skips the confirmation that Laravel Rust asks for in production.

## Databases and caches

When you attach a database, Cloud sets the `DATABASE_URL` environment variable, and Laravel Rust chooses its driver from the URL. Make sure your `laravel-rust` dependency enables the [matching Cargo feature](#cargo-features).

### Caching

When you attach a cache, such as [Laravel Valkey](https://laravel.com/cloud/docs/resources/caches/valkey), Cloud sets `REDIS_URL` and `CACHE_STORE=redis`.

If you attach a database without a cache, Cloud automatically sets `CACHE_STORE=database` as long as your migrations create the cache tables. That way, all of your instances share cached values and locks. Cloud checks your migrations on each deploy; if it doesn't find the cache tables, it leaves `CACHE_STORE` unset so your application keeps its current cache instead of failing on a missing table.

Without a shared store, Laravel Rust keeps cached values in each instance's memory, so they aren't shared across instances.

### Sessions and recommended variables

By default, Laravel Rust stores sessions in an encrypted cookie unless you set `SESSION_DRIVER`. When you attach a database or cache, Cloud's review dialog suggests **Recommended changes** for your session and queue drivers, such as `SESSION_DRIVER=redis` and `QUEUE_CONNECTION=redis`. These options are selected by default and added to your custom environment variables when you confirm.

Cloud only sets `CACHE_STORE=database` or recommends a `database` driver for sessions and queues when it finds the corresponding migration macro in `database/migrations`:

| Feature | Migration macro | File name in `database/migrations` |
| - | - | - |
| Cache (`CACHE_STORE=database`) | `laravel::cache::tables!()` | Any file containing `cache` |
| Sessions (`SESSION_DRIVER=database`) | `laravel::session::table!()` | Any file containing `session` |
| Queues (`QUEUE_CONNECTION=database`) | `laravel::queue::tables!()` | Any file containing `job` |

Keep in mind that Cloud only sets `CACHE_STORE` and suggests these recommended changes when your `laravel-rust` dependency enables the attached resource's [Cargo feature](#cargo-features).

## Queues

Laravel Rust supports [managed queues](https://laravel.com/cloud/docs/queues). When you attach a managed queue, Cloud sets `QUEUE_CONNECTION=cloud` and the queue's configuration for you. Managed queues require the `sqs` Cargo feature. Failed jobs appear in the Cloud dashboard, where you may retry them.

To process jobs on your own compute instead, add a queue worker to your App cluster or a [worker cluster](https://laravel.com/cloud/docs/workers). Cloud runs your binary's `queue:work` command, such as `example-app queue:work`. Without a managed queue, Laravel Rust uses its `database` queue connection by default.

Each job sets its own tries, backoff, and timeout, so the queue worker takes only the connection, `--queue`, and `--sleep` options. A job that doesn't set them gets one attempt and a 60-second timeout, so set a longer timeout on jobs that run longer.

## Task scheduling

To run your application's scheduled tasks, click your environment's App cluster or a worker cluster on the infrastructure canvas and enable the **Scheduler** toggle. Then, save and redeploy. Cloud runs your binary's `schedule:work` command, which runs your due tasks every minute. When your environment [scales to zero](https://laravel.com/cloud/docs/compute#scale-to-zero), Cloud wakes it to run scheduled tasks.

## Other resources

* **Object storage:** When you attach a [bucket](https://laravel.com/cloud/docs/resources/object-storage), Cloud sets `LARAVEL_CLOUD_DISK_CONFIG`, and Laravel Rust adds a disk for each bucket. Cloud also sets `FILESYSTEM_DISK` to your default bucket. Buckets don't need a Cargo feature.
* **WebSockets:** When you attach a [Laravel Reverb](https://laravel.com/cloud/docs/resources/websockets) cluster, Cloud sets `BROADCAST_CONNECTION=reverb` and the `REVERB_*` variables your application needs.
* **Email:** When you attach [email](https://laravel.com/cloud/docs/resources/email), Cloud sets `MAIL_MAILER=resend` and the Resend variables.
* **Inertia SSR:** When editing your App cluster, toggle on the **Use Inertia SSR** option, then save and redeploy. Cloud builds your assets with `npm run build:ssr`, runs the SSR server alongside your application, and sets `INERTIA_SSR=true`.

## Logging

Cloud sets `LOG_CHANNEL=laravel-cloud-socket`, so your application's logs, scheduled command output, and reported errors stream to your environment's [logs](https://laravel.com/cloud/docs/logs) with their levels. Set `LOG_LEVEL` to change which levels Laravel Rust records. It defaults to `info`.

[Issues](https://laravel.com/cloud/docs/issues) doesn't capture errors from Laravel Rust applications yet. Errors your application reports appear in your logs.
