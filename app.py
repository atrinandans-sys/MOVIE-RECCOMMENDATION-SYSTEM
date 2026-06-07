import streamlit as st
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from recommender import get_recommendations, get_movies_by_genre, DF, COSINE_SIM

st.set_page_config(
    page_title="CineMatch — Movie Recommender",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@300;400;500;600&display=swap');
  html, body, [class*="css"] { background-color: #0a0a0f; color: #e8e8e8; font-family: 'Inter', sans-serif; }
  .main-header { font-family: 'Bebas Neue', sans-serif; font-size: 4rem; letter-spacing: 0.08em; background: linear-gradient(135deg, #e50914 0%, #ff6b35 50%, #ffd700 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; margin-bottom: 0; line-height: 1; }
  .subtitle { color: #888; font-size: 0.95rem; font-weight: 300; letter-spacing: 0.15em; text-transform: uppercase; margin-top: 4px; margin-bottom: 2rem; }
  .genre-badge { display: inline-block; padding: 3px 12px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; margin-bottom: 8px; }
  .badge-horror { background: #3d0000; color: #ff4444; border: 1px solid #660000; }
  .badge-thriller { background: #1a1a3e; color: #7b7bff; border: 1px solid #2d2d6b; }
  .badge-romantic { background: #3d001a; color: #ff69b4; border: 1px solid #660033; }
  .movie-card { background: #111118; border: 1px solid #1e1e2e; border-radius: 12px; padding: 18px 20px; margin-bottom: 14px; }
  .movie-title { font-family: 'Bebas Neue', sans-serif; font-size: 1.35rem; letter-spacing: 0.04em; color: #f0f0f0; margin-bottom: 2px; }
  .movie-meta { font-size: 0.78rem; color: #666; margin-bottom: 8px; }
  .movie-desc { font-size: 0.85rem; color: #aaa; line-height: 1.6; margin-bottom: 10px; }
  .movie-cast { font-size: 0.78rem; color: #777; }
  .rating-pill { display: inline-block; background: #1a1a00; color: #ffd700; border: 1px solid #333300; border-radius: 20px; padding: 2px 10px; font-size: 0.75rem; font-weight: 600; margin-right: 8px; }
  .sim-pill { display: inline-block; background: #001a1a; color: #00d4aa; border: 1px solid #003333; border-radius: 20px; padding: 2px 10px; font-size: 0.75rem; font-weight: 600; }
  .section-heading { font-family: 'Bebas Neue', sans-serif; font-size: 1.6rem; letter-spacing: 0.06em; color: #ccc; border-bottom: 1px solid #1e1e2e; padding-bottom: 8px; margin-bottom: 16px; margin-top: 24px; }
  .selected-movie-box { background: linear-gradient(135deg, #1a0000 0%, #0a0a1a 100%); border: 1px solid #e50914; border-radius: 14px; padding: 20px 24px; margin-bottom: 24px; }
  .selected-title { font-family: 'Bebas Neue', sans-serif; font-size: 2rem; letter-spacing: 0.05em; color: #fff; }
  div[data-testid="stSidebar"] { background: #07070d; border-right: 1px solid #1a1a2e; }
  .stSelectbox > div > div { background: #111118 !important; border-color: #2a2a3e !important; color: #e8e8e8 !important; }
  .stButton > button { background: linear-gradient(135deg, #e50914, #c00000) !important; color: white !important; border: none !important; border-radius: 8px !important; font-weight: 600 !important; letter-spacing: 0.05em !important; padding: 10px 24px !important; width: 100%; }
  hr { border-color: #1e1e2e !important; }
</style>
""", unsafe_allow_html=True)

GENRE_BADGE = {
    "Horror":   '<span class="genre-badge badge-horror">Horror</span>',
    "Thriller": '<span class="genre-badge badge-thriller">Thriller</span>',
    "Romantic": '<span class="genre-badge badge-romantic">Romantic</span>',
}
GENRE_EMOJI = {"Horror": "👻", "Thriller": "🔍", "Romantic": "💝", "All": "🎬"}

def render_movie_card(row, show_similarity=False):
    badge = GENRE_BADGE.get(row["genre"], "")
    sim_html = ""
    if show_similarity and "similarity" in row:
        pct = int(row["similarity"] * 100)
        sim_html = f'<span class="sim-pill">Match {pct}%</span>'
    st.markdown(f"""
    <div class="movie-card">
      {badge}
      <div class="movie-title">{row['title']} <span style="color:#555;font-size:1rem;font-family:Inter,sans-serif;font-weight:300">({row['year']})</span></div>
      <div class="movie-meta">Directed by {row['director']}</div>
      <div class="movie-desc">{row['description']}</div>
      <div class="movie-cast">🎭 {row['cast']}</div>
      <div style="margin-top:10px"><span class="rating-pill">⭐ {row['rating']}</span>{sim_html}</div>
    </div>
    """, unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<p style="font-family:\'Bebas Neue\',sans-serif;font-size:1.4rem;color:#e50914;letter-spacing:0.08em;">🎬 CineMatch</p>', unsafe_allow_html=True)
    st.markdown('<p style="font-size:0.75rem;color:#555;text-transform:uppercase;letter-spacing:0.1em;margin-top:-10px;">Movie Recommender</p>', unsafe_allow_html=True)
    st.divider()
    mode = st.radio("Mode", ["🎯 Get Recommendations", "📂 Browse by Genre"], label_visibility="collapsed")
    st.divider()
    genre_filter = st.selectbox("Filter Genre", ["All", "Horror", "Thriller", "Romantic"], format_func=lambda g: f"{GENRE_EMOJI[g]}  {g}")
    n_results = st.slider("Number of results", min_value=3, max_value=40, value=6)
    st.divider()
    horror_n = len(DF[DF["genre"] == "Horror"])
    thrill_n = len(DF[DF["genre"] == "Thriller"])
    roman_n  = len(DF[DF["genre"] == "Romantic"])
    st.markdown(f"""
    <div style="font-size:0.75rem;color:#555;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:8px">Library</div>
    <div style="display:flex;flex-direction:column;gap:6px">
      <div style="display:flex;justify-content:space-between;font-size:0.82rem"><span style="color:#ff4444">👻 Horror</span><span style="color:#888">{horror_n} films</span></div>
      <div style="display:flex;justify-content:space-between;font-size:0.82rem"><span style="color:#7b7bff">🔍 Thriller</span><span style="color:#888">{thrill_n} films</span></div>
      <div style="display:flex;justify-content:space-between;font-size:0.82rem"><span style="color:#ff69b4">💝 Romantic</span><span style="color:#888">{roman_n} films</span></div>
      <div style="display:flex;justify-content:space-between;font-size:0.82rem;border-top:1px solid #1e1e2e;padding-top:6px;margin-top:2px"><span style="color:#aaa">Total</span><span style="color:#e50914;font-weight:600">{len(DF)} films</span></div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<h1 class="main-header">CineMatch</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">AI-Powered Movie Recommendation Engine</p>', unsafe_allow_html=True)

if mode == "🎯 Get Recommendations":
    filtered_df = get_movies_by_genre(genre_filter, DF)
    movie_list = filtered_df["title"].tolist()
    col1, col2 = st.columns([3, 1])
    with col1:
        selected = st.selectbox("Pick a movie you loved:", movie_list)
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        run = st.button("Find Similar Movies")

    if selected:
        movie_row = DF[DF["title"] == selected].iloc[0]
        badge = GENRE_BADGE.get(movie_row["genre"], "")
        st.markdown(f"""
        <div class="selected-movie-box">
          {badge}
          <div class="selected-title">{movie_row['title']}</div>
          <div style="color:#777;font-size:0.82rem;margin-top:4px">{movie_row['year']} &nbsp;·&nbsp; Dir. {movie_row['director']} &nbsp;·&nbsp; ⭐ {movie_row['rating']}</div>
          <div style="color:#999;font-size:0.88rem;margin-top:10px;line-height:1.6">{movie_row['description']}</div>
        </div>
        """, unsafe_allow_html=True)

    if run and selected:
        with st.spinner("Analyzing content patterns..."):
            recs = get_recommendations(selected, DF, COSINE_SIM, genre_filter=genre_filter if genre_filter != "All" else None, n=n_results)
        if recs.empty:
            st.warning("No similar movies found for this filter. Try 'All' genres.")
        else:
            st.markdown(f'<div class="section-heading">Recommended For You — {n_results} Picks</div>', unsafe_allow_html=True)
            col_a, col_b = st.columns(2)
            for i, (_, row) in enumerate(recs.iterrows()):
                with (col_a if i % 2 == 0 else col_b):
                    render_movie_card(row, show_similarity=True)
    elif not run:
        st.markdown('<div class="section-heading">Popular Picks</div>', unsafe_allow_html=True)
        top = filtered_df.sort_values("rating", ascending=False).head(6)
        col_a, col_b = st.columns(2)
        for i, (_, row) in enumerate(top.iterrows()):
            with (col_a if i % 2 == 0 else col_b):
                render_movie_card(row)
else:
    browse_genre = genre_filter if genre_filter != "All" else "All"
    browsed = get_movies_by_genre(browse_genre, DF).sort_values("rating", ascending=False)
    label = browse_genre if browse_genre != "All" else "All Genres"
    st.markdown(f'<div class="section-heading">{GENRE_EMOJI.get(browse_genre,"🎬")}  {label} — {len(browsed)} Films</div>', unsafe_allow_html=True)
    sort_by = st.selectbox("Sort by", ["Rating (High to Low)", "Year (Newest)", "Year (Oldest)", "Title A–Z"])
    if sort_by == "Rating (High to Low)":   browsed = browsed.sort_values("rating", ascending=False)
    elif sort_by == "Year (Newest)":         browsed = browsed.sort_values("year", ascending=False)
    elif sort_by == "Year (Oldest)":         browsed = browsed.sort_values("year", ascending=True)
    else:                                    browsed = browsed.sort_values("title", ascending=True)
    browsed = browsed.head(n_results)
    col_a, col_b = st.columns(2)
    for i, (_, row) in enumerate(browsed.iterrows()):
        with (col_a if i % 2 == 0 else col_b):
            render_movie_card(row)

st.divider()
st.markdown('<div style="text-align:center;color:#333;font-size:0.75rem;padding:12px 0;">Built with Python · scikit-learn · Streamlit &nbsp;·&nbsp; TF-IDF Content-Based Filtering</div>', unsafe_allow_html=True)
