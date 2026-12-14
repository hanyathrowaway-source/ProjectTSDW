"""Reusable helpers for the exploratory analysis (Task E).

All functions work on the processed `tracks` table (one row per track_id)
and return DataFrames, so the notebooks and `pipeline.py` share the same code.
"""
import numpy as np
import pandas as pd

from .transformation import AUDIO_FEATURES

PROFILE_FEATURES = ["danceability", "energy", "valence", "acousticness",
                    "speechiness", "instrumentalness", "loudness", "tempo", "duration_min"]
POP_FEATURES = AUDIO_FEATURES + ["loudness", "tempo", "duration_min"]


def eta_squared(df, value, group):
    """Share of the total variance of `value` that lies between groups (0-1)."""
    gm = df[value].mean()
    g = df.groupby(group)[value]
    ss_between = (g.size() * (g.mean() - gm) ** 2).sum()
    ss_total = ((df[value] - gm) ** 2).sum()
    return float(ss_between / ss_total)


def genre_profile(tracks, features=PROFILE_FEATURES):
    """Per-genre mean of each feature, plus eta^2 and the range of the genre means
    relative to the overall standard deviation."""
    means = tracks.groupby("primary_genre")[features].mean()
    rows = []
    for f in features:
        rows.append({"feature": f,
                     "eta_squared": round(eta_squared(tracks, f, "primary_genre"), 3),
                     "range_of_genre_means": round(means[f].max() - means[f].min(), 3),
                     "range_in_overall_sd": round((means[f].max() - means[f].min()) / tracks[f].std(), 2),
                     "highest_genre": means[f].idxmax(),
                     "lowest_genre": means[f].idxmin()})
    return means.round(3), pd.DataFrame(rows)


def popularity_correlations(df, features=POP_FEATURES, method="spearman"):
    """Correlation of each feature with track_popularity."""
    return df[features + ["track_popularity"]].corr(method=method)["track_popularity"].drop("track_popularity")


def popularity_correlations_by_genre(tracks, features=POP_FEATURES):
    out = {g: popularity_correlations(d, features) for g, d in tracks.groupby("primary_genre")}
    return pd.DataFrame(out).round(3)


def popularity_sensitivity(tracks, merged, features=POP_FEATURES):
    """Spearman correlation with popularity under alternative preprocessing choices.

    A: unique tracks, everything kept (the reference choice)
    B: all playlist rows (repeated tracks counted several times)
    C: unique tracks, drop tracks flagged by 2+ IQR outlier flags
    D: unique tracks, drop popularity == 0 (possibly 'no data yet')
    E: unique tracks, drop near-duplicate re-releases
    """
    variants = {
        "A_unique_tracks": tracks,
        "B_all_playlist_rows": merged,
        "C_no_multi_outliers": tracks[tracks["iqr_outlier_count"] < 2],
        "D_no_zero_popularity": tracks[tracks["track_popularity"] > 0],
        "E_no_near_duplicates": tracks[~tracks["near_duplicate_extra"]],
    }
    cols = {k: popularity_correlations(v, features) for k, v in variants.items()}
    out = pd.DataFrame(cols).round(3)
    out.loc["n_rows"] = [len(v) for v in variants.values()]
    out["max_abs_change_vs_A"] = (out.drop(columns="max_abs_change_vs_A", errors="ignore")
                                  .sub(out["A_unique_tracks"], axis=0).abs().max(axis=1).round(3))
    out.loc["n_rows", "max_abs_change_vs_A"] = np.nan
    return out


def decade_summary(tracks, min_n=100):
    """Median and mean per release decade for loudness, duration and tempo.
    Decades with fewer than `min_n` tracks are marked and left out of trend statements."""
    g = tracks.groupby("release_decade")
    out = g.agg(n_tracks=("track_id", "size"),
                median_loudness=("loudness", "median"),
                mean_loudness=("loudness", "mean"),
                median_duration_min=("duration_min", "median"),
                mean_duration_min=("duration_min", "mean"),
                median_tempo=("tempo", "median"),
                mean_tempo=("tempo", "mean")).round(2)
    out["enough_data"] = out["n_tracks"] >= min_n
    return out.reset_index()


def decade_sensitivity(tracks):
    """Median loudness by decade for three date-handling choices."""
    base = tracks.groupby("release_decade")["loudness"].median().rename("A_all_dates")
    exact = (tracks[tracks["release_date_precision"] == "day"]
             .groupby("release_decade")["loudness"].median().rename("B_exact_day_only"))
    no_out = (tracks[tracks["iqr_outlier_count"] < 2]
              .groupby("release_decade")["loudness"].median().rename("C_no_multi_outliers"))
    return pd.concat([base, exact, no_out], axis=1).round(2).reset_index()


def write_eda_tables(tracks, merged, reports_dir):
    """Write the summary tables used by notebook 04 and the final report."""
    means, ev = genre_profile(tracks)
    means.reset_index().to_csv(reports_dir / "eda_genre_profile.csv", index=False)
    ev.to_csv(reports_dir / "eda_genre_effect_size.csv", index=False)
    popularity_correlations_by_genre(tracks).reset_index(names="feature").to_csv(
        reports_dir / "eda_popularity_corr_by_genre.csv", index=False)
    popularity_sensitivity(tracks, merged).reset_index(names="feature").to_csv(
        reports_dir / "eda_popularity_sensitivity.csv", index=False)
    decade_summary(tracks).to_csv(reports_dir / "eda_decade_summary.csv", index=False)
    decade_sensitivity(tracks).to_csv(reports_dir / "eda_decade_sensitivity.csv", index=False)
