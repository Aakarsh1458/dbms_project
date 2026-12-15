# Data sources

| Dataset | Source and handling |
| --- | --- |
| Franchises | `nba_api.stats.static.teams` provides IDs and franchise metadata. LeagueStandingsV3 provides division and conference. |
| Rosters | CommonTeamRoster gives player IDs, names, jersey, position, height, weight and birth dates. A snapshot commits after all 30 team responses pass verification. |
| Biography | CommonPlayerInfo optionally adds country and draft biography. |
| Statistics | LeagueDashPlayerStats optionally loads regular-season totals. |
| Seasonal financial thresholds | The NBA's official 2026–27 release supplies the cap, tax and two apron values included in `data/thresholds.2026-27.csv`. |
| Contracts and annual pay | Manually verify player amounts and contract dates against player contract reporting. The import stores source and retrieval date and keeps missing annual amounts unavailable. |
| Free agency | Use a documented UFA or RFA designation in a verified contract row. The API derives upcoming and expired cases from dates, ownership and designation. |
| Future picks | Manually enter the reported unconditional ownership in the pick CSV. Source and retrieval date are mandatory. Protected, conditional and swap rights require independent interpretation and are outside this schema. |

The NBA package endpoint reference documents the parameters and response fields. Live Stats API payloads and MySQL persistence still need verification on a networked setup. Country and draft biography are optional to avoid issuing hundreds of requests during a routine roster refresh. Cache files remain local and may be replayed for the same observation date using `--use-cache`. Retry failures retain existing roster data. Missing contract and pick values are never filled from the synthetic integration examples.

Reference links

- [Official NBA division and conference structure](https://www.nba.com/news/about)

- [nba_api endpoint guide](https://github.com/swar/nba_api/blob/master/docs/nba_api/stats/endpoint_guide.md)
- [CommonTeamRoster fields](https://github.com/swar/nba_api/blob/master/docs/nba_api/stats/endpoints/commonteamroster.md)
- [NBA 2026–27 cap release](https://www.nba.com/news/nba-salary-cap-2026-27-season)
- [Basketball Reference contracts](https://www.basketball-reference.com/contracts/)
- [RealGM future draft picks](https://basketball.realgm.com/nba/draft/future_drafts/detailed)
- [NBA headshot example](https://cdn.nba.com/headshots/nba/latest/1040x760/2544.png)
- [NBA team logo example](https://cdn.nba.com/logos/nba/1610612747/global/L/logo.svg)
