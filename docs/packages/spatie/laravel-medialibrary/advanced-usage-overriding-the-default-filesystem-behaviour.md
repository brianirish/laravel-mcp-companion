# Spatie - Advanced Usage/Overriding The Default Filesystem Behaviour

Source: https://spatie.be/docs/laravel-medialibrary/v11/advanced-usage/overriding-the-default-filesystem-behaviour

SPATIE

Laravel Media Library
=====================

spatie.be/open-source

Docs

Laravel-medialibrary

Advanced-usage

Overriding default filesystem behavior

Overriding default filesystem behavior
======================================

`Spatie\MediaLibrary\MediaCollections\Filesystem` handles adding, copying, renaming, and deleting files across your configured disks.

If you need to change how those operations work, extend `Spatie\MediaLibrary\MediaCollections\Filesystem` and bind your subclass in `AppServiceProvider`:

```php
use App\CustomFilesystem;
use Illuminate\Support\ServiceProvider;
use Spatie\MediaLibrary\MediaCollections\Filesystem;

class AppServiceProvider extends ServiceProvider
{
    public function register(): void
    {
        $this->app->bind(Filesystem::class, CustomFilesystem::class);
    }
}
```
Generally speaking, you don't want to mess with this class, so only override it if you know what you're doing.

Generating custom URLs

Naming generated files

Help us improve this page