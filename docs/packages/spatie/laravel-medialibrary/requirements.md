# Spatie - Requirements

Source: https://spatie.be/docs/laravel-medialibrary/v11/requirements

SPATIE

Laravel Media Library
=====================

spatie.be/open-source

Docs

Laravel-medialibrary

Requirements

Requirements
============

### On this page

1. Older versions

Laravel Media Library requires **PHP 8.2+** and **Laravel 12+**, along with the `exif`, `fileinfo`, and `json` PHP extensions (most PHP setups already include these).

To create image conversions, you need at least one supported image driver installed on your server: **GD** (default), **Imagick**, or **vips** (configured via `image_driver` in `config/media-library.php`).

Extra dependencies for non-image formats:

* **PDF thumbnails**: Imagick, Ghostscript, and `spatie/pdf-to-image`
* **SVG thumbnails**: Imagick
* **Video thumbnails**: `ffmpeg` and `php-ffmpeg/php-ffmpeg`

If you run into trouble with Ghostscript when converting PDFs, check issues regarding Ghostscript.

##Older versions
----------------

If your project doesn't meet these requirements, you can use an older version of the package. We only actively maintain the latest major version of Media Library.

Questions and issues

Upgrading

Help us improve this page