"""Tests for community package documentation fetching."""

import pytest
import json
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from laravel_mcp_companion.docs_updater import CommunityPackageFetcher, DocumentationSourceType


class TestCommunityPackageFetcher:
    """Test community package documentation fetching functionality."""
    
    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for testing."""
        with tempfile.TemporaryDirectory() as temp:
            yield Path(temp)
    
    @pytest.fixture
    def fetcher(self, temp_dir):
        """Create a CommunityPackageFetcher instance."""
        return CommunityPackageFetcher(temp_dir)
    
    def test_init(self, fetcher, temp_dir):
        """Test CommunityPackageFetcher initialization."""
        assert fetcher.target_dir == temp_dir
        assert fetcher.cache_duration == 86400
        assert fetcher.max_retries == 3
        assert (temp_dir / "packages").exists()
    
    def test_list_available_packages(self, fetcher):
        """Test listing available packages."""
        packages = fetcher.list_available_packages()
        assert "spatie" in packages
        assert "livewire" in packages
        assert "inertia" in packages
        assert "filament" in packages
        assert "pest" in packages
        assert "debugbar" in packages
        assert "ide-helper" in packages
        assert len(packages) == 7
    
    def test_get_package_cache_path(self, fetcher, temp_dir):
        """Test getting package cache path."""
        # Test main package
        path = fetcher.get_package_cache_path("livewire")
        assert path == temp_dir / "packages" / "livewire"
        assert path.exists()
        
        # Test sub-package
        sub_path = fetcher.get_package_cache_path("spatie", "laravel-permission")
        assert sub_path == temp_dir / "packages" / "spatie" / "laravel-permission"
        assert sub_path.exists()
    
    def test_get_cache_metadata_path(self, fetcher, temp_dir):
        """Test getting cache metadata path."""
        # Test main package
        path = fetcher.get_cache_metadata_path("livewire")
        assert path == temp_dir / "packages" / "livewire" / ".metadata" / "cache.json"
        
        # Test sub-package
        sub_path = fetcher.get_cache_metadata_path("spatie", "laravel-permission")
        assert sub_path == temp_dir / "packages" / "spatie" / "laravel-permission" / ".metadata" / "cache.json"
    
    def test_is_cache_valid_no_metadata(self, fetcher):
        """Test cache validation when no metadata exists."""
        assert not fetcher.is_cache_valid("livewire")
    
    def test_is_cache_valid_expired(self, fetcher, temp_dir):
        """Test cache validation with expired cache."""
        import time
        import os
        
        # Create expired metadata
        metadata_path = fetcher.get_cache_metadata_path("livewire")
        metadata_path.parent.mkdir(parents=True, exist_ok=True)
        
        metadata = {
            "cache_time": time.time() - 86401  # 1 second past expiration
        }
        
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)
        
        # Set file modification time to be expired
        old_time = time.time() - 86401  # 1 second past expiration
        os.utime(metadata_path, (old_time, old_time))
        
        assert not fetcher.is_cache_valid("livewire")
    
    def test_is_cache_valid_fresh(self, fetcher, temp_dir):
        """Test cache validation with fresh cache."""
        import time
        
        # Create fresh metadata
        metadata_path = fetcher.get_cache_metadata_path("livewire")
        metadata_path.parent.mkdir(parents=True, exist_ok=True)
        
        metadata = {
            "cache_time": time.time() - 3600  # 1 hour ago
        }
        
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)
        
        assert fetcher.is_cache_valid("livewire")
    
    def test_fetch_package_docs_unknown_package(self, fetcher):
        """Test fetching docs for unknown package."""
        assert not fetcher.fetch_package_docs("unknown-package")
    
    def test_fetch_package_docs_with_cache(self, fetcher, temp_dir):
        """Test fetching docs when cache is valid."""
        # Create valid cache
        import time
        metadata_path = fetcher.get_cache_metadata_path("livewire")
        metadata_path.parent.mkdir(parents=True, exist_ok=True)
        
        metadata = {
            "cache_time": time.time() - 3600  # 1 hour ago
        }
        
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)
        
        # Should return True without fetching
        assert fetcher.fetch_package_docs("livewire")
    
    @patch('urllib.request.urlopen')
    def test_fetch_and_process_content(self, mock_urlopen, fetcher):
        """Test content fetching and processing."""
        # Mock response
        mock_response = MagicMock()
        mock_response.read.return_value = b'''
        <html>
        <body>
            <nav>Navigation content</nav>
            <main>
                <h1>Test Documentation</h1>
                <p>This is test content.</p>
                <pre><code class="language-php">
                    echo "Hello World";
                </code></pre>
            </main>
            <footer>Footer content</footer>
        </body>
        </html>
        '''
        mock_response.__enter__.return_value = mock_response
        mock_urlopen.return_value = mock_response
        
        content = fetcher._fetch_and_process_content("https://example.com", "test", "section")
        
        assert content is not None
        assert "# Test - Section" in content
        assert "Source: https://example.com" in content
        assert "Test Documentation" in content
        assert "This is test content." in content
        assert "echo \"Hello World\";" in content
        assert "Navigation content" not in content  # nav removed
        assert "Footer content" not in content  # footer removed
    
    def test_clean_markdown_content(self, fetcher):
        """Test markdown content cleaning."""
        dirty_content = """Too many blank lines



