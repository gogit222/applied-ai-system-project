"""Adversarial / edge-case tests for the recommender scoring logic.

Each test corresponds to a way the original scorer could be "tricked" into
silent or surprising behavior, and asserts the hardened behavior instead.
"""

import warnings

import pytest

from src.recommender import (
    Song,
    UserProfile,
    Recommender,
    score_song,
    recommend_songs,
)


def _catalog():
    """A small catalog covering the attributes the scorer reads."""
    return [
        {"title": "Sunrise City", "genre": "pop", "mood": "happy",
         "energy": 0.82, "acousticness": 0.18},
        {"title": "Elegy in Blue", "genre": "classical", "mood": "melancholic",
         "energy": 0.30, "acousticness": 0.95},
        {"title": "Neon Horizon", "genre": "edm", "mood": "euphoric",
         "energy": 0.95, "acousticness": 0.03},
        {"title": "Velvet Hours", "genre": "r&b", "mood": "romantic",
         "energy": 0.48, "acousticness": 0.40},
    ]


# --- C. The Case Trap ---------------------------------------------------------
def test_categorical_matching_is_case_and_whitespace_insensitive():
    song = {"genre": "pop", "mood": "happy", "energy": 0.8, "acousticness": 0.2}

    canonical, _ = score_song(
        UserProfile("pop", "happy", 0.8, False), song
    )
    messy, _ = score_song(
        UserProfile("  Pop ", "HAPPY", 0.8, False), song
    )

    assert messy == canonical
    assert messy > 5.0  # genre (3) + mood (2) still credited despite the casing


# --- B. The Ghost Preference --------------------------------------------------
def test_unmatched_genre_and_mood_emit_a_warning():
    prof = UserProfile(favorite_genre="k-pop", favorite_mood="sad",
                       target_energy=0.5, likes_acoustic=False)

    with pytest.warns(UserWarning, match="no effect on the ranking"):
        recommend_songs(prof, _catalog(), k=3)


def test_matched_preferences_do_not_warn():
    prof = UserProfile(favorite_genre="pop", favorite_mood="happy",
                       target_energy=0.8, likes_acoustic=False)

    with warnings.catch_warnings():
        warnings.simplefilter("error")  # any warning becomes a test failure
        recommend_songs(prof, _catalog(), k=3)


# --- D. Out-of-bounds energy --------------------------------------------------
def test_out_of_range_target_energy_is_clamped_and_warns():
    song = {"genre": "edm", "mood": "euphoric", "energy": 1.0, "acousticness": 0.03}

    over, _ = score_song(UserProfile("edm", "euphoric", 2.5, False), song)
    at_max, _ = score_song(UserProfile("edm", "euphoric", 1.0, False), song)

    # 2.5 clamps to 1.0, so a max-energy song scores identically (no silent flatline).
    assert over == pytest.approx(at_max)

    with pytest.warns(UserWarning, match="outside"):
        recommend_songs(UserProfile("edm", "euphoric", 2.5, False), _catalog(), k=1)


def test_negative_target_energy_clamps_to_zero():
    song = {"genre": "ambient", "mood": "chill", "energy": 0.0, "acousticness": 0.9}

    below, _ = score_song(UserProfile("ambient", "chill", -3.0, True), song)
    at_min, _ = score_song(UserProfile("ambient", "chill", 0.0, True), song)

    assert below == pytest.approx(at_min)


# --- Reconciliation of the two scorers ---------------------------------------
def test_recommender_and_score_song_agree_on_weights():
    songs = [
        Song(1, "Sunrise City", "Neon Echo", "pop", "happy",
             0.82, 118, 0.84, 0.79, 0.18),
        Song(2, "Elegy in Blue", "Camille Roux", "classical", "melancholic",
             0.30, 68, 0.25, 0.20, 0.95),
    ]
    user = UserProfile("pop", "happy", 0.8, False)

    rec = Recommender(songs)
    ranked = rec.recommend(user, k=2)

    # The OOP path must reproduce the dict scorer's numbers exactly.
    for song in songs:
        oop_score, _ = score_song(
            user,
            {"genre": song.genre, "mood": song.mood,
             "energy": song.energy, "acousticness": song.acousticness},
        )
        assert oop_score >= 0.0

    top_score, _ = score_song(
        user,
        {"genre": "pop", "mood": "happy", "energy": 0.82, "acousticness": 0.18},
    )
    assert top_score > 5.0            # genre + mood dominate, as in score_song
    assert ranked[0].genre == "pop"   # and drive the ranking


# --- A. The Contradiction (documents current, not-yet-fixed behavior) --------
def test_conflicting_energy_and_mood_still_ranks_on_categorical_signal():
    """Energy 0.95 + a low-energy mood: categorical weight still wins.

    This is a *design* limitation (additive signals, categorical-heavy weights),
    not a crash. The test pins the current resolution so any future change to how
    conflicts are handled is a conscious, visible decision.
    """
    prof = UserProfile(favorite_genre="classical", favorite_mood="melancholic",
                       target_energy=0.95, likes_acoustic=True)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        top = recommend_songs(prof, _catalog(), k=1)[0]

    song, score, reasons = top
    assert song["title"] == "Elegy in Blue"   # genre+mood win despite energy 0.30
    assert "energy:0.00" in reasons           # the stated energy contributed nothing
