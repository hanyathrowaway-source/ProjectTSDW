# Final Report: Spotify Songs Data Wrangling Project

**Course:** Teknik Sampling dan Data Wrangling, Bachelor of Data Science, ITS
**Dataset:** Spotify Genre Data (`spotify_songs.csv`)
**Group:** George Eldzen Edison (5052241024) and _Member 2 (name, NRP)_

---

## 1. Summary

The Spotify songs file looks like a clean table of 32,833 tracks, but it is really a table of *playlist entries*: 13.6% of the rows repeat a track that is already in the data. This project documents the quality of that file, cleans and restructures it into two related tables, validates the result with eight automated PASS/FAIL checks, and uses it to answer three questions about genres, popularity and change over time.

Main results:

- Real data errors were few (6 rows dropped, 7 artist spellings fixed, 1,257 playlist names re-spaced, one text date column converted). The main structural problem is that genre and playlist belong together, not to the track.
- Genres have recognisable but overlapping audio profiles; audio features explain very little of popularity; tracks have become louder and (since the 1990s) shorter.
- The choice of unit (row vs unique track) changes the *size* of the results (2 to 4 points of mean popularity, up to about 0.04 in correlations) but not their direction or ranking.

## 2. Data (Task A)

| Item | Value |
|---|---|
| Source | TidyTuesday 2020-01-21, collected from the Spotify API with `spotifyr`; provided through the course repository |
| Files | 1 (`data/raw/spotify_songs.csv`, kept unchanged) |
| Size | 32,833 rows x 23 columns |
| Unit of observation | one track on one playlist |
| Identifiers | `track_id`, `playlist_id`, `track_album_id` |
| Contents | 28,356 unique tracks, 471 playlists, 22,545 albums, 6 genres, 24 subgenres, release dates 1957 to 2020 |

The data dictionary (43 entries) is in `reports/data_dictionary.csv`. The workflow diagram is `figures/workflow_diagram.png`. Analytical questions:

1. How do audio profiles differ between genres, relative to the spread inside each genre?
2. Which audio features relate to popularity, and is this stable across genres and preprocessing choices?
3. How did loudness, duration and tempo change across release decades?

## 3. Data quality assessment (Task B)

Seven categories were checked and 17 items logged in `reports/quality_issue_log.csv` (evidence, classification, proposed treatment, final decision). Selected results:

| Category | Finding | Classification | Decision |
|---|---|---|---|
| Missing values | 5 rows without title, artist and album (0.015%); no other missing cell | Genuine error | Dropped |
| Duplicates | 0 exact duplicates; 4,477 rows (13.6%) repeat a `track_id` | Valid but redundant | Split into `tracks` and `track_playlist` |
| Potential duplicates | 631 tracks with a different id but same title, artist and audio values | Valid but possibly redundant | Kept and flagged; tested in sensitivity analysis |
| Invalid values | 1 row with placeholder all-zero audio values | Genuine error | Dropped |
| Unusual values | 6 tracks with loudness above 0 dB, 25 tracks shorter than 60 s, popularity 0 for 8.2% of rows | Valid but unusual | Kept and flagged |
| Data types | Release date stored as text in three formats | Genuine error | Parsed, precision kept |
| Inconsistent categories | 7 artist names with spelling variants; 1,257 playlist names with repeated spaces | Genuine error | Standardised |
| Outliers | IQR rule flags 11,781 tracks in at least one numeric column | Valid but unusual | Kept, flagged with `iqr_outlier_count` |
| Structure | Genre belongs to the playlist; 1,687 tracks sit under more than one genre; 5 playlists carry labels of several genres | Structural | `primary_genre`, `n_genres`, conflict flag |

Five quality indicators were computed on the raw and processed data (completeness, validity, type conformity, consistency, uniqueness); see section 6.

## 4. Cleaning and transformation (Task C)

