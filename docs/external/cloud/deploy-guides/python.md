Source: https://laravel.com/cloud/docs/deploy-guides/python.md

# Python deploy guide

Configure your Django, FastAPI, or Flask application for production on Laravel Cloud.

The [Python quickstart](https://laravel.com/cloud/docs/quickstart#python) walks you through your first deployment to Laravel Cloud. Once your application is up and running, this guide will help you get it ready for production. We'll cover choosing a production server, configuring your framework to run behind Cloud's proxy, and connecting to your databases, caches, and static files.

## Install dependencies

Cloud installs your application's dependencies automatically during the build. To decide how, it looks for the following files in order and uses the first one it finds:

| File | Installation |
| - | - |
| `uv.lock` | Export locked dependencies with uv, then install with pip |
| `poetry.lock` | Export locked dependencies with Poetry, then install with pip |
| `Pipfile.lock` | Export locked dependencies with Pipenv, then install with pip |
| `requirements.txt` | Install with pip, including referenced requirements files |
| `pyproject.toml` | Install the project with pip |

You should list your production server, such as Gunicorn or Uvicorn, among these dependencies. When Cloud exports dependencies from a lockfile, it leaves out your development groups, so it installs only what your application needs in production. Cloud installs packages into a shared Python user directory and adds their executables to your `PATH`, so you can call `gunicorn` or `uvicorn` directly from your start command.

## Run your application

### Choose a production server

Django and Flask applications use the Web Server Gateway Interface (WSGI) by default, while FastAPI applications use the Asynchronous Server Gateway Interface (ASGI). Cloud discovers your application's entrypoint and pre-fills a start command using a compatible server from your dependencies. Cloud knows how to generate commands for each of the following servers:

| Server | Application interface |
| - | - |
| Gunicorn | WSGI |
| uWSGI or pyuwsgi | WSGI |
| Waitress | WSGI |
| Granian | WSGI or ASGI |
| Hypercorn | WSGI or ASGI |
| Uvicorn | ASGI |
| Daphne | ASGI |

Cloud also recognizes Django projects that are configured for ASGI, as well as application factories in Flask and FastAPI projects.

If none of these servers appear in your dependencies, Cloud falls back to Gunicorn for WSGI applications or Uvicorn for ASGI applications and pre-fills a `pip install --user` step in your build command to install it. That said, we recommend adding the server to your own dependencies so you stay in control of which version is installed.

Your start command should always use a production server. Django's `runserver`, `flask run`, and reload modes such as `fastapi dev` or `uvicorn --reload` are great for development, but don't use them to run your application in production.

### Bind to the right interface

Your server must listen on the port set by the `PORT` environment variable, which is `3000` by default. It must also accept IPv6 connections, since that is how Cloud's proxy and startup probes reach your application. The pre-filled Gunicorn command already takes care of this with `--bind [::]:$PORT`. If you are using Uvicorn, your start command should look like this:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
uvicorn main:app --host :: --port $PORT
```

Replace `main:app` with your own application's entrypoint. If a factory creates your application, be sure to keep the `--factory` flag.

> [!NOTE]
>
> Environments created before Cloud started pre-filling `--host ::` may still use `--host ''`. When Uvicorn runs multiple workers, it uses an IPv4 socket for this value, which Cloud can't reach. Change it to `--host ::` so your application stays reachable as your worker count grows.

If you are using a different server, make sure your start command still listens on IPv6. Listening only on the loopback interface, or on a hardcoded port, will also prevent Cloud from reaching your application. If your application deploys successfully but still isn't reachable, take a look at the [deployment troubleshooting](https://laravel.com/cloud/docs/deployments#deployment-succeeds-but-serves-no-traffic) guide.

### Set the worker count

Cloud sets the `WEB_CONCURRENCY` environment variable based on the resources allocated to your app instance. Django and Flask applications receive `(2 × whole CPU cores) + 1` workers, capped so that each worker has a 150 MiB memory budget. FastAPI applications receive one worker per whole CPU core. Either way, your application always receives at least one worker.

If your repository includes a `gunicorn.conf.py` file, Cloud leaves your Gunicorn configuration in charge. It doesn't pass its own thread options, and `WEB_CONCURRENCY` is `(2 × whole CPU cores) + 1` workers, capped so that each worker has a 150 MiB memory budget, unless your configuration file sets `workers`. Laravel Cloud then [scales your application](https://laravel.com/cloud/docs/compute#memory-based-estimate) on its memory rather than on Gunicorn's thread pool.

Gunicorn and Uvicorn read `WEB_CONCURRENCY` automatically. If you are using another server, you will need to set its worker count option yourself. To change the number of workers, you may override `WEB_CONCURRENCY` in your [environment variables](https://laravel.com/cloud/docs/environments#environment-variables) or pass your server's worker count flag directly. If your application uses a lot of memory per worker, you may want to lower the count.

### Shut down gracefully

When an instance stops, whether during a deployment or while scaling down, Cloud sends a `SIGTERM` signal to your server. Gunicorn and Uvicorn both handle this signal gracefully by letting active requests finish before exiting.

You should keep your server's shutdown deadline shorter than your environment's **graceful shutdown timeout** so the rest of the instance has time to stop cleanly. Gunicorn's `--graceful-timeout` option defaults to 30 seconds, while Uvicorn provides a `--timeout-graceful-shutdown` option. If your requests need more time to complete, adjust both your server's deadline and your environment's timeout.

### Running behind the proxy

Cloud handles TLS for you before forwarding requests to your application, so your server only needs to speak plain HTTP. Cloud's proxy passes the original request scheme in the `X-Forwarded-Proto` header and the client's address chain in the `X-Forwarded-For` header. Before relying on these headers, you should configure your server's or framework's trusted proxy settings.

For Django, add the following to your `settings.py` file so that `request.is_secure()` correctly recognizes HTTPS requests that arrive through Cloud's proxy:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
```

This setting also allows Django's HTTPS redirects and other secure request checks to use the original scheme. If you also run the same application behind a different proxy, be sure to review Django's [proxy setting documentation](https://docs.djangoproject.com/en/5.2/ref/settings/#secure-proxy-ssl-header) for its trust requirements.

### Health checks

Cloud's default health checks don't request a route in your application, and Cloud doesn't detect a health route for Django, Flask, or FastAPI applications. Instead, add a lightweight route such as `/up` that returns a `200` response once your application can serve requests. Then, point your environment's startup and readiness [health checks](https://laravel.com/cloud/docs/health-checks) at `/up` so a deployment goes live only once your application is ready.

In Django, a health check request arrives with the instance's IP address as its `Host` header, which `ALLOWED_HOSTS` rejects. Answer the health route in a middleware that runs before Django validates the host, such as `myapp/middleware.py`:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
from django.http import HttpResponse

class HealthCheckMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/up":
            return HttpResponse("OK")

        return self.get_response(request)
```

Then, add it to the top of `MIDDLEWARE` in your `settings.py` file, ahead of `CommonMiddleware`:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
MIDDLEWARE = [
    "myapp.middleware.HealthCheckMiddleware",
    # ...
]
```

Cloud's default health checks don't reach Django, so you only need this middleware when you point your checks at a route in your application.

### Logging

Anything your application writes to standard output or standard error appears in your environment's [logs](https://laravel.com/cloud/docs/logs). Python's `logging` module and Gunicorn's error log write to standard error by default. However, when `DEBUG` is disabled, Django doesn't send its own errors to the console, so add a console handler to your `settings.py` file:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
```

## Django environment variables

New Django environments include a securely generated `SECRET_KEY`, which you are free to edit. If Cloud can discover your settings module in your repository, it will also set `DJANGO_SETTINGS_MODULE` for you.

In addition, Cloud provides `DEBUG=false`, along with comma-separated `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` values based on your environment's active domains. However, Django doesn't read these variables on its own, so you will need to add the following to your `settings.py` file:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import os

SECRET_KEY = os.environ["SECRET_KEY"]
DEBUG = os.environ.get("DEBUG", "false").lower() == "true"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if host.strip()
]

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",")
    if origin.strip()
]
```

These values automatically include any [custom domains](https://laravel.com/cloud/docs/domains) you have added. Note that `ALLOWED_HOSTS` contains plain hostnames, while `CSRF_TRUSTED_ORIGINS` includes the `https://` scheme. You may override any of these variables in your [environment settings](https://laravel.com/cloud/docs/environments#environment-variables), but you should always keep debug mode disabled in production.

## Databases and caches

When you attach a database or cache from the infrastructure canvas, Cloud injects a `DATABASE_URL` (`postgresql://...` or `mysql://...`) or `REDIS_URL` (`rediss://...`) variable into your application's environment. You may read these values from `os.environ`.

Django doesn't read `DATABASE_URL` on its own, but the [dj-database-url](https://github.com/jazzband/dj-database-url) package makes it easy. Add it to your dependencies along with a driver for your database, such as [Psycopg](https://www.psycopg.org/psycopg3/) for Postgres, or [mysqlclient](https://github.com/PyMySQL/mysqlclient) or [PyMySQL](https://github.com/PyMySQL/PyMySQL) for MySQL, then configure your database like so:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import dj_database_url

DATABASES = {"default": dj_database_url.config()}
```

If you are using PyMySQL, add `PyMySQL[rsa]` to your dependencies, then register it as Django's MySQL driver at the top of your `settings.py` file:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import pymysql

pymysql.install_as_MySQLdb()
```

If you are using SQLAlchemy, you will need to tell it which driver you installed. For example, if you are using Psycopg 3 with a Postgres database:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import os

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url

url = make_url(os.environ["DATABASE_URL"])
engine = create_engine(url.set(drivername="postgresql+psycopg"))
```

If you are using PyMySQL with a MySQL database, use `mysql+pymysql` as the driver name instead.

For Redis, [redis-py](https://redis.readthedocs.io/en/stable/connections.html) will automatically configure TLS when it sees the `rediss://` scheme:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import os

import redis

cache = redis.from_url(os.environ["REDIS_URL"])
```

### Run migrations

Database migrations belong in your environment's [deploy commands](https://laravel.com/cloud/docs/environments#deploy-commands). Cloud runs these commands just before your new deployment goes live. If one of them fails, Cloud cancels the rollout.

New Django environments start with a migration command that is commented out. When you connect a database, Cloud enables it for you automatically, as long as you haven't customized your deploy commands. If you have, add the migration step yourself:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
python manage.py migrate
```

If you are using Alembic or Flask-Migrate, your deploy command will be `alembic upgrade head` or `flask db upgrade`, respectively.

## Static files

### Django

Cloud provides the following environment variables to Django applications, both during the build and while your application is running:

```ini theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
STATIC_ROOT=/var/www/html/public/static
STATIC_URL=/static/
```

Since Django doesn't read these variables on its own, you should add the following to your `settings.py` file, using your project's existing `BASE_DIR`:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import os

STATIC_ROOT = os.environ.get("STATIC_ROOT", BASE_DIR / "staticfiles")
STATIC_URL = os.environ.get("STATIC_URL", "/static/")
```

The fallback values let you use the same settings on your local machine. Next, add the `collectstatic` command to your [build commands](https://laravel.com/cloud/docs/environments#build-commands) so Django collects your assets into `STATIC_ROOT`:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
python manage.py collectstatic --noinput
```

Cloud pre-fills this command for you when it detects a Django project with an uncommented `STATIC_ROOT` setting or a WhiteNoise dependency. If your build commands don't include it, add it alongside your existing commands. Running it during the build includes the collected files in your deployment.

With these defaults in place, Cloud's Nginx server serves your collected files under `/static/` on your application's domain, as long as you are using Django's local static file storage. For example, `css/app.css` will be available at `https://your-app.laravel.cloud/static/css/app.css`. There's no need for object storage with this setup.

If you would like to change either value, you may override these variables in your environment's [environment variables](https://laravel.com/cloud/docs/environments#environment-variables). Since Cloud serves files from `/var/www/html/public`, a different URL prefix needs to match the directory layout. For example, you could use `STATIC_ROOT=/var/www/html/public/assets` with `STATIC_URL=/assets/`.

To serve files from outside the public directory, you may configure [WhiteNoise](https://whitenoise.readthedocs.io/en/stable/django.html) to serve them through your application, or use a Django storage backend for [object storage](https://laravel.com/cloud/docs/resources/object-storage). Keep in mind that changing these environment variables won't reconfigure Nginx or upload your files to object storage for you.

### Flask and FastAPI

The environment variables described in the previous section only apply to Django. Flask serves its `static` directory at `/static` by default, while FastAPI requires you to mount a directory using [`StaticFiles`](https://fastapi.tiangolo.com/tutorial/static-files/). Neither framework needs any additional environment variables to serve static files.

## Object storage

For user uploads and other files your application needs to keep, attach a [bucket](https://laravel.com/cloud/docs/resources/object-storage) as your environment's default bucket. Cloud injects the `AWS_BUCKET`, `AWS_ENDPOINT_URL`, `AWS_REGION`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY` variables. For public buckets, Cloud also injects the bucket's public base URL as `AWS_URL`. When creating your S3 client with [boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html), be sure to pass the endpoint explicitly:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import os

import boto3

s3 = boto3.client("s3", endpoint_url=os.environ["AWS_ENDPOINT_URL"])
s3.upload_file("avatar.png", os.environ["AWS_BUCKET"], "avatars/avatar.png")
```

You don't need to pass the region or access keys yourself, since boto3 reads them from the environment automatically. If you use [django-storages](https://django-storages.readthedocs.io/en/latest/backends/amazon-S3.html), set its `AWS_STORAGE_BUCKET_NAME` and `AWS_S3_ENDPOINT_URL` settings from these variables.

### Multiple buckets

When you attach another bucket, Cloud injects its variables with a [prefix](https://laravel.com/cloud/docs/resources/object-storage#bucket-variable-prefixes). boto3 doesn't read prefixed variables, so pass each value to the client yourself. For example, this client connects to a bucket with the prefix `user-uploads`:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import os

import boto3
from botocore.config import Config

user_uploads = boto3.client(
    "s3",
    region_name=os.environ["USER_UPLOADS_AWS_REGION"],
    endpoint_url=os.environ["USER_UPLOADS_AWS_ENDPOINT_URL"],
    aws_access_key_id=os.environ["USER_UPLOADS_AWS_ACCESS_KEY_ID"],
    aws_secret_access_key=os.environ["USER_UPLOADS_AWS_SECRET_ACCESS_KEY"],
    config=Config(
        request_checksum_calculation="when_required",
        response_checksum_validation="when_required",
    ),
)
user_uploads.upload_file(
    "avatar.png", os.environ["USER_UPLOADS_AWS_BUCKET"], "avatars/avatar.png"
)
```

In Django, you may add the bucket as another storage with django-storages. Add an entry to the `STORAGES` setting, next to your `default` and `staticfiles` storages:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
import os

from botocore.config import Config

STORAGES = {
    # ...
    "user_uploads": {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": os.environ.get("USER_UPLOADS_AWS_BUCKET"),
            "region_name": os.environ.get("USER_UPLOADS_AWS_REGION"),
            "endpoint_url": os.environ.get("USER_UPLOADS_AWS_ENDPOINT_URL"),
            "access_key": os.environ.get("USER_UPLOADS_AWS_ACCESS_KEY_ID"),
            "secret_key": os.environ.get("USER_UPLOADS_AWS_SECRET_ACCESS_KEY"),
            "client_config": Config(
                request_checksum_calculation="when_required",
                response_checksum_validation="when_required",
            ),
        },
    },
}
```

Then, choose the storage on the model field that should use it:

```python theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
from django.core.files.storage import storages
from django.db import models

def user_uploads_storage():
    return storages["user_uploads"]

class Profile(models.Model):
    avatar = models.FileField(storage=user_uploads_storage)
```

The `os.environ.get` lookups allow Django to load your settings locally without the bucket's variables.

## Background workers

To process jobs or run other long-lived work alongside your web server, add a [custom background process](https://laravel.com/cloud/docs/workers#custom-background-processes) to your App cluster or a worker cluster. For example, a Celery worker for a project named `proj` or an RQ worker might use:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
celery -A proj worker --loglevel=INFO
rq worker
```

Both may use the cache you attach as their broker. Celery requires TLS settings for `rediss://` URLs, so set its `broker_use_ssl` option when you point it at `REDIS_URL`. RQ's `rq worker` command reads the `RQ_REDIS_URL` variable, so add `RQ_REDIS_URL="${REDIS_URL}"` to your [environment variables](https://laravel.com/cloud/docs/environments#environment-variables). Cloud restarts a background process if it exits unexpectedly.

## Scheduled tasks

To run recurring commands, use [scheduled tasks](https://laravel.com/cloud/docs/scheduled-tasks#other-stacks). Open your App cluster or a worker cluster on the infrastructure canvas, add a command and schedule under **Scheduled commands**, then save and deploy. For example, to remove expired Django sessions:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
python manage.py clearsessions
```

Laravel Cloud wakes a sleeping App cluster to run the command, so you can keep [scale to zero](https://laravel.com/cloud/docs/compute#scale-to-zero) enabled.
