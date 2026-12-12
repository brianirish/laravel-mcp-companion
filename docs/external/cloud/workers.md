Source: https://laravel.com/cloud/docs/workers.md

# Workers

Run queue workers and custom background processes on Laravel Cloud.

## Introduction

Workers run long-lived background processes alongside your application. All supported frameworks and runtimes can use workers for tasks such as processing jobs, consuming messages, synchronizing data, or running custom commands.

You can run workers on your environment's App cluster or on a dedicated worker cluster. App cluster processes share compute with your web traffic, while worker clusters let you size and scale background work independently.

## Worker clusters

Worker clusters are optional compute resources that mirror your environment's App compute. They use the same repository, branch, runtime and version, environment variables, deployment commands, database, and other resources. You can size each worker cluster independently and configure it with its own background processes.

Dedicated worker clusters are useful when you want your App cluster to serve web traffic while separate compute resources handle background workloads.

To add a worker cluster, click **Add worker cluster** on your environment's infrastructure canvas dashboard.


> [!NOTE]
>
> Worker clusters do not serve web traffic. If your application needs more HTTP throughput, modify your App cluster's size, replica count, or autoscaling settings and redeploy your application.

## App cluster background processes

You may also run background processes on your environment's App cluster. App cluster processes suit development, low-volume workloads, and small applications. For production workloads with meaningful background activity, use a dedicated worker cluster so that background processing does not compete with web traffic for CPU and memory.

## Configuring background processes

To configure a background process, click the App or worker cluster in your environment's infrastructure canvas dashboard. In the **Background processes** section, click **New background process**, configure the process, then save and deploy your environment changes.


### Queue workers

Laravel Rust, Laravel Go, Laravel PHP, and Symfony applications can use the queue worker configuration. Choose it and set the number of worker processes to run. Laravel Cloud runs your framework's worker command, such as your binary's `queue:work` command for Laravel Rust or `php artisan queue:work` for Laravel PHP, and restarts the workers after each deployment, so you do not need to restart them yourself. For other runtimes, run your worker as a [custom background process](#custom-background-processes).


The queue worker settings show only the options that your framework's worker command accepts:

| Framework | Worker options |
| - | - |
| Laravel PHP | connection, `--queue`, `--backoff`, `--sleep`, `--rest`, `--timeout`, `--tries`, `--force` |
| Laravel Rust, Laravel Go | connection, `--queue`, `--sleep` |
| Symfony | connection, `--queue`, `--sleep` |

Laravel Rust and Laravel Go jobs set their own tries, backoff, and timeout. For Symfony, the connection is the Messenger transport, and Symfony configures retries with Messenger's [retry strategy](https://laravel.com/cloud/docs/queues#delays-and-retries). The Laravel Cloud API rejects a new value for an option that your framework's worker does not use.

### Custom background processes

For arbitrary long-lived processes, select the **Custom worker** tab and provide the command and number of processes to run. Laravel Cloud automatically restarts a custom process if it exits prematurely.

> [tab] Laravel
>
> For example, to run Laravel Horizon, use the following command and configure a single process:
>
> ```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> php artisan horizon
> ```

> [tab] Symfony
>
> For example, a Symfony Messenger worker might use the following command:
>
> ```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> php bin/console messenger:consume async
> ```

> [tab] JavaScript
>
> Run the command that starts your application's background process. For example:
>
> ```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> node worker.js
> ```

> [tab] Go
>
> Run your compiled binary with the arguments that start its background work. For example:
>
> ```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> ./app worker
> ```

> [tab] Python
>
> Run the command that starts your application's background process. For example:
>
> ```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> python worker.py
> ```

> [tab] Ruby and Rails
>
> Run the command for your application's job backend. For example, a Rails application with Solid Queue and its `bin/jobs` binstub uses:
>
> ```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> bundle exec bin/jobs
> ```
>
> Sidekiq uses `bundle exec sidekiq`, while GoodJob uses `bundle exec good_job start`. Configure the required database or cache connections and keep each backend in your production bundle. See [Rails background jobs](https://laravel.com/cloud/docs/deploy-guides/ruby#caches-and-background-jobs).

> [tab] Rust
>
> Run your compiled binary with the arguments that start its background work. Your binaries are on the `PATH`, so you may refer to them by name. For example:
>
> ```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> my-app worker
> ```


> [!WARNING]
>
> Each configured process runs on every instance of its App or worker cluster. For example, a cluster with five replicas and a process configured to run 10 times starts 50 processes. Make sure your compute size and autoscaling range can handle their memory usage.

## Workers and scale to zero

Worker clusters can either stay awake at all times or follow the App cluster and sleep alongside it. Configure this behavior in the worker cluster's settings.

If a worker cluster runs queue workers or other work that must not be interrupted, keep it awake. A worker cluster that follows an App cluster stops when the App cluster's sleep timeout elapses, even if a background process is still running. For queue workers, see [Queue workers and scale to zero](https://laravel.com/cloud/docs/queues#queue-workers-and-scale-to-zero).

## Queue clusters (deprecated)

> [!WARNING]
>
> Queue clusters are deprecated. You cannot create new queue clusters, and Laravel Cloud will sunset existing queue clusters on **September 30, 2026**. We recommend migrating to [managed queues](https://laravel.com/cloud/docs/queues#managed-queues) or worker clusters. For a step-by-step walkthrough, see [Migrate from queue clusters](https://laravel.com/cloud/docs/knowledge-base/migrate-from-queue-clusters).

Queue clusters run `php artisan queue:work` in a fully isolated cluster whose sole purpose is running and scaling queue worker processes based on job latency and queue pressure. If you have an existing queue cluster, it remains visible in your environment's infrastructure canvas and continues processing jobs until the sunset date. Jobs dispatched after that date stay in your queue driver unprocessed. Redis and database queues retain them indefinitely. An SQS connection drops them after its message retention period, which is at most 14 days.
