Source: https://herd.laravel.com/docs/windows/herd-pro-services/mysql.md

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

# MySQL

# Installing MySQL via Herd Pro

MySQL is the most popular relational database engine for web development, and setting up a database server with a few clicks makes it incredibly easy to follow tutorials or get up and running with a professional setup in minutes. Many popular hosting platforms like [Laravel Forge](https://forge.laravel.com) support MySQL databases out of the box, making the switch from local to production a breeze.

If you are new to Laravel and want to move from SQLite to a database service, MySQL is the best choice for most applications.


## Configuration

Herd provides a sensible default configuration for your MySQL instance that works seamlessly for new setups, and you can change the port of the service to run it in parallel to existing installations on your machine.

Enabling the autostart option automatically starts a service instance when you start Herd.

If you want to modify the settings of the database, you can right click the service in the settings and open its data directory. In this data directory, there is a `my.cnf` that this specific MySQL instance loads on startup.

Make sure to restart the service if you make changes to this configuration.

## Creating databases

While Laravel applications can create a database when running the migrations for the first time, it's a good practice to set up the database within the database instance yourself.

The service details on the right side of the selected service allow you to open TablePlus or AdminerEvo with a single click. Herd automatically detects TablePlus on your machine and provides a connection string to access the database instance. If you don't use TablePlus, it opens AdminerEvo where it inserts the correct login credentials for you.


## Connecting from your Laravel application

To connect your application to the server, you can use the credentials that are listed next to the running service in the settings, or you can use the ones below.

```env theme={null}
DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3307
DB_DATABASE=laravel # set this to your project database
DB_USERNAME=root
DB_PASSWORD=
```

## Database service migrations

Whether you set up a newer version of MySQL or migrate from existing instances on your machine, the most comfortable way is to use a database client like [TablePlus](https://tableplus.com/windows) to export and import the database tables.

## Connecting via CLI

If you want to access your MySQL instance via the command line or use [squashed migrations](https://laravel.com/docs/11.x/migrations#squashing-migrations), you need to add the `mysql` binary to your path. The CLI tool it at the following location:

```bash theme={null}
%USERPROFILE%\.config\herd\bin\services\mysql\<VERSION>\bin
```

This translates to something like this for your user account:

```bash theme={null}
C:\Users\sebastian\.config\herd\bin\services\mysql\8.0.36\bin
```

You can add the path to the binary to your PATH by running the following commands in Powershell or CMD. Please make sure to restart your terminal session after changing the PATH variable so that the terminal loads the new value.

### Powershell

```ps1 theme={null}
setx PATH "$env:PATH;$env:USERPROFILE\.config\herd\bin\services\mysql\8.0.36\bin"
```

### Command Prompt (CMD)

```bash theme={null}
setx PATH "%PATH%;%USERPROFILE%\.config\herd\bin\services\mysql\8.0.36\bin"
```

After that, you can connect to the MySQL server running on port 3306 via the following command:

```bash theme={null}
mysql -u root -h 127.0.0.1 -P 3306 -p
```
