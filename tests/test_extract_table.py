from __future__ import annotations

from datetime import datetime, timezone
from itertools import product
import unittest
from unittest import mock

import extract_table
from leagues import DEFAULT_LEAGUE_ID, load_league


_DEFAULT_NRR = object()


def valid_standings(nrr: object = _DEFAULT_NRR) -> list[dict[str, object]]:
    return [
        {
            "teamKey": meta.key,
            "shortName": meta.short_name,
            "fullName": meta.full_name,
            "matches": 8,
            "wins": 4,
            "losses": 4,
            "noResult": 0,
            "points": 8,
            "nrr": float(index) / 10 if nrr is _DEFAULT_NRR else nrr,
            "rank": index,
            "remainingMatches": 6,
        }
        for index, meta in enumerate(extract_table.TEAM_META.values(), start=1)
    ]


def valid_fixture(match_no: int = 44) -> dict[str, object]:
    team_keys = list(extract_table.TEAM_META)
    team_a = team_keys[match_no % len(team_keys)]
    team_b = team_keys[(match_no + 1) % len(team_keys)]
    return {
        "id": f"test-fixture-{match_no}",
        "matchNo": match_no,
        "teamA": team_a,
        "teamB": team_b,
        "dateTimeGMT": "2026-05-02T14:00:00Z",
        "dateTimeLocal": None,
        "venue": "MA Chidambaram Stadium, Chennai",
        "status": "scheduled",
        "sourceUrl": extract_table.CRICDATA_SERIES_INFO_URL,
    }


def valid_fixtures(count: int) -> list[dict[str, object]]:
    # Eight games each are played, so the remaining league matches are numbered 41-70.
    return [valid_fixture(match_no) for match_no in range(41, 41 + count)]


def completed_standings(nrr: object = _DEFAULT_NRR) -> list[dict[str, object]]:
    rows = valid_standings(nrr)
    for row in rows:
        row.update({"matches": 14, "wins": 7, "losses": 7, "points": 14, "remainingMatches": 0})
    return rows


FROZEN_MID_SEASON = datetime(2026, 5, 1, 12, tzinfo=timezone.utc)


def analysis_stub() -> dict[str, object]:
    return {
        "method": "Exact all-combinations",
        "simulationCount": 1,
        "generatedAt": "2026-05-01T12:00:00Z",
        "overallProbabilities": {},
        "teamAnalysis": {"4": {}, "2": {}},
        "qualificationPath": {"4": {}, "2": {}},
    }


# CricketData's 2025-26 league results, team names and statuses as written at
# https://cricketdata.org/cricket-data-formats/series/super-smash-2025-26-68d49a2e-d03d-4eb4-9241-11ac57a4252d
# (association names: the Northern Brave are "Northern Knights", later "Northern Districts").
SUPER_SMASH_2025_26 = [
    ("Auckland", "Northern Knights", "No result due to rain"),
    ("Central Districts", "Wellington", "Central Districts won by 46 runs"),
    ("Canterbury", "Otago", "Canterbury won by 28 runs"),
    ("Auckland", "Wellington", "Auckland won by 5 wkts"),
    ("Central Districts", "Otago", "Otago won by 41 runs"),
    ("Northern Knights", "Wellington", "Wellington won by 13 runs"),
    ("Canterbury", "Central Districts", "Canterbury won by 36 runs"),
    ("Auckland", "Wellington", "Match abandoned due to rain (with toss)"),
    ("Canterbury", "Central Districts", "Canterbury won by 9 wkts"),
    ("Northern Knights", "Otago", "Match tied"),
    ("Auckland", "Otago", "Auckland won by 88 runs"),
    ("Central Districts", "Wellington", "Central Districts won by 2 runs"),
    ("Canterbury", "Northern Knights", "Northern Knights won by 87 runs"),
    ("Otago", "Wellington", "Otago won by 6 wkts"),
    ("Auckland", "Canterbury", "Canterbury won by 17 runs"),
    ("Northern Knights", "Wellington", "Northern Knights won by 6 wkts"),
    ("Auckland", "Otago", "Auckland won by 5 wkts"),
    ("Central Districts", "Northern Knights", "Northern Knights won by 6 wkts (2nd innings reduced to 15 overs due to Bad light, DLS target 120)"),
    ("Auckland", "Canterbury", "Auckland won by 9 wkts"),
    ("Otago", "Wellington", "Otago won by 5 wkts"),
    ("Auckland", "Central Districts", "Central Districts won by 10 runs"),
    ("Northern Knights", "Otago", "Northern Knights won by 31 runs"),
    ("Canterbury", "Wellington", "Wellington won by 88 runs"),
    ("Central Districts", "Northern Knights", "Match abandoned due to rain (without toss)"),
    ("Canterbury", "Otago", "Match abandoned due to rain (without toss)"),
    ("Auckland", "Northern Districts", "Northern Districts won by 107 runs"),
    ("Canterbury", "Wellington", "Wellington won by 13 runs (DLS Method)"),
    ("Central Districts", "Otago", "Central Districts won by 6 wkts"),
    ("Canterbury", "Northern Districts", "No result - due to rain"),
    ("Auckland", "Central Districts", "Auckland won by 9 runs (DLS method)"),
]

