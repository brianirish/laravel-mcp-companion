# Spatie - Downloading Media/Downloading A Single File

Source: https://spatie.be/docs/laravel-medialibrary/v11/downloading-media/downloading-a-single-file

SPATIE

Laravel Media Library
=====================

spatie.be/open-source

Docs

Laravel-medialibrary

Downloading-media

Downloading a single file

Downloading a single file
=========================

### On this page

1. Are you a visual learner?

`Media` implements Laravel's `Responsable` interface, so you can return a `Media` instance straight from a controller to stream it as a download:

```php
use Spatie\MediaLibrary\MediaCollections\Models\Media;

class DownloadMediaController
{
    public function show(Media $mediaItem)
    {
        return $mediaItem;
    }
}
```
If you want to render the file inline in the browser (for example, opening a PDF in a tab) or stream a specific conversion, see outputting media.

For full control over a local file response, you can also return Laravel's download helper directly:

```php
use Spatie\MediaLibrary\MediaCollections\Models\Media;

class DownloadMediaController
{
    public function show(Media $mediaItem)
    {
        return response()->download($mediaItem->getPath(), $mediaItem->file_name);
    }
}
```
##Are you a visual learner?
---------------------------

Here's a video that shows how to download files.

Want to see more videos like this? Check out our free video course on how to use Laravel Media Library.

Creating a custom image generator

Downloading multiple files

Help us improve this page