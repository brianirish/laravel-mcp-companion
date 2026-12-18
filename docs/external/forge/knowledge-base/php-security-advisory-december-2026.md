Source: https://laravel.com/forge/docs/knowledge-base/php-security-advisory-december-2026.md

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

# PHP security advisory (December 2026)

> Security advisory for the critical PHP vulnerabilities fixed in PHP 8.6.1, 8.5.14, 8.4.29, 8.3.38, and 8.2.37, and how to patch PHP on Laravel Forge servers.

## Overview

The PHP security team has released PHP 8.6.1, 8.5.14, 8.4.29, 8.3.38, and 8.2.37. These releases fix 15 vulnerabilities that affect every supported PHP branch, including five critical vulnerabilities rated between **9.2 and 9.3 under CVSS v4.0**.

None of the critical vulnerabilities affect a default PHP setup. Each one requires a specific server API, setting, character set, or application code pattern. Two of them only affect PHP running as an Apache module (`mod_php`), which Forge does not use.

Some of the high and medium severity vulnerabilities can affect typical PHP-FPM setups, so we recommend updating every PHP version on every server, even if none of the critical vulnerabilities apply to you.

> [!WARNING]
>
> Laravel Forge's automatic security updates **do not** patch PHP. Forge installs PHP from a dedicated package repository, and Ubuntu's unattended upgrades only apply updates from Ubuntu's own security repository. You must update PHP on each of your servers yourself, using one of the options below.

## Affected PHP versions

| PHP Version | Fixed Version |
| - | - |
| 8.6 | 8.6.1 |
| 8.5 | 8.5.14 |
| 8.4 | 8.4.29 |
| 8.3 | 8.3.38 |
| 8.2 | 8.2.37 |
| 8.1 | 8.1.34, package revision `8.1.34-20` |
| 8.0 | 8.0.30, package revision `1:8.0.30-37` |
| 7.4 | 7.4.33, package revision `1:7.4.33-43` |
| 7.3 | 7.3.33, package revision `7.3.33-47` |
| 7.2 | 7.2.34, package revision `7.2.34-76` |
| 7.1 | 7.1.33, package revision `7.1.33-91` |
| 7.0 | 7.0.33, package revision `7.0.33-102` |
| 5.6 | 5.6.40, package revision `5.6.40-114` |

PHP 8.1 and earlier have reached end of life, so the PHP team did not publish new releases for them. Instead, Ondřej Surý backported the applicable fixes to these versions as new package revisions. The PHP version number stays the same, so `php -v` reports the same version before and after the update. To confirm that one of these versions is patched, check that the installed package revision matches the table above, or is newer:

```bash theme={null}
dpkg -l 'php8.1*' | awk '/^ii/ {print $2, $3}'
```

These backports are a stopgap rather than a long-term fix, as end-of-life PHP versions do not receive regular security updates.