**C1 - Missing data.** The file has no relevant missing values, so a controlled experiment was run on a copy: 10% and 20% of `loudness` were hidden at random (10 repetitions) and filled by four methods.

| Method (20% hidden) | RMSE (dB) | MAE (dB) | SD ratio | Comment |
|---|---:|---:|---:|---|
| Regression on audio features and genre | 2.07 | 1.54 | 0.95 | **Selected**: lowest error |
| KNN (k = 5) | 2.18 | 1.62 | 0.95 | Close second |
| Genre median | 2.96 | 2.14 | 0.91 | Ignores other features |
| Overall mean | 3.04 | 2.30 | 0.89 | Worst, shrinks variance most |

Regression assumes an approximately linear relation between loudness and the other features and that values are missing at random; both are plausible here (loudness is strongly related to energy). No value of the real data was imputed.

**C2 - Cleaning.** Whitespace normalised; 5 unidentifiable rows and 1 failed-analysis row dropped (6 rows, 0.018%); artist spelling unified; release date parsed; label conflicts flagged. Details in `reports/cleaning_log.csv`.

**C3 - Transformations (more than four).** Date/time transformation (year, decade), feature construction (`duration_min`, `tempo_band`, `popularity_tier`, key and mode labels, flags), scaling (z-scores), grouping and aggregation (primary genre, playlist counts, genre summary), flagging/subsetting (outliers, near-duplicates).

**C4 - Integration.** Because there is one source table, two related tables were derived: `tracks` (28,351 rows, one per `track_id`) and `track_playlist` (32,827 rows, one per track-playlist-label). They were merged back with a many-to-one join that is checked not to change the row count (`spotify_processed.csv`).

**C5 - Sensitivity analysis.** Mean popularity per genre was computed three ways: all playlist rows, unique tracks, unique tracks without near-duplicates. The ranking of genres is identical, but counting playlist rows raises the means by about 2 to 4 points. Notebook 04 repeats this for popularity correlations with five variants (section 7).

## 5. Validation (Task D)

| Check | Result |
|---|---|
| V1 required columns exist | PASS |
| V2 data types are correct | PASS |
| V3 values satisfy domain constraints | PASS |
| V4 identifiers are unique where required | PASS |
| V5 identifying fields are complete | PASS |
| V6 derived variables are internally consistent | PASS |
| V7 merge preserves intended structure | PASS |
| V8 subgenre maps to one genre | PASS |

## 6. Before and after

| Indicator | Before | After |
|---|---:|---:|
| Completeness of identifying fields (%) | 99.985 | 100 |
| Validity: rows passing all domain rules (%) | 99.997 | 100 |
| Type conformity: release date as datetime (%) | 0 | 100 |
| Consistency: clean spacing and single artist spelling (%) | 96.028 | 100 |
| Uniqueness: distinct `track_id` in the track table (%) | 86.364 | 100 |

These indicators measure what the pipeline can fix; they do not prove that the Spotify measurements themselves are accurate.

## 7. Exploratory analysis (Task E)

Figures are in `figures/` and the code in `notebooks/04_validation_eda.ipynb`. The unit is one row per track (28,351 tracks); genre is the most frequent playlist genre.

### Q1. Genres

Danceability and speechiness differ most between genres (eta-squared 0.19 and 0.21), energy less (0.14), tempo hardly (0.02).

| Genre | Danceability | Energy | Valence | Acousticness |
|---|---:|---:|---:|---:|
| edm | 0.657 | 0.803 | 0.402 | 0.082 |
| latin | 0.712 | 0.708 | 0.606 | 0.214 |
| pop | 0.635 | 0.698 | 0.503 | 0.174 |
| r&b | 0.671 | 0.588 | 0.539 | 0.263 |
| rap | 0.714 | 0.649 | 0.503 | 0.197 |
| rock | 0.517 | 0.734 | 0.532 | 0.146 |

