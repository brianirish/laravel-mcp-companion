# Spatie - Converting Other File Types/Using Image Generators

Source: https://spatie.be/docs/laravel-medialibrary/v11/converting-other-file-types/using-image-generators

SPATIE

Laravel Media Library
=====================

spatie.be/open-source

Docs

Laravel-medialibrary

Converting-other-file-types

Using image generators

Using image generators
======================

### On this page

1. PDF
2. SVG
3. Video

Media Library converts standard images out of the box. For other file types like PDFs, SVGs, and videos, it uses **image generators** to extract a base image first, then runs your normal conversions on it.

You define conversions for these file types the exact same way as for regular images:

```php
$this->addMediaConversion('thumb')
    ->width(368)
    ->height(232)
    ->performOnCollections('videos');
```
The package ships with image generators for:

* PDF
* SVG
* Video
* WebP and AVIF (enabled automatically when your PHP/GD or Imagick build supports them)

##PDF
-----

The PDF generator requires Imagick, Ghostscript, and spatie/pdf-to-image. If you hit Ghostscript errors, check issues regarding Ghostscript.

By default, Media Library generates the thumbnail from the first page. Use `pdfPageNumber()` on your conversion to pick a different page:

```php
$this->addMediaConversion('thumb')
    ->width(368)
    ->height(232)
    ->pdfPageNumber(2);
```
##SVG
-----

Converting SVG files only requires Imagick.

Be careful if you let users upload SVGs. Because SVGs are XML, Imagick may try to load external references inside them depending on your server's ImageMagick configuration. If you accept untrusted SVGs, harden your ImageMagick `policy.xml` (for example, by disabling the `SVG`, `URL`, and `HTTPS` coders), keep ImageMagick and its delegates up to date, or sanitize/reject SVGs before storing them. See the ImageMagick security policy documentation for details.

##Video
-------

The video generator uses PHP-FFMpeg:

```php
composer require php-ffmpeg/php-ffmpeg
```
You also need `ffmpeg` and `ffprobe` installed on your server (see FFmpeg's download page). You can configure binary paths, timeouts, and thread limits via `ffmpeg_path`, `ffprobe_path`, `ffmpeg_timeout`, and `ffmpeg_threads` in `config/media-library.php`.

Use `extractVideoFrameAtSecond()` to pick which timestamp to capture (defaults to `0`, supports floats):

```php
$this->addMediaConversion('thumb')
    ->width(368)
    ->height(232)
    ->extractVideoFrameAtSecond(20)
    ->performOnCollections('videos');
```
Once generated, you can use the thumbnail as a `poster` on a `<video>` tag:

```php
<video controls poster="{{ $video->getUrl('thumb') }}">
    <source src="{{ $video->getUrl() }}" type="video/mp4">
    Your browser does not support the video tag.
</video>
```
Responsive images demo

Creating a custom image generator

Help us improve this page