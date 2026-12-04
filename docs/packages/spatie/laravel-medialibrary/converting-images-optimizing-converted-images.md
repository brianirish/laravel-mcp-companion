# Spatie - Converting Images/Optimizing Converted Images

Source: https://spatie.be/docs/laravel-medialibrary/v11/converting-images/optimizing-converted-images

SPATIE

Laravel Media Library
=====================

spatie.be/open-source

Docs

Laravel-medialibrary

Converting-images

Optimizing converted images

Optimizing converted images
===========================

### On this page

1. Are you a visual learner?
2. Which tools do what?

Media Library automatically shrinks converted images by running them through a chain of image optimization binaries.

Optimization only applies to converted images; your original files are left untouched. To skip optimization for a specific conversion, chain `nonOptimized()`:

```php
public function registerMediaConversions(?Media $media = null): void
{
    $this->addMediaConversion('thumb')
        ->width(368)
        ->height(232)
        ->sharpen(10)
        ->nonOptimized();
}
```
The package uses these optimizers when they are available on your server:

* JpegOptim
* Optipng
* Pngquant 2
* SVGO
* Gifsicle
* cwebp
* Avifenc

See the installation page for how to install them.

##Are you a visual learner?
---------------------------

Here's a video that shows how to optimize images.

Want to see more videos like this? Check out our free video course on how to use Laravel Media Library.

##Which tools do what?
----------------------

Media Library picks the right optimizer for each image format automatically. You can customize any of these arguments under `image_optimizers` in `config/media-library.php`.

### ##JPGs

JPGs run through JpegOptim with:

* `-m85`: sets the maximum quality to 85%
* `--force`: ensures progressive encoding runs even if the output is slightly larger
* `--strip-all`: strips metadata such as comments and EXIF data
* `--all-progressive`: produces a progressive JPEG

### ##PNGs

PNGs run through two tools in sequence. First, Pngquant 2 (a lossy compressor) runs with `--force`. Then Optipng runs with:

* `-i0`: produces a non-interlaced image
* `-o2`: sets optimization level 2
* `-quiet`: suppresses output

### ##SVGs

SVGs are minified with SVGO using its defaults, except `--disable=cleanupIDs` because stripping IDs can break pages that render multiple SVGs.

Note that SVGO can occasionally break complex SVGs. Sara Soueidan has a great write-up on SVGO if you run into issues.

### ##GIFs

GIFs are optimized with Gifsicle using `-b` (modify in place) and `-O3` (maximum compression).

### ##WebP

WebP images are optimized with cwebp using `-m 6 -pass 10 -mt -q 90`.

### ##AVIF

AVIF images are optimized with Avifenc using constant quality (`-a cq-level=23 -a end-usage=q`), SSIM tuning (`-a tune=ssim`), and all available CPU cores (`-j all`).

Retrieving converted images

Regenerating images

Help us improve this page