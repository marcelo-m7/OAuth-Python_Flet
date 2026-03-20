import os
import unittest
from unittest.mock import patch

from src.config import ConfigError, build_base_url, get_github_oauth_config


class ConfigTests(unittest.TestCase):
    def test_build_base_url_prefers_app_base_url(self):
        with patch.dict(os.environ, {"APP_BASE_URL": "https://example.com/"}, clear=True):
            self.assertEqual(build_base_url(), "https://example.com")

    def test_get_github_oauth_config_uses_redirect_env(self):
        env = {
            "GITHUB_CLIENT_ID": "abc",
            "GITHUB_CLIENT_SECRET": "secret",
            "GITHUB_REDIRECT_URI": "https://example.com/oauth_callback",
        }
        with patch.dict(os.environ, env, clear=True):
            cfg = get_github_oauth_config()
        self.assertEqual(cfg.client_id, "abc")
        self.assertEqual(cfg.redirect_uri, "https://example.com/oauth_callback")

    def test_missing_oauth_values_raise(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ConfigError):
                get_github_oauth_config()


if __name__ == "__main__":
    unittest.main()