If any of your sites still run PHP 8.1 or earlier, we strongly recommend [installing a supported PHP version](https://forge.laravel.com/docs/servers/php.md#installing-php-versions) and [switching your sites to it](https://forge.laravel.com/docs/sites/the-basics.md#php-versions).

> [!NOTE]
>
> PHP 8.2 reaches end of life on December 31, 2026, so this is likely the last official release for PHP 8.2. We recommend planning an upgrade to PHP 8.3 or later.

## Vulnerabilities

Every vulnerability below affects PHP 8.2 to 8.6.

### Critical

| CVE | Vulnerability | Affected configurations |
| - | - | - |
| CVE-2026-151070 | String escaping bypass in mysqlnd, which can lead to SQL injection | MySQL connections that use the `gb18030` character set |
| CVE-2026-128988 | Shell escaping bypass, which can lead to command injection | Locales with legacy multibyte character sets |
| CVE-2026-150691 | Memory corruption in the OPcache JIT | The OPcache JIT is enabled |
| CVE-2026-151113 | Memory corruption during internal redirects, which can lead to remote code execution | PHP running as an Apache module (`mod_php`). Forge servers are not affected |
| CVE-2026-150630 | Memory corruption after an aborted `virtual()` or SSI include, which can lead to remote code execution | PHP running as an Apache module (`mod_php`). Forge servers are not affected |

### High severity

* Temporary files left behind by aborted requests, which can fill the disk under PHP-FPM, CGI, and LiteSpeed (CVE-2024-8928).
* Excessive CPU or memory use when `DateTimeZone::getTransitions()` receives request-controlled timestamps (CVE-2026-150739).
* Worker threads hanging in `escapeshellarg()` and `escapeshellcmd()` on thread-safe (ZTS) builds (CVE-2026-150185).

### Medium severity

* Cross-site scripting in the sample PHP-FPM status page, `status.html` (CVE-2026-150387).
* A small memory disclosure in mysqlnd to a malicious database server (CVE-2026-151083).
* A race condition in the OPcache shared script cache that can crash workers (CVE-2026-150690).
* Uninitialized memory returned in PDO Firebird BLOB values from a malicious database server (CVE-2026-151112).
* The session files handler in strict mode revealing whether a path exists (CVE-2026-150728).
* Two stack exhaustion crashes in SOAP when parsing an attacker-controlled WSDL (CVE-2026-151055 and CVE-2026-151056).

## Checking your exposure

The steps below help you understand how exposed your servers are before you patch. They do not replace the update: every server running PHP 8.2 or later should be updated, regardless of these results.

### MySQL connection character set

The mysqlnd escaping bypass (CVE-2026-151070) only applies to connections using the `gb18030` character set. Laravel applications use `utf8mb4` by default. Check whether your application or PHP configuration sets `gb18030` anywhere:

```bash theme={null}
grep -rni "gb18030" /home/*/*/config/database.php /home/*/*/.env /etc/php/ 2>/dev/null
```

### OPcache JIT

The OPcache JIT vulnerability (CVE-2026-150691) only applies when the JIT is enabled. Check the JIT setting for every installed PHP version:

```bash theme={null}
grep -Rn "opcache.jit" /etc/php/*/fpm/
```

If the JIT is enabled for any PHP version, we recommend updating that server first.

## Where Forge installs PHP from

Forge installs PHP from Ondřej Surý's package repository at `packages.sury.org/php` on every supported Ubuntu version. The PHP versions you may install depend on your server's Ubuntu version:

| Ubuntu Version | Available PHP Versions |
| - | - |
| 26.04 LTS | 8.3 to 8.6 |
| 24.04 LTS | 7.0 to 8.6 |
| 22.04 LTS | 7.0 to 8.6 |

Patched packages usually reach this repository shortly after the upstream release, but they may not be available the moment PHP publishes the release.

### Patch status by Ubuntu version

Patched packages, including the backported package revisions for PHP 8.1 and earlier, are now available for every PHP version on every supported Ubuntu version. The status is the same on x86 (amd64) and ARM (arm64) servers:

| PHP Version | Ubuntu 26.04 LTS | Ubuntu 24.04 LTS | Ubuntu 22.04 LTS |
| - | - | - | - |
| 8.6 | **Patched** | **Patched** | **Patched** |
| 8.5 | **Patched** | **Patched** | **Patched** |
| 8.4 | **Patched** | **Patched** | **Patched** |
| 8.3 | **Patched** | **Patched** | **Patched** |
| 8.2 | Not available | **Patched** | **Patched** |
| 8.1 | Not available | **Patched** | **Patched** |
| 8.0 | Not available | **Patched** | **Patched** |
| 7.4 | Not available | **Patched** | **Patched** |
| 7.3 | Not available | **Patched** | **Patched** |
| 7.2 | Not available | **Patched** | **Patched** |
| 7.1 | Not available | **Patched** | **Patched** |
| 7.0 | Not available | **Patched** | **Patched** |

If your server runs Ubuntu 20.04 or earlier, these versions have reached end of life and will not receive a fix, so we recommend [creating a new server](https://forge.laravel.com/docs/servers/the-basics.md) on a supported Ubuntu version and migrating your sites to it.

## What you need to do

### Step 1: Check your current PHP version

SSH into your server and run the following command. It checks every PHP version installed on the server and prints the version used by both the CLI and PHP-FPM, along with the installed package version:

```bash theme={null}
for v in $(ls /etc/php); do
  cli=$(php$v -r 'echo PHP_VERSION;' 2>/dev/null || echo "not installed")
  fpm=$(php-fpm$v -v 2>/dev/null | awk 'NR==1 {print $2}')
  pkg=$(dpkg-query -W -f='${Version}' php$v-cli 2>/dev/null | sed 's/^[0-9]*://; s/+.*//')
  echo "PHP $v: CLI ${cli}, FPM ${fpm:-not installed}, package ${pkg:-unknown}"
done
```

The output looks similar to the following:

```text theme={null}
PHP 8.1: CLI 8.1.34, FPM 8.1.34, package 8.1.34-13
PHP 8.4: CLI 8.4.28, FPM 8.4.28, package 8.4.28-1
```

Make a note of the versions displayed so that you can verify the upgrade afterward.

### Step 2: Update PHP

You may update PHP from the Forge dashboard or manually via SSH. We recommend the Forge dashboard because it also repairs the server's PHP package source before upgrading.

If the update does not install the fixed version listed in the [Affected PHP versions](#affected-php-versions) table, run the update again. If it still does not install the fixed version, contact support.

> [!NOTE]
>
> Updating PHP restarts the PHP-FPM service for that version. Sites running that version may experience a few seconds of downtime, so you may want to update during a period of low traffic.

> [tab] Forge dashboard
>
> 1. Navigate to your server in the Forge dashboard and open **Runtime** > **PHP**.
> 2. Click the **...** menu next to the PHP version you want to patch.
> 3. Click **Update PHP X.X** and confirm the update.
>
> Repeat these steps for every PHP version installed on the server, including versions that your sites do not currently use. These steps are the same on Ubuntu 22.04, 24.04 and 26.04.
>
> If you manage many servers, you may also trigger the update through the [Forge API](https://forge.laravel.com/docs/api-reference/introduction.md) rather than the dashboard.

> [tab] Manually via SSH
>
> First, confirm that your server's PHP package source is configured. On Ubuntu 22.04, 24.04 and 26.04, you should see `/etc/apt/sources.list.d/php.list`:
>
> ```bash theme={null}
> ls /etc/apt/sources.list.d/
> ```
>
> If the expected file is missing, use the **Forge dashboard** option instead. It reconfigures the package source automatically.
>
> Next, refresh the package lists and check which version will be installed. Replace `8.4` with the version you want to patch:
>
> ```bash theme={null}
> sudo apt-get update
> apt-cache policy php8.4-fpm
> ```
>
> The `Candidate` version should match the fixed version in the [Affected PHP versions](#affected-php-versions) table. Patched packages are available for every supported PHP and Ubuntu version. If the `Candidate` version does not match, your server probably uses an outdated PHP package source. Use the **Forge dashboard** option instead. It reconfigures the package source before it updates PHP.
>
> Finally, upgrade every installed package for that PHP version. The `--only-upgrade` flag ensures that no new packages are installed, and the `--force-confold` option keeps your existing `php.ini` and PHP-FPM configuration files:
>
> ```bash theme={null}
> sudo apt-get install --only-upgrade -y \
>   -o Dpkg::Options::="--force-confold" \
>   $(dpkg -l 'php8.4*' | awk '/^ii/ {print $2}')
> ```
>
> Repeat these commands for every PHP version installed on the server. These commands are the same on Ubuntu 22.04, 24.04 and 26.04.

To patch many servers at once, you may create a [Recipe](https://forge.laravel.com/docs/recipes.md) that runs as `root` and contains the manual commands above, then run it against all of your servers.

### Step 3: Restart long-running PHP processes

The package upgrade restarts PHP-FPM. However, long-running PHP processes started from the CLI keep running the old version of PHP until they are restarted. These include queue workers, Laravel Horizon, Laravel Octane, Laravel Reverb, and any other [background processes](https://forge.laravel.com/docs/resources/background-processes.md) you have configured.

Restart these processes after updating PHP. For example, you may run the following in each affected Laravel application:

```bash theme={null}
php artisan queue:restart
php artisan horizon:terminate
php artisan octane:reload
```

If PHP-FPM did not restart automatically, you may restart it from your server's dashboard by opening the actions dropdown and selecting **Restart PHP X.X**.

### Step 4: Verify the fix is active

Run the command from [Step 1](#step-1-check-your-current-php-version) again. For PHP 8.2 and later, confirm that the CLI and FPM versions match the fixed versions in the [Affected PHP versions](#affected-php-versions) table. For PHP 8.1 and earlier, the version number does not change, so confirm that the package version matches the package revision in the same table, or is newer.

## More information

For the official release announcement, see the PHP news archive at [https://www.php.net/archive/2026.php](https://www.php.net/archive/2026.php). To learn more about managing PHP on your servers, see the [PHP documentation](https://forge.laravel.com/docs/servers/php.md).
