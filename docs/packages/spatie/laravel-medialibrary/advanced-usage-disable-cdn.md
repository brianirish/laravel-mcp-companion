# Spatie - Advanced Usage/Disable Cdn

Source: https://spatie.be/docs/laravel-medialibrary/v11/advanced-usage/disable-cdn

SPATIE

Laravel Media Library
=====================

spatie.be/open-source

Docs

Laravel-medialibrary

Advanced-usage

Disable CDN

Disable CDN
===========

Media Library Pro loads Sortable from a CDN to power drag-and-drop sorting in its components.

If you'd rather bundle Sortable yourself, add `include_sortable_cdn_script` set to `false` in `config/media-library.php`:

```php
// config/media-library.php

'include_sortable_cdn_script' => false,
```
Then install `sortablejs` via npm and expose it on `window` in your `app.js`:

```php
import Sortable from 'sortablejs';

window.Sortable = Sortable;
```
Naming generated files

Customising database connections

Help us improve this page