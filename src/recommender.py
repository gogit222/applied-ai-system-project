from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import math
import warnings
from statistics import mean

@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool

def build_taste_profile() -> UserProfile:
    """Return a specific taste profile for the recommender to compare against."""
    return UserProfile(
        favorite_genre="pop",
        favorite_mood="happy",
        target_energy=0.8,
        likes_acoustic=False,
    )


class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        self.songs = songs

        # detect tempo range from provided songs (fallbacks used if empty)
        tempos = [s.tempo_bpm for s in songs if isinstance(s.tempo_bpm, (int, float))]
        self.tempo_min = min(tempos) if tempos else 40.0
        self.tempo_max = max(tempos) if tempos else 200.0

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        # Delegate to the single source-of-truth scorer so the OOP and
        # dict-based entry points can never diverge in their weights.
        scored: List[Tuple[float, Song]] = []
        for s in self.songs:
            score, _ = score_song(user, _song_to_dict(s))
            scored.append((score, s))

        # sort by descending score
        scored.sort(key=lambda t: t[0], reverse=True)
        return [s for _, s in scored[:k]]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        parts = []
        if _norm_cat(song.genre) is not None and _norm_cat(song.genre) == _norm_cat(user.favorite_genre):
            parts.append(f"Matches your favorite genre: {song.genre}")
        if _norm_cat(song.mood) is not None and _norm_cat(song.mood) == _norm_cat(user.favorite_mood):
            parts.append(f"Matches your mood: {song.mood}")

        e_score = gaussian_score(song.energy, _clamp01(user.target_energy), xmin=0.0, xmax=1.0, sigma=0.1)
        parts.append(f"Energy closeness: {e_score:.2f}")

        if user.likes_acoustic:
            parts.append(f"Acousticness: {song.acousticness:.2f}")
        return "; ".join(parts) if parts else "Recommended based on similarity to your preferences."

def load_songs(csv_path: str) -> List[Dict]:
    """Load songs from a CSV file into a list of dictionaries."""
    import csv

    csv_file = Path(csv_path)
    if not csv_file.is_absolute():
        csv_file = Path(__file__).resolve().parent.parent / csv_file

    results: List[Dict] = []
    with csv_file.open(newline='', encoding='utf-8') as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            row = dict(row)
            for f in ('energy', 'valence', 'danceability', 'acousticness',
                      'instrumentalness', 'liveness'):
                if row.get(f, '') != '':
                    row[f] = float(row[f])
            if row.get('tempo_bpm', '') != '':
                row['tempo_bpm'] = float(row['tempo_bpm'])
            if row.get('popularity', '') != '':
                row['popularity'] = int(row['popularity'])
            results.append(row)
    return results

def _read_prefs(user_prefs) -> Tuple[Optional[str], Optional[str], Optional[float], bool]:
    """Extract (genre, mood, target_energy, likes_acoustic) from a UserProfile or dict.

    Single source of truth so score_song and recommend_songs read prefs identically.
    """
    if isinstance(user_prefs, UserProfile):
        return (
            user_prefs.favorite_genre,
            user_prefs.favorite_mood,
            user_prefs.target_energy,
            user_prefs.likes_acoustic,
        )
    return (
        user_prefs.get('favorite_genre', user_prefs.get('genre')),
        user_prefs.get('favorite_mood', user_prefs.get('mood')),
        user_prefs.get('target_energy', user_prefs.get('energy')),
        user_prefs.get('likes_acoustic', False),
    )

def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """Score a single song against user preferences using weighted recipe signals.

    Categorical matching is case- and whitespace-insensitive, and target_energy is
    clamped to [0, 1] so out-of-range input degrades gracefully instead of silently
    flatlining the energy term.
    """
    reasons: List[str] = []
    score = 0.0

    favorite_genre, favorite_mood, target_energy, likes_acoustic = _read_prefs(user_prefs)

    # `favorite_genre` may be an empty string (no preference) -> treat as absent.
    if favorite_genre and _norm_cat(song.get('genre')) == _norm_cat(favorite_genre):
        score += 3.0
        reasons.append('genre')

    if favorite_mood and _norm_cat(song.get('mood')) == _norm_cat(favorite_mood):
        score += 2.0
        reasons.append('mood')

    if target_energy is not None and 'energy' in song:
        s = gaussian_score(song['energy'], _clamp01(target_energy), xmin=0.0, xmax=1.0, sigma=0.1)
        score += s * 2.0
        reasons.append(f'energy:{s:.2f}')

    if likes_acoustic is not None and 'acousticness' in song:
        if likes_acoustic:
            score += song['acousticness'] * 0.5
        else:
            score += (1.0 - song['acousticness']) * 0.2
        reasons.append('acousticness')

    return score, reasons

