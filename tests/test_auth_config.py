import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from auth_service import GitHubOAuthService
from config import ConfigError, build_base_url, load_config
from user_store import CURRENT_USER_KEY, USER_INDEX_KEY, UserStore


class FakeStorage:
    def __init__(self):
        self.data = {}

    def get(self, key):
        return self.data.get(key)

    def set(self, key, value):
        self.data[key] = value

    def remove(self, key):
        self.data.pop(key, None)


class FakePage:
    def __init__(self):
        self.client_storage = FakeStorage()
        self.auth = None
        self.login_calls = []
        self.logout_called = False

    def login(self, provider, **kwargs):
        self.login_calls.append((provider, kwargs))

    def logout(self):
        self.logout_called = True


class FakeUser:
    def __init__(self, data):
        self.data = data


class FakeAuthorization:
    def __init__(self, data):
        self.user = FakeUser(data)


class FakeEvent:
    def __init__(self, error="", error_description=""):
        self.error = error
        self.error_description = error_description


class ConfigTests(unittest.TestCase):
    def test_build_base_url_uses_app_base_url(self):
        with patch.dict(os.environ, {"APP_BASE_URL": "https://example.com/app/"}, clear=True):
            self.assertEqual(build_base_url(), "https://example.com/app")

    def test_load_config_without_github_env_leaves_oauth_disabled(self):
        with patch.dict(os.environ, {}, clear=True):
            config = load_config()
            self.assertIsNone(config.github_oauth)
            self.assertEqual(config.port, 8080)

    def test_load_config_requires_client_secret_when_partial_github_config_exists(self):
        with patch.dict(
            os.environ,
            {"GITHUB_CLIENT_ID": "abc", "GITHUB_REDIRECT_URI": "http://localhost:8080/oauth_callback"},
            clear=True,
        ):
            with self.assertRaises(ConfigError):
                load_config()


class UserStoreTests(unittest.TestCase):
    def test_upsert_creates_and_sets_current_user(self):
        store = UserStore(FakeStorage())
        user, created = store.upsert_github_user(
            {"id": 42, "login": "octocat", "name": "Octo Cat", "email": "octo@example.com"}
        )

        self.assertTrue(created)
        self.assertEqual(user.username, "octocat")
        self.assertIn("42", store.client_storage.get(USER_INDEX_KEY))
        self.assertEqual(store.client_storage.get(CURRENT_USER_KEY)["display_name"], "Octo Cat")


class AuthServiceTests(unittest.TestCase):
    def test_start_login_uses_expected_scope_and_does_not_store_tokens(self):
        with patch.dict(
            os.environ,
            {
                "GITHUB_CLIENT_ID": "abc",
                "GITHUB_CLIENT_SECRET": "def",
                "GITHUB_REDIRECT_URI": "http://localhost:8080/oauth_callback",
            },
            clear=True,
        ):
            config = load_config()
        page = FakePage()
        store = UserStore(page.client_storage)
        service = GitHubOAuthService(page, config, store)

        result = service.start_login()

        self.assertTrue(result.success)
        self.assertEqual(len(page.login_calls), 1)
        _, kwargs = page.login_calls[0]
        self.assertEqual(kwargs["scope"], ["read:user", "user:email"])
        self.assertIsNone(page.client_storage.get("token"))

    def test_complete_login_creates_user_from_github_profile(self):
        with patch.dict(
            os.environ,
            {
                "GITHUB_CLIENT_ID": "abc",
                "GITHUB_CLIENT_SECRET": "def",
                "GITHUB_REDIRECT_URI": "http://localhost:8080/oauth_callback",
            },
            clear=True,
        ):
            config = load_config()
        page = FakePage()
        page.auth = FakeAuthorization(
            {"id": 7, "login": "hubber", "name": "Hub User", "avatar_url": "https://example.com/a.png"}
        )
        store = UserStore(page.client_storage)
        service = GitHubOAuthService(page, config, store)

        result = service.complete_login(FakeEvent())

        self.assertTrue(result.success)
        self.assertTrue(result.created)
        self.assertEqual(result.user.id, "7")
        self.assertEqual(store.get_current_user().username, "hubber")

    def test_complete_login_returns_error_for_failed_oauth(self):
        with patch.dict(os.environ, {}, clear=True):
            config = load_config()
        page = FakePage()
        service = GitHubOAuthService(page, config, UserStore(page.client_storage))

        result = service.complete_login(FakeEvent(error="access_denied", error_description="user canceled"))

        self.assertFalse(result.success)
        self.assertIn("access_denied", result.message)


if __name__ == "__main__":
    unittest.main()
