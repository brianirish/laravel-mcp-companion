Source: https://laravel.com/cloud/docs/deploy-guides/nodejs.md

# Node.js deploy guide

Configure your Express, Hono, NestJS, or other Node.js application for production on Laravel Cloud.

The [Node.js](https://laravel.com/cloud/docs/quickstart#node-js) and [NestJS](https://laravel.com/cloud/docs/quickstart#nestjs) quickstarts walk you through your first deployment to Laravel Cloud. Once your application is up and running, this guide will help you get it ready for production. We'll cover how to build, start, and configure your Express, Hono, NestJS, or other Node.js application for Cloud.

## Build your application

### Choose a runtime version

Cloud can run your JavaScript application on Node.js, Bun, or Deno. There's nothing to configure here, since Cloud detects the right runtime from the files in your repository:

| Runtime | Detected by |
| - | - |
| Bun | `bun.lock`, `bun.lockb`, or `bunfig.toml` |
| Deno | `deno.json` or `deno.lock` |
| Node.js | `package-lock.json` |

You may choose your Node.js, Bun, or Deno version from the **Runtime** section of your environment's **General Settings** page. After changing it, redeploy your environment so the new version takes effect. If you're using Node.js, it's also a good idea to keep the `engines` field in your `package.json` compatible with the version you select. You can find the supported versions in the [Runtimes](https://laravel.com/cloud/docs/runtimes#node-js-bun-and-deno) documentation.

### Install and compile during the build

By default, Cloud pre-fills a build command that installs your application's dependencies:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
npm ci --audit false
```

If your application has a compilation step, such as a TypeScript build, add it to your [build commands](https://laravel.com/cloud/docs/environments#build-commands):

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
npm ci --audit false
npm run build
```

Prefer Yarn, pnpm, or Bun? You may swap these commands out by following the [Using Yarn, PNPM, or Bun](https://laravel.com/cloud/docs/knowledge-base/using-yarn-bun-pnpm) guide.

## Run your application

### Set the start command

Cloud pre-fills a start command based on the `start` script or `main` entry in your `package.json`, such as `node server.js`. If neither of these points to a file, the start command falls back to `npm start`, `bun run start`, or `deno task start`, depending on your runtime.

NestJS applications get one extra step. Since the Nest CLI's `start` script runs `nest start` rather than naming a file, Cloud reads the `start:prod` script next. For an application created with the Nest CLI, whose `start:prod` script is `node dist/main`, Cloud pre-fills `node dist/main.js`. If no script names a file, the start command falls back to `npm run start:prod`, `bun run start:prod`, or `deno task start:prod`. In every case, Cloud uses the `web` process from your Procfile instead if your repository has one.

Your start command should run your compiled output directly with `node`, such as `node dist/server.js`. When you keep compilation in your build commands, your application starts quickly when a new instance boots or when your environment wakes up after [scaling to zero](https://laravel.com/cloud/docs/compute#scale-to-zero), since there's nothing left to compile. Tools such as `nodemon`, `tsx watch`, and `ts-node` are great for development, but don't use them to run your application in production.

### Listen on the right port

Cloud routes traffic to your application on the port set by the `PORT` environment variable. This is `3000` by default, or the port you chose when creating your application. Your application should read this value and leave the host out of its listen call:

```js theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
app.listen(process.env.PORT || 3000);
```

When you don't pass a host, Node.js listens on all of the available IPv4 and IPv6 interfaces. Cloud's startup probes reach your application over IPv6. If you pass an IPv4-only host such as `0.0.0.0`, or a loopback-only host such as `127.0.0.1` or `localhost`, Cloud won't be able to reach your application.

If you are using Hono on Node.js, you will start your server through `@hono/node-server`:

```js theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import { serve } from "@hono/node-server";

serve({ fetch: app.fetch, port: Number(process.env.PORT) || 3000 });
```

The `main.ts` file that the Nest CLI generates already reads `PORT` and leaves out the host. If you have changed it, make sure your NestJS application still listens like this:

```ts theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
await app.listen(process.env.PORT ?? 3000);
```

If your application deploys successfully but still isn't reachable, take a look at the [deployment troubleshooting](https://laravel.com/cloud/docs/deployments#deployment-succeeds-but-serves-no-traffic) guide.

### Memory and workers

Cloud sets the JavaScript heap limit for your Node.js or Deno application based on your instance's memory. When your application runs out of heap, it exits with an out-of-memory error in your logs, rather than the instance killing it with no error at all. If your application runs several processes, Cloud gives each process an equal share of the memory. If your application forks its own workers, set `WEB_CONCURRENCY` to the number of workers so Cloud can divide the memory between them.

To set your own heap size, add `--max-old-space-size` to `NODE_OPTIONS` for Node.js or to `DENO_V8_FLAGS` for Deno. Cloud doesn't override a heap size you set. Deno expects its V8 flags separated by commas:

```ini theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
DENO_V8_FLAGS=--max-old-space-size=512,--max-semi-space-size=32
```

When your start command runs `deno serve --parallel`, Cloud sets `DENO_JOBS` to the number of whole CPU cores on your instance. Deno reads `DENO_JOBS` to decide how many workers to start. To run a different number of workers, set `DENO_JOBS` in your [environment variables](https://laravel.com/cloud/docs/environments#environment-variables).

### Shut down gracefully

When an instance stops, whether during a deployment or while scaling down, Cloud sends a `SIGTERM` signal to your process. To avoid cutting off requests that are still in progress, your application should handle this signal and wait for those requests to finish before exiting:

```js theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
const server = app.listen(process.env.PORT || 3000);

process.on("SIGTERM", () => {
  server.close(() => process.exit(0));

  setTimeout(() => process.exit(1), 25_000).unref();
});
```

Here, `server.close` stops accepting new connections and invokes its callback once all of the active connections have ended. The fallback timer makes sure your process exits even if a connection lingers. Keep this timer shorter than your environment's **graceful shutdown timeout** so the rest of the instance has time to stop cleanly. Once that timeout passes, Cloud terminates any process that is still running.

NestJS doesn't listen for shutdown signals by default. Call `enableShutdownHooks` in your `main.ts` file, and Nest will close its HTTP server and run your modules' `onModuleDestroy` and `onApplicationShutdown` hooks when it receives `SIGTERM`:

```ts theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
const app = await NestFactory.create(AppModule);

app.enableShutdownHooks();

await app.listen(process.env.PORT ?? 3000);
```

### Running behind the proxy

Cloud handles TLS for you before forwarding requests to your application, so your server only needs to speak plain HTTP. Cloud's proxy passes the original request scheme in the `X-Forwarded-Proto` header and the client's address chain in the `X-Forwarded-For` header.

Before relying on these headers to determine the request scheme or client IP address, you should configure your framework's trusted proxy settings. In Express, you may tell your application to trust the proxy running alongside it, which allows `req.protocol` and `req.secure` to reflect the original scheme:

```js theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
app.set("trust proxy", 1);
```

NestJS applications use Express by default, so you may apply the same setting through `NestExpressApplication`:

```ts theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import { NestExpressApplication } from "@nestjs/platform-express";

const app = await NestFactory.create<NestExpressApplication>(AppModule);

app.set("trust proxy", 1);
```

Express's [proxy documentation](https://expressjs.com/en/guide/behind-proxies.html) describes the other available options. In general, you should avoid trusting forwarded headers from arbitrary sources, since clients can set them to any value they like.

### Health checks

Cloud's default health checks don't request a route in your application, and Cloud doesn't detect a health route for JavaScript applications. Instead, add a lightweight route such as `/up` that responds once your application can serve requests:

```js theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
app.get("/up", (req, res) => res.sendStatus(200));
```

Then, point your environment's startup and readiness [health checks](https://laravel.com/cloud/docs/health-checks) at `/up` so a deployment goes live only once your application is ready.

### Logging

Anything your application writes to standard output or standard error, including uncaught exceptions, appears in your environment's [logs](https://laravel.com/cloud/docs/logs). Both `console.log` and loggers such as [pino](https://getpino.io) write to standard output by default, so there's nothing to configure.

## Environment variables

Cloud sets your environment variables directly on your application's process, so you can read them from `process.env` just like you normally would. There's no need for a loader such as `dotenv`. Your build commands receive the same variables through a `.env` file in the build context.

In addition to your own variables, Cloud automatically sets `NODE_ENV=production` and `APP_URL`, which contains your application's URL, on every deployment. To add your own values, see the [environment variables](https://laravel.com/cloud/docs/environments#environment-variables) documentation.

A custom variable may refer to another variable with `${NAME}`, such as `CALLBACK_URL="${APP_URL}/auth/callback"`. Cloud resolves the reference before it sets the variable, so `process.env.CALLBACK_URL` holds the final URL. See [referencing other variables](https://laravel.com/cloud/docs/environments#referencing-other-variables) for which variables you can reference.

## Databases and storage

### Databases and caches

When you attach a database or cache from the infrastructure canvas, Cloud injects a `DATABASE_URL` (`postgresql://...` or `mysql://...`) or `REDIS_URL` (`rediss://...`) variable into your application's environment. Most popular libraries accept these URLs directly, so connecting usually takes just a line or two of code.

For Postgres, you may pass the connection URL straight to [node-postgres](https://node-postgres.com/features/connecting):

```js theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import pg from "pg";

const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL });
```

For MySQL, [mysql2](https://sidorares.github.io/node-mysql2/docs) accepts the connection URL as well:

```js theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import mysql from "mysql2/promise";

const pool = mysql.createPool(process.env.DATABASE_URL);
```

For Redis, [node-redis](https://redis.io/docs/latest/develop/clients/nodejs/) will automatically configure TLS when it sees the `rediss://` scheme:

```js theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import { createClient } from "redis";

const client = createClient({ url: process.env.REDIS_URL });

await client.connect();
```

If you are using an ORM such as Prisma or Drizzle, you may point its configuration at `DATABASE_URL` as well.

### Run migrations

Database migrations belong in your environment's [deploy commands](https://laravel.com/cloud/docs/environments#deploy-commands). Cloud runs these commands just before your new deployment goes live. If one of them fails, Cloud cancels the rollout. Keep in mind that deploy commands must finish within 15 minutes, and any changes they make to the filesystem will not be kept.

For example, if you are using Prisma, your deploy command might look like this:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
npx prisma migrate deploy
```

### Object storage

When you attach a [bucket](https://laravel.com/cloud/docs/resources/object-storage) as your environment's default bucket, Cloud injects the `AWS_BUCKET`, `AWS_ENDPOINT_URL`, `AWS_REGION`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY` variables. When creating your S3 client with the AWS SDK for JavaScript, be sure to pass the endpoint explicitly:

```js theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import { S3Client } from "@aws-sdk/client-s3";

const s3 = new S3Client({
  region: process.env.AWS_REGION,
  endpoint: process.env.AWS_ENDPOINT_URL,
});
```

You don't need to pass the access keys yourself, since the SDK reads them from the environment automatically.

If you attach more than one bucket, only the default bucket uses the standard `AWS_*` names. See [Bucket variable prefixes](https://laravel.com/cloud/docs/resources/object-storage#bucket-variable-prefixes) for a JavaScript example that connects to another bucket.

## Background processes

If your application needs a queue consumer or another long-running process alongside your web server, you may add it as a [custom background process](https://laravel.com/cloud/docs/workers#custom-background-processes) on your App cluster or a worker cluster:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
node worker.js
```

Cloud monitors your background processes and automatically restarts them if they exit unexpectedly. If you use a Redis-backed queue such as [BullMQ](https://docs.bullmq.io), your worker may connect to the cache you attach using `REDIS_URL`:

```js theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import { Worker } from "bullmq";
import IORedis from "ioredis";

const connection = new IORedis(process.env.REDIS_URL, { maxRetriesPerRequest: null });

new Worker("emails", async (job) => sendEmail(job.data), { connection });
```

## Scheduled tasks

To run recurring commands, use [scheduled tasks](https://laravel.com/cloud/docs/scheduled-tasks#other-stacks). Open your App cluster or a worker cluster on the infrastructure canvas, add a command and schedule under **Scheduled commands**, then save and deploy. For example, if your repository includes a cleanup script:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
node scripts/prune-sessions.js
```

Laravel Cloud wakes a sleeping App cluster to run the command, so you can keep [scale to zero](https://laravel.com/cloud/docs/compute#scale-to-zero) enabled.
