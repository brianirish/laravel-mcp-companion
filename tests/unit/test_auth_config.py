"""OAuth 2.1 resource-server configuration (HTTP transport).

The server validates bearer tokens; it never issues them. Misconfiguration
must fail at startup, not at request time: an auth setup that half-works is
worse than none because it presents as protection.
"""

import argparse

import httpx
import pytest

from laravel_mcp_companion.server import build_auth_provider, create_mcp_server


def make_args(**overrides):
    defaults = {
        "transport": "http",
        "auth_jwks_uri": None,
        "auth_issuer": None,
        "auth_audience": None,
        "auth_required_scope": [],
    }
    defaults.update(overrides)
    return argparse.Namespace(**defaults)


class TestBuildAuthProvider:
    def test_no_auth_config_returns_none(self):
        assert build_auth_provider(make_args()) is None

    def test_jwks_requires_issuer_and_audience(self):
        with pytest.raises(SystemExit):
            build_auth_provider(make_args(auth_jwks_uri="https://as.example/jwks"))

    def test_jwks_with_issuer_but_no_audience_refused(self):
        with pytest.raises(SystemExit):
            build_auth_provider(make_args(
                auth_jwks_uri="https://as.example/jwks",
                auth_issuer="https://as.example",
            ))

    def test_jwt_verifier_built_when_fully_configured(self):
        from fastmcp.server.auth.providers.jwt import JWTVerifier

        provider = build_auth_provider(make_args(
            auth_jwks_uri="https://as.example/jwks",
            auth_issuer="https://as.example",
            auth_audience="laravel-mcp-companion",
            auth_required_scope=["mcp:read"],
        ))
        assert isinstance(provider, JWTVerifier)
        assert provider.required_scopes == ["mcp:read"]

    def test_static_tokens_build_a_static_verifier(self, monkeypatch):
        from fastmcp.server.auth.providers.jwt import StaticTokenVerifier

        monkeypatch.setenv("AUTH_STATIC_TOKENS", "sekrit:client-a,other:client-b")
        provider = build_auth_provider(make_args())
        assert isinstance(provider, StaticTokenVerifier)

    def test_static_and_jwks_are_mutually_exclusive(self, monkeypatch):
        monkeypatch.setenv("AUTH_STATIC_TOKENS", "sekrit:client-a")
        with pytest.raises(SystemExit):
            build_auth_provider(make_args(
                auth_jwks_uri="https://as.example/jwks",
                auth_issuer="https://as.example",
                auth_audience="laravel-mcp-companion",
            ))

    def test_malformed_static_tokens_refused(self, monkeypatch):
        monkeypatch.setenv("AUTH_STATIC_TOKENS", "token-without-client-id")
        with pytest.raises(SystemExit):
            build_auth_provider(make_args())

    def test_auth_on_stdio_warns_and_is_ignored(self, monkeypatch, caplog):
        monkeypatch.setenv("AUTH_STATIC_TOKENS", "sekrit:client-a")
        provider = build_auth_provider(make_args(transport="stdio"))
        assert provider is None
        assert any("stdio" in r.message for r in caplog.records)


class TestHTTPAuthBehavior:
    @pytest.fixture
    def authed_app(self, test_docs_dir, monkeypatch):
        monkeypatch.setenv("AUTH_STATIC_TOKENS", "sekrit:client-a")
        provider = build_auth_provider(make_args())
        server = create_mcp_server(
            "TestServer", test_docs_dir, "12.x", transform_mode=None, auth=provider
        )
        return server.http_app()

    async def test_request_without_token_gets_401_with_www_authenticate(self, authed_app):
        transport = httpx.ASGITransport(app=authed_app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://localhost", follow_redirects=True
        ) as client:
            res = await client.post(
                "/mcp/",
                json={"jsonrpc": "2.0", "id": 1, "method": "ping"},
                headers={"accept": "application/json, text/event-stream"},
            )
            assert res.status_code == 401
            assert "www-authenticate" in {k.lower() for k in res.headers}

    async def test_request_with_valid_token_is_not_rejected(self, authed_app):
        transport = httpx.ASGITransport(app=authed_app)
        # ASGITransport does not run the lifespan; the MCP session manager
        # needs it, so enter it explicitly.
        async with authed_app.router.lifespan_context(authed_app):
            async with httpx.AsyncClient(
                transport=transport, base_url="http://localhost", follow_redirects=True
            ) as client:
                res = await client.post(
                    "/mcp/",
                    json={"jsonrpc": "2.0", "id": 1, "method": "ping"},
                    headers={
                        "accept": "application/json, text/event-stream",
                        "authorization": "Bearer sekrit",
                    },
                )
                assert res.status_code != 401


