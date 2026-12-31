from datetime import datetime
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

QUICK_PICKS = [
    "Inception",
    "The Dark Knight",
    "Interstellar",
    "Avatar",
    "Pulp Fiction",
]

# Subtle genre-specific poster themes (background gradient + accent glow)
GENRE_THEMES = {
    "Science Fiction": ("#0d1f2d", "#183b4a", "#5ec2d6"),
    "Action": ("#241114", "#3d1a1f", "#e06c65"),
    "Adventure": ("#1b1f14", "#2f3720", "#b8c96c"),
    "Drama": ("#231a12", "#3a2b1c", "#d9a441"),
    "Crime": ("#1c1816", "#332924", "#c98b5b"),
    "Thriller": ("#141920", "#222c38", "#8aa4c2"),
    "Horror": ("#1e111a", "#321a2a", "#b56b96"),
    "Comedy": ("#261e10", "#3d2f18", "#f0bf5d"),
    "Animation": ("#18162b", "#29254a", "#9c94e8"),
    "Fantasy": ("#1a1526", "#2f2545", "#c496e8"),
    "Romance": ("#26151c", "#3d202d", "#e38aa8"),
    "Mystery": ("#131b21", "#202f3a", "#78adc7"),
    "History": ("#221b13", "#382c1d", "#cfa567"),
    "Family": ("#16221b", "#23382c", "#7ec498"),
}
DEFAULT_THEME = ("#211910", "#352718", "#d9a441")