**Finding 1.** Genres have recognisable profiles (rap and latin the most danceable, EDM the most energetic, rock the least danceable, r&b the least energetic), but at least 79% of the variance of every feature is within genres, so genre is a hint, not a classifier. Removing the 6% multi-genre tracks changes genre means by at most 0.007.

### Q2. Popularity

Spearman correlation with popularity (unique tracks): instrumentalness -0.17, acousticness +0.12, duration -0.12, energy -0.11, danceability +0.05, loudness +0.05, valence +0.03, liveness -0.03, tempo -0.01, speechiness 0.00.

**Finding 2.** Audio features explain very little of popularity, and the direction differs between genres (for example loudness +0.19 in latin but -0.04 in rap; valence +0.11 in EDM but -0.13 in r&b). Under five preprocessing variants (all playlist rows; without multi-outlier tracks; without popularity 0; without near-duplicates) the signs and the four strongest features are unchanged, and magnitudes move by at most 0.04.

### Q3. Decades

| Decade | Tracks | Median loudness (dB) | Median duration (min) | Median tempo (BPM) |
|---|---:|---:|---:|---:|
| 1960s | 132 | -9.45 | 3.16 | 119.2 |
| 1970s | 783 | -9.34 | 4.04 | 122.9 |
| 1980s | 1,089 | -9.25 | 4.32 | 119.2 |
| 1990s | 2,081 | -8.21 | 4.36 | 107.6 |
| 2000s | 3,807 | -6.24 | 3.99 | 116.0 |
| 2010s | 19,830 | -5.88 | 3.46 | 123.9 |
| 2020s (Jan 2020 only) | 626 | -6.41 | 3.15 | 122.0 |

The 1950s (3 tracks) are not interpreted.

**Finding 3.** Median loudness rose by about 3.4 dB from the 1960s-80s to the 2010s, the largest step being 1990s to 2000s; median duration fell from 4.4 to 3.5 minutes between the 1990s and the 2010s; tempo shows no trend. The decade medians barely change when only exact release dates are used or outlier-flagged tracks are removed.

### How preprocessing affects results

| Decision | Effect |
|---|---|
| Row vs unique track | Mean popularity per genre 2 to 4 points higher with rows; correlations up to about 0.03 larger in size; rankings and signs unchanged |
| Keep vs remove popularity 0 | Duration and energy correlations with popularity shrink by about a third (zero-popularity tracks are longer and more energetic on average) |
| Keep vs remove outlier-flagged tracks | Almost no change |
| Multi-genre tracks included or not | Genre means change by at most 0.007 |
| Exact release dates only | Decade medians change by a few tenths of a dB at most |

### Limitations and possible preprocessing bias

- The tracks come from selected playlists and about 70% were released in the 2010s; older decades contain only songs that are still on playlists today (survivorship). The results describe this collection, not all music.
- Genre comes from the playlist. The "primary genre" of multi-genre tracks (ties broken alphabetically) is a convention.
- Popularity is a snapshot; 0 may mean "unpopular" or "no data". The 2020s group contains only January 2020.
- Dates with year-only precision (5.8% of tracks) are set to 1 January; album dates of re-releases are not the original song dates.
- Six rows were dropped; they were unusable, not random, but too few to matter.
- Correlations are descriptive, not causal; with 28 thousand tracks even tiny correlations are statistically significant, so effect size and stability were interpreted instead of p-values.

## 8. Reproducibility

```bash
pip install -r requirements.txt
python -m src.pipeline                    # raw csv -> processed tables, reports, EDA tables
jupyter nbconvert --to notebook --execute --inplace notebooks/0[1-4]*.ipynb
```

All paths are relative to the repository root. The pipeline reads only `data/raw/spotify_songs.csv`. Notebook 05 is the self-contained version published on Kaggle.

## 9. Contributions and use of AI

See the README for the member contribution table. An AI assistant (Claude) was used to help draft code, notebooks and text; the group reviewed, ran and verified everything submitted.