class TestATokenMustSayWhenItExpires:
    """FastMCP checks `exp` only when a token has one, and FastMCP 3 never
    reads `nbf`. A signed token with no expiry worked for ever."""

    ISSUER = "https://auth.example"
    AUDIENCE = "laravel-mcp-companion"

    @pytest.fixture(scope="class")
    def keys(self):
        from fastmcp.server.auth.providers.jwt import RSAKeyPair

        return RSAKeyPair.generate()

    @pytest.fixture
    def verifier(self, keys):
        from fastmcp.server.auth.providers.jwt import JWTVerifier

        from laravel_mcp_companion.server import harden_verifier

        return harden_verifier(
            JWTVerifier(public_key=keys.public_key, issuer=self.ISSUER, audience=self.AUDIENCE),
            require_expiry=True,
        )

    def token(self, keys, **claims):
        return keys.create_token(issuer=self.ISSUER, audience=self.AUDIENCE, additional_claims=claims)

    def without_expiry(self, keys):
        """Signed like any other, with the exp claim left out."""
        import time

        from joserfc import jwt
        from joserfc.jwk import RSAKey

        payload = {"sub": "someone", "iss": self.ISSUER, "aud": self.AUDIENCE, "iat": int(time.time())}
        key = RSAKey.import_key(keys.private_key.get_secret_value())
        return jwt.encode({"alg": "RS256"}, payload, key, algorithms=["RS256"])

    async def test_an_ordinary_token_is_accepted(self, keys, verifier):
        assert await verifier.verify_token(self.token(keys)) is not None

    async def test_a_token_with_no_expiry_is_refused(self, keys, verifier):
        assert await verifier.verify_token(self.without_expiry(keys)) is None

    async def test_fastmcp_alone_would_have_accepted_it(self, keys):
        """If this starts failing, FastMCP has begun to require exp itself."""
        from fastmcp.server.auth.providers.jwt import JWTVerifier

        bare = JWTVerifier(public_key=keys.public_key, issuer=self.ISSUER, audience=self.AUDIENCE)

        assert await bare.verify_token(self.without_expiry(keys)) is not None

    async def test_a_token_that_is_not_valid_yet_is_refused(self, keys, verifier):
        import time

        assert await verifier.verify_token(self.token(keys, nbf=int(time.time()) + 3600)) is None

    async def test_a_clock_a_few_seconds_ahead_is_allowed_for(self, keys, verifier):
        import time

        assert await verifier.verify_token(self.token(keys, nbf=int(time.time()) + 5)) is not None

    async def test_a_not_before_time_that_cannot_be_read_is_refused(self, keys, verifier):
        assert await verifier.verify_token(self.token(keys, nbf="soon")) is None

    def test_the_jwks_verifier_is_built_to_require_it(self):
        provider = build_auth_provider(make_args(
            auth_jwks_uri="https://auth.example/jwks.json", auth_issuer=self.ISSUER, auth_audience=self.AUDIENCE,
        ))

        assert provider.verify_token.__closure__ is not None
        assert True in [cell.cell_contents for cell in provider.verify_token.__closure__]

    async def test_a_static_token_needs_no_expiry(self, monkeypatch):
        monkeypatch.setenv("AUTH_STATIC_TOKENS", "sekrit:someone")

        provider = build_auth_provider(make_args())

        assert await provider.verify_token("sekrit") is not None
