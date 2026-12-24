Source: https://laravel.com/cloud/docs/deploy-guides/go.md

# Go deploy guide

Configure your Go application for production on Laravel Cloud.

The [Go quickstart](https://laravel.com/cloud/docs/quickstart#go) walks you through your first deployment to Laravel Cloud. Once your application is up and running, this guide helps you get it ready for production. We'll cover how to compile your Go application, start it, and configure it so that it runs smoothly on Cloud.

If your application uses Laravel Go, follow the [Laravel Go deploy guide](https://laravel.com/cloud/docs/deploy-guides/laravel-go) instead. Cloud configures Laravel Go applications for you, so most of this guide doesn't apply to them.

## Compile during the build

Cloud installs your Go modules automatically and pre-fills a build command based on your application's entrypoint. If your `main` package lives at the root of your repository, the default build command looks like this:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o app .
```

If your entrypoint lives in a directory such as `cmd/server`, Cloud builds that package instead. When your repository contains more than one entrypoint, you may select the one you would like to deploy. Cloud also sets `CGO_ENABLED=1` for you when it detects cgo dependencies or C source files. Of course, if your application has additional requirements, you're free to edit the command.

The default start command, `./app`, runs the binary produced by your build. Because you compile in your [build commands](https://laravel.com/cloud/docs/environments#build-commands), there's nothing left to compile at runtime. Your application starts quickly when a new instance boots or when your environment wakes up after [scaling to zero](https://laravel.com/cloud/docs/compute#scale-to-zero).

If your application includes other executables, compile them during the build as well. For example, an application with both a server and a migration command might use the following build command:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o app ./cmd/server && CGO_ENABLED=0 go build -o migrate ./cmd/migrate
```

Remember to use `CGO_ENABLED=1` for any binary that requires cgo. If you change your server binary's name or output path, update your start command to match.

If your application depends on Go modules in private GitHub repositories, see [using private Go modules](https://laravel.com/cloud/docs/knowledge-base/private-go-modules).

## Run your application

### Listen on the right port

Cloud routes traffic to your application on the port set by the `PORT` environment variable, which is `3000` by default. Have your application read this value and leave the host out of its listen address:

```go theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
port := os.Getenv("PORT")

log.Fatal(http.ListenAndServe(":"+port, mux))
```

When you use a bare `:port` address with Go's `net/http` server, it listens on all of the available IPv4 and IPv6 interfaces. Listening on IPv6 matters because Cloud's startup probes reach your application over IPv6. If you use an IPv4-only listener such as `net.Listen("tcp4", ...)`, or a loopback-only address, Cloud can't reach your application.

If your application deploys successfully but still isn't reachable, take a look at the [deployment troubleshooting](https://laravel.com/cloud/docs/deployments#deployment-succeeds-but-serves-no-traffic) guide.

### Shut down gracefully

When an instance stops, whether during a deployment or while scaling down, Cloud sends a `SIGTERM` signal to your process. To avoid cutting off requests that are still in progress, handle this signal in your application and wait for those requests to finish before exiting. If you are using a `net/http` server, you may use the following function with your application's handler:

```go theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import (
    "context"
    "errors"
    "log"
    "net/http"
    "os"
    "os/signal"
    "syscall"
    "time"
)

func serve(handler http.Handler) {
    ctx, stop := signal.NotifyContext(context.Background(), syscall.SIGTERM, os.Interrupt)
    defer stop()

    srv := &http.Server{Addr: ":" + os.Getenv("PORT"), Handler: handler}

    go func() {
        if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
            log.Fatal(err)
        }
    }()

    <-ctx.Done()

    shutdownCtx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
    defer cancel()

    if err := srv.Shutdown(shutdownCtx); err != nil {
        log.Printf("HTTP shutdown: %v", err)
    }
}
```

Call this function from `main`, and your process keeps running until `Shutdown` returns. Keep your application's shutdown timeout shorter than your environment's **graceful shutdown timeout** so the rest of the instance has time to stop cleanly. Once that timeout passes, Cloud terminates any process that is still running.

### Running behind the proxy

Cloud handles TLS for you before forwarding requests to your application, so your server only needs to speak plain HTTP. Cloud's proxy also passes the original request scheme in the `X-Forwarded-Proto` header and the client's address chain in the `X-Forwarded-For` header.

Before relying on these headers to determine the request scheme or client IP address, configure your framework's trusted proxy settings. Frameworks such as Gin and Echo include these settings. In general, avoid trusting forwarded headers from arbitrary sources, since clients can set them to any value they like.

### Health checks

Cloud's default health checks don't request a route in your application, and Cloud doesn't detect a health route for Go applications. Instead, add a lightweight route such as `/up` that responds once your application can serve requests:

```go theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
mux.HandleFunc("GET /up", func(w http.ResponseWriter, r *http.Request) {
    w.WriteHeader(http.StatusOK)
})
```

Then, point your environment's startup and readiness [health checks](https://laravel.com/cloud/docs/health-checks) at `/up` so a deployment goes live only once your application is ready.

### Logging

Anything your application writes to standard output or standard error, including panic messages, appears in your environment's [logs](https://laravel.com/cloud/docs/logs). Go's `log` package writes to standard error by default. If you would rather log each entry as a single JSON object, you may use `log/slog`:

```go theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
logger := slog.New(slog.NewJSONHandler(os.Stdout, nil))

logger.Info("order shipped", "order_id", 1234)
```

## Databases and caches

When you attach a database or cache from the infrastructure canvas, Cloud injects a `DATABASE_URL` (`postgresql://...` or `mysql://...`) or `REDIS_URL` (`rediss://...`) variable into your application's environment. You may read these values with `os.Getenv`.

For Postgres, you may pass the connection URL straight to [pgx](https://pkg.go.dev/github.com/jackc/pgx/v5/pgxpool):

```go theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
pool, err := pgxpool.New(ctx, os.Getenv("DATABASE_URL"))
if err != nil {
    log.Fatal(err)
}
defer pool.Close()
```

For Redis, [go-redis](https://pkg.go.dev/github.com/redis/go-redis/v9#ParseURL) can parse the URL for you, and it configures TLS automatically when it sees the `rediss://` scheme:

```go theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
options, err := redis.ParseURL(os.Getenv("REDIS_URL"))
if err != nil {
    log.Fatal(err)
}

client := redis.NewClient(options)
defer client.Close()
```

The [MySQL driver](https://pkg.go.dev/github.com/go-sql-driver/mysql#Config) is a little different, since it expects its own DSN format rather than a URL. You may parse the connection URL and let `mysql.Config` build the DSN for you:

```go theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import (
    "database/sql"
    "errors"
    "net/url"
    "os"
    "strings"

    "github.com/go-sql-driver/mysql"
)

func connectMySQL() (*sql.DB, error) {
    u, err := url.Parse(os.Getenv("DATABASE_URL"))
    if err != nil || u.Scheme != "mysql" || u.User == nil || u.Host == "" {
        return nil, errors.New("DATABASE_URL must be a MySQL connection URL")
    }

    config := mysql.NewConfig()
    config.User = u.User.Username()
    config.Passwd, _ = u.User.Password()
    config.Net = "tcp"
    config.Addr = u.Host
    config.DBName = strings.TrimPrefix(u.Path, "/")
    config.ParseTime = true

    return sql.Open("mysql", config.FormatDSN())
}
```

If your application needs any driver-specific options, you may add them to the configuration before opening the connection.

### Run migrations

Database migrations belong in your environment's [deploy commands](https://laravel.com/cloud/docs/environments#deploy-commands). Cloud runs these commands just before your new deployment goes live. If one of them fails, Cloud cancels the rollout.

If your application includes the `cmd/migrate` executable from the [build example](#compile-during-the-build), your deploy command is:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
./migrate
```

If you prefer a separate migration tool, install or compile it during your build, then use its command here instead.

## Object storage

When you attach a [bucket](https://laravel.com/cloud/docs/resources/object-storage) as your environment's default bucket, Cloud injects the `AWS_BUCKET`, `AWS_ENDPOINT_URL`, `AWS_REGION`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY` variables. For public buckets, Cloud also injects the bucket's public base URL as `AWS_URL`. When creating your S3 client with the [AWS SDK for Go](https://pkg.go.dev/github.com/aws/aws-sdk-go-v2/service/s3), be sure to pass the endpoint explicitly:

```go theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
cfg, err := config.LoadDefaultConfig(ctx)
if err != nil {
    log.Fatal(err)
}

client := s3.NewFromConfig(cfg, func(o *s3.Options) {
    o.BaseEndpoint = aws.String(os.Getenv("AWS_ENDPOINT_URL"))
})
```

You don't need to pass the region or access keys yourself, since the SDK reads them from the environment automatically.

### Multiple buckets

When you attach another bucket, Cloud injects its variables with a [prefix](https://laravel.com/cloud/docs/resources/object-storage#bucket-variable-prefixes). The SDK doesn't read prefixed variables, so set each value on the client yourself. The following client connects to a bucket with the prefix `user-uploads`. It uses the `cfg` value from the previous example and the SDK's `credentials` package:

```go theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
userUploads := s3.NewFromConfig(cfg, func(o *s3.Options) {
    o.Region = os.Getenv("USER_UPLOADS_AWS_REGION")
    o.BaseEndpoint = aws.String(os.Getenv("USER_UPLOADS_AWS_ENDPOINT_URL"))
    o.Credentials = credentials.NewStaticCredentialsProvider(
        os.Getenv("USER_UPLOADS_AWS_ACCESS_KEY_ID"),
        os.Getenv("USER_UPLOADS_AWS_SECRET_ACCESS_KEY"),
        "",
    )
    o.RequestChecksumCalculation = aws.RequestChecksumCalculationWhenRequired
    o.ResponseChecksumValidation = aws.ResponseChecksumValidationWhenRequired
})
```

When you call this client, pass the value of `USER_UPLOADS_AWS_BUCKET` as the bucket name.

## Background workers

To process jobs or run other long-lived work alongside your web server, add a [custom background process](https://laravel.com/cloud/docs/workers#custom-background-processes) to your App cluster or a worker cluster. Compile your worker during the build, or give your server binary a subcommand that starts it:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
./app worker
```

Cloud restarts a background process if it exits unexpectedly. If your worker consumes jobs from Redis, it may connect using the same `REDIS_URL` as your application.

## Scheduled tasks

To run recurring commands, use [scheduled tasks](https://laravel.com/cloud/docs/scheduled-tasks#other-stacks). Open your App cluster or a worker cluster on the infrastructure canvas, add a command and schedule under **Scheduled commands**, then save and deploy. For example, if your binary has a subcommand that prunes expired sessions:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
./app prune-sessions
```

Laravel Cloud wakes a sleeping App cluster to run the command, so you can keep [scale to zero](https://laravel.com/cloud/docs/compute#scale-to-zero) enabled.
