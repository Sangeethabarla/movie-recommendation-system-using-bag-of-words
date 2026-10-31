
from pathlib import Path
import html
import json

import pandas as pd
import streamlit as st

from recommender import recommend


# ============================================================
# 1. CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "data" / "tmdb_5000_movies.csv"
CSS_PATH = BASE_DIR / "assets" / "style.css"

st.set_page_config(
    page_title="CineMatch | Movie Discovery",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ============================================================
# 2. LOAD CSS
# ============================================================

def load_css():
    if CSS_PATH.exists():
        css = CSS_PATH.read_text(encoding="utf-8")
        st.html(f"<style>{css}</style>")
    else:
        st.warning("CSS file not found: assets/style.css")


load_css()


# ============================================================
# 3. LOAD DATASET
# ============================================================

@st.cache_data
def load_movies():

    if not DATA_PATH.exists():
        st.error(f"Dataset not found: {DATA_PATH}")
        st.stop()

    df = pd.read_csv(DATA_PATH)

    if "title" not in df.columns:
        st.error("Dataset must contain a title column.")
        st.stop()

    df = df.dropna(subset=["title"]).copy()
    df["title"] = df["title"].astype(str)

    return df


movies = load_movies()

movie_titles = sorted(movies["title"].unique().tolist())


# ============================================================
# 4. SESSION STATE
# ============================================================

defaults = {
    "page": "home",
    "selected_movie": None,
    "recommendations": [],
    "detail_movie": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# 5. HELPER FUNCTIONS
# ============================================================

def safe_text(value, default="Not available"):

    if value is None:
        return default

    try:
        if pd.isna(value):
            return default
    except (TypeError, ValueError):
        pass

    value = str(value).strip()

    return value if value else default


def safe_html(value):
    return html.escape(str(value))


def to_number(value, default=0.0):

    try:
        if value is None or pd.isna(value):
            return default

        return float(value)

    except (ValueError, TypeError):
        return default


def parse_genres(value):

    if isinstance(value, list):
        genre_data = value
    else:
        try:
            genre_data = json.loads(value) if value else []
        except (ValueError, TypeError):
            return []

    if not isinstance(genre_data, list):
        return []

    result = []

    for genre in genre_data:
        if isinstance(genre, dict):
            name = genre.get("name")

            if name:
                result.append(str(name))

    return result


def get_rating(movie):

    return to_number(
        movie.get(
            "vote_average",
            movie.get("rating", 0)
        )
    )


def get_movie_details(title):

    result = movies[movies["title"] == title]

    if result.empty:
        return {}

    return result.iloc[0].to_dict()


def get_similarity(value):

    score = to_number(value)

    if score <= 1:
        score *= 100

    return max(0.0, min(score, 100.0))


# ============================================================
# 6. RECOMMENDATION ENGINE
# ============================================================

def get_recommendations(title):

    # Original recommendation engine.
    # Do not change recommender.py.

    results = recommend(title, number=10)

    if isinstance(results, pd.DataFrame):
        return results.to_dict(orient="records")

    if isinstance(results, list):
        return results

    return []


# ============================================================
# 7. HEADER
# ============================================================

def render_header():

    left, right = st.columns([3, 1])

    with left:

        st.html(
            """
            <div class="brand-container">

                <div class="brand-logo">🎬</div>

                <div>
                    <div class="brand-name">
                        CINE<span>MATCH</span>
                    </div>

                    <div class="brand-caption">
                        YOUR NEXT FAVORITE MOVIE IS JUST A MATCH AWAY
                    </div>
                </div>

            </div>
            """
        )

    with right:

        st.html(
            """
            <div class="nav-label">
                <span class="nav-dot"></span>
                MOVIE DISCOVERY
            </div>
            """
        )

    st.html('<div class="top-divider"></div>')


# ============================================================
# 8. FOOTER
# ============================================================

def render_footer():

    st.html(
        """
        <footer class="footer">

            <div class="footer-brand">
                CINE<span>MATCH</span>
            </div>

            <p>
                Discover more. Watch better.
                Find your next favorite.
            </p>

            <div class="footer-line"></div>

            <div class="footer-bottom">

                <span>
                    Powered by Bag-of-Words & Cosine Similarity
                </span>

                <span>
                    MADE WITH ♥ FOR MOVIE LOVERS
                </span>

            </div>

        </footer>
        """
    )


# ============================================================
# 9. FEATURED MOVIE
# ============================================================

def render_featured_movie():

    if movies.empty:
        return

    if "popularity" in movies.columns:

        featured = movies.sort_values(
            "popularity",
            ascending=False
        ).iloc[0]

    elif "vote_average" in movies.columns:

        featured = movies.sort_values(
            "vote_average",
            ascending=False
        ).iloc[0]

    else:
        featured = movies.iloc[0]

    title = safe_text(featured.get("title"))
    rating = get_rating(featured)

    genres = parse_genres(
        featured.get("genres", "[]")
    )

    genre_text = " • ".join(genres[:3])

    st.html(
        f"""
        <section class="hero">

            <div class="hero-content">

                <div class="eyebrow">
                    <span class="eyebrow-line"></span>
                    EDITOR'S PICK
                </div>

                <h1>
                    Find your next<br>
                    <span>favorite story.</span>
                </h1>

                <p class="hero-description">
                    Discover films that match your taste.
                    Explore movies selected through intelligent
                    content-based recommendations.
                </p>

                <div class="hero-meta">

                    <span class="hero-tag">
                        FEATURED MOVIE
                    </span>

                    <span>⭐ {rating:.1f}/10</span>

                    <span>
                        {safe_html(genre_text or "Explore cinema")}
                    </span>

                </div>

                <div class="featured-title">
                    {safe_html(title)}
                </div>

            </div>

            <div class="hero-art">

                <div class="hero-orbit orbit-one"></div>
                <div class="hero-orbit orbit-two"></div>

                <div class="hero-film">C</div>

                <div class="hero-art-caption">
                    CINEMATIC DISCOVERY
                </div>

            </div>

        </section>
        """
    )


# ============================================================
# 10. MOVIE SEARCH AND GENRE FILTER
# ============================================================

def render_movie_search():

    st.html(
        """
        <div class="section-heading">

            <div class="eyebrow">
                DISCOVER SOMETHING NEW
            </div>

            <h2>
                Find your <span>perfect movie.</span>
            </h2>

            <p>
                Choose a movie you love.
                We'll find films with similar content.
            </p>

        </div>
        """
    )

    # Extract available genres.
    all_genres = set()

    if "genres" in movies.columns:

        for value in movies["genres"].dropna():
            all_genres.update(parse_genres(value))

    all_genres = sorted(all_genres)

    filter_col, search_col = st.columns([1, 2])

    with filter_col:

        selected_genre = st.selectbox(
            "FILTER BY GENRE",
            ["All Genres"] + all_genres,
            key="genre_filter"
        )

    # Filter dataset based on genre.
    if (
        selected_genre == "All Genres"
        or "genres" not in movies.columns
    ):

        filtered_movies = movies

    else:

        filtered_movies = movies[
            movies["genres"].apply(
                lambda value: selected_genre in parse_genres(value)
            )
        ]

    filtered_titles = sorted(
        filtered_movies["title"].dropna().unique().tolist()
    )

    if not filtered_titles:
        filtered_titles = movie_titles

    with search_col:

        selected_movie = st.selectbox(
            "SEARCH OR SELECT A MOVIE",
            options=filtered_titles,
            key="movie_selector"
        )

    button_col, hint_col = st.columns([1, 2])

    with button_col:

        find_clicked = st.button(
            "✦  Find Similar Movies",
            type="primary",
            use_container_width=True
        )

    with hint_col:

        st.html(
            """
            <div class="search-hint">
                Discover movies based on genres and keywords.
            </div>
            """
        )

    # Generate recommendations.
    if find_clicked:

        with st.spinner(
            "Finding movies that match your taste..."
        ):

            try:

                results = get_recommendations(selected_movie)

                st.session_state.selected_movie = selected_movie
                st.session_state.recommendations = results

                st.session_state.page = "home"
                st.session_state.detail_movie = None

                st.rerun()

            except Exception as error:

                st.error(
                    f"Recommendation error: {error}"
                )


# ============================================================
# 11. SELECTED MOVIE INFORMATION
# ============================================================

def render_selected_movie():

    title = st.session_state.selected_movie

    if not title:
        return

    details = get_movie_details(title)

    rating = get_rating(details)

    genres = parse_genres(
        details.get("genres", "[]")
    )

    overview = safe_text(
        details.get("overview")
    )

    genre_html = "".join(
        f'<span class="genre-chip">{safe_html(g)}</span>'
        for g in genres[:5]
    )

    st.html(
        '<div class="content-divider"></div>'
    )

    st.html(
        """
        <div class="result-heading">

            <div class="eyebrow">
                YOUR SELECTED MOVIE
            </div>

            <h2>
                Starting with your <span>favorite.</span>
            </h2>

        </div>
        """
    )

    st.html(
        f"""
        <div class="selected-movie-card">

            <div class="selected-poster">

                <div class="poster-symbol">✦</div>

                <div class="poster-label">
                    YOUR PICK
                </div>

            </div>

            <div class="selected-info">

                <div class="eyebrow">
                    SELECTED FOR YOU
                </div>

                <h2>{safe_html(title)}</h2>

                <div class="movie-meta">
                    ⭐ {rating:.1f}/10
                </div>

                <div class="genre-list">
                    {genre_html}
                </div>

                <p>{safe_html(overview)}</p>

            </div>

        </div>
        """
    )


# ============================================================
# 12. RECOMMENDATION CARDS
# ============================================================

def render_recommendations():

    recommendations = st.session_state.recommendations

    st.html(
        """
        <div class="result-heading recommendation-heading">

            <div class="eyebrow">
                CURATED FOR YOUR TASTE
            </div>

            <h2>
                Movies you'll <span>love next.</span>
            </h2>

            <p>
                Recommendations generated using
                Bag-of-Words and Cosine Similarity.
            </p>

        </div>
        """
    )

    if not recommendations:

        st.info(
            "No recommendations found. Try another movie."
        )

        return

    st.html(
        f"""
        <div class="results-count">
            ✦ {len(recommendations)} MOVIES MATCHED YOUR TASTE
        </div>
        """
    )

    # Five cards per row.
    for start in range(0, len(recommendations), 5):

        batch = recommendations[start:start + 5]

        columns = st.columns(5, gap="medium")

        for index, movie in enumerate(batch):

            title = safe_text(
                movie.get("title"),
                "Unknown movie"
            )

            rating = to_number(
                movie.get(
                    "rating",
                    movie.get("vote_average", 0)
                )
            )

            similarity = get_similarity(
                movie.get("similarity", 0)
            )

            rank = start + index + 1

            with columns[index]:

                st.html(
                    f"""
                    <div class="movie-card">

                        <div class="poster-placeholder">

                            <div class="poster-number">
                                {rank:02d}
                            </div>

                            <div class="poster-center">
                                ✦
                            </div>

                            <div class="poster-bottom">
                                CINEMATCH
                            </div>

                        </div>

                        <div class="movie-card-content">

                            <div class="match-label">
                                {similarity:.1f}% MATCH
                            </div>

                            <h3>
                                {safe_html(title)}
                            </h3>

                            <div class="card-rating">
                                ⭐ {rating:.1f}/10
                            </div>

                            <div class="similarity-track">

                                <div
                                    class="similarity-fill"
                                    style="width:{similarity:.1f}%">
                                </div>

                            </div>

                        </div>

                    </div>
                    """
                )

                if st.button(
                    "›  Movie details",
                    key=f"details_{rank}",
                    use_container_width=True
                ):

                    st.session_state.detail_movie = title
                    st.session_state.page = "detail"

                    st.rerun()


# ============================================================
# 13. FULL-SCREEN MOVIE DETAILS PAGE
# ============================================================

def render_movie_details(title):

    details = get_movie_details(title)

    if not details:

        st.error(
            "Movie details could not be found."
        )

        if st.button("← Back to recommendations"):

            st.session_state.page = "home"
            st.rerun()

        return

    rating = get_rating(details)

    genres = parse_genres(
        details.get("genres", "[]")
    )

    overview = safe_text(
        details.get("overview")
    )

    release_date = safe_text(
        details.get("release_date"),
        "Release date unavailable"
    )

    runtime = safe_text(
        details.get("runtime"),
        "Not available"
    )

    tagline = safe_text(
        details.get("tagline"),
        "A story worth discovering."
    )

    vote_count = safe_text(
        details.get("vote_count"),
        "Not available"
    )

    popularity = to_number(
        details.get("popularity", 0)
    )

    genre_html = "".join(
        f'<span class="detail-chip">{safe_html(g)}</span>'
        for g in genres
    )

    # Detail page header.
    st.html(
        """
        <div class="detail-topbar">

            <div class="detail-brand">
                🎬 CINE<span>MATCH</span>
            </div>

            <div class="detail-label">
                MOVIE PROFILE
            </div>

        </div>
        """
    )

    # Back button.
    if st.button(
        "← Back to recommendations",
        key="back_details"
    ):

        st.session_state.page = "home"
        st.rerun()

    # Movie details.
    st.html(
        f"""
        <section class="detail-hero">

            <div class="detail-backdrop">
                <div class="detail-glow"></div>
            </div>

            <div class="detail-layout">

                <div class="detail-poster">

                    <div class="detail-poster-symbol">
                        ✦
                    </div>

                    <div class="detail-poster-caption">
                        CINEMATCH
                    </div>

                </div>

                <div class="detail-information">

                    <div class="eyebrow">
                        MOVIE DISCOVERY
                    </div>

                    <h1>
                        {safe_html(title)}
                    </h1>

                    <p class="detail-tagline">
                        {safe_html(tagline)}
                    </p>

                    <div class="detail-rating">

                        <span>
                            ⭐ {rating:.1f}/10
                        </span>

                        <span>
                            {safe_html(release_date)}
                        </span>

                        <span>
                            {safe_html(runtime)} min
                        </span>

                    </div>

                    <div class="detail-genres">
                        {genre_html}
                    </div>

                    <h3>
                        ABOUT THE MOVIE
                    </h3>

                    <p class="detail-overview">
                        {safe_html(overview)}
                    </p>

                    <div class="detail-stats">

                        <div class="detail-stat">
                            <span>RATING</span>
                            <strong>{rating:.1f}/10</strong>
                        </div>

                        <div class="detail-stat">
                            <span>VOTE COUNT</span>
                            <strong>{safe_html(vote_count)}</strong>
                        </div>

                        <div class="detail-stat">
                            <span>POPULARITY</span>
                            <strong>{popularity:.1f}</strong>
                        </div>

                    </div>

                </div>

            </div>

        </section>
        """
    )

    st.html(
        """
        <div class="detail-footer">
            DISCOVER MORE MOVIES WITH CINEMATCH
        </div>
        """
    )


# ============================================================
# 14. APPLICATION ROUTING
# ============================================================

if st.session_state.page == "detail":

    render_movie_details(
        st.session_state.detail_movie
    )

else:

    render_header()

    render_featured_movie()

    render_movie_search()

    if st.session_state.selected_movie:

        render_selected_movie()

        render_recommendations()

    render_footer()