```

Code block
```

Trailing spaces     
More content"""
        
        clean = fetcher._clean_markdown_content(dirty_content)
        
        assert "\n\n\n" not in clean  # No triple newlines
        assert "Trailing spaces\nMore content" in clean  # Trailing whitespace removed
        assert "```\nCode block" in clean  # Code block cleaned
    
    def test_spatie_package_structure(self, fetcher):
        """Test Spatie package structure."""
        spatie_config = fetcher.community_packages["spatie"]
        
        assert spatie_config["name"] == "Spatie Packages"
        assert spatie_config["type"] == DocumentationSourceType.COMMUNITY_PACKAGE
        assert "packages" in spatie_config
        
        # Check sub-packages
        packages = spatie_config["packages"]
        assert "laravel-permission" in packages
        assert "laravel-medialibrary" in packages
        assert "laravel-backup" in packages
        
        # Check a sub-package structure
        permission = packages["laravel-permission"]
        assert permission["name"] == "Laravel Permission"
        assert "docs_url" in permission
        assert "sections" in permission
        assert "introduction" in permission["sections"]
    
    def test_fetch_all_packages(self, fetcher):
        """Test fetching all packages with mocked responses."""
        with patch.object(fetcher, 'fetch_package_docs') as mock_fetch:
            mock_fetch.return_value = True
            
            results = fetcher.fetch_all_packages()
            
            assert len(results) == 7
            assert all(results.values())
            assert mock_fetch.call_count == 7
    
    def test_fetch_inertia_docs_from_llms_index(self, fetcher, monkeypatch):
        """The fetcher discovers pages from llms.txt and saves clean markdown.

        The index fixture was recorded in 2026-12, after the docs moved under
        laravel.com: its links are site-relative ("/inertia/docs/3.x/
        routing.md"). The page fixture, from 2026-08, opens with the banner
        blockquote the site used to serve, which is stripped.
        """
        from tests.conftest import load_fixture, urlopen_returning

        monkeypatch.setattr(
            "laravel_mcp_companion.docs_updater.urllib.request.urlopen",
            urlopen_returning(b"", url_map={
                "docs/llms.txt": load_fixture("inertia_llms.txt").encode(),
                ".md": load_fixture("inertia_routing.md").encode(),
            }),
        )
        config = fetcher.community_packages["inertia"]
        assert fetcher._fetch_inertia_docs(config) is True

        package_dir = fetcher.get_package_cache_path("inertia")
        routing = package_dir / "routing.md"
        assert routing.exists()
        content = routing.read_text()
        assert content.startswith("Source: https://laravel.com/inertia/docs/3.x/routing.md")
        assert "# Routing" in content
        assert "Documentation Index" not in content  # banner stripped

        import json as json_mod
        meta = json_mod.loads(fetcher.get_cache_metadata_path("inertia").read_text())
        assert meta["success_rate"] == 1.0
        assert meta["source_type"] == "llms_index"
        assert meta["total_sections"] == 53
        assert meta["version"] == "3.x"
        assert len(list(package_dir.glob("*.md"))) == 53

    def test_inertia_saves_only_the_newest_version_listed_in_the_index(self, fetcher, monkeypatch):
        """The index lists every maintained major version (v3, then v2, then
        v1) and pages are saved by their final URL segment, so the versions
        collide and the last one fetched won: routing.md came out as the v1
        page, complete with its "no longer maintained" warning."""
        from tests.conftest import urlopen_returning

        def page(version):
            return f"# Routing\n\nThis is the Inertia {version} routing guide. ".encode() + b"Details. " * 20

        index = (
            "- [Routing](/inertia/docs/3.x/the-basics/routing.md)\n"
            "- [Layouts](/inertia/docs/3.x/the-basics/layouts.md)\n"
            "- [Routing](/inertia/docs/2.x/the-basics/routing.md)\n"
            "- [Routing](/inertia/docs/1.x/the-basics/routing.md)\n"
        )
        monkeypatch.setattr(
            "laravel_mcp_companion.docs_updater.urllib.request.urlopen",
            urlopen_returning(b"", url_map={
                "docs/llms.txt": index.encode(),
                "docs/3.x/": page("v3"),
                # v2 and v1 are deliberately unmapped: requesting them fails the test.
            }),
        )
        assert fetcher._fetch_inertia_docs(fetcher.community_packages["inertia"]) is True

        package_dir = fetcher.get_package_cache_path("inertia")
        assert "Inertia v3 routing guide" in (package_dir / "routing.md").read_text()
        assert sorted(p.name for p in package_dir.glob("*.md")) == ["layouts.md", "routing.md"]

        import json as json_mod
        meta = json_mod.loads(fetcher.get_cache_metadata_path("inertia").read_text())
        assert meta["total_sections"] == 2
        assert meta["success_rate"] == 1.0

    def test_inertia_refresh_prunes_pages_dropped_from_the_index(self, fetcher, monkeypatch):
        """A page the index no longer lists must not stay searchable after a
        complete refresh — unified search indexes this directory recursively."""
        from tests.conftest import load_fixture, urlopen_returning

        stale = fetcher.get_package_cache_path("inertia") / "removed-upstream.md"
        stale.write_text("Source: old\n\n# Removed\n\nStale content.\n")

        monkeypatch.setattr(
            "laravel_mcp_companion.docs_updater.urllib.request.urlopen",
            urlopen_returning(b"", url_map={
                "docs/llms.txt": load_fixture("inertia_llms.txt").encode(),
                ".md": load_fixture("inertia_routing.md").encode(),
            }),
        )
        assert fetcher._fetch_inertia_docs(fetcher.community_packages["inertia"]) is True
        assert not stale.exists()
        assert (fetcher.get_package_cache_path("inertia") / "routing.md").exists()

    def test_inertia_partial_fetch_does_not_prune(self, fetcher, monkeypatch):
        """Failing to replace docs is no excuse to delete them."""
        from tests.conftest import load_fixture, urlopen_returning

        stale = fetcher.get_package_cache_path("inertia") / "removed-upstream.md"
        stale.write_text("Source: old\n\n# Removed\n\nStale content.\n")

        real = urlopen_returning(b"", url_map={
            "docs/llms.txt": load_fixture("inertia_llms.txt").encode(),
            "routing.md": load_fixture("inertia_routing.md").encode(),
        })

        def flaky(request, *a, **k):
            # Index and routing succeed; every other page 404s.
            return real(request)

        monkeypatch.setattr("laravel_mcp_companion.docs_updater.urllib.request.urlopen", flaky)
        fetcher._fetch_inertia_docs(fetcher.community_packages["inertia"])
        assert stale.exists()

    def test_llms_index_relative_links_resolve_and_stay_on_the_docs_path(self, temp_dir):
        """Relative links are resolved against the index URL before the
        docs-path check, so one that points elsewhere -- another path on
        the same host, another host, or out of the docs through "../" -- is
        still refused rather than fetched."""
        from laravel_mcp_companion.docs_updater import fetch_llms_index_docs

        prefix = "https://laravel.com/inertia/docs/"
        index = (
            "- [Routing](/inertia/docs/3.x/routing.md)\n"
            "- [Pages](3.x/pages.md)\n"
            "- [Absolute](https://laravel.com/inertia/docs/3.x/forms.md)\n"
            "- [Forge](/forge/docs/servers.md)\n"
            "- [Other host](//evil.example/inertia/docs/3.x/x.md)\n"
            "- [Escape](/inertia/docs/../../forge/docs/secret.md)\n"
            "- [Off site](https://evil.example/inertia/docs/3.x/y.md)\n"
        )
        requested = []

        def fetch(url: str) -> bytes:
            requested.append(url)
            if url.endswith("llms.txt"):
                return index.encode()
            return ("# Page\n\n" + "Words about Inertia. " * 10).encode()

        result = fetch_llms_index_docs("Inertia.js", f"{prefix}llms.txt", prefix, temp_dir, fetch)

        assert result is not None
        assert result["version"] == "3.x"
        assert result["sections"] == ["routing", "pages", "forms"]
        assert requested[1:] == [
            f"{prefix}3.x/routing.md",
            f"{prefix}3.x/pages.md",
            f"{prefix}3.x/forms.md",
        ]

    def test_fetch_inertia_docs_empty_index_fails(self, fetcher, monkeypatch):
        from tests.conftest import urlopen_returning

        monkeypatch.setattr(
            "laravel_mcp_companion.docs_updater.urllib.request.urlopen",
            urlopen_returning(b"# No links here at all\n"),
        )
        config = fetcher.community_packages["inertia"]
        assert fetcher._fetch_inertia_docs(config) is False

    def test_inertia_configuration_structure(self, fetcher):
        """The config carries the llms index, not the deleted JSX repo."""
        inertia_config = fetcher.community_packages["inertia"]

        assert inertia_config["name"] == "Inertia.js"
        assert inertia_config["type"] == DocumentationSourceType.DIRECT_URL
        # The docs moved under laravel.com in 2026-12. The index's links are
        # relative, so it must name the final URL, not the old redirect.
        assert inertia_config["llms_index"] == "https://laravel.com/inertia/docs/llms.txt"
        assert inertia_config["llms_page_prefix"] == "https://laravel.com/inertia/docs/"
        assert "repo" not in inertia_config
    
    def test_livewire_configuration_fixed(self, fetcher):
        """Test that Livewire configuration has been fixed to remove 404 sections."""
        livewire_config = fetcher.community_packages["livewire"]
        sections = livewire_config["sections"]
        
        # Check that problematic sections are removed
        assert "file-uploads" not in sections  # Should be "uploads"
        assert "file-downloads" not in sections  # Should be "downloads"  
        assert "alpine-js" not in sections  # Should be "alpine"
        assert "flash-messages" not in sections  # Doesn't exist
        assert "traits" not in sections  # Doesn't exist
        assert "javascript-hooks" not in sections  # Consolidated into "javascript"
        assert "defer" not in sections  # Consolidated into "javascript"
        assert "entangle" not in sections  # Consolidated into "javascript"
        assert "reactive" not in sections  # Consolidated into "javascript"
        assert "spa-mode" not in sections  # Covered by "navigate"
        
        # Check that correct sections exist
        assert "uploads" in sections
        assert "downloads" in sections
        assert "alpine" in sections
        assert "javascript" in sections
        assert "navigate" in sections
    
    def test_simplified_update_behavior(self, fetcher):
        """Test that the simplified --update parameter updates everything."""
        # The --update parameter should update all packages
        available_packages = fetcher.list_available_packages()
        assert len(available_packages) == 7  # All packages should be updated
        assert "spatie" in available_packages
        assert "livewire" in available_packages
        assert "inertia" in available_packages
        assert "filament" in available_packages
        assert "pest" in available_packages
        assert "debugbar" in available_packages
        assert "ide-helper" in available_packages