# https://cricketdata.org/cricket-data-formats/series/sa20-2025-26-f530b0f7-25c0-422e-bf8b-1f2c1e6c68f6, which
# writes Durban's Super Giants as "Durban Super Giants" and "Durbans Super Giants".
SA20_2025_26 = [
    ("Durban Super Giants", "MI Cape Town", "Durban Super Giants won by 15 runs"),
    ("Joburg Super Kings", "Pretoria Capitals", "Joburg Super Kings won by 22 runs"),
    ("Paarl Royals", "Sunrisers Eastern Cape", "Sunrisers Eastern Cape won by 137 runs"),
    ("Durban Super Giants", "MI Cape Town", "No result due to rain"),
    ("Pretoria Capitals", "Sunrisers Eastern Cape", "Sunrisers Eastern Cape won by 48 runs"),
    ("Durban Super Giants", "Joburg Super Kings", "Joburg Super Kings won by 6 wkts"),
    ("Paarl Royals", "Sunrisers Eastern Cape", "Paarl Royals won by 5 wkts"),
    ("MI Cape Town", "Pretoria Capitals", "Pretoria Capitals won by 85 runs"),
    ("Durban Super Giants", "Joburg Super Kings", "Match tied (Joburg Super Kings won the Super Over)"),
    ("MI Cape Town", "Paarl Royals", "Paarl Royals won by 1 run"),
    ("Joburg Super Kings", "Sunrisers Eastern Cape", "Match abandoned due to rain (with toss)"),
    ("Durban Super Giants", "Pretoria Capitals", "Match abandoned due to rain (with toss)"),
    ("MI Cape Town", "Paarl Royals", "Paarl Royals won by 7 wkts"),
    ("Pretoria Capitals", "Sunrisers Eastern Cape", "Sunrisers Eastern Cape won by 10 wkts"),
    ("Joburg Super Kings", "MI Cape Town", "MI Cape Town won by 4 wkts (12 Overs game due to rain, DLS Target 128)"),
    ("Durban Super Giants", "Pretoria Capitals", "Pretoria Capitals won by 15 runs"),
    ("Joburg Super Kings", "Paarl Royals", "No result due to lightning"),
    ("Durbans Super Giants", "Sunrisers Eastern Cape", "Match abandoned due to rain (no toss)"),
    ("Paarl Royals", "Pretoria Capitals", "Pretoria Capitals won by 21 runs"),
    ("Joburg Super Kings", "MI Cape Town", "MI Cape Town won by 36 runs"),
    ("Sunrisers Eastern Cape", "Durbans Super Giants", "Durbans Super Giants won by 2 wkts"),
    ("MI Cape Town", "Pretoria Capitals", "Pretoria Capitals won by 53 runs"),
    ("Paarl Royals", "Durbans Super Giants", "Paarl Royals won by 6 wkts"),
    ("Joburg Super Kings", "Sunrisers Eastern Cape", "Sunrisers Eastern Cape won by 61 runs"),
    ("Paarl Royals", "Pretoria Capitals", "Paarl Royals won by 6 wkts"),
    ("MI Cape Town", "Sunrisers Eastern Cape", "MI Cape Town won by 3 wkts"),
    ("Durbans Super Giants", "Paarl Royals", "Durbans Super Giants won by 58 runs"),
    ("Joburg Super Kings", "Pretoria Capitals", "Pretoria Capitals won by 21 runs"),
    ("MI Cape Town", "Sunrisers Eastern Cape", "Sunrisers Eastern Cape won by 7 wkts"),
    ("Joburg Super Kings", "Paarl Royals", "Joburg Super Kings won by 44 runs"),
]


