Source: https://laravel.com/cloud/docs/deploy-guides/static-sites.md

# Static sites deploy guide

Build and serve a static website on Laravel Cloud.

Laravel Cloud makes it easy to deploy static websites alongside your full-stack applications. When you enable **Run as a static website** while creating an application, Cloud builds your site and serves the generated files directly with Nginx, without running an application process.

This mode is a great fit for sites whose build output is plain HTML, CSS, JavaScript, and static assets, such as marketing sites built with a static site generator, single-page applications, or static exports of frontend frameworks. You don't need to enable it just to serve a full-stack application's own assets; for example, a Laravel application already serves its `public` directory on its own.

## Create a static website

When you create an application from a repository, you'll see a **Run as a static website** switch on the creation form. Turning it on reveals two optional fields:

* **Static root path**: The directory to serve, relative to your application's root directory. Leave it blank to serve the application root directly. The path must stay inside your application (so it can't contain `..`) and may be up to 255 characters long.
* **Build command**: The commands that generate your static files. Leave it blank if your files are ready to serve directly from your repository.


If Cloud detects one of the [supported static site generators](#supported-static-site-generators), it turns the switch on and fills in both fields for you automatically. Plain HTML, Hugo, Jekyll, Jigsaw, Pelican, and Zola sites always run as static websites, so Cloud hides the switch for them altogether.

Keep in mind that you choose an application's serving mode once when you create it, and you can't convert an existing application between a static website and a process-based application later. Any environments you add down the road inherit the same serving mode and build command, though you may update the static root path and build command anytime from your environment's **Deployments** settings.

## How Cloud builds your site

Cloud builds a static website using the same steps it uses for any other application in the detected language, then runs your build command. Your environment variables are available during the build, as described in [How variables reach your application](https://laravel.com/cloud/docs/environments#how-variables-reach-your-application).

Once the build finishes, Cloud copies only your static root directory into the serving image, leaving your source code, dependencies, and build tools behind. If that directory doesn't exist when the build completes, the deployment will fail. You can read more about the serving image in the [base images](https://laravel.com/cloud/docs/base-images#static-sites) documentation.

Before serving your site, Cloud strips any top-level files and directories in the static root whose names start with a dot, except `.well-known`. Nginx also blocks requests for hidden files (other than `.well-known`) in any subdirectory, as well as files with extensions such as `.bak`, `.conf`, `.log`, `.sh`, and `.sql`.

If Cloud doesn't detect a language in your repository, it simply serves the repository as a plain HTML site with no build step.

## How Cloud serves requests

When a request arrives, Nginx looks for a matching file in the following order:

1. The exact file, such as `/styles.css`.
2. The path with `.html` appended, so `/about` serves `about.html`.
3. An `index.html` file inside a matching directory, so `/docs` serves `docs/index.html`.
4. The `index.html` file at the static root.

That final fallback lets single-page applications handle client-side routing without any extra configuration. Requests for missing files that include an extension, such as `/logo.png`, still return a 404 response rather than falling back to `index.html`. Note that Cloud doesn't use a `404.html` file from your site as a custom error page.

Paths starting with `/healthz-` are reserved for Cloud's health checks.

### Caching

Cloud's [edge network](https://laravel.com/cloud/docs/network#cache-control) caches every file from a static website for up to one year. By default, **Purge edge cache on deploy** is enabled so each deployment clears the edge cache automatically. If you disable that setting, visitors may continue receiving older files after you deploy.

Browsers cache CSS, JavaScript, fonts, and images for five minutes, and check HTML files (along with any other file types) with the edge before each use. Because Cloud doesn't assume your filenames include content hashes, browsers never cache files permanently.

## Limitations

Because a static website doesn't run an application process, it can't use features that depend on one. Static websites can't:

* Attach databases, caches, object storage, WebSockets, queues, or email.
* Run background processes, queue workers, or scheduled tasks.
* Run deploy commands, post-deploy commands, or a start command.
* Use Octane, Inertia SSR, Nightwatch, or error monitoring.
* Configure custom health checks (Cloud handles health checks automatically).

If your site needs any of these features, create the application with the **Run as a static website** switch turned off.

## Supported static site generators

Laravel Cloud automatically detects the following static site generators and pre-fills your configuration. Of course, you're always free to adjust the static root path and build command if your project is set up differently.

### Plain HTML

If your repository contains an `index.html` file at its root or inside a `public` directory and has no dependency manifest, such as `package.json` or `composer.json`, Cloud treats it as a plain HTML site and serves whichever directory contains `index.html`. Since plain HTML sites don't need a build step, Cloud hides the build command field.

### Astro

Cloud detects Astro from the `astro` package in your `package.json` file. Unless your Astro config sets `output: 'server'`, Cloud treats the site as static (and if it can't read the `output` setting from your config, it defaults to static as well).

For static Astro sites, Cloud enables the static website switch, serves the `dist` directory, and configures the following build command:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
npm run build -- --site "$APP_URL"
```

Cloud installs your dependencies before running the build. If your project uses Yarn, pnpm, or Bun, Cloud uses that package manager's `run build` command instead. The `--site` flag sets your site's URL using the `APP_URL` variable that Cloud provides.

### Hugo

Cloud detects Hugo from your site's configuration file, such as `hugo.toml` or `config/_default/hugo.toml`. It serves the `public` directory and builds your site with Hugo extended:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
hugo --minify
```

If your configuration file is named `config.toml`, `config.yaml`, or `config.json`, Cloud automatically adds a `--config` option pointing to it.

To choose a specific Hugo version, add a `HUGO_VERSION` environment variable, such as `HUGO_VERSION=0.168.0`. Otherwise, Cloud uses `module.hugoVersion.max` from your configuration, or falls back to Hugo 0.168.0 if that setting isn't present. Cloud also sets `HUGO_BASEURL` to your application's URL.

If your repository includes a `package.json` file, Cloud installs your JavaScript dependencies before running the build so tools like PostCSS and Tailwind CSS are ready to use.

### Jekyll

When Cloud finds the `jekyll` or `github-pages` gem in your `Gemfile` or `Gemfile.lock`, it serves the `_site` directory and runs:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
bundle install --jobs=4 --retry=3

bundle exec jekyll build
```

Cloud sets `JEKYLL_ENV=production` and `BUNDLE_WITHOUT=development:test` automatically. If your `Gemfile` places the `jekyll` gem in the `development` group, Cloud sets `BUNDLE_WITHOUT=test` instead so Bundler still installs Jekyll.

### Jigsaw

Cloud detects Jigsaw from the `tightenco/jigsaw` package in the `require` or `require-dev` section of your `composer.json` file. It serves the `build_production` directory and builds your site with:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
composer install --no-interaction --prefer-dist --optimize-autoloader

vendor/bin/jigsaw build production
```

If your `package.json` includes `@tighten/jigsaw-vite-plugin`, Cloud swaps `vendor/bin/jigsaw build production` for commands that install your JavaScript dependencies and run your `build` script instead.

### Nuxt

By default, Cloud runs Nuxt applications as a server unless you turn on the **Run as a static website** switch when creating the application. To deploy a statically generated Nuxt site, set the static root path to `.output/public` and use the following build command:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
npm ci --audit false
npx nuxt generate
```

Keep in mind that a generated site doesn't run a Nuxt server, so server routes won't execute. If you'd rather run Nuxt as a server, follow the [Nuxt deploy guide](https://laravel.com/cloud/docs/deploy-guides/nuxt).

### Pelican

Cloud detects Pelican from a `pelicanconf.py` file or a `pelican` dependency. It serves the `output` directory and builds your site using:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
pelican content -s 'publishconf.py' --extra-settings SITEURL="\"$APP_URL\""
```

Cloud uses `publishconf.py` when your repository has one, and falls back to `pelicanconf.py` otherwise. The `SITEURL` setting is populated from the `APP_URL` variable that Cloud provides.

If your dependencies don't already include Pelican, Cloud installs `pelican[markdown]` using the version in your `PELICAN_VERSION` environment variable, or Pelican 4.12.0 by default. If your dependencies do include Pelican, setting `PELICAN_VERSION` pins it to that version. Make sure `PELICAN_VERSION` is a full version number, such as `4.12.0`, or the deployment will fail.

### Zola

Cloud detects Zola from a `zola.toml` file, or from a `config.toml` file that sets `base_url` when your repository has a `content` directory and no `Cargo.toml` file. It serves the `public` directory and runs:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
zola build --base-url "$APP_URL"
```

To use a specific Zola version, set a `ZOLA_VERSION` environment variable. Otherwise, Cloud uses Zola 0.23.6 by default.
