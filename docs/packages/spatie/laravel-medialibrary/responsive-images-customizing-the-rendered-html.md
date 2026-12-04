# Spatie - Responsive Images/Customizing The Rendered Html

Source: https://spatie.be/docs/laravel-medialibrary/v11/responsive-images/customizing-the-rendered-html

SPATIE

Laravel Media Library
=====================

spatie.be/open-source

Docs

Laravel-medialibrary

Responsive-images

Customizing the rendered HTML

Customizing the rendered HTML
=============================

Whenever you output a `Media` instance in a Blade view, Media Library renders an `<img>` tag with `src`, `srcset`, and `alt` attributes. You can customize those views by publishing them:

```php
php artisan vendor:publish --provider="Spatie\MediaLibrary\MediaLibraryServiceProvider" --tag="media-library-views"
```
This publishes four Blade files to `resources/views/vendor/media-library`:

* `image.blade.php`: renders media without responsive images
* `responsiveImage.blade.php`: renders media with responsive images and no tiny placeholder
* `responsiveImageWithPlaceholder.blade.php`: renders media with responsive images and a tiny placeholder
* `placeholderSvg.blade.php`: renders the inline base64 SVG wrapper used for the tiny placeholder

Edit these published views to your heart's content.

Using your own width calculator

Generating your own tiny placeholder

Help us improve this page