class ExtractTableTests(unittest.TestCase):
    def test_parse_cricdata_points_and_fixtures_payloads(self) -> None:
        points_payload = {
            "status": "success",
            "data": [
                {
                    "teamname": meta.full_name,
                    "matches": 8,
                    "wins": 4,
                    "losses": 4,
                    "nr": 0,
                    "points": 8,
                    "nrr": "0.250",
                }
                for meta in extract_table.TEAM_META.values()
            ],
        }
        fixtures_payload = {
            "status": "success",
            "data": {
                "matchList": [
                    {
                        "id": "match-44",
                        "name": "Chennai Super Kings vs Mumbai Indians, 44th Match",
                        "teams": ["Chennai Super Kings", "Mumbai Indians"],
                        "status": "Match not started",
                        "dateTimeGMT": "2026-05-02T14:00:00",
                        "venue": "MA Chidambaram Stadium, Chennai",
                    },
                    {
                        "id": "old-match",
                        "name": "Rajasthan Royals vs Delhi Capitals, 43rd Match",
                        "teams": ["Rajasthan Royals", "Delhi Capitals"],
                        "status": "Rajasthan Royals won by 5 wickets",
                        "matchEnded": True,
                    },
                ]
            },
        }

        standings = extract_table.parse_cricdata_standings(points_payload)
        fixtures = extract_table.parse_cricdata_fixtures(
            fixtures_payload,
            datetime(2026, 5, 1, tzinfo=timezone.utc),
        )

        self.assertEqual(len(standings), 10)
        self.assertEqual(standings[0]["fullName"], "Chennai Super Kings")
        self.assertEqual(standings[0]["nrr"], 0.25)
        self.assertEqual(len(fixtures), 1)
        self.assertEqual(fixtures[0]["id"], "match-44")
        self.assertEqual(fixtures[0]["teamA"], "Chennai")
        self.assertEqual(fixtures[0]["teamB"], "Mumbai")
        self.assertEqual(fixtures[0]["dateTimeGMT"], "2026-05-02T14:00:00Z")

    def test_parse_cricdata_standings_allows_missing_nrr(self) -> None:
        points_payload = {
            "status": "success",
            "data": [
                {
                    "teamname": meta.full_name,
                    "matches": 8,
                    "wins": 4,
                    "losses": 4,
                    "nr": 0,
                    "points": 8,
                }
                for meta in extract_table.TEAM_META.values()
            ],
        }

        standings = extract_table.parse_cricdata_standings(points_payload)

        self.assertEqual(len(standings), 10)
        self.assertIsNone(standings[0]["nrr"])

    def test_derive_cricdata_standings_from_match_results(self) -> None:
        info_payload = {
            "status": "success",
            "data": {
                "matchList": [
                    {
                        "id": "m1",
                        "name": "Punjab Kings vs Royal Challengers Bengaluru, 1st Match",
                        "teams": ["Punjab Kings", "Royal Challengers Bengaluru"],
                        "status": "Punjab Kings won by 7 wickets",
                        "matchEnded": True,
                    },
                    {
                        "id": "m2",
                        "name": "Sunrisers Hyderabad vs Rajasthan Royals, 2nd Match",
                        "teams": ["Sunrisers Hyderabad", "Rajasthan Royals"],
                        "status": "No result",
                        "matchEnded": True,
                    },
                    {
                        "id": "m3",
                        "name": "Gujarat Titans vs Delhi Capitals, 3rd Match",
                        "teams": ["Gujarat Titans", "Delhi Capitals"],
                        "status": "Match not started",
                    },
                ]
            },
        }

        standings = extract_table.derive_cricdata_standings_from_matches(info_payload)
        by_key = {row["teamKey"]: row for row in standings}

        self.assertEqual(by_key["Punjab"]["wins"], 1)
        self.assertEqual(by_key["Punjab"]["points"], 2)
        self.assertEqual(by_key["Bangalore"]["losses"], 1)
        self.assertEqual(by_key["Hyderabad"]["noResult"], 1)
        self.assertEqual(by_key["Rajasthan"]["points"], 1)
        self.assertEqual(by_key["Gujarat"]["matches"], 0)

    def test_derive_cricdata_standings_counts_ties_and_reads_winners_by_whole_words(self) -> None:
        extract_table.use_league(load_league("super-smash-men-2026-27"))
        self.addCleanup(extract_table.use_league, load_league(DEFAULT_LEAGUE_ID))
        results = [
            ("Otago Volts", "Northern Brave", "Match tied"),
            # "CK" is inside "wickets" and "OV" inside "Super Over"; neither team won here.
            ("Canterbury Kings", "Wellington Firebirds", "Wellington Firebirds won by 5 wickets"),
            ("Otago Volts", "Auckland Aces", "Match tied (Auckland Aces won the Super Over)"),
        ]
        info_payload = {
            "status": "success",
            "data": {"matchList": [
                {"id": f"m{number}", "name": f"{a} vs {b}, {number}th Match", "teams": [a, b], "status": status, "matchEnded": True}
                for number, (a, b, status) in enumerate(results, start=1)
            ]},
        }

        rows = {row["teamKey"]: row for row in extract_table.derive_cricdata_standings_from_matches(info_payload)}

        self.assertEqual((rows["OV"]["ties"], rows["OV"]["losses"], rows["OV"]["points"]), (1, 1, 2))
        self.assertEqual((rows["NB"]["ties"], rows["NB"]["points"]), (1, 2))
        self.assertEqual((rows["WF"]["wins"], rows["CK"]["losses"]), (1, 1))
        self.assertEqual((rows["AA"]["wins"], rows["AA"]["points"]), (1, 4))
        extract_table.validate_source_data(list(rows.values()), [], datetime(2027, 2, 1, tzinfo=timezone.utc), strict_zero_fixtures=False)

    def test_derive_cricdata_standings_leaves_out_unnumbered_playoff_games(self) -> None:
        # CricketData names WBBL playoffs "..., Knockout" and "..., Challenger" with no match number;
        # counting them put teams over 10 games and stopped the build (December 2026).
        extract_table.use_league(load_league("wbbl-2026-27"))
        self.addCleanup(extract_table.use_league, load_league(DEFAULT_LEAGUE_ID))
        games = [
            ("Hobart Hurricanes Women vs Melbourne Renegades Women, 40th Match", "Hobart Hurricanes Women won by 4 runs"),
            ("Hobart Hurricanes Women vs Melbourne Renegades Women, Knockout", "Hobart Hurricanes Women won by 6 wickets"),
            ("Perth Scorchers Women vs Hobart Hurricanes Women, The Challenger", "Hobart Hurricanes Women won by 9 runs"),
            ("Melbourne Stars Women vs Hobart Hurricanes Women, Final", "Match not started"),
        ]
        info_payload = {
            "status": "success",
            "data": {"matchList": [
                {"id": f"m{index}", "name": name, "teams": name.split(",")[0].split(" vs "), "status": status, "matchEnded": "won" in status}
                for index, (name, status) in enumerate(games)
            ]},
        }

        rows = {row["teamKey"]: row for row in extract_table.derive_cricdata_standings_from_matches(info_payload)}

        self.assertEqual((rows["HUR"]["matches"], rows["HUR"]["wins"]), (1, 1))
        self.assertEqual((rows["REN"]["matches"], rows["SCO"]["matches"]), (1, 0))
        self.assertFalse(extract_table.is_cricdata_playoff({"name": "Royal Challengers Bengaluru vs Punjab Kings"}))

    def test_cricketdata_team_names_from_last_season_rebuild_the_official_tables(self) -> None:
        self.addCleanup(extract_table.use_league, load_league(DEFAULT_LEAGUE_ID))
        # Records from the official 2025-26 tables (see OFFICIAL_TABLES in test_cricsheet.py): W-L-NR-T, then the
        # points before bonus points, which CricketData's results don't carry and the SA20 table supplies live.
        official = {
            "super-smash-men-2026-27": {
                "NB": (5, 1, 3, 1, 28), "AA": (5, 3, 2, 0, 24), "CK": (4, 4, 2, 0, 20),
                "CS": (4, 5, 1, 0, 18), "OV": (3, 5, 1, 1, 16), "WF": (3, 6, 1, 0, 14),
            },
            "sa20-2026-27": {
                "SEC": (5, 3, 2, 0, 24), "PC": (5, 4, 1, 0, 22), "PR": (5, 4, 1, 0, 22),
                "JSK": (4, 4, 2, 0, 20), "DSG": (3, 4, 3, 0, 18), "MICT": (3, 6, 1, 0, 14),
            },
        }
        for league_id, results in (("super-smash-men-2026-27", SUPER_SMASH_2025_26), ("sa20-2026-27", SA20_2025_26)):
            with self.subTest(league_id):
                extract_table.use_league(load_league(league_id))
                info_payload = {"status": "success", "data": {"matchList": [
                    {"id": f"m{number}", "name": f"{a} vs {b}, {number}th Match", "teams": [a, b], "status": status, "matchEnded": True}
                    for number, (a, b, status) in enumerate(results, start=1)
                ]}}

                rows = extract_table.derive_cricdata_standings_from_matches(info_payload)

                self.assertEqual(
                    {row["teamKey"]: (row["wins"], row["losses"], row["noResult"], row.get("ties", 0), row["points"]) for row in rows},
                    official[league_id],
                )

    def test_bonus_points_for_losers_are_simulated(self) -> None:
        extract_table.use_league(load_league("super-smash-women-2026-27"))
        self.addCleanup(extract_table.use_league, load_league(DEFAULT_LEAGUE_ID))
        keys = list(extract_table.TEAM_META)
        standings = [
            {"teamKey": key, "shortName": key, "fullName": key, "matches": 8, "wins": 4, "losses": 4, "noResult": 0,
             "points": 16, "nrr": 0.0, "rank": rank, "remainingMatches": 2}
            for rank, key in enumerate(keys, start=1)
        ]
        fixtures = [
            {"id": f"f{index}", "matchNo": 25 + index, "teamA": keys[index % 6], "teamB": keys[(index + 1) % 6]}
            for index in range(6)
        ]

        with mock.patch.object(extract_table, "DEFAULT_MONTE_CARLO_SIMULATIONS", 2000):
            analysis = extract_table.run_analysis(standings, fixtures, FROZEN_MID_SEASON)

        self.assertEqual(analysis["method"], "Monte Carlo")
        self.assertAlmostEqual(sum(value["top3"] for value in analysis["overallProbabilities"].values()), 300.0, places=1)

    def test_points_table_nrr_is_attached_only_when_record_matches_results(self) -> None:
        standings = valid_standings(nrr=None)
        points_payload = {
            "status": "success",
            "data": [
                {
                    "teamname": row["fullName"],
                    "matches": row["matches"],
                    "wins": row["wins"],
                    "losses": row["losses"],
                    "nr": row["noResult"],
                    "points": row["points"],
                    "nrr": "0.250",
                }
                for row in standings
            ],
        }
        points_payload["data"][0]["losses"] = 5
        warnings: list[str] = []

        extract_table.apply_cricdata_nrr_from_points(standings, points_payload, warnings)

        self.assertIsNone(standings[0]["nrr"])
        self.assertEqual(standings[1]["nrr"], 0.25)
        self.assertTrue(any("did not match match results" in warning for warning in warnings))

    def test_validation_rejects_impossible_match_counts(self) -> None:
        standings = [
            {
                "teamKey": meta.key,
                "shortName": meta.short_name,
                "fullName": meta.full_name,
                "matches": 15 if meta.key == "Mumbai" else 8,
                "wins": 4,
                "losses": 4,
                "noResult": 0,
                "points": 8,
                "nrr": 0.0,
                "rank": index,
                "remainingMatches": 0,
            }
            for index, meta in enumerate(extract_table.TEAM_META.values(), start=1)
        ]

        with self.assertRaisesRegex(extract_table.SourceValidationError, "above 14"):
            extract_table.validate_source_data(
                standings,
                [{"teamA": "Chennai", "teamB": "Mumbai"}],
                datetime(2026, 5, 1, tzinfo=timezone.utc),
                strict_zero_fixtures=True,
            )

    def test_validation_rejects_bad_row_arithmetic(self) -> None:
        standings = valid_standings()
        standings[0]["points"] = 9

        with self.assertRaisesRegex(extract_table.SourceValidationError, "Invalid standings points"):
            extract_table.validate_source_data(
                standings,
                [valid_fixture()],
                datetime(2026, 5, 1, tzinfo=timezone.utc),
                strict_zero_fixtures=True,
            )

    def test_validation_rejects_inconsistent_win_loss_totals(self) -> None:
        standings = valid_standings()
        standings[0]["matches"] = 9
        standings[0]["losses"] = 5
        standings[0]["remainingMatches"] = 5

        with self.assertRaisesRegex(extract_table.SourceValidationError, "wins=40, losses=41"):
            extract_table.validate_source_data(
                standings,
                [valid_fixture()],
                datetime(2026, 5, 1, tzinfo=timezone.utc),
                strict_zero_fixtures=True,
            )

    def test_validation_rejects_partial_fixture_feed_when_required(self) -> None:
        standings = valid_standings()

        with self.assertRaisesRegex(extract_table.SourceValidationError, "Fixture feed appears partial"):
            extract_table.validate_source_data(
                standings,
                [valid_fixture()],
                datetime(2026, 5, 1, tzinfo=timezone.utc),
                strict_zero_fixtures=True,
                strict_partial_fixtures=True,
            )

    def test_series_id_prefers_explicit_configuration(self) -> None:
        session = mock.Mock()

        with mock.patch.dict(extract_table.os.environ, {"CRICDATA_SERIES_ID": "ipl-2026-series"}, clear=True):
            series_id = extract_table.find_cricdata_series_id(session, "api-key")

        self.assertEqual(series_id, "ipl-2026-series")
        session.get.assert_not_called()

    def test_build_payload_requires_cricketdata_api_key(self) -> None:
        with mock.patch.dict(extract_table.os.environ, {}, clear=True):
            with self.assertRaisesRegex(extract_table.SourceValidationError, "CRICDATA_API_KEY"):
                extract_table.build_payload()

    def test_build_payload_uses_cricketdata_only(self) -> None:
        standings = valid_standings()
        fixtures = valid_fixtures(30)

        with mock.patch.object(
            extract_table,
            "fetch_cricdata_data",
            return_value=(standings, fixtures, []),
        ) as cricdata_mock, mock.patch.object(
            extract_table,
            "run_analysis",
            return_value=analysis_stub(),
        ):
            payload = extract_table.build_payload()

        self.assertEqual(payload["metadata"]["source"], "CricketData")
        self.assertEqual(payload["metadata"]["source_url"], extract_table.CRICDATA_SOURCE_URL)
        self.assertEqual(payload["metadata"]["season_status"], "league_stage")
        self.assertEqual(payload["metadata"]["warnings"], [])
        cricdata_mock.assert_called_once()

    def test_build_payload_allows_missing_nrr_for_probability_generation(self) -> None:
        standings = valid_standings(nrr=None)
        fixtures = valid_fixtures(30)

        with mock.patch.object(
            extract_table,
            "fetch_cricdata_data",
            return_value=(
                standings,
                fixtures,
                ["CricketData standings omitted NRR for all teams; probabilities were generated without NRR."],
            ),
        ), mock.patch.object(
            extract_table,
            "run_analysis",
            return_value=analysis_stub(),
        ):
            payload = extract_table.build_payload()

        self.assertEqual(payload["metadata"]["source"], "CricketData")
        self.assertIsNone(payload["standings"][0]["nrr"])
        self.assertIn("omitted NRR", payload["metadata"]["warnings"][0])

    def test_build_payload_rejects_invalid_cricketdata_standings_without_fallback(self) -> None:
        invalid_standings = valid_standings()
        invalid_standings[0]["matches"] = 9
        invalid_standings[0]["losses"] = 5
        invalid_standings[0]["remainingMatches"] = 5
        cricdata_fixtures = valid_fixtures(30)

        with mock.patch.object(
            extract_table,
            "fetch_cricdata_data",
            return_value=(invalid_standings, cricdata_fixtures, []),
        ) as cricdata_mock:
            with self.assertRaisesRegex(extract_table.SourceValidationError, "Inconsistent league result totals"):
                extract_table.build_payload()

        cricdata_mock.assert_called_once()

    def test_build_payload_rejects_partial_cricketdata_fixtures(self) -> None:
        standings = valid_standings()
        partial_fixtures = [valid_fixture()]

        # The partial-feed check only applies before the league stage ends, so pin the clock.
        with mock.patch.object(
            extract_table,
            "fetch_cricdata_data",
            return_value=(standings, partial_fixtures, []),
        ) as cricdata_mock, mock.patch.object(extract_table, "utc_now", return_value=FROZEN_MID_SEASON):
            with self.assertRaisesRegex(extract_table.SourceValidationError, "Fixture feed appears partial"):
                extract_table.build_payload()

        cricdata_mock.assert_called_once()

    def test_build_payload_ignores_playoff_fixtures_once_league_is_complete(self) -> None:
        playoff_fixtures = [dict(valid_fixture(), matchNo=None), dict(valid_fixture(45), matchNo=None)]

        with mock.patch.object(
            extract_table,
            "fetch_cricdata_data",
            return_value=(completed_standings(), playoff_fixtures, []),
        ), mock.patch.object(extract_table, "utc_now", return_value=FROZEN_MID_SEASON):
            payload = extract_table.build_payload()

        self.assertEqual(payload["fixtures"], [])
        self.assertEqual(payload["metadata"]["season_status"], "playoffs")
        self.assertIn("Ignored 2 non-league fixture(s)", payload["metadata"]["warnings"][0])
        self.assertEqual(payload["analysis"]["method"], "Final standings")

    def test_league_stage_fixtures_drops_match_numbers_beyond_the_league(self) -> None:
        warnings: list[str] = []
        fixtures = valid_fixtures(29) + [valid_fixture(71)]

        kept = extract_table.league_stage_fixtures(fixtures, valid_standings(), warnings)

        self.assertEqual(len(kept), 29)
        self.assertNotIn(71, [fixture["matchNo"] for fixture in kept])
        self.assertEqual(len(warnings), 1)

    def test_league_stage_fixtures_rejects_more_fixtures_than_remain(self) -> None:
        fixtures = [dict(valid_fixture(41 + index % 30), id=f"dup-{index}") for index in range(31)]

        with self.assertRaisesRegex(extract_table.SourceValidationError, "lists 31 league match"):
            extract_table.league_stage_fixtures(fixtures, valid_standings(), [])

    def test_completed_league_with_nrr_uses_final_table(self) -> None:
        standings = extract_table.ranked_standings(completed_standings())

        analysis = extract_table.run_analysis(standings, [], FROZEN_MID_SEASON)

        top4 = {key for key, value in analysis["overallProbabilities"].items() if value["top4"] == 100.0}
        self.assertEqual(analysis["method"], "Final standings")
        self.assertEqual(top4, {row["teamKey"] for row in standings if row["rank"] <= 4})
        self.assertEqual(sum(value["top2"] for value in analysis["overallProbabilities"].values()), 200.0)

    def test_completed_league_without_nrr_shares_tied_slots(self) -> None:
        standings = completed_standings(nrr=None)

        analysis = extract_table.run_analysis(standings, [], FROZEN_MID_SEASON)

        # All ten teams finish level on points and wins, so four slots are shared ten ways.
        self.assertEqual({value["top4"] for value in analysis["overallProbabilities"].values()}, {40.0})

    def test_season_with_no_results_yet_starts_every_team_level(self) -> None:
        extract_table.use_league(load_league("wpl-2027"))
        self.addCleanup(extract_table.use_league, load_league(DEFAULT_LEAGUE_ID))
        names = [meta.full_name for meta in extract_table.TEAM_META.values()]
        unplayed = [
            {"id": f"m{number}", "name": f"{a} vs {b}, {number}th Match", "teams": [a, b],
             "dateTimeGMT": f"2027-01-{14 + number // 2:02d}T14:00:00", "matchStarted": False, "matchEnded": False}
            for number, (a, b) in enumerate(
                [(x, y) for _ in range(2) for i, x in enumerate(names) for y in names[i + 1:]], start=1
            )
        ]

        def fake_json(session, endpoint, api_key, params=None):
            if endpoint != "series_info":
                raise AssertionError(f"{endpoint} should not be called before the first result")
            return {"status": "success", "data": {"matchList": unplayed}}

        now = datetime(2027, 1, 13, 20, tzinfo=timezone.utc)
        with mock.patch.dict(extract_table.os.environ, {"CRICDATA_API_KEY": "key"}, clear=True), mock.patch.object(
            extract_table, "find_cricdata_series_id", return_value="wpl-2027"
        ), mock.patch.object(extract_table, "fetch_cricdata_json", side_effect=fake_json), mock.patch.object(
            extract_table, "utc_now", return_value=now
        ):
            payload = extract_table.build_payload()

        odds = payload["analysis"]["overallProbabilities"]
        self.assertEqual(payload["metadata"]["warnings"], [])
        self.assertEqual({row["matches"] for row in payload["standings"]}, {0})
        self.assertEqual(len(payload["fixtures"]), 20)
        self.assertEqual({value["top3"] for value in odds.values()}, {60.0})
        self.assertEqual({value["top1"] for value in odds.values()}, {20.0})

    def test_simulation_rank_tolerates_missing_nrr(self) -> None:
        table = {
            row["teamKey"]: {"points": row["points"], "wins": row["wins"], "nrr": None}
            for row in valid_standings(nrr=None)
        }

        self.assertEqual(len(extract_table.simulation_rank(table)), 10)

    def test_exact_model_notes_explain_equal_records_can_diverge_by_schedule(self) -> None:
        standings = valid_standings(nrr=None)
        fixtures = [valid_fixture()]

        analysis = extract_table.run_exact_dp_analysis(
            standings,
            fixtures,
            datetime(2026, 5, 1, tzinfo=timezone.utc),
        )

        self.assertTrue(
            any("identical records" in note and "remaining fixtures" in note for note in analysis["modelNotes"])
        )

    def test_exact_dp_matches_bruteforce_when_equal_records_have_different_schedules(self) -> None:
        def row(team_key: str, points: int, wins: int, rank: int) -> dict[str, object]:
            meta = extract_table.TEAM_META[team_key]
            return {
                "teamKey": team_key,
                "shortName": meta.short_name,
                "fullName": meta.full_name,
                "matches": 10,
                "wins": wins,
                "losses": 10 - wins,
                "noResult": 0,
                "points": points,
                "nrr": None,
                "rank": rank,
                "remainingMatches": 1,
            }

        standings = [
            row("Chennai", 16, 8, 1),
            row("Delhi", 16, 8, 2),
            row("Kolkata", 14, 7, 3),
            row("Gujarat", 12, 6, 4),
            row("Rajasthan", 12, 6, 5),
            row("Bangalore", 12, 6, 6),
            row("Mumbai", 10, 5, 7),
            row("Punjab", 10, 5, 8),
            row("Hyderabad", 8, 4, 9),
            row("Lucknow", 6, 3, 10),
        ]
        fixtures = [
            {"id": "f1", "matchNo": 1, "teamA": "Gujarat", "teamB": "Rajasthan"},
            {"id": "f2", "matchNo": 2, "teamA": "Bangalore", "teamB": "Lucknow"},
            {"id": "f3", "matchNo": 3, "teamA": "Mumbai", "teamB": "Punjab"},
        ]

        analysis = extract_table.run_exact_dp_analysis(
            standings,
            fixtures,
            datetime(2026, 5, 1, tzinfo=timezone.utc),
        )

        team_keys = [item["teamKey"] for item in standings]
        team_index = {team_key: idx for idx, team_key in enumerate(team_keys)}
        base_points = [int(item["points"]) for item in standings]
        base_wins = [int(item["wins"]) for item in standings]
        fixture_pairs = [(str(item["teamA"]), str(item["teamB"])) for item in fixtures]
        brute_force_totals = {team_key: 0.0 for team_key in team_keys}

        for outcomes in product((0, 1), repeat=len(fixture_pairs)):
            points = base_points[:]
            wins = base_wins[:]
            for outcome, (left, right) in zip(outcomes, fixture_pairs):
                winner = left if outcome == 0 else right
                idx = team_index[winner]
                points[idx] += 2
                wins[idx] += 1
            shares = extract_table.top_share_for_state(points, wins, 4)
            for idx, team_key in enumerate(team_keys):
                brute_force_totals[team_key] += shares[idx]

        scenario_count = 2 ** len(fixture_pairs)
        for team_key in ("Gujarat", "Rajasthan", "Bangalore"):
            expected = round((brute_force_totals[team_key] / scenario_count) * 100, 2)
            self.assertEqual(analysis["overallProbabilities"][team_key]["top4"], expected)

        self.assertEqual(
            (standings[3]["matches"], standings[3]["wins"], standings[3]["points"]),
            (standings[4]["matches"], standings[4]["wins"], standings[4]["points"]),
        )
        self.assertEqual(
            (standings[4]["matches"], standings[4]["wins"], standings[4]["points"]),
            (standings[5]["matches"], standings[5]["wins"], standings[5]["points"]),
        )
        self.assertGreater(
            analysis["overallProbabilities"]["Gujarat"]["top4"],
            analysis["overallProbabilities"]["Bangalore"]["top4"],
        )


if __name__ == "__main__":
    unittest.main()
