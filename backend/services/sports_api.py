"""Multi-provider live sports scores, schedules, standings, and player stats client."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import threading
import time
from datetime import datetime, timezone
from typing import Any

import requests

from backend.data.sports_catalog import SPORTS_BY_ID


class TTLCache:
    """Simple thread-safe in-memory TTL cache with stale fallback support."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._store: dict[str, tuple[float, Any]] = {}

    def get(self, key: str, allow_stale: bool = False) -> Any | None:
        now = time.time()
        with self._lock:
            entry = self._store.get(key)
            if not entry:
                return None
            expires_at, value = entry
            if allow_stale or expires_at > now:
                return value
            return None

    def set(self, key: str, value: Any, ttl_seconds: int) -> None:
        with self._lock:
            self._store[key] = (time.time() + ttl_seconds, value)


class SportsAPIService:
    """Aggregates keyless and optional-key live sports APIs across multiple sports."""

    ESPN_BASE = "https://site.api.espn.com/apis/site/v2/sports"
    ESPN_STANDINGS_BASE = "https://site.api.espn.com/apis/v2/sports"
    JOLPICA_BASE = "https://api.jolpi.ca/ergast/f1"
    CHESS_PUB_BASE = "https://api.chess.com/pub"
    LICHESS_BASE = "https://lichess.org/api"
    THESPORTSDB_BASE = "https://www.thesportsdb.com/api/v1/json"
    CRICAPI_BASE = "https://api.cricapi.com/v1"
    PANDASCORE_BASE = "https://api.pandascore.co"

    SPORT_LEAGUE_MAP: dict[str, list[dict[str, str]]] = {
        "football": [
            {"path": "soccer/eng.1", "label": "English Premier League"},
            {"path": "soccer/esp.1", "label": "La Liga"},
            {"path": "soccer/uefa.champions", "label": "UEFA Champions League"},
            {"path": "soccer/ita.1", "label": "Serie A"},
            {"path": "soccer/ger.1", "label": "Bundesliga"},
        ],
        "basketball": [
            {"path": "basketball/nba", "label": "NBA"},
            {"path": "basketball/wnba", "label": "WNBA"},
        ],
        "tennis": [
            {"path": "tennis/atp", "label": "ATP Tour"},
            {"path": "tennis/wta", "label": "WTA Tour"},
        ],
        "baseball": [
            {"path": "baseball/mlb", "label": "MLB"},
        ],
        "hockey": [
            {"path": "hockey/nhl", "label": "NHL"},
        ],
        "cricket": [
            {"path": "cricket", "label": "International & Domestic Cricket"},
        ],
        "rugby": [
            {"path": "rugby", "label": "Rugby Union"},
        ],
    }

    def __init__(self, config: Any) -> None:
        self.config = config
        self.cache = TTLCache()
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "SportifyAI/1.0 (https://sportify.local; contact@sportify.local)",
                "Accept": "application/json",
            }
        )

    def _fetch_json(
        self,
        url: str,
        cache_key: str,
        ttl: int,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        timeout: float = 4.0,
    ) -> tuple[Any | None, str | None]:
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached, None

        try:
            resp = self.session.get(url, params=params, headers=headers, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            self.cache.set(cache_key, data, ttl)
            return data, None
        except requests.RequestException:
            stale = self.cache.get(cache_key, allow_stale=True)
            if stale is not None:
                return stale, "Showing cached data (live feed temporarily unreachable)"
            return None, "Live feed temporarily unreachable"
        except ValueError:
            return None, "Live feed returned unexpected response format"

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    # ------------------------------------------------------------------
    # Normalization helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _normalize_espn_events(
        data: dict[str, Any],
        sport: str,
        league_label: str,
    ) -> list[dict[str, Any]]:
        matches: list[dict[str, Any]] = []
        for event in (data or {}).get("events", [])[:15]:
            competitions = event.get("competitions") or []
            if not competitions:
                continue
            comp = competitions[0]
            competitors = comp.get("competitors") or []
            status_obj = comp.get("status") or event.get("status") or {}
            status_type = status_obj.get("type") or {}
            state = status_type.get("state", "pre")
            status_detail = status_type.get("shortDetail") or status_type.get("description") or "Scheduled"

            home = next((c for c in competitors if c.get("homeAway") == "home"), None)
            away = next((c for c in competitors if c.get("homeAway") == "away"), None)
            if not home and len(competitors) >= 1:
                home = competitors[0]
            if not away and len(competitors) >= 2:
                away = competitors[1]

            def team_payload(comp_item: dict[str, Any] | None) -> dict[str, Any]:
                if not comp_item:
                    return {"name": "TBD", "short": "TBD", "score": "-", "logo": ""}
                team = comp_item.get("team") or comp_item.get("athlete") or {}
                return {
                    "name": team.get("displayName") or team.get("shortDisplayName") or team.get("name") or "TBD",
                    "short": team.get("abbreviation") or team.get("shortName") or team.get("displayName") or "TBD",
                    "score": str(comp_item.get("score", "-")) if comp_item.get("score") is not None else "-",
                    "logo": team.get("logo") or "",
                }

            venue = (comp.get("venue") or {}).get("fullName") or ""
            matches.append(
                {
                    "id": str(event.get("id") or ""),
                    "sport": sport,
                    "league": league_label,
                    "title": event.get("name") or event.get("shortName") or "Match",
                    "date": event.get("date") or "",
                    "state": "live" if state == "in" else ("completed" if state == "post" else "upcoming"),
                    "status_text": status_detail,
                    "venue": venue,
                    "home": team_payload(home),
                    "away": team_payload(away),
                    "source": "ESPN Public Feed",
                }
            )
        return matches

    # ------------------------------------------------------------------
    # Live Scores & Schedules
    # ------------------------------------------------------------------
    def _fetch_single_sport_scores(
        self, sp: str, sport_scope: str, league: str | None, ttl: int
    ) -> tuple[list[dict[str, Any]], list[str], list[str]]:
        matches: list[dict[str, Any]] = []
        sources: list[str] = []
        warnings: list[str] = []

        if sp in ("football", "basketball", "tennis", "baseball", "hockey", "rugby"):
            leagues = self.SPORT_LEAGUE_MAP.get(sp, [])
            if league:
                leagues = [l for l in leagues if l["path"] == league] or leagues[:1]
            else:
                leagues = leagues[:2] if sport_scope == "all" else leagues[:3]

            for lg in leagues:
                url = f"{self.ESPN_BASE}/{lg['path']}/scoreboard"
                data, err = self._fetch_json(url, f"espn_sb:{lg['path']}", ttl)
                if err:
                    warnings.append(f"{lg['label']}: {err}")
                if data:
                    sources.append("ESPN Public Feed")
                    matches.extend(self._normalize_espn_events(data, sp, lg["label"]))

        elif sp == "cricket":
            cricapi_key = getattr(self.config, "CRICAPI_KEY", "")
            if cricapi_key:
                data, err = self._fetch_json(
                    f"{self.CRICAPI_BASE}/currentMatches",
                    "cricapi:currentMatches",
                    ttl,
                    params={"apikey": cricapi_key, "offset": 0},
                )
                if err:
                    warnings.append(f"CricketData: {err}")
                if data and data.get("status") == "success":
                    sources.append("CricketData API")
                    for m in (data.get("data") or [])[:10]:
                        teams = m.get("teams") or ["Team A", "Team B"]
                        scores = m.get("score") or []
                        score_a = (
                            f"{scores[0].get('r', '-')}/{scores[0].get('w', '-')} ({scores[0].get('o', '-')} ov)"
                            if len(scores) > 0
                            else "-"
                        )
                        score_b = (
                            f"{scores[1].get('r', '-')}/{scores[1].get('w', '-')} ({scores[1].get('o', '-')} ov)"
                            if len(scores) > 1
                            else "-"
                        )
                        matches.append(
                            {
                                "id": str(m.get("id") or ""),
                                "sport": "cricket",
                                "league": m.get("matchType", "CRICKET").upper(),
                                "title": m.get("name") or f"{teams[0]} vs {teams[1]}",
                                "date": m.get("dateTimeGMT") or m.get("date") or "",
                                "state": "live"
                                if m.get("matchStarted") and not m.get("matchEnded")
                                else ("completed" if m.get("matchEnded") else "upcoming"),
                                "status_text": m.get("status") or "Scheduled",
                                "venue": m.get("venue") or "",
                                "home": {"name": teams[0], "short": teams[0][:3].upper(), "score": score_a, "logo": ""},
                                "away": {"name": teams[1] if len(teams) > 1 else "TBD", "short": (teams[1][:3].upper() if len(teams) > 1 else "TBD"), "score": score_b, "logo": ""},
                                "source": "CricketData API",
                            }
                        )
            else:
                espn_data, err = self._fetch_json(f"{self.ESPN_BASE}/cricket/scoreboard", "espn_sb:cricket", ttl)
                if espn_data:
                    sources.append("ESPN Public Feed")
                    matches.extend(self._normalize_espn_events(espn_data, "cricket", "International Cricket"))
                elif err:
                    warnings.append("Cricket: Live ball-by-ball feed requires optional CRICAPI_KEY in .env.")

                tsdb_events = self._fetch_thesportsdb_events_by_sport("Cricket", ttl)
                if tsdb_events:
                    sources.append("TheSportsDB")
                    matches.extend(tsdb_events)

        elif sp == "formula1":
            f1_matches, f1_err = self._fetch_f1_schedule_and_last(ttl)
            if f1_err:
                warnings.append(f"Formula 1: {f1_err}")
            if f1_matches:
                sources.append("Jolpica F1 API")
                matches.extend(f1_matches)

        elif sp == "chess":
            chess_matches, chess_err = self._fetch_chess_live_feed(ttl)
            if chess_err:
                warnings.append(f"Chess: {chess_err}")
            if chess_matches:
                sources.append("Lichess & Chess.com Public API")
                matches.extend(chess_matches)

        elif sp == "esports":
            pandascore_key = getattr(self.config, "PANDASCORE_API_KEY", "")
            if pandascore_key:
                ps_matches, ps_err = self._fetch_pandascore_matches(pandascore_key, ttl)
                if ps_err:
                    warnings.append(f"Esports (PandaScore): {ps_err}")
                if ps_matches:
                    sources.append("PandaScore API")
                    matches.extend(ps_matches)
            else:
                warnings.append("Esports: Live match feeds require optional PANDASCORE_API_KEY in .env.")

        else:
            catalog_entry = SPORTS_BY_ID.get(sp)
            sport_name = catalog_entry["name"] if catalog_entry else sp.title()
            tsdb_matches = self._fetch_thesportsdb_events_by_sport(sport_name, ttl)
            if tsdb_matches:
                sources.append("TheSportsDB")
                matches.extend(tsdb_matches)
            else:
                warnings.append(
                    f"No live scoreboard events are currently active for {sport_name} from free public feeds."
                )

        return matches, sources, warnings

    def get_live_scores(self, sport: str = "all", league: str | None = None) -> dict[str, Any]:
        sport = (sport or "all").lower().strip()
        ttl = getattr(self.config, "LIVE_CACHE_TTL", 90)
        warnings: list[str] = []
        matches: list[dict[str, Any]] = []
        sources: list[str] = []

        if sport == "all":
            target_sports = ["football", "basketball", "cricket", "formula1", "tennis", "chess"]
        else:
            target_sports = [sport]

        if len(target_sports) == 1:
            matches, sources, warnings = self._fetch_single_sport_scores(target_sports[0], sport, league, ttl)
        else:
            with ThreadPoolExecutor(max_workers=len(target_sports)) as pool:
                results = list(
                    pool.map(lambda s: self._fetch_single_sport_scores(s, sport, league, ttl), target_sports)
                )
            for m_list, s_list, w_list in results:
                matches.extend(m_list)
                sources.extend(s_list)
                warnings.extend(w_list)

        state_rank = {"live": 0, "upcoming": 1, "completed": 2}
        matches.sort(key=lambda m: (state_rank.get(m.get("state", "upcoming"), 3), m.get("date", "")))

        return {
            "sport": sport,
            "updated_at": self._now_iso(),
            "sources": sorted(set(sources)),
            "warnings": warnings,
            "matches": matches[:30],
        }

    def _fetch_f1_schedule_and_last(self, ttl: int) -> tuple[list[dict[str, Any]], str | None]:
        items: list[dict[str, Any]] = []
        last_data, err = self._fetch_json(
            f"{self.JOLPICA_BASE}/current/last/results.json",
            "jolpica:last_results",
            max(ttl, 300),
        )
        if last_data:
            races = (((last_data.get("MRData") or {}).get("RaceTable") or {}).get("Races")) or []
            for race in races[:1]:
                results = race.get("Results") or []
                p1 = results[0] if len(results) > 0 else {}
                p2 = results[1] if len(results) > 1 else {}
                p1_name = f"{(p1.get('Driver') or {}).get('familyName', 'P1')} ({(p1.get('Constructor') or {}).get('name', '')})"
                p2_name = f"{(p2.get('Driver') or {}).get('familyName', 'P2')} ({(p2.get('Constructor') or {}).get('name', '')})"
                items.append(
                    {
                        "id": f"f1-last-{race.get('season')}-{race.get('round')}",
                        "sport": "formula1",
                        "league": f"Formula 1 {race.get('season', '')} • Round {race.get('round', '')}",
                        "title": race.get("raceName") or "Latest Grand Prix",
                        "date": f"{race.get('date', '')}T{race.get('time', '00:00:00Z')}",
                        "state": "completed",
                        "status_text": "Latest Race Result",
                        "venue": ((race.get("Circuit") or {}).get("circuitName")) or "",
                        "home": {"name": p1_name, "short": "P1", "score": "1st", "logo": ""},
                        "away": {"name": p2_name, "short": "P2", "score": "2nd", "logo": ""},
                        "source": "Jolpica F1 API",
                    }
                )

        sched_data, sched_err = self._fetch_json(
            f"{self.JOLPICA_BASE}/current.json",
            "jolpica:schedule",
            max(ttl, 600),
        )
        if sched_data:
            today = datetime.now(timezone.utc).date().isoformat()
            races = (((sched_data.get("MRData") or {}).get("RaceTable") or {}).get("Races")) or []
            upcoming = [r for r in races if (r.get("date") or "") >= today][:3]
            if not upcoming and races:
                upcoming = races[-2:]
            for race in upcoming:
                circuit = race.get("Circuit") or {}
                loc = circuit.get("Location") or {}
                items.append(
                    {
                        "id": f"f1-race-{race.get('season')}-{race.get('round')}",
                        "sport": "formula1",
                        "league": f"Formula 1 {race.get('season', '')} • Round {race.get('round', '')}",
                        "title": race.get("raceName") or "Grand Prix",
                        "date": f"{race.get('date', '')}T{race.get('time', '14:00:00Z')}",
                        "state": "upcoming" if (race.get("date") or "") >= today else "completed",
                        "status_text": f"{loc.get('locality', '')}, {loc.get('country', '')}".strip(", "),
                        "venue": circuit.get("circuitName") or "",
                        "home": {"name": "20 Drivers", "short": "GRID", "score": "Race", "logo": ""},
                        "away": {"name": circuit.get("circuitName") or "Circuit", "short": "CIRCUIT", "score": race.get("date", ""), "logo": ""},
                        "source": "Jolpica F1 API",
                    }
                )

        return items, err or sched_err

    def _fetch_chess_live_feed(self, ttl: int) -> tuple[list[dict[str, Any]], str | None]:
        data, err = self._fetch_json(f"{self.LICHESS_BASE}/tv/channels", "lichess:tv", ttl)
        if not data or not isinstance(data, dict):
            return [], err
        items: list[dict[str, Any]] = []
        for channel_name in ("Top Rated", "Blitz", "Bullet", "Rapid", "Classical"):
            ch = data.get(channel_name)
            if not ch:
                continue
            user = ch.get("user") or {}
            items.append(
                {
                    "id": f"lichess-{channel_name.lower().replace(' ', '-')}-{ch.get('gameId', '')}",
                    "sport": "chess",
                    "league": f"Lichess Live TV • {channel_name}",
                    "title": f"{user.get('name', 'Grandmaster')} ({ch.get('rating', '?')})",
                    "date": self._now_iso(),
                    "state": "live",
                    "status_text": f"Live {channel_name} Stream",
                    "venue": "Lichess Arena",
                    "home": {
                        "name": f"{user.get('title', '')} {user.get('name', 'Player')}".strip(),
                        "short": user.get("title") or "GM",
                        "score": str(ch.get("rating") or "-"),
                        "logo": "",
                    },
                    "away": {
                        "name": "Featured Opponent",
                        "short": "TV",
                        "score": ch.get("color", "live").upper(),
                        "logo": "",
                    },
                    "source": "Lichess Public API",
                }
            )
        return items, None

    def _fetch_pandascore_matches(self, api_key: str, ttl: int) -> tuple[list[dict[str, Any]], str | None]:
        data, err = self._fetch_json(
            f"{self.PANDASCORE_BASE}/matches/upcoming",
            "pandascore:upcoming",
            ttl,
            params={"per_page": 8},
            headers={"Authorization": f"Bearer {api_key}"},
        )
        if not isinstance(data, list):
            return [], err
        items: list[dict[str, Any]] = []
        for m in data[:8]:
            opponents = m.get("opponents") or []
            team1 = ((opponents[0].get("opponent") or {}) if len(opponents) > 0 else {})
            team2 = ((opponents[1].get("opponent") or {}) if len(opponents) > 1 else {})
            game_name = (m.get("videogame") or {}).get("name") or "Esports"
            league_name = (m.get("league") or {}).get("name") or game_name
            items.append(
                {
                    "id": str(m.get("id") or ""),
                    "sport": "esports",
                    "league": f"{game_name} • {league_name}",
                    "title": m.get("name") or "Esports Match",
                    "date": m.get("begin_at") or "",
                    "state": "live" if m.get("status") == "running" else "upcoming",
                    "status_text": (m.get("status") or "upcoming").replace("_", " ").title(),
                    "venue": (m.get("tournament") or {}).get("name") or "Online/LAN",
                    "home": {"name": team1.get("name", "TBD"), "short": team1.get("acronym") or "T1", "score": "-", "logo": team1.get("image_url") or ""},
                    "away": {"name": team2.get("name", "TBD"), "short": team2.get("acronym") or "T2", "score": "-", "logo": team2.get("image_url") or ""},
                    "source": "PandaScore API",
                }
            )
        return items, None

    def _fetch_thesportsdb_events_by_sport(self, sport_name: str, ttl: int) -> list[dict[str, Any]]:
        api_key = getattr(self.config, "THESPORTSDB_API_KEY", "123")
        today = datetime.now(timezone.utc).date().isoformat()
        data, _ = self._fetch_json(
            f"{self.THESPORTSDB_BASE}/{api_key}/eventsday.php",
            f"tsdb:eventsday:{today}:{sport_name}",
            max(ttl, 300),
            params={"d": today, "s": sport_name},
        )
        events = (data or {}).get("events") or []
        results: list[dict[str, Any]] = []
        for ev in events[:8]:
            hs = ev.get("intHomeScore")
            as_ = ev.get("intAwayScore")
            has_score = hs is not None and as_ is not None
            results.append(
                {
                    "id": str(ev.get("idEvent") or ""),
                    "sport": sport_name.lower().replace(" ", ""),
                    "league": ev.get("strLeague") or sport_name,
                    "title": ev.get("strEvent") or "Match",
                    "date": f"{ev.get('dateEvent', '')}T{ev.get('strTime', '00:00:00')}",
                    "state": "completed" if has_score else "upcoming",
                    "status_text": ev.get("strStatus") or ("Final" if has_score else "Scheduled"),
                    "venue": ev.get("strVenue") or "",
                    "home": {
                        "name": ev.get("strHomeTeam") or "Home",
                        "short": (ev.get("strHomeTeam") or "H")[:3].upper(),
                        "score": str(hs) if hs is not None else "-",
                        "logo": ev.get("strHomeTeamBadge") or "",
                    },
                    "away": {
                        "name": ev.get("strAwayTeam") or "Away",
                        "short": (ev.get("strAwayTeam") or "A")[:3].upper(),
                        "score": str(as_) if as_ is not None else "-",
                        "logo": ev.get("strAwayTeamBadge") or "",
                    },
                    "source": "TheSportsDB",
                }
            )
        return results

    # ------------------------------------------------------------------
    # Standings & Rankings
    # ------------------------------------------------------------------
    def get_standings(self, sport: str = "football", league: str | None = None) -> dict[str, Any]:
        sport = (sport or "football").lower().strip()
        ttl = getattr(self.config, "METADATA_CACHE_TTL", 600)

        if sport == "formula1":
            return self._get_f1_standings(ttl)
        if sport == "chess":
            return self._get_chess_standings(ttl)
        if sport in ("football", "basketball", "baseball", "hockey"):
            league_path = league or self.SPORT_LEAGUE_MAP[sport][0]["path"]
            return self._get_espn_standings(sport, league_path, ttl)

        return {
            "sport": sport,
            "title": f"{SPORTS_BY_ID.get(sport, {}).get('name', sport.title())} Standings",
            "updated_at": self._now_iso(),
            "source": "Sportify AI",
            "columns": [],
            "rows": [],
            "note": (
                "Live league table APIs are available directly for Football, Basketball, Formula 1, Chess, Baseball, and Hockey. "
                "Ask Sportify AI for current tournament standings or historical rankings!"
            ),
        }

    def _get_f1_standings(self, ttl: int) -> dict[str, Any]:
        data, err = self._fetch_json(
            f"{self.JOLPICA_BASE}/current/driverstandings.json",
            "jolpica:driver_standings",
            ttl,
        )
        rows: list[dict[str, Any]] = []
        season = ""
        if data:
            lists = ((((data.get("MRData") or {}).get("StandingsTable") or {}).get("StandingsLists")) or [])
            if lists:
                season = str(lists[0].get("season") or "")
                for item in (lists[0].get("DriverStandings") or [])[:15]:
                    driver = item.get("Driver") or {}
                    constructors = item.get("Constructors") or [{}]
                    rows.append(
                        {
                            "rank": item.get("position", "-"),
                            "name": f"{driver.get('givenName', '')} {driver.get('familyName', '')}".strip(),
                            "team": constructors[0].get("name", ""),
                            "played": item.get("wins", "0"),
                            "points": item.get("points", "0"),
                        }
                    )
        return {
            "sport": "formula1",
            "title": f"Formula 1 Drivers' Championship ({season or 'Current Season'})",
            "updated_at": self._now_iso(),
            "source": "Jolpica F1 API",
            "columns": ["Pos", "Driver", "Constructor", "Wins", "Points"],
            "rows": rows,
            "note": err or "",
        }

    def _get_chess_standings(self, ttl: int) -> dict[str, Any]:
        data, err = self._fetch_json(
            f"{self.CHESS_PUB_BASE}/leaderboards",
            "chesscom:leaderboards",
            ttl,
        )
        rows: list[dict[str, Any]] = []
        if data and isinstance(data, dict):
            for idx, player in enumerate((data.get("live_blitz") or [])[:15], start=1):
                rows.append(
                    {
                        "rank": str(player.get("rank") or idx),
                        "name": player.get("name") or player.get("username") or "Player",
                        "team": player.get("title") or "GM",
                        "played": player.get("username") or "-",
                        "points": str(player.get("score") or "-"),
                    }
                )
        return {
            "sport": "chess",
            "title": "Chess.com Live Blitz Global Leaderboard",
            "updated_at": self._now_iso(),
            "source": "Chess.com Public API",
            "columns": ["Rank", "Player", "Title", "Handle", "Rating"],
            "rows": rows,
            "note": err or "",
        }

    def _get_espn_standings(self, sport: str, league_path: str, ttl: int) -> dict[str, Any]:
        url = f"{self.ESPN_STANDINGS_BASE}/{league_path}/standings"
        data, err = self._fetch_json(url, f"espn_standings:{league_path}", ttl)
        rows: list[dict[str, Any]] = []
        title = f"{league_path.upper()} Standings"
        if data:
            title = data.get("name") or title
            children = data.get("children") or [data]
            entries = (((children[0].get("standings") or {}).get("entries")) or [])
            for idx, entry in enumerate(entries[:15], start=1):
                team = entry.get("team") or {}
                stats = {s.get("name"): s.get("displayValue") for s in (entry.get("stats") or []) if s.get("name")}
                rows.append(
                    {
                        "rank": stats.get("rank") or str(idx),
                        "name": team.get("displayName") or team.get("name") or "Team",
                        "team": team.get("abbreviation") or "",
                        "played": stats.get("gamesPlayed") or stats.get("wins") or "-",
                        "points": stats.get("points") or stats.get("winPercent") or stats.get("record") or "-",
                    }
                )
        return {
            "sport": sport,
            "title": title,
            "updated_at": self._now_iso(),
            "source": "ESPN Public Feed",
            "columns": ["Rank", "Team", "Code", "GP/W", "Pts/Pct"],
            "rows": rows,
            "note": err or "",
        }

    # ------------------------------------------------------------------
    # Player & Team Lookup
    # ------------------------------------------------------------------
    def search_entities(self, query: str) -> dict[str, Any]:
        q = (query or "").strip()
        if not q:
            return {"query": "", "players": [], "teams": [], "warnings": ["Provide a player or team name."]}

        ttl = getattr(self.config, "METADATA_CACHE_TTL", 600)
        api_key = getattr(self.config, "THESPORTSDB_API_KEY", "123")
        warnings: list[str] = []

        players_data, p_err = self._fetch_json(
            f"{self.THESPORTSDB_BASE}/{api_key}/searchplayers.php",
            f"tsdb:player:{q.lower()}",
            ttl,
            params={"p": q},
        )
        teams_data, t_err = self._fetch_json(
            f"{self.THESPORTSDB_BASE}/{api_key}/searchteams.php",
            f"tsdb:team:{q.lower()}",
            ttl,
            params={"t": q},
        )
        if p_err:
            warnings.append(p_err)
        if t_err:
            warnings.append(t_err)

        players: list[dict[str, Any]] = []
        for p in ((players_data or {}).get("player") or [])[:8]:
            players.append(
                {
                    "id": str(p.get("idPlayer") or ""),
                    "name": p.get("strPlayer") or "",
                    "sport": p.get("strSport") or "",
                    "team": p.get("strTeam") or "Free Agent / Retired",
                    "nationality": p.get("strNationality") or "",
                    "position": p.get("strPosition") or "",
                    "born": p.get("dateBorn") or "",
                    "thumb": p.get("strThumb") or p.get("strCutout") or "",
                    "bio": (p.get("strDescriptionEN") or "")[:240],
                    "source": "TheSportsDB",
                }
            )

        teams: list[dict[str, Any]] = []
        for t in ((teams_data or {}).get("teams") or [])[:6]:
            teams.append(
                {
                    "id": str(t.get("idTeam") or ""),
                    "name": t.get("strTeam") or "",
                    "sport": t.get("strSport") or "",
                    "league": t.get("strLeague") or "",
                    "country": t.get("strCountry") or "",
                    "stadium": t.get("strStadium") or "",
                    "formed": t.get("intFormedYear") or "",
                    "badge": t.get("strBadge") or t.get("strTeamBadge") or "",
                    "bio": (t.get("strDescriptionEN") or "")[:220],
                    "source": "TheSportsDB",
                }
            )

        return {
            "query": q,
            "players": players,
            "teams": teams,
            "warnings": warnings,
        }

    # ------------------------------------------------------------------
    # Chat Grounding Helper
    # ------------------------------------------------------------------
    def build_live_context_for_chat(self, message: str, sport_category: str = "all") -> tuple[str, list[str]]:
        """Fetch relevant live sports context when a user query touches current scores/standings."""
        lower = (message or "").lower()
        live_triggers = (
            "live",
            "score",
            "scores",
            "today",
            "tonight",
            "schedule",
            "fixture",
            "upcoming",
            "standings",
            "table",
            "ranking",
            "rankings",
            "points table",
            "result",
            "results",
            "current",
            "latest",
            "who won",
            "ಲೈವ್",
            "ಸ್ಕೋರ್",
            "ಪಂದ್ಯ",
            "ವೇಳಾಪಟ್ಟಿ",
            "ಅಂಕಪಟ್ಟಿ",
        )
        if not any(tok in lower for tok in live_triggers):
            return "", []

        detected_sport = sport_category if sport_category != "all" else "all"
        if detected_sport == "all":
            keyword_map = {
                "cricket": ("cricket", "ipl", "t20", "odi", "test match", "ಕ್ರಿಕೆಟ್"),
                "football": ("football", "soccer", "premier league", "epl", "la liga", "champions league", "ಫುಟ್"),
                "basketball": ("basketball", "nba", "wnba", "ಬ್ಯಾಸ್ಕೆಟ್"),
                "formula1": ("formula 1", "f1", "grand prix", "verstappen", "hamilton", "ಫಾರ್ಮುಲಾ"),
                "tennis": ("tennis", "atp", "wta", "wimbledon", "grand slam", "ಟೆನಿಸ್"),
                "chess": ("chess", "lichess", "chess.com", "fide", "gukesh", "ಚೆಸ್"),
                "baseball": ("baseball", "mlb", "ಬೇಸ್"),
                "hockey": ("hockey", "nhl", "fih", "ಹಾಕಿ"),
                "esports": ("esports", "valorant", "cs2", "dota", "league of legends", "worlds"),
            }
            for sp_id, words in keyword_map.items():
                if any(w in lower for w in words):
                    detected_sport = sp_id
                    break

        scores_payload = self.get_live_scores(detected_sport)
        lines: list[str] = [
            f"[LIVE SPORTS API SNAPSHOT | fetched_utc={scores_payload['updated_at']} | sport={detected_sport}]"
        ]
        used_sources = list(scores_payload.get("sources") or [])

        matches = scores_payload.get("matches") or []
        if matches:
            lines.append("Matches / Events:")
            for m in matches[:10]:
                lines.append(
                    f"- [{m['state'].upper()}] ({m['league']}) {m['away']['name']} ({m['away']['score']}) "
                    f"vs {m['home']['name']} ({m['home']['score']}) | Status: {m['status_text']} | Date: {m['date']}"
                )
        else:
            lines.append("Matches / Events: No live/scheduled matches returned from configured feeds right now.")

        if any(tok in lower for tok in ("standing", "table", "ranking", "points", "leaderboard", "ಅಂಕಪಟ್ಟಿ")):
            sp_for_standings = "football" if detected_sport == "all" else detected_sport
            standings = self.get_standings(sp_for_standings)
            if standings.get("rows"):
                used_sources.append(standings["source"])
                lines.append(f"Standings ({standings['title']}):")
                for row in standings["rows"][:10]:
                    lines.append(
                        f"- #{row['rank']} {row['name']} ({row['team']}) | GP/W: {row['played']} | Pts/Rating: {row['points']}"
                    )

        if scores_payload.get("warnings"):
            lines.append("Feed Notes: " + " ; ".join(scores_payload["warnings"]))

        return "\n".join(lines), sorted(set(used_sources))
