import gzip
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

from scripts import store_insights


def response(results):
    return io.BytesIO(
        json.dumps({"results": results, "resultCount": len(results)}).encode()
    )


class StoreInsightsTest(unittest.TestCase):
    def setUp(self):
        self.stdout = self.enterContext(patch("sys.stdout", new_callable=io.StringIO))
        self.stderr = self.enterContext(patch("sys.stderr", new_callable=io.StringIO))
        self.env = self.enterContext(patch.dict("os.environ", clear=True))
        self.urlopen = self.enterContext(
            patch("scripts.store_insights.request.urlopen")
        )
        self.temp_dir = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def test_country_summary_json(self):
        self.urlopen.side_effect = [
            response(
                [
                    {"trackId": 123, "version": "9.9"},
                    {
                        "trackId": 6839970208,
                        "version": "2.1.0",
                        "averageUserRating": 4.25,
                        "userRatingCount": 48,
                        "averageUserRatingForCurrentVersion": 5,
                        "userRatingCountForCurrentVersion": 2,
                    },
                ]
            ),
            response(
                [{"trackId": 6839970208, "version": "2.1.0", "userRatingCount": 0}]
            ),
            response([]),
        ]

        self.assertEqual(
            store_insights.main(
                ["--countries", "us", "KR", "US", "JP", "--format", "json"]
            ),
            0,
        )
        report = json.loads(self.stdout.getvalue())
        self.assertEqual(
            report,
            {
                "public_app_store": [
                    {
                        "country": "US",
                        "status": "listed",
                        "version": "2.1.0",
                        "average_rating": 4.25,
                        "rating_count": 48,
                    },
                    {
                        "country": "KR",
                        "status": "listed",
                        "version": "2.1.0",
                        "average_rating": None,
                        "rating_count": 0,
                    },
                    {"country": "JP", "status": "not_found"},
                ],
                "local_exports": {},
            },
        )
        urls = [urlsplit(call.args[0]) for call in self.urlopen.call_args_list]
        self.assertEqual(
            [parse_qs(url.query) for url in urls],
            [
                {"id": ["6839970208"], "country": [country]}
                for country in ("US", "KR", "JP")
            ],
        )
        self.assertTrue(
            all(
                (url.scheme, url.netloc, url.path)
                == ("https", "itunes.apple.com", "/lookup")
                for url in urls
            )
        )
        self.assertTrue(
            all(call.kwargs == {"timeout": 10} for call in self.urlopen.call_args_list)
        )

    def test_lookup_errors_keep_other_results_without_logging_provider_data(self):
        self.urlopen.side_effect = [
            HTTPError(
                store_insights.LOOKUP_URL, 503, "private HTTP diagnostic", {}, None
            ),
            io.BytesIO(b"private non-JSON response"),
            response(
                [
                    {
                        "trackId": 6839970208,
                        "version": "1.0",
                        "averageUserRating": 4,
                        "userRatingCount": 2,
                    }
                ]
            ),
        ]
        self.assertEqual(store_insights.main(["--countries", "US", "GB", "KR"]), 1)
        output = self.stdout.getvalue()
        self.assertIn("| US | lookup_error | — | — | — |", output)
        self.assertIn("| GB | lookup_error | — | — | — |", output)
        self.assertIn("| KR | listed | 1.0 | 4 | 2 |", output)
        self.assertNotIn("private", output + self.stderr.getvalue())

    def test_local_reports_use_env_or_explicit_paths_without_network(self):
        apple = self.temp_dir / "apple.tsv.gz"
        play = self.temp_dir / "play.csv"
        with gzip.open(apple, "wt", encoding="utf-8") as report:
            report.write(
                "Apple Identifier\tUnits\tDeveloper Proceeds\n6839970208\t5\tprivate\n"
                "6839970208\t-1\tprivate\n111\t20\tprivate\n"
            )
        play.write_text(
            "Package Name,Daily Device Installs,Daily Device Uninstalls,Total User Installs\n"
            "com.offgridaid.app,10,2,50\ncom.offgridaid.app,3,,53\nexample.other,11,1,100\n",
            encoding="utf-16",
        )
        self.env.update(
            APP_STORE_CONNECT_REPORT=str(apple), PLAY_CONSOLE_REPORT="not used"
        )

        self.assertEqual(
            store_insights.main(
                [
                    "--skip-lookup",
                    "--play-console-report",
                    str(play),
                    "--format",
                    "json",
                ]
            ),
            0,
        )
        self.assertEqual(
            json.loads(self.stdout.getvalue()),
            {
                "public_app_store": [],
                "local_exports": {
                    "app_store_connect": {
                        "status": "summarized",
                        "rows": 2,
                        "totals": {"units": 4},
                    },
                    "play_console": {
                        "status": "summarized",
                        "rows": 2,
                        "totals": {
                            "daily device installs": 13,
                            "daily device uninstalls": 2,
                        },
                    },
                },
            },
        )
        self.urlopen.assert_not_called()

    def test_app_store_downloads_export_sums_counts(self):
        apple = self.temp_dir / "apple-downloads.tsv"
        apple.write_text(
            "Date\tDownload Type\tCounts\n"
            "2026-12-01\tFirst-time Download\t4\n"
            "2026-12-01\tRedownload\t3\n",
            encoding="utf-8",
        )
        self.assertEqual(
            store_insights.summarize_export(apple, "app_store_connect"),
            {"status": "summarized", "rows": 2, "totals": {"counts": 7}},
        )

    def test_app_store_downloads_export_filters_by_app_apple_identifier(self):
        apple = self.temp_dir / "apple-downloads.tsv"
        apple.write_text(
            "App Apple Identifier\tDownload Type\tCounts\n"
            "6839970208\tFirst-time Download\t4\n"
            "1\tFirst-time Download\t9\n",
            encoding="utf-8",
        )
        self.assertEqual(
            store_insights.summarize_export(apple, "app_store_connect"),
            {"status": "summarized", "rows": 1, "totals": {"counts": 4}},
        )

    def test_app_store_installations_and_deletions_export_is_rejected(self):
        apple = self.temp_dir / "apple-installations-deletions.tsv"
        apple.write_text(
            "App Apple Identifier\tEvent\tCounts\n"
            "6839970208\tInstallation\t7\n"
            "6839970208\tDeletion\t2\n",
            encoding="utf-8",
        )
        self.assertEqual(
            store_insights.summarize_export(apple, "app_store_connect"),
            {"status": "invalid_report"},
        )

    def test_local_markdown_displays_export_totals(self):
        play = self.temp_dir / "play.csv"
        play.write_text("Daily User Installs\n5\n", encoding="utf-8-sig")
        self.env["PLAY_CONSOLE_REPORT"] = str(play)

        self.assertEqual(store_insights.main(["--skip-lookup"]), 0)
        self.assertIn("Lookup skipped.", self.stdout.getvalue())
        self.assertIn("**Play Console**: summarized", self.stdout.getvalue())
        self.assertIn("daily user installs: 5", self.stdout.getvalue())
        self.urlopen.assert_not_called()

    def test_export_failures_do_not_expose_paths_or_report_values(self):
        apple = self.temp_dir / "private_report.tsv"
        apple.write_text(
            "Units\tTitle\nprivate_value\tOff Grid Aid\n", encoding="utf-8"
        )
        self.env.update(
            APP_STORE_CONNECT_REPORT=str(apple),
            PLAY_CONSOLE_REPORT=str(self.temp_dir / "private_missing"),
        )

        self.assertEqual(store_insights.main(["--skip-lookup", "--format", "json"]), 1)
        output = self.stdout.getvalue()
        self.assertEqual(
            json.loads(output)["local_exports"],
            {
                "app_store_connect": {"status": "invalid_report"},
                "play_console": {"status": "unreadable"},
            },
        )
        self.assertNotIn("private", output + self.stderr.getvalue())
        self.urlopen.assert_not_called()

    def test_no_matches_does_not_turn_other_app_metrics_into_zeros(self):
        play = self.temp_dir / "play.csv"
        play.write_text(
            "Package Name,Daily Device Installs\nexample.other,14\n", encoding="utf-8"
        )
        self.assertEqual(
            store_insights.summarize_export(play, "play_console"),
            {"status": "no_matching_rows"},
        )

    def test_invalid_country_is_rejected_without_network(self):
        with self.assertRaises(SystemExit) as exit_context:
            store_insights.main(["--countries", "USA"])
        self.assertEqual(exit_context.exception.code, 2)
        self.assertIn("expected a two-letter country code", self.stderr.getvalue())
        self.urlopen.assert_not_called()
