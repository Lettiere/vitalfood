from django.contrib.staticfiles import finders
from django.test import TestCase, override_settings
import json


@override_settings(DEBUG=True)
class StaticAssetTests(TestCase):
    assets = (
        "website/css/vital-food.css",
        "dashboard/css/app.css",
        "website/js/vital-food.js",
        "dashboard/js/app.js",
        "js/pwa.js",
        "js/pwa-detection.js",
        "css/pwa-install.css",
        "pwa/icon.svg",
        "pwa/icons/vitalfood-192.png",
        "pwa/icons/vitalfood-512.png",
        "pwa/icons/vitalfood-maskable-512.png",
    )

    def test_required_assets_resolve_and_return_200(self):
        for asset in self.assets:
            with self.subTest(asset=asset):
                self.assertTrue(finders.find(asset))
                self.assertEqual(self.client.get(f"/static/{asset}").status_code, 200)

    def test_missing_asset_remains_404(self):
        self.assertEqual(self.client.get("/static/does-not-exist.css").status_code, 404)

    def test_pwa_endpoints(self):
        manifest = self.client.get("/manifest.webmanifest")
        worker = self.client.get("/service-worker.js")
        self.assertEqual(manifest.status_code, 200)
        self.assertEqual(manifest["Content-Type"], "application/manifest+json")
        self.assertIn("no-cache", manifest["Cache-Control"])
        self.assertEqual(worker.status_code, 200)
        self.assertEqual(worker["Content-Type"], "application/javascript")
        self.assertEqual(worker["Service-Worker-Allowed"], "/")
        self.assertIn("no-cache", worker["Cache-Control"])

    def test_templates_generate_expected_asset_paths(self):
        site = self.client.get("/").content.decode()
        self.assertIn('/static/website/css/vital-food.css', site)
        self.assertIn('/static/website/js/vital-food.js', site)
        self.assertIn('/static/js/pwa-detection.js', site)
        self.assertIn('id="pwa-install-modal"', site)

    def test_manifest_has_installable_icon(self):
        response = self.client.get("/manifest.webmanifest")
        manifest = json.loads(b"".join(response.streaming_content).decode())
        self.assertEqual(manifest["name"], "VitalFood")
        self.assertEqual(manifest["short_name"], "VitalFood")
        self.assertEqual(manifest["start_url"], "/")
        self.assertEqual(manifest["scope"], "/")
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual({icon["sizes"] for icon in manifest["icons"]}, {"192x192", "512x512"})
        self.assertTrue(any(icon.get("purpose") == "maskable" for icon in manifest["icons"]))
        for icon in manifest["icons"]:
            self.assertEqual(icon["type"], "image/png")
            self.assertEqual(self.client.get(icon["src"]).status_code, 200)