st.set_page_config(
    page_title="CineMatch | Movie Discovery",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# 2. STYLES
# ============================================================

@st.cache_data
def _read_css(path_str: str) -> str:
    path = Path(path_str)
    return path.read_text(encoding="utf-8") if path.exists() else ""


def load_css():
    css = _read_css(str(CSS_PATH))
    if css:
        st.html(f"<style>{css}</style>")


load_css()


# ============================================================
# 3. DATA LOADING & CACHING
# ============================================================

def _parse_genres(value) -> tuple[str, ...]:
    if not isinstance(value, str) or not value.strip():
        return ()
    try:
        data = json.loads(value)
    except (ValueError, TypeError):
        return ()
    if not isinstance(data, list):
        return ()
    return tuple(
        str(item["name"])
        for item in data
        if isinstance(item, dict) and item.get("name")
    )


def _extract_year(value) -> str:
    if not isinstance(value, str) or len(value) < 4:
        return ""
    year = value[:4]
    return year if year.isdigit() else ""


@st.cache_data
def load_catalog():
    if not DATA_PATH.exists():
        st.error(f"Dataset not found: {DATA_PATH}")
        st.stop()

    df = pd.read_csv(DATA_PATH)
    if "title" not in df.columns:
        st.error("Dataset must contain a 'title' column.")
        st.stop()

    df = df.dropna(subset=["title"]).copy()
    df["title"] = df["title"].astype(str).str.strip()
    df["genres_list"] = df["genres"].apply(_parse_genres) if "genres" in df.columns else [() for _ in range(len(df))]
    df["primary_genre"] = df["genres_list"].apply(lambda g: g[0] if g else "Cinema")
    df["release_year"] = df["release_date"].apply(_extract_year) if "release_date" in df.columns else ""

    # Precompute genre index for instant filtering
    all_genres = sorted({genre for genres in df["genres_list"] for genre in genres})
    titles_by_genre = {"All Genres": sorted(df["title"].unique().tolist())}
    for genre in all_genres:
        mask = df["genres_list"].apply(lambda g, target=genre: target in g)
        titles_by_genre[genre] = sorted(df.loc[mask, "title"].unique().tolist())

    # O(1) lookup keeping the most-voted entry when duplicate titles exist
    sort_col = "vote_count" if "vote_count" in df.columns else "popularity"
    dedup = df.sort_values(sort_col, ascending=False, na_position="last").drop_duplicates(subset=["title"], keep="first")
    movie_map = dedup.set_index("title", drop=False).to_dict(orient="index")

    # Pick an acclaimed popular film as Editor's Pick
    if {"vote_count", "vote_average"}.issubset(df.columns):
        popular_acclaimed = df[df["vote_count"] >= 3000]
        pool = popular_acclaimed if not popular_acclaimed.empty else df
        featured_title = str(pool.sort_values(["vote_average", "popularity"], ascending=False).iloc[0]["title"])
    else:
        featured_title = str(df.iloc[0]["title"])

    return movie_map, all_genres, titles_by_genre, featured_title


@st.cache_data(show_spinner=False)
def get_recommendations(title: str, number: int = 10) -> list[dict]:
    results = recommend(title, number=number)
    return results if isinstance(results, list) else []


MOVIE_MAP, ALL_GENRES, TITLES_BY_GENRE, FEATURED_TITLE = load_catalog()
MOVIE_COUNT = len(MOVIE_MAP)
GENRE_COUNT = len(ALL_GENRES)
AVAILABLE_QUICK_PICKS = [title for title in QUICK_PICKS if title in MOVIE_MAP]


# ============================================================
# 4. SESSION STATE & CALLBACKS
# ============================================================

DEFAULT_STATE = {
    "page": "home",
    "selected_movie": None,
    "recommendations": [],
    "detail_movie": None,
    "genre_filter": "All Genres",
    "movie_selector": FEATURED_TITLE,
    "sort_by": "Match Score",
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


def run_match_for(title: str):
    """Callback to generate recommendations and navigate to the home results view."""
    if title not in MOVIE_MAP:
        return
    st.session_state.selected_movie = title
    st.session_state.recommendations = get_recommendations(title, number=10)
    st.session_state.genre_filter = "All Genres"
    st.session_state.movie_selector = title
    st.session_state.detail_movie = None
    st.session_state.page = "home"


def open_detail(title: str):
    st.session_state.detail_movie = title
    st.session_state.page = "detail"


def go_home():
    st.session_state.page = "home"
    st.session_state.detail_movie = None


def on_genre_change():
    genre = st.session_state.genre_filter
    titles = TITLES_BY_GENRE.get(genre, TITLES_BY_GENRE["All Genres"])
    if titles and st.session_state.movie_selector not in titles:
        st.session_state.movie_selector = titles[0]


# ============================================================
# 5. FORMATTING HELPERS
# ============================================================

def safe_text(value, default="Not available") -> str:
    if value is None:
        return default
    try:
        if pd.isna(value):
            return default
    except (TypeError, ValueError):
        pass
    text = str(value).strip()
    return text if text else default


def safe_html(value) -> str:
    return html.escape(str(value))


def to_number(value, default=0.0) -> float:
    try:
        if value is None or pd.isna(value):
            return default
        return float(value)
    except (ValueError, TypeError):
        return default


def format_similarity(value) -> float:
    score = to_number(value)
    if score <= 1.0:
        score *= 100.0
    return max(0.0, min(score, 100.0))


def format_runtime(value) -> str:
    minutes = to_number(value)
    return f"{int(round(minutes))} min" if minutes > 0 else "Runtime N/A"


def format_votes(value) -> str:
    votes = int(round(to_number(value)))
    return f"{votes:,}" if votes > 0 else "N/A"


def format_date(value) -> str:
    raw = safe_text(value, "")
    if not raw:
        return "Date unavailable"
    try:
        return datetime.strptime(raw, "%Y-%m-%d").strftime("%b %d, %Y")
    except ValueError:
        return raw


def format_currency(value) -> str:
    amount = to_number(value)
    if amount <= 0:
        return "N/A"
    if amount >= 1_000_000_000:
        return f"${amount / 1_000_000_000:.2f}B"
    if amount >= 1_000_000:
        return f"${amount / 1_000_000:.0f}M"
    return f"${amount:,.0f}"


def get_monogram(title: str) -> str:
    words = [w for w in str(title).replace(":", " ").split() if w.lower() not in {"the", "a", "an"}]
    if not words:
        return title[:2].upper() if title else "CM"
    if len(words) == 1:
        return words[0][:2].upper()
    return (words[0][0] + words[1][0]).upper()


def get_theme(genre: str) -> tuple[str, str, str]:
    return GENRE_THEMES.get(genre, DEFAULT_THEME)


def sort_recommendations(items: list[dict], sort_by: str) -> list[dict]:
    enriched = []
    for item in items:
        title = safe_text(item.get("title"), "Unknown movie")
        meta = MOVIE_MAP.get(title, {})
        enriched.append(
            {
                **item,
                "title": title,
                "rating": to_number(item.get("rating", meta.get("vote_average", 0))),
                "year": safe_text(meta.get("release_year"), ""),
                "primary_genre": safe_text(meta.get("primary_genre"), "Cinema"),
                "sim_pct": format_similarity(item.get("similarity", 0)),
            }
        )

    if sort_by == "Highest Rated":
        return sorted(enriched, key=lambda m: (m["rating"], m["sim_pct"]), reverse=True)
    if sort_by == "Newest First":
        return sorted(enriched, key=lambda m: (m["year"] or "0000", m["sim_pct"]), reverse=True)
    return sorted(enriched, key=lambda m: m["sim_pct"], reverse=True)


# ============================================================
# 6. HEADER & FOOTER
# ============================================================

def render_header():
    left, right = st.columns([3, 1], vertical_alignment="center")
    with left:
        st.html(
            """
            <div class="brand-container">
                <div class="brand-logo">🎬</div>
                <div>
                    <div class="brand-name">CINE<span>MATCH</span></div>
                    <div class="brand-caption">CONTENT-BASED MOVIE DISCOVERY</div>
                </div>
            </div>
            """
        )
    with right:
        st.html(
            f"""
            <div class="nav-pill">
                <span class="nav-dot"></span>
                {MOVIE_COUNT:,} FILMS INDEXED
            </div>
            """
        )
    st.html('<div class="top-divider"></div>')


def render_footer():
    st.html(
        """
        <footer class="footer">
            <div class="footer-brand">CINE<span>MATCH</span></div>
            <p>Discover more. Watch better. Find your next favorite film.</p>
            <div class="footer-line"></div>
            <div class="footer-bottom">
                <span>Powered by Bag-of-Words &amp; Cosine Similarity</span>
                <span>TMDB 5000 Dataset</span>
            </div>
        </footer>
        """
    )


# ============================================================
# 7. HERO & STATS
# ============================================================

def render_hero():
    featured = MOVIE_MAP.get(FEATURED_TITLE, {})
    title = safe_text(featured.get("title"), FEATURED_TITLE)
    rating = to_number(featured.get("vote_average"))
    year = safe_text(featured.get("release_year"), "")
    genres = featured.get("genres_list", ())
    genre_text = " • ".join(genres[:3]) or "Explore cinema"
    bg_a, bg_b, accent = get_theme(featured.get("primary_genre", "Drama"))
    monogram = get_monogram(title)

    st.html(
        f"""
        <section class="hero">
            <div class="hero-content">
                <div class="eyebrow">
                    <span class="eyebrow-line"></span>
                    EDITOR'S PICK
                </div>
                <h1>Find your next<br><span>favorite story.</span></h1>
                <p class="hero-description">
                    Pick a film you love and let NLP match its genres and keywords
                    against thousands of movies to surface your next great watch.
                </p>
                <div class="hero-meta">
                    <span class="hero-tag">{safe_html(title)}</span>
                    <span>⭐ {rating:.1f}/10</span>
                    {f'<span>{safe_html(year)}</span>' if year else ''}
                    <span>{safe_html(genre_text)}</span>
                </div>
            </div>
            <div class="hero-art">
                <div class="hero-orbit orbit-one"></div>
                <div class="hero-orbit orbit-two"></div>
                <div class="hero-film" style="background: linear-gradient(145deg, {bg_b}, {bg_a} 70%, #090909); border-color: {accent}66; color: {accent};">
                    {safe_html(monogram)}
                </div>
                <div class="hero-art-caption">FEATURED • {safe_html(year or "CLASSIC")}</div>
            </div>
        </section>
        """
    )

    cta_left, cta_right, _ = st.columns([1.2, 1.2, 3.6])
    with cta_left:
        st.button(
            f"✦  Similar to {title}",
            type="primary",
            use_container_width=True,
            key="hero_match_btn",
            on_click=run_match_for,
            args=(title,),
        )
    with cta_right:
        st.button(
            "View movie profile",
            type="secondary",
            use_container_width=True,
            key="hero_detail_btn",
            on_click=open_detail,
            args=(title,),
        )

    st.html(
        f"""
        <div class="stats-strip">
            <div class="stat-item"><strong>{MOVIE_COUNT:,}</strong><span>Movies Indexed</span></div>
            <div class="stat-item"><strong>{GENRE_COUNT}</strong><span>Genres</span></div>
            <div class="stat-item"><strong>BoW</strong><span>CountVectorizer</span></div>
            <div class="stat-item"><strong>Cosine</strong><span>Similarity Scoring</span></div>
        </div>
        """
    )


# ============================================================
# 8. SEARCH & QUICK PICKS
# ============================================================

def render_search():
    st.html(
        """
        <div class="section-heading">
            <div class="eyebrow">DISCOVER SOMETHING NEW</div>
            <h2>Find your <span>perfect movie.</span></h2>
            <p>Filter by genre, search any title, or tap a popular pick below.</p>
        </div>
        """
    )

    filter_col, search_col, action_col = st.columns([1, 2, 1], vertical_alignment="bottom")

    with filter_col:
        selected_genre = st.selectbox(
            "FILTER BY GENRE",
            ["All Genres"] + ALL_GENRES,
            key="genre_filter",
            on_change=on_genre_change,
        )

    filtered_titles = TITLES_BY_GENRE.get(selected_genre, TITLES_BY_GENRE["All Genres"])
    if st.session_state.movie_selector not in filtered_titles:
        st.session_state.movie_selector = filtered_titles[0]

    with search_col:
        selected_movie = st.selectbox(
            "SEARCH OR SELECT A MOVIE",
            options=filtered_titles,
            key="movie_selector",
        )

    with action_col:
        st.button(
            "✦  Find Similar",
            type="primary",
            use_container_width=True,
            key="find_similar_btn",
            on_click=run_match_for,
            args=(selected_movie,),
        )

    if AVAILABLE_QUICK_PICKS:
        st.html('<div class="quick-picks-label">POPULAR STARTING POINTS</div>')
        chip_cols = st.columns(len(AVAILABLE_QUICK_PICKS))
        for idx, pick in enumerate(AVAILABLE_QUICK_PICKS):
            with chip_cols[idx]:
                st.button(
                    pick,
                    type="secondary",
                    use_container_width=True,
                    key=f"quick_pick_{idx}",
                    on_click=run_match_for,
                    args=(pick,),
                )


# ============================================================
# 9. SELECTED MOVIE & RECOMMENDATION GRID
# ============================================================

def render_selected_movie():
    title = st.session_state.selected_movie
    if not title or title not in MOVIE_MAP:
        return

    details = MOVIE_MAP[title]
    rating = to_number(details.get("vote_average"))
    year = safe_text(details.get("release_year"), "")
    runtime = format_runtime(details.get("runtime"))
    genres = details.get("genres_list", ())
    overview = safe_text(details.get("overview"))
    bg_a, bg_b, accent = get_theme(details.get("primary_genre", "Cinema"))
    monogram = get_monogram(title)

    genre_html = "".join(
        f'<span class="genre-chip">{safe_html(g)}</span>'
        for g in genres[:5]
    )

    st.html('<div class="content-divider"></div>')
    st.html(
        f"""
        <div class="selected-movie-card">
            <div class="selected-poster" style="background: linear-gradient(150deg, {bg_b}, {bg_a}); border-color: {accent}55;">
                <div class="poster-symbol" style="color: {accent};">{safe_html(monogram)}</div>
                <div class="poster-label">YOUR PICK</div>
            </div>
            <div class="selected-info">
                <div class="eyebrow">BASED ON YOUR SELECTION</div>
                <h2>{safe_html(title)}</h2>
                <div class="movie-meta">
                    <span>⭐ {rating:.1f}/10</span>
                    {f'<span>• {safe_html(year)}</span>' if year else ''}
                    <span>• {safe_html(runtime)}</span>
                </div>
                <div class="genre-list">{genre_html}</div>
                <p>{safe_html(overview)}</p>
            </div>
        </div>
        """
    )


def render_movie_card_grid(items: list[dict], key_prefix: str = "rec"):
    for start in range(0, len(items), 5):
        batch = items[start : start + 5]
        cols = st.columns(5, gap="medium")

        for offset, movie in enumerate(batch):
            rank = start + offset + 1
            title = movie["title"]
            rating = movie["rating"]
            similarity = movie["sim_pct"]
            year = movie["year"]
            primary_genre = movie["primary_genre"]
            bg_a, bg_b, accent = get_theme(primary_genre)
            monogram = get_monogram(title)

            with cols[offset]:
                st.html(
                    f"""
                    <div class="movie-card">
                        <div class="poster-placeholder" style="background: radial-gradient(circle at 50% 42%, {accent}2e, transparent 58%), linear-gradient(155deg, {bg_b}, {bg_a} 72%, #0a0a0a);">
                            <span class="poster-number">{rank:02d}</span>
                            {f'<span class="poster-year">{safe_html(year)}</span>' if year else ''}
                            <div class="poster-center" style="color: {accent};">{safe_html(monogram)}</div>
                            <span class="poster-genre">{safe_html(primary_genre.upper())}</span>
                        </div>
                        <div class="movie-card-content">
                            <div class="match-label" style="color: {accent};">{similarity:.1f}% MATCH</div>
                            <h3 title="{safe_html(title)}">{safe_html(title)}</h3>
                            <div class="card-rating">⭐ {rating:.1f}/10</div>
                            <div class="similarity-track">
                                <div class="similarity-fill" style="width:{similarity:.1f}%; background: linear-gradient(90deg, {accent}99, {accent});"></div>
                            </div>
                        </div>
                    </div>
                    """
                )
                st.button(
                    "View details",
                    type="secondary",
                    key=f"{key_prefix}_details_{rank}_{title}",
                    use_container_width=True,
                    on_click=open_detail,
                    args=(title,),
                )


def render_recommendations():
    raw_recs = st.session_state.recommendations
    head_left, head_right = st.columns([3, 1], vertical_alignment="bottom")

    with head_left:
        st.html(
            """
            <div class="result-heading recommendation-heading">
                <div class="eyebrow">CURATED FOR YOUR TASTE</div>
                <h2>Movies you'll <span>love next.</span></h2>
            </div>
            """
        )

    if not raw_recs:
        st.info("No recommendations found for this title. Try selecting another movie.")
        return

    with head_right:
        sort_by = st.selectbox(
            "SORT RESULTS",
            ["Match Score", "Highest Rated", "Newest First"],
            key="sort_by",
        )

    sorted_recs = sort_recommendations(raw_recs, sort_by)

    st.html(
        f'<div class="results-count">✦ {len(sorted_recs)} SIMILAR FILMS • SORTED BY {safe_html(sort_by.upper())}</div>'
    )
    render_movie_card_grid(sorted_recs, key_prefix="home")


# ============================================================
# 10. MOVIE PROFILE PAGE
# ============================================================

def render_movie_details(title: str | None):
    details = MOVIE_MAP.get(title) if title else None

    st.html(
        """
        <div class="detail-topbar">
            <div class="detail-brand">🎬 CINE<span>MATCH</span></div>
            <div class="detail-label">MOVIE PROFILE</div>
        </div>
        """
    )

    if not details:
        st.error("Movie details could not be found.")
        st.button("← Back to discovery", type="secondary", on_click=go_home)
        return

    rating = to_number(details.get("vote_average"))
    genres = details.get("genres_list", ())
    primary_genre = details.get("primary_genre", "Cinema")
    overview = safe_text(details.get("overview"))
    release_date = format_date(details.get("release_date"))
    runtime = format_runtime(details.get("runtime"))
    tagline = safe_text(details.get("tagline"), "")
    vote_count = format_votes(details.get("vote_count"))
    popularity = to_number(details.get("popularity"))
    revenue = format_currency(details.get("revenue"))
    bg_a, bg_b, accent = get_theme(primary_genre)
    monogram = get_monogram(title)

    nav_left, nav_right, _ = st.columns([1.3, 1.5, 3.2])
    with nav_left:
        st.button("← Back to discovery", type="secondary", use_container_width=True, on_click=go_home)
    with nav_right:
        st.button(
            "✦  Match movies like this",
            type="primary",
            use_container_width=True,
            key="detail_match_btn",
            on_click=run_match_for,
            args=(title,),
        )

    genre_html = "".join(f'<span class="detail-chip">{safe_html(g)}</span>' for g in genres)
    tagline_html = f'<p class="detail-tagline">“{safe_html(tagline)}”</p>' if tagline else ""

    st.html(
        f"""
        <section class="detail-hero">
            <div class="detail-backdrop">
                <div class="detail-glow" style="background: {accent}22;"></div>
            </div>
            <div class="detail-layout">
                <div class="detail-poster" style="background: radial-gradient(circle at center, {accent}2e, transparent 58%), linear-gradient(150deg, {bg_b}, #090909); border-color: {accent}66;">
                    <div class="detail-poster-symbol" style="color: {accent};">{safe_html(monogram)}</div>
                    <div class="detail-poster-caption">{safe_html(primary_genre.upper())}</div>
                </div>
                <div class="detail-information">
                    <div class="eyebrow">MOVIE PROFILE</div>
                    <h1>{safe_html(title)}</h1>
                    {tagline_html}
                    <div class="detail-rating">
                        <span>⭐ {rating:.1f}/10</span>
                        <span>{safe_html(release_date)}</span>
                        <span>{safe_html(runtime)}</span>
                    </div>
                    <div class="detail-genres">{genre_html}</div>
                    <h3>OVERVIEW</h3>
                    <p class="detail-overview">{safe_html(overview)}</p>
                    <div class="detail-stats">
                        <div class="detail-stat"><span>RATING</span><strong>{rating:.1f}/10</strong></div>
                        <div class="detail-stat"><span>VOTE COUNT</span><strong>{safe_html(vote_count)}</strong></div>
                        <div class="detail-stat"><span>POPULARITY</span><strong>{popularity:.1f}</strong></div>
                        <div class="detail-stat"><span>BOX OFFICE</span><strong>{safe_html(revenue)}</strong></div>
                    </div>
                </div>
            </div>
        </section>
        """
    )

    # Related movies strip directly inside the profile page
    similar = sort_recommendations(get_recommendations(title, number=5), "Match Score")
    if similar:
        st.html(
            """
            <div class="result-heading recommendation-heading">
                <div class="eyebrow">MORE LIKE THIS</div>
                <h2>Similar <span>recommendations.</span></h2>
            </div>
            """
        )
        render_movie_card_grid(similar, key_prefix="detail")

    render_footer()


# ============================================================
# 11. ROUTING
# ============================================================

if st.session_state.page == "detail":
    render_movie_details(st.session_state.detail_movie)
else:
    render_header()
    render_hero()
    render_search()
    if st.session_state.selected_movie:
        render_selected_movie()
        render_recommendations()
    render_footer()
