# Functional dependencies and normalization

The following functional dependency groups describe the intended model.

| Determinant | Dependent attributes |
| --- | --- |
| team ID or unique abbreviation | Franchise name, city and division |
| division name | Conference |
| player ID | Display name, position, physical and draft biography |
| season ID or unique season label | Published thresholds, threshold provenance and latest snapshot date |
| contract ID | Player, original team, agreement dates, free agency designation and provenance |
| contract ID and season ID | Annual salary |
| real membership ID | Player, team, season, observation dates and jersey |
| player ID and season ID in statistics | Games, points, rebounds and assists |
| trade ID | Season, creation and execution times, lifecycle state |
| trade ID and player ID, or trade ID and pick ID | Sending and receiving participant IDs |
| draft pick ID, or draft year and round and original team | Current real owner and provenance |
| player ID and season ID in simulation, or pick ID in simulation | Effective simulated owner and latest trade |

**1NF.** Fields are atomic. Salary years and trade assets each get their own rows. A roster is represented by membership records rather than a list within a team record.

**2NF.** Salary, statistics and transfer data depend on the whole composite key. The individual determinants resolve to referenced entities. Trade teams contain keys only.

**3NF.** Player and team names live in their own entities. Trade status lives on the trade. Salary and thresholds are independent inputs. Views compute payroll and cap positions, and the API derives media links. The generated `active_player` index helper derives its value mechanically from membership state and supports a unique filtered equivalent in MySQL. Simulation overlays materialize the latest ownership linked to the trade log, and both are recorded in the same transaction. Conference is stored with its division and joined into the franchise API response.
