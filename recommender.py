import ast
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_PATH = Path(__file__).resolve().parent / "data" / "tmdb_5000_movies.csv"
REQUIRED_COLUMNS = ["id", "title", "genres", "keywords", "overview", "vote_average"]


def extract_names(value):
    """Parse JSON-like TMDB list columns into a space-separated string of names."""
    if not isinstance(value, str) or not value.strip():
        return ""
    try:
        data = ast.literal_eval(value)
        if not isinstance(data, list):
            return ""
        return " ".join(
            str(item["name"])
            for item in data
            if isinstance(item, dict) and item.get("name")
        )
    except (ValueError, SyntaxError, TypeError):
        return ""


def _load_model():
    """Load the dataset and build the Bag-of-Words feature matrix."""
    df = pd.read_csv(DATA_PATH, usecols=REQUIRED_COLUMNS)
    df = df.dropna(subset=["title"]).reset_index(drop=True)
    df["title"] = df["title"].astype(str)
    df["_title_lower"] = df["title"].str.strip().str.lower()

    genres_text = df["genres"].apply(extract_names)
    keywords_text = df["keywords"].apply(extract_names)
    big_string = (genres_text + " " + keywords_text).fillna("")

    vectorizer = CountVectorizer()
    count_matrix = vectorizer.fit_transform(big_string)
    return df, count_matrix


# Built once at module import; similarities are computed per query to keep
# memory usage minimal (~38 KB per lookup instead of a ~184 MB dense matrix).
movies, _count_matrix = _load_model()


def recommend(movie_title, number=10):
    """Return top-N similar movies using Bag-of-Words and cosine similarity."""
    if not movie_title or number <= 0:
        return []

    target = str(movie_title).strip().lower()
    matching = movies.index[movies["_title_lower"] == target]
    if matching.empty:
        return []

    movie_index = int(matching[0])
    similarities = cosine_similarity(
        _count_matrix[movie_index], _count_matrix
    ).ravel()

    # Exclude the queried movie itself, then sort descending by similarity.
    ranked = sorted(
        (
            (idx, float(score))
            for idx, score in enumerate(similarities)
            if idx != movie_index
        ),
        key=lambda item: item[1],
        reverse=True,
    )[:number]

    recommendations = []
    for index, score in ranked:
        row = movies.iloc[index]
        recommendations.append(
            {
                "title": row["title"],
                "movie_id": row["id"],
                "similarity": round(score, 3),
                "overview": row["overview"],
                "rating": row["vote_average"],
            }
        )

    return recommendations
