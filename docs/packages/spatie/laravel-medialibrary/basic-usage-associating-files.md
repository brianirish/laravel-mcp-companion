# Spatie - Basic Usage/Associating Files

Source: https://spatie.be/docs/laravel-medialibrary/v11/basic-usage/associating-files

SPATIE

Laravel Media Library
=====================

spatie.be/open-source

Docs

Laravel-medialibrary

Basic-usage

Associating files

Associating files
=================

### On this page

1. Attaching media to an unsaved model
2. Validating uploads
3. Are you a visual learner?

You can associate a file with a model like this:

```php
$yourModel = YourModel::find(1);
$yourModel
    ->addMedia($pathToFile)
    ->toMediaCollection();
```
The file is now associated with `$yourModel` and **moved** to the configured disk, which deletes the original file at `$pathToFile`.

If you want to keep the original file in place instead of moving it, chain `preservingOriginal()` (or use `copyMedia($pathToFile)`):

```php
$yourModel
    ->addMedia($pathToFile)
    ->preservingOriginal()
    ->toMediaCollection();
```
You can also add a remote file by URL:

```php
$url = 'https://example.com/images/mountain.jpg';
$yourModel
    ->addMediaFromUrl($url)
    ->toMediaCollection();
```
If a file already lives on one of your Laravel storage disks, add it with `addMediaFromDisk()`:

```php
$yourModel
    ->addMediaFromDisk('/path/to/file', 's3')
    ->toMediaCollection();
```
Just like `addMedia()`, `addMediaFromDisk()` deletes the source file on that disk after copying it unless you chain `preservingOriginal()`.

##Attaching media to an unsaved model
-------------------------------------

You can also call `addMedia()->toMediaCollection()` on a model that hasn't been saved yet. Media Library holds on to the pending attachment and stores the file once you call `$yourModel->save()`.

##Validating uploads
--------------------

By default, Media Library blocks filenames that contain potentially executable extensions such as `.php`, `.phtml`, `.phar`, or `.htaccess` (configured via `disallowed_extensions` in `config/media-library.php`). You can also enable a strict extension allowlist with `allowed_extensions`, or restrict a collection by MIME type with `acceptsMimeTypes()` or `acceptsFile()`.

Still, whenever you accept file uploads from users, validate them in your request first using Laravel's file validation rules before passing them to Media Library.

##Are you a visual learner?
---------------------------

Here's a video that shows how to associate files.

Want to see more videos like this? Check out our free video course on how to use Laravel Media Library.

Preparing your model

Retrieving media

Help us improve this page