def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """Return the top-k songs ranked by their computed recommendation scores.

    Emits warnings when a stated preference cannot influence the ranking (a genre or
    mood absent from the catalog, or an out-of-range target_energy) so silent
    no-op preferences become visible instead of producing confident nonsense.
    """
    favorite_genre, favorite_mood, target_energy, _ = _read_prefs(user_prefs)
    _warn_if_unmatched(favorite_genre, 'genre', songs)
    _warn_if_unmatched(favorite_mood, 'mood', songs)
    _warn_if_energy_out_of_range(target_energy)

    scored: List[Tuple[Dict, float, str]] = [
        (song, score, ", ".join(reasons))
        for song in songs
        for score, reasons in [score_song(user_prefs, song)]
    ]
    return sorted(scored, key=lambda item: item[1], reverse=True)[:k]


# --- Scoring helpers ---
def _norm_cat(value: Optional[str]) -> Optional[str]:
    """Normalize a categorical value (genre/mood) for tolerant equality matching.

    Case- and whitespace-insensitive so 'Pop', ' pop ', and 'pop' all compare equal.
    """
    if value is None:
        return None
    return str(value).strip().lower()

def _clamp01(x: float) -> float:
    """Clamp a numeric value into [0, 1]."""
    return max(0.0, min(1.0, x))

def _song_to_dict(song: "Song") -> Dict:
    """Project a Song dataclass onto the dict shape score_song expects."""
    return {
        'genre': song.genre,
        'mood': song.mood,
        'energy': song.energy,
        'acousticness': song.acousticness,
    }

def _warn_if_unmatched(value: Optional[str], field: str, songs: List[Dict]) -> None:
    """Warn if a stated categorical preference matches no song in the catalog."""
    if not value:
        return
    target = _norm_cat(value)
    if not any(_norm_cat(s.get(field)) == target for s in songs):
        warnings.warn(
            f"No song in the catalog matches {field}={value!r}; "
            f"this preference had no effect on the ranking.",
            stacklevel=2,
        )

def _warn_if_energy_out_of_range(target_energy: Optional[float]) -> None:
    """Warn if target_energy falls outside [0, 1] (it will be clamped when scored)."""
    if target_energy is not None and not (0.0 <= target_energy <= 1.0):
        warnings.warn(
            f"target_energy={target_energy} is outside [0, 1]; "
            f"clamping to {_clamp01(target_energy)} for scoring.",
            stacklevel=2,
        )

def normalize(x: float, xmin: float, xmax: float) -> float:
    """Normalize a value into the range [0, 1]."""
    if xmax == xmin:
        return 0.0
    return (x - xmin) / (xmax - xmin)

def gaussian_score(x: float, pref: float, xmin: float = 0.0, xmax: float = 1.0, sigma: float = 0.1) -> float:
    """Return a Gaussian-based closeness score for a value relative to a preference."""
    xn = normalize(x, xmin, xmax)
    pn = normalize(pref, xmin, xmax)
    # Gaussian kernel
    denom = 2.0 * sigma * sigma
    if denom <= 0:
        return 1.0 if abs(xn - pn) < 1e-9 else 0.0
    return math.exp(-((xn - pn) ** 2) / denom)


def demo_tune_sigma(value: float, pref: float, xmin: float, xmax: float, sigmas: Optional[List[float]] = None) -> List[Tuple[float, float]]:
    """Return example Gaussian scores across a range of sigma values."""
    if sigmas is None:
        sigmas = [0.02, 0.05, 0.08, 0.1, 0.15, 0.2]
    out: List[Tuple[float, float]] = []
    for s in sigmas:
        out.append((s, gaussian_score(value, pref, xmin=xmin, xmax=xmax, sigma=s)))
    return out
