# Trade rules

A proposal carries a season and a nonempty set of directed player and pick moves. The backend checks participants, ownership and duplicates. The same team cannot send an asset to itself. Pick years must be after the selected season's start year. Preview computes the effective roster changes and compares known salary amounts per participant.

- Effective roster size must stay between zero and `TRADE_MAX_ROSTER`.
- For teams projected to finish above the cap and adding known salary, incoming salary may be no greater than outgoing salary times `TRADE_MAX_SALARY_RATIO` plus `TRADE_SALARY_BUFFER`.
- Incomplete salary information produces warnings. When `TRADE_REQUIRE_SALARIES=true`, incomplete information blocks affected player trades. Missing amounts make full payroll projections unavailable.
- Contracts stay attached to players. Payroll follows effective roster ownership and keeps the original signing team accessible.
- All MySQL writes use one transaction. The season row serializes roster changes in that season and picks are locked individually in stable order. Execution rechecks current ownership before writing. A failed asset change rolls back the entire trade.
- The shared simulation overlays real data in one local league scenario. Draft pick overrides persist across seasons. Real roster imports keep their own history.
- Cancelling a proposal changes its status. Completed trades are immutable and replaying a completed trade ID returns its existing result.

The engine implements classroom rules. The official agreement covers further apron restrictions, salary exceptions, player consent and eligibility, trade aggregation, protected picks and other cases beyond this implementation. See the [official NBA/NBPA CBA](https://nbpa.com/cba).
