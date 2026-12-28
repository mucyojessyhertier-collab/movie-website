

from http.server import HTTPServer, BaseHTTPRequestHandler
import os
from urllib.parse import urlparse, unquote
import hashlib
import secrets
import sqlite3

sessions = {}
def get_database():
    return sqlite3.connect("mucyo_users.db")


def create_database():
    connection = get_database()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profile_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
avatar TEXT DEFAULT '🎬'
        )
    """)
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN avatar TEXT DEFAULT '🎬'")
    except sqlite3.OperationalError:
        pass
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            movie_title TEXT NOT NULL,
            UNIQUE(username, movie_title)
        )
    """)
    connection.commit()
    connection.close()


create_database()

html = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>MUCYO MOVIES</title>
<meta name="viewport" content="width=device-width, initial-scale=1">

<style>
* {
    box-sizing: border-box;
}

body {
    background: #080808;
    color: white;
    font-family: Arial, sans-serif;
    margin: 0;
}

header {
    background: #080808;
    padding: 22px 5%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #252525;
}

.logo {
    color: #e50914;
    font-size: 28px;
    font-weight: bold;
}

nav a {
    color: white;
    text-decoration: none;
    margin-left: 20px;
}

.hero {
    padding: 100px 7%;
    min-height: 400px;
    background:
    linear-gradient(90deg, #080808 20%, transparent),
    linear-gradient(0deg, #080808, transparent),
    <img class="poster" alt="${movie[0]} poster">
    background-size: cover;
    background-position: center;
}

.hero h1 {
    font-size: 48px;
    margin-bottom: 10px;
}

.hero p {
    color: #ddd;
    max-width: 450px;
    line-height: 1.6;
}

button {
    background: #e50914;
    color: white;
    border: none;
    padding: 13px 24px;
    border-radius: 5px;
    cursor: pointer;
    font-weight: bold;
}

button:hover {
    background: #b20710;
}

.search {
    padding: 30px 5% 10px;
}

input {
    width: 100%;
    max-width: 500px;
    padding: 15px;
    background: #202020;
    color: white;
    border: 1px solid #444;
    border-radius: 6px;
    font-size: 16px;
}

h2 {
    margin: 30px 5% 15px;
}

.movies {
    display: flex;
    flex-wrap: wrap;
    gap: 22px;
    padding: 10px 5% 35px;
}
.categories {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    padding: 10px 5%;
}

.categories button {
    background: #252525;
    border: 1px solid #e50914;
}

.categories button:hover {
    background: #e50914;
}

.movie {
    background: linear-gradient(145deg, #172b49, #071326);
    width: 230px;
    padding: 12px;
    border-radius: 18px;
    transition: all 0.35s ease;
    cursor: pointer;
    border: 1px solid rgba(77, 166, 255, 0.2);
    box-shadow: 0 5px 20px rgba(0,0,0,0.5);
    overflow: hidden;
}

.movie:hover {
    transform: translateY(-10px) scale(1.04);
    border-color: #4da6ff;
    box-shadow: 0 0 28px rgba(77,166,255,0.5);
}

.movie img {
    width: 100%;
    height: 310px;
    object-fit: cover;
    border-radius: 12px;
    transition: transform 0.4s ease;
}

.movie:hover img {
    transform: scale(1.06);
}

.movie h3 {
    font-size: 17px;
    color: white;
    margin: 14px 0;
    font-weight: bold;
}

.rating {
    color: #ffd700;
    font-size: 15px;
    font-weight: bold;
    margin: 8px 0;
}

.description {
    color: #cccccc;
    font-size: 13px;
    line-height: 1.5;
    margin: 8px 0;
}

.movie button {
    width: 100%;
    padding: 12px;
    margin-top: 8px;
    border-radius: 8px;
    font-weight: bold;
    cursor: pointer;
    transition: 0.3s ease;
}

}

.player-section {
    text-align: center;
    padding: 30px 15px 60px;
}

video {
    width: 90%;
    max-width: 850px;
    background: black;
    border-radius: 10px;
}

footer {
    background: #151515;
    text-align: center;
    padding: 25px;
    color: #888;
}

@media (max-width: 600px) {
    .hero h1 {
        font-size: 34px;
    }

    .movie {
        width: calc(50% - 12px);
    }

    nav a {
        margin-left: 8px;
        font-size: 13px;
    }
}

/* DISNEY-INSPIRED MOVIE DETAILS PAGE */

#movieDetails {
    display: none;
    position: fixed;
    inset: 0;
    width: 100%;
    height: 100%;
    padding: 0;
    overflow-y: auto;
    background: #071326;
    color: white;
    z-index: 999999;
    box-sizing: border-box;
}

.details-nav {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 5%;
    background: #071326;
}

.details-nav h2 {
    color: #4da6ff;
    letter-spacing: 2px;
}

.details-nav button {
    background: transparent;
    color: white;
    border: none;
    padding: 10px;
    cursor: pointer;
}

.details-nav button:hover {
    color: #4da6ff;
}


.details-information {
    max-width: 650px;
}

.details-information h1 {
    font-size: 52px;
    margin-bottom: 20px;
}

.details-information p {
    color: #d0d9e8;
    line-height: 1.8;
    font-size: 17px;
}

.movie-metadata {
    display: flex;
    flex-wrap: wrap;
    gap: 18px;
    margin: 25px 0;
    color: #8ecaff;
}

#detailsWatch {
    background: #087cff;
    color: white;
    border: none;
    padding: 15px 30px;
    border-radius: 8px;
    font-size: 17px;
    cursor: pointer;
}

#detailsWatch {
    background: linear-gradient(90deg, #087cff, #4da6ff);
    color: white;
    border: none;
    padding: 15px 32px;
    border-radius: 8px;
    font-size: 17px;
    font-weight: bold;
    cursor: pointer;
    box-shadow: 0 0 15px rgba(77,166,255,0.4);
    transition: all 0.3s ease;
}

#detailsWatch:hover {
    transform: scale(1.07);
    box-shadow: 0 0 30px rgba(77,166,255,0.8);
}
#movieDetails .player-section {
    padding: 35px 7%;
}

#movieDetails video {
    width: 100%;
    max-height: 600px;
    background: black;
}

.recommendation-title {
    padding: 20px 7%;
    color: white;
}

#similarMovies {
    padding: 10px 7% 50px;
}

@media (max-width: 700px) {
    .details-nav {
        flex-direction: column;
        gap: 10px;
    }

    .details-information h1 {
        font-size: 34px;
    }

    .details-hero {
        min-height: 450px;
    }
}

.featured-movie {
    min-height: 480px;
    margin: 35px 0;
    padding: 60px;
    display: flex;
    align-items: center;
    position: relative;
    overflow: hidden;
    background:
        linear-gradient(90deg, #071326 5%, rgba(7,19,38,0.85) 45%, rgba(7,19,38,0.15)),
        linear-gradient(0deg, #071326, transparent 60%),
        url("https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=1600");
    background-size: cover;
    background-position: center;
    border-radius: 20px;
    border: 1px solid rgba(77,166,255,0.3);
    box-shadow: 0 0 35px rgba(0,140,255,0.25);
}
#featuredTrailerFrame {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    border: none;
    z-index: 0;
    pointer-events: none;
}

.featured-overlay {
    position: absolute;
    inset: 0;
    background: linear-gradient(
        90deg,
        rgba(0, 0, 0, 0.95),
        rgba(0, 0, 0, 0.55),
        rgba(0, 0, 0, 0.15)
    );
    z-index: 1;
}

.featured-content {
    position: relative;
    z-index: 2;
}

.featured-content {
    max-width: 600px;
    position: relative;
    z-index: 2;
}
.featured-movie {
    min-height: 550px;
    position: relative;
    overflow: hidden;
    isolation: isolate;
    background-size: cover;
    background-position: center;
    border-radius: 20px;
}

.featured-overlay {
    position: absolute;
    inset: 0;
    background: linear-gradient(
        90deg,
        rgba(0, 0, 0, 0.95),
        rgba(0, 0, 0, 0.55),
        rgba(0, 0, 0, 0.15)
    );
    z-index: 1;
}

.featured-content {
    position: relative;
    z-index: 1;
    max-width: 650px;
    padding: 50px 0;
}

#featuredTitle,
#featuredDescription {
    transition: opacity 0.5s ease;
}

@media (max-width: 768px) {
    .featured-movie {
        min-height: 420px;
        padding: 25px;
    }

    .featured-content {
        padding: 30px 0;
    }

    #featuredTitle {
        font-size: 32px;
    }
}

.featured-label {
    display: inline-block;
    color: #4da6ff;
    font-weight: bold;
    letter-spacing: 4px;
    font-size: 14px;
    margin-bottom: 15px;
}

.featured-content h1 {
    font-size: 58px;
    color: white;
    margin: 15px 0;
    text-shadow: 0 4px 15px black;
}

.featured-content p {
    color: #e0e8f5;
    font-size: 18px;
    line-height: 1.8;
    margin-bottom: 25px;
}

@media (max-width: 600px) {
    .featured-movie {
        min-height: 350px;
        padding: 25px;
    }

    .featured-content h1 {
        font-size: 35px;
    }
}

.featured-content p {
    font-size: 17px;
    line-height: 1.6;
}
#cinemaButton,
#trailerButton {
    width: auto;
    padding: 12px 25px;
    margin: 10px 8px 15px 0;
}

.player-section:fullscreen {
    background: #050b16;
    padding: 25px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.player-section:fullscreen video {
    width: 100%;
    max-height: 85vh;
    object-fit: contain;
}

.cinema-player {
    width: 100%;
    max-width: 100%;
    background: #000;
    border-radius: 12px;
    overflow: hidden;
    position: relative;
    border: 1px solid #333;
    box-sizing: border-box;
}

.cinema-player video {
    display: block;
    width: 100%;
    height: auto;
    max-height: 650px;
    background: #000;
    object-fit: contain;
}
.player-controls {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 15px;
    background: #111;
    flex-wrap: wrap;
}

.cinema-player.hide-controls .player-controls {
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.4s ease;
}

.cinema-player .player-controls {
    opacity: 1;
    transition: opacity 0.4s ease;
}

.player-controls button {
    background: #e50914;
    color: white;
    border: none;
    padding: 10px 15px;
    border-radius: 6px;
    cursor: pointer;
    font-weight: bold;
}

.player-controls button:hover {
    background: #ff3030;
}

#progressBar {
    flex: 1;
    min-width: 100px;
    accent-color: #e50914;
    cursor: pointer;
}

#volumeControl {
    width: 85px;
    accent-color: #e50914;
    cursor: pointer;
}

#speedControl {
    background: #222;
    color: white;
    padding: 9px;
    border: 1px solid #444;
    border-radius: 6px;
}

#videoTime {
    color: white;
    font-size: 13px;
}

.cinema-mode {
    box-shadow: 0 0 35px rgba(229, 9, 20, 0.4);
}

.cinema-player:fullscreen {
    position: fixed;
    inset: 0;
    width: 100vw !important;
    height: 100vh !important;
    max-width: none !important;
    margin: 0;
    padding: 0;
    background: #000;
    display: grid;
    grid-template-rows: minmax(0, 1fr) auto;
}
.cinema-player:fullscreen video {
    display: block;
    width: 100% !important;
    max-width: none !important;
    height: 100% !important;
    max-height: none !important;
    min-width: 0;
    min-height: 0;
    object-fit: contain;
}
.cinema-player:fullscreen .player-controls {
    width: 100%;
    min-height: 70px;
}
</style>
</head>

<body>

<header>
    <div class="logo">MUCYO MOVIES</div>
    <nav>
        <a href="#">Home</a>
        <a href="#movies">Movies</a>
        <a href="#player">Watch</a>
<a href="/profiles" class="profile-button">👤 PROFILE</a>
    </nav>
</header>

<section class="hero">
    <h1>Unlimited Movies.</h1>
    <p>Welcome to MUCYO MOVIES.
    Discover movies and enjoy your entertainment.</p>
    <button onclick="document.getElementById('movies').scrollIntoView({behavior:'smooth'})">
        EXPLORE MOVIES
    </button>
</section>

<div class="search">
    <input id="search" placeholder="Search your favorite movie..."
    oninput="searchMovies()">
</div>

<h2>Browse Categories</h2>

<div class="categories">
    <button onclick="filterCategory('all')">ALL</button>
    <button onclick="filterCategory('action')">ACTION</button>
    <button onclick="filterCategory('comedy')">COMEDY</button>
    <button onclick="filterCategory('adventure')">ADVENTURE</button>
    <button onclick="filterCategory('animation')">ANIMATION</button>
</div>
<section id="featuredMovie" class="featured-movie">

<iframe
    id="featuredTrailerFrame"
    src=""
    allow="autoplay; encrypted-media"
    frameborder="0">
</iframe>

    <div class="featured-overlay"></div>

    <div class="featured-content">
        <span class="featured-label">⭐ FEATURED MOVIE</span>

        <h1 id="featuredTitle">Big Buck Bunny</h1>

        <p id="featuredDescription">
            Discover amazing movies on MUCYO MOVIES.
        </p>

        <button id="featuredWatch" class="watch-button">
            ▶ WATCH NOW
        </button>
    </div>

</section>
<section id="watchlistSection">
    <h2>❤️ MY WATCHLIST</h2>
    <div class="movies" id="watchlistMovies"></div>
</section>
<h2>Popular Movies</h2>

<div class="movies" id="movies">

<div class="movie" data-category="animation">
    <img src="https://upload.wikimedia.org/wikipedia/commons/c/c5/Big_buck_bunny_poster_big.jpg">
    <h3>Big Buck Bunny</h3>
<p class="rating">⭐ 8.5/10</p>
<button onclick="openMovieDetails('Big Buck Bunny', 'https://www.w3schools.com/html/mov_bbb.mp4', 'animation')">WATCH NOW</button>
</div>
<div class="movie" data-category="adventure">

    <<img src="https://upload.wikimedia.org/wikipedia/commons/0/0c/ElephantsDreamPoster.jpg">
    <h3>Elephants Dream</h3>
<p class="rating">⭐ 8.5/10</p>
<button onclick="openMovieDetails('Elephants Dream', 'https://storage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4', 'animation')">WATCH NOW</button>
</div>

<div class="movie" data-category="adventure">
<img src="https://upload.wikimedia.org/wikipedia/commons/8/8f/Sintel_poster.jpg">
    <h3>Sintel</h3>
<p class="rating">⭐ 8.5/10</p>
<button onclick="openMovieDetails('Sintel', 'https://storage.googleapis.com/gtv-videos-bucket/sample/Sintel.mp4', 'adventure')">WATCH NOW</button>
</div>

</div>


<div id="movieDetails" class="details-popup">

    <nav class="details-nav">
        <h2>MUCYO MOVIES</h2>
        <div>
            <button onclick="closeMovieDetails()">HOME</button>
            <button onclick="closeMovieDetails()">MOVIES</button>
            <button onclick="closeMovieDetails()">ABOUT</button>
        </div>
    </nav>

    <div class="details-hero">
        <div class="details-information">
            <h1 id="detailsTitle"></h1>

            <p id="detailsSummary"></p>

            <div class="movie-metadata">
                <span id="detailsDate">Coming soon</span>
                <span id="detailsDuration">Coming soon</span>
                <span id="detailsLanguage">Coming soon</span>
                <span id="detailsQuality">Coming soon</span>
            </div>

            <button id="detailsWatch" class="watch-button">
                ▶ WATCH NOW
            </button>
        </div>
    </div>

    <div class="player-section" id="player">
        <h2>NOW PLAYING</h2>
<button id="trailerButton" class="watch-button">
<div id="trailerContainer" style="display:none; margin:20px 0;">
    <iframe
        id="trailerFrame"
        width="100%"
        height="400"
        src=""
        title="Movie Trailer"
        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
        referrerpolicy="strict-origin-when-cross-origin"
        allowfullscreen>
    </iframe>
</div>
    WATCH TRAILER
</button>

<button id="cinemaButton" class="watch-button">
    CINEMA MODE
</button>
<div class="cinema-player" id="cinemaPlayer">
<iframe
    id="youtubeTrailerPlayer"
    width="100%"
    height="500"
    style="display:none; border:0;"
    referrerpolicy="strict-origin-when-cross-origin"
    allow="autoplay; encrypted-media; picture-in-picture"
    allowfullscreen>
</iframe>

    <video id="videoPlayer" width="100%">
        <source id="videoSource" src="" type="video/mp4">
        Your browser does not support HTML5 video.
    </video>

    <div class="player-controls">

        <button onclick="togglePlay()" id="playButton">
            ▶
        </button>

        <input
            type="range"
            id="progressBar"
            min="0"
            max="100"
            value="0"
        >

        <span id="videoTime">00:00</span>

        <input
            type="range"
            id="volumeControl"
            min="0"
            max="1"
            step="0.1"
            value="1"
        >

        <select id="speedControl">
            <option value="0.5">0.5x</option>
            <option value="1" selected>1x</option>
            <option value="1.5">1.5x</option>
            <option value="2">2x</option>
        </select>

        <button onclick="toggleCinema()">
            CINEMA
        </button>

        <button onclick="toggleFullscreen()">
            ⛶
        </button>

    </div>
</div>
    </div>

    <h2 class="recommendation-title">YOU MAY ALSO LIKE</h2>
    <div id="similarMovies" class="movies"></div>

</div>

<footer>
    © 2026 MUCYO MOVIES. All Rights Reserved.
</footer>

<script>

let controlsHideTimer;

function revealVideoControls() {
    const playerContainer = document.getElementById("cinemaPlayer");
    const videoElement = document.getElementById("videoPlayer");

    playerContainer.classList.remove("hide-controls");
    clearTimeout(controlsHideTimer);

    if (!document.fullscreenElement || videoElement.paused) return;

    controlsHideTimer = setTimeout(() => {
        if (document.fullscreenElement && !videoElement.paused) {
            playerContainer.classList.add("hide-controls");
        }
    }, 3000);
}

const playerContainerForControls = document.getElementById("cinemaPlayer");

playerContainerForControls.addEventListener("mousemove", revealVideoControls);
playerContainerForControls.addEventListener("click", revealVideoControls);

document.addEventListener("fullscreenchange", () => {
    playerContainerForControls.classList.remove("hide-controls");
    clearTimeout(controlsHideTimer);

    if (document.fullscreenElement) {
        revealVideoControls();
    }
});
function togglePlay() {
    const player = document.getElementById("videoPlayer");
    const button = document.getElementById("playButton");

    if (player.paused) {
        player.play();
        button.textContent = "⏸";
    } else {
        player.pause();
        button.textContent = "▶";
    }
}

const player = document.getElementById("videoPlayer");

player.addEventListener("play", () => {
    document.getElementById("playButton").textContent = "⏸";
});

player.addEventListener("pause", () => {
    document.getElementById("playButton").textContent = "▶";
});

player.addEventListener("timeupdate", () => {
    const progress = document.getElementById("progressBar");

    if (player.duration) {
        progress.value = (player.currentTime / player.duration) * 100;
    }

    const minutes = Math.floor(player.currentTime / 60);
    const seconds = Math.floor(player.currentTime % 60);

    document.getElementById("videoTime").textContent =
        `${minutes}:${String(seconds).padStart(2, "0")}`;
});

document.getElementById("progressBar").addEventListener("input", (event) => {
    if (player.duration) {
        player.currentTime = (event.target.value / 100) * player.duration;
    }
});

document.getElementById("volumeControl").addEventListener("input", (event) => {
    player.volume = Number(event.target.value);
});

document.getElementById("speedControl").addEventListener("change", (event) => {
    player.playbackRate = Number(event.target.value);
});

function toggleCinema() {
    document.getElementById("cinemaPlayer").classList.toggle("cinema-mode");
}

function toggleFullscreen() {
    const container = document.getElementById("cinemaPlayer");

    if (!document.fullscreenElement) {
        container.requestFullscreen().then(() => {
            container.style.width = "100vw";
            container.style.height = "100vh";
        }).catch(error => {
            console.error("Fullscreen error:", error);
        });
    } else {
        document.exitFullscreen();
    }
}

function watch(link) {
    let player = document.getElementById("video");
    player.src = link;
    player.play();
    player.scrollIntoView({behavior:"smooth"});
}

function filterCategory(category) {
    document.querySelectorAll(".movie").forEach(movie => {
        let matchesCategory =
            category === "all" ||
            movie.dataset.category === category;

        movie.style.display = matchesCategory ? "block" : "none";
    });
function playMovie(videoUrl) {
    const player = document.getElementById("videoPlayer");
    const source = document.getElementById("videoSource");

    source.src = videoUrl;
    player.load();
    player.play();
    player.scrollIntoView({ behavior: "smooth" });
}
}
function searchMovies() {
    let value = document.getElementById("search").value.toLowerCase();

    document.querySelectorAll(".movie").forEach(movie => {
        movie.style.display =
        movie.innerText.toLowerCase().includes(value)
        ? "block" : "none";
    });
}
const extraMovies = [
  ["The Lion King", "adventure", "/videos/lionking.mp4"],
["Finding Nemo", "adventure", "/videos/findingnemo.mp4"],
["Toy Story", "comedy", "/videos/toystory.mp4"],
["Shrek", "comedy", "/videos/shrek.mp4"],
["Cars", "adventure", "/videos/cars.mp4"],
["Frozen", "adventure", "/videos/frozen.mp4"],
["Moana", "adventure", "/videos/moana.mp4"],
["Coco", "adventure", "/videos/coco.mp4"],
["The Incredibles", "action", "/videos/incredibles.mp4"],
["Madagascar", "comedy", "/videos/madagascar.mp4"],
["Kung Fu Panda", "action", "/videos/kungfupanda.mp4"],
["Ratatouille", "comedy", "/videos/ratatouille.mp4"],
["Up", "adventure", "/videos/up.mp4"],
["WALL-E", "adventure", "/videos/walle.mp4"],
["Monsters Inc", "comedy", "/videos/monstersinc.mp4"],
["Despicable Me", "comedy", "/videos/despicableme.mp4"],
["How to Train Your Dragon", "adventure", "/videos/dragon.mp4"],
["The Croods", "adventure", "/videos/croods.mp4"],
["Ice Age", "comedy", "/videos/iceage.mp4"],
["Tangled", "adventure", "/videos/tangled.mp4"],
["Puss in Boots", "adventure", "/videos/pussinboots.mp4"],
["The Secret Life of Pets", "comedy", "/videos/secretlife.mp4"],
["Sing", "comedy", "/videos/sing.mp4"],
["Brave", "adventure", "/videos/brave.mp4"],
["The Good Dinosaur", "adventure", "/videos/gooddinosaur.mp4"],
["Inside Out", "comedy", "/videos/insideout.mp4"],
["Inside Out 2", "comedy", "/videos/insideout2.mp4"],
["Elemental", "adventure", "/videos/elemental.mp4"],
["Encanto", "adventure", "/videos/encanto.mp4"],
["The Bad Guys", "comedy", "/videos/badguys.mp4"],
["Megamind", "comedy", "/videos/megamind.mp4"],
["Hotel Transylvania", "comedy", "/videos/hoteltransylvania.mp4"],
["Rio", "adventure", "/videos/rio.mp4"],
["The Angry Birds Movie", "comedy", "/videos/angrybirds.mp4"],
["The Lorax", "adventure", "/videos/lorax.mp4"],
["Minions", "comedy", "/videos/minions.mp4"],
["Lightyear", "adventure", "/videos/lightyear.mp4"],
["Onward", "adventure", "/videos/onward.mp4"],
["Luca", "adventure", "/videos/luca.mp4"],
["The Super Mario Bros. Movie", "adventure", "/videos/mario.mp4"],
["Spider-Man: Into the Spider-Verse", "action", "/videos/spiderman.mp4"],
["Spider-Man: Across the Spider-Verse", "action", "/videos/spiderman2.mp4"],
["The Lego Movie", "comedy", "/videos/lego.mp4"],
["The Lego Batman Movie", "comedy", "/videos/legobatman.mp4"],
["Paddington", "comedy", "/videos/paddington.mp4"],
["Paddington 2", "comedy", "/videos/paddington2.mp4"],
["The Jungle Book", "adventure", "/videos/junglebook.mp4"],
["Mulan", "action", "/videos/mulan.mp4"],
["Aladdin", "adventure", "/videos/aladdin.mp4"],
["Beauty and the Beast", "adventure", "/videos/beautybeast.mp4"],
["The Little Mermaid", "adventure", "/videos/mermaid.mp4"],
["Zootopia", "comedy", "/videos/zootopia.mp4"],
["Wreck-It Ralph", "comedy", "/videos/ralph.mp4"],
["Ralph Breaks the Internet", "comedy", "/videos/ralph2.mp4"],
["Bolt", "adventure", "/videos/bolt.mp4"],
["Chicken Run", "comedy", "/videos/chickenrun.mp4"],
["The Peanuts Movie", "comedy", "/videos/peanuts.mp4"],
["Ferdinand", "comedy", "/videos/ferdinand.mp4"],
["The Boss Baby", "comedy", "/videos/bossbaby.mp4"],
["The Boss Baby: Family Business", "comedy", "/videos/bossbaby2.mp4"],
["Trolls", "comedy", "/videos/trolls.mp4"],
["Trolls World Tour", "comedy", "/videos/trolls2.mp4"],
["The SpongeBob Movie", "comedy", "/videos/spongebob.mp4"],
["Sonic the Hedgehog", "adventure", "/videos/sonic.mp4"],
["Sonic the Hedgehog 2", "adventure", "/videos/sonic2.mp4"],
["Sonic the Hedgehog 3", "adventure", "/videos/sonic3.mp4"],
["The Mitchells vs. the Machines", "comedy", "/videos/mitchells.mp4"],
["The Sea Beast", "adventure", "/videos/seabeast.mp4"],
["Nimona", "adventure", "/videos/nimona.mp4"],
["Klaus", "adventure", "/videos/klaus.mp4"],
["The Polar Express", "adventure", "/videos/polarexpress.mp4"],
["Arthur Christmas", "comedy", "/videos/arthurchristmas.mp4"],
["Rise of the Guardians", "adventure", "/videos/guardians.mp4"],
["Over the Hedge", "comedy", "/videos/hedge.mp4"],
["Bee Movie", "comedy", "/videos/beemovie.mp4"],
["The Adventures of Tintin", "adventure", "/videos/tintin.mp4"],
["Cloudy with a Chance of Meatballs", "comedy", "/videos/cloudy.mp4"],
["Cloudy with a Chance of Meatballs 2", "comedy", "/videos/cloudy2.mp4"],
["The Princess and the Frog", "adventure", "/videos/princessfrog.mp4"],
["The Emperor's New Groove", "comedy", "/videos/emperor.mp4"],
["Atlantis: The Lost Empire", "adventure", "/videos/atlantis.mp4"],
["Treasure Planet", "adventure", "/videos/treasureplanet.mp4"],
["Spirit: Stallion of the Cimarron", "adventure", "/videos/spirit.mp4"],
["The Iron Giant", "adventure", "/videos/irongiant.mp4"],
["Coraline", "adventure", "/videos/coraline.mp4"],
["ParaNorman", "comedy", "/videos/paranorman.mp4"],
["The Boxtrolls", "adventure", "/videos/boxtrolls.mp4"],
["The Addams Family", "comedy", "/videos/addams.mp4"],
["The Addams Family 2", "comedy", "/videos/addams2.mp4"],
["The Wild Robot", "adventure", "/videos/wildrobot.mp4"],
["Migration", "adventure", "/videos/migration.mp4"],
["Ruby Gillman: Teenage Kraken", "comedy", "/videos/rubygillman.mp4"],
["Wish", "adventure", "/videos/wish.mp4"],
["The Garfield Movie", "comedy", "/videos/garfield.mp4"],
["PAW Patrol: The Movie", "adventure", "/videos/pawpatrol.mp4"],
["PAW Patrol: The Mighty Movie", "adventure", "/videos/pawpatrol2.mp4"]
];
let watchlist = JSON.parse(
    localStorage.getItem("mucyoWatchlist") || "[]"
);
const movieContainer = document.getElementById("movies");

extraMovies.forEach(movie => {
    const card = document.createElement("div");
    card.className = "movie";
    card.dataset.category = movie[1];

card.innerHTML = `
    <img class="poster" alt="${movie[0]} poster">
    <h3>${movie[0]}</h3>
    <p class="description">Enjoy this movie on MUCYO MOVIES.</p>
    <p class="rating">⭐ New movie</p>
    <button class="watchlist-button">❤️ ADD TO WATCHLIST</button>
`;

const localPosters = {
    "Ice Age": "/posters/iceage.jpg",
    "Kung Fu Panda": "/posters/kungfupanda.jpg",
    "Up": "/posters/up.jpg",
    "Frozen": "/posters/frozen.jpg",
    "Moana": "/posters/moana.jpg",
    "Coco": "/posters/coco.jpg"
};

const poster = card.querySelector(".poster");

if (localPosters[movie[0]]) {
    poster.src = localPosters[movie[0]];
} else {
    fetch(`https://en.wikipedia.org/api/rest_v1/page/summary/${encodeURIComponent(movie[0])}`)
    .then(response => response.json())
    .then(data => {
        poster.src = data.thumbnail
            ? data.thumbnail.source
            : "https://placehold.co/220x300/171717/ffffff?text=No+Poster";
    })
    .catch(() => {
        poster.src = "https://placehold.co/220x300/171717/ffffff?text=No+Poster";
    });
}const watchButton = document.createElement("button");
watchButton.textContent = "WATCH NOW";
watchButton.className = "watch-button";

watchButton.addEventListener("click", (event) => {
    event.stopPropagation();
    openMovieDetails(movie[0], movie[2], movie[1]);
});
card.appendChild(watchButton);

const infoButton = document.createElement("button");
infoButton.textContent = "MORE INFO";
infoButton.className = "watch-button";

infoButton.addEventListener("click", () => {
    openMovieDetails(movie[0], movie[2], movie[1]);
});
const watchlistForm = document.createElement("form");
watchlistForm.method = "POST";
watchlistForm.action = "/watchlist/add";

const movieInput = document.createElement("input");
movieInput.type = "hidden";
movieInput.name = "movie_title";
movieInput.value = movie[0];

const watchlistButton = document.createElement("button");
watchlistButton.type = "submit";
watchlistButton.textContent = "❤️ ADD TO WATCHLIST";
watchlistButton.className = "watch-button watchlist-button";

watchlistForm.appendChild(movieInput);
watchlistForm.appendChild(watchlistButton);
card.appendChild(watchlistForm);

card.addEventListener("click", () => {
   
    openMovieDetails(movie[0], movie[2], movie[1]);
});

movieContainer.appendChild(card);
});
const movieInformation = {
    "Finding Nemo": {
        summary: "A clownfish travels across the ocean to find his missing son.",
        date: "2003",
        duration: "100 minutes",
        rating: "8.2/10"
    },
    "Toy Story": {
        summary: "Toys come to life when humans are not around.",
        date: "1995",
        duration: "81 minutes",
        rating: "8.3/10"
    },
    "Shrek": {
        summary: "An ogre goes on an adventure to rescue a princess.",
        date: "2001",
        duration: "90 minutes",
        rating: "7.9/10"
    },
    "Cars": {
        summary: "A racing car discovers friendship in a small town.",
        date: "2006",
        duration: "117 minutes",
        rating: "7.2/10"
    },
    "Frozen": {
        summary: "Two sisters face an icy adventure in their kingdom.",
        date: "2013",
        duration: "102 minutes",
        rating: "7.4/10"
    }
};


function renderWatchlist() {
    const container = document.getElementById("watchlistMovies");
    container.innerHTML = "";

    watchlist.forEach(title => {
        const movie = extraMovies.find(item => item[0] === title);
        if (!movie) return;

        const mainCard = [...document.querySelectorAll("#movies .movie")]
            .find(card =>
                card.querySelector("h3")?.textContent.trim() === title
            );

        const poster = mainCard?.querySelector("img")?.src || "";

        const card = document.createElement("div");
        card.className = "movie";

        card.innerHTML = `
            <img class="poster" src="${poster}" alt="${title} poster">
            <h3>${title}</h3>
            <button class="watch-button">WATCH NOW</button>
            <button class="watchlist-button">REMOVE ❤️</button>
        `;

        card.querySelector(".watch-button").onclick = () => {
            openMovieDetails(movie[0], movie[2], movie[1]);
        };

        card.querySelector(".watchlist-button").onclick = () => {
            watchlist = watchlist.filter(item => item !== title);
            localStorage.setItem("mucyoWatchlist", JSON.stringify(watchlist));
            renderWatchlist();
        };

        container.appendChild(card);
    });
}

renderWatchlist();

function openMovieDetails(title, videoUrl, genre) {
    const popup = document.getElementById("movieDetails");
    const info = movieInformation[title] || {};

    document.getElementById("detailsTitle").textContent = title;

    const movieCard = [...document.querySelectorAll(".movie")].find(card =>
        card.querySelector("h3")?.textContent.trim() === title
    );

    const cardImage = movieCard?.querySelector("img");
    const hero = document.querySelector(".details-hero");

    hero.style.backgroundImage = cardImage
        ? `linear-gradient(to right, #071326 10%, rgba(7,19,38,0.65)), url("${cardImage.src}")`
        : "linear-gradient(#071326, #071326)";

    document.getElementById("detailsSummary").textContent =
        info.summary || "Enjoy this movie on MUCYO MOVIES.";

    document.getElementById("detailsDate").textContent =
        info.date || "Coming soon";

    document.getElementById("detailsDuration").textContent =
        info.duration || "Not available";

    document.getElementById("detailsLanguage").textContent =
        info.language || "Not added";

    document.getElementById("detailsQuality").textContent =
        info.quality || "Not specified";

document.getElementById("detailsWatch").onclick = function() {
    const player = document.getElementById("videoPlayer");
    const source = document.getElementById("videoSource");

    const savedTime = localStorage.getItem("progress_" + videoUrl);

    source.src = videoUrl;
    player.load();

    player.onloadedmetadata = function() {
        const duration = player.duration;
        const saved = Number(savedTime);

        if (
            savedTime !== null &&
            Number.isFinite(saved) &&
            saved > 0 &&
            saved < duration
        ) {
            player.currentTime = saved;
        }
    };

    player.scrollIntoView({ behavior: "smooth" });
};
const similarContainer = document.getElementById("similarMovies");
similarContainer.innerHTML = "";

const matchingMovies = extraMovies.filter(movie =>
    movie[0] !== title && movie[1] === genre
);

const recommendations = (
    matchingMovies.length > 0
        ? matchingMovies
        : extraMovies.filter(movie => movie[0] !== title)
).slice(0, 6);

recommendations.forEach(movie => {
    const card = document.createElement("div");
    card.className = "movie";

    const existingCard = [...document.querySelectorAll(".movie")]
        .find(item => item.querySelector("h3")?.textContent.trim() === movie[0]);

    const image = existingCard?.querySelector("img");

    card.innerHTML = `
        <img src="${image ? image.src : ''}" alt="${movie[0]}">
        <h3>${movie[0]}</h3>
        <button class="watch-button">WATCH NOW</button>
    `;

    card.querySelector("button").onclick = () => {
        openMovieDetails(movie[0], movie[2], movie[1]);
    };

    similarContainer.appendChild(card);
});
    popup.style.display = "block";
}
function closeMovieDetails() {
    document.getElementById("movieDetails").style.display = "none";
}
function playMovie(videoUrl) {
    const player = document.getElementById("videoPlayer");
    const source = document.getElementById("videoSource");

    source.src = videoUrl;
    player.load();

    const savedTime = localStorage.getItem("progress_" + videoUrl);

    if (savedTime) {
        player.addEventListener("loadedmetadata", function restore() {
            player.currentTime = Number(savedTime);
            player.removeEventListener("loadedmetadata", restore);
        });
    }

    player.play();
    player.scrollIntoView({ behavior: "smooth" });
}
const progressPlayer = document.getElementById("videoPlayer");

progressPlayer.addEventListener("timeupdate", function() {
    const videoUrl = document.getElementById("videoSource").src;

    if (videoUrl && Number.isFinite(progressPlayer.duration)) {
        localStorage.setItem(
            "progress_" + videoUrl,
            String(progressPlayer.currentTime)
        );
    }
});

progressPlayer.addEventListener("ended", function() {
    const videoUrl = document.getElementById("videoSource").src;
    localStorage.removeItem("progress_" + videoUrl);
});
const dailyFeaturedMovies = [
    { title: "Big Buck Bunny", description: "A fun animated adventure.", genre: "animation", video: "https://www.w3schools.com/html/mov_bbb.mp4", poster: "https://upload.wikimedia.org/wikipedia/commons/c/c5/Big_buck_bunny_poster_big.jpg" },
    { title: "Elephants Dream", description: "Explore a mysterious animated world.", genre: "animation", video: "https://storage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4", poster: "https://upload.wikimedia.org/wikipedia/commons/0/0c/ElephantsDreamPoster.jpg" },
    { title: "Sintel", description: "A fantasy adventure.", genre: "adventure", video: "https://storage.googleapis.com/gtv-videos-bucket/sample/Sintel.mp4", poster: "https://upload.wikimedia.org/wikipedia/commons/8/8f/Sintel_poster.jpg" },
    { title: "Frozen", description: "An animated adventure.", genre: "animation", video: "", poster: "" },
    { title: "Encanto", description: "A magical family adventure.", genre: "animation", video: "", poster: "" },
    { title: "Spider-Man: Into the Spider-Verse", description: "A superhero adventure.", genre: "action", video: "", poster: "" },
    { title: "Spider-Man: Across the Spider-Verse", description: "A superhero adventure.", genre: "action", video: "", poster: "" },
    { title: "The Super Mario Bros. Movie", description: "A gaming adventure.", genre: "adventure", video: "", poster: "" },
    { title: "WALL-E", description: "A robot's space adventure.", genre: "animation", video: "", poster: "" },
    { title: "Up", description: "An unforgettable adventure.", genre: "adventure", video: "", poster: "" },
    { title: "Toy Story", description: "A toy-filled adventure.", genre: "animation", video: "", poster: "" },
    { title: "Finding Nemo", description: "An underwater adventure.", genre: "adventure", video: "", poster: "" },
    { title: "Ratatouille", description: "A cooking adventure.", genre: "animation", video: "", poster: "" },
    { title: "Brave", description: "A courageous adventure.", genre: "adventure", video: "", poster: "" },
    { title: "Moana", description: "An ocean adventure.", genre: "adventure", video: "", poster: "" },
    { title: "The Incredibles", description: "A superhero family adventure.", genre: "action", video: "", poster: "" },
    { title: "Coco", description: "A musical family adventure.", genre: "animation", video: "", poster: "" },
    { title: "Zootopia", description: "An animal city adventure.", genre: "animation", video: "", poster: "" },
    { title: "The Lego Movie", description: "A brick-built adventure.", genre: "animation", video: "", poster: "" }
];
const today = new Date();
const dayNumber = Math.floor(
    Date.UTC(today.getFullYear(), today.getMonth(), today.getDate()) /
    86400000
);

let featuredIndex = dayNumber % dailyFeaturedMovies.length;

function showFeaturedMovie() {
    const featured = dailyFeaturedMovies[featuredIndex];

    const title = document.getElementById("featuredTitle");
    const description = document.getElementById("featuredDescription");
    const banner = document.getElementById("featuredMovie");
    const trailerFrame = document.getElementById("featuredTrailerFrame");
    title.style.opacity = "0";
    description.style.opacity = "0";

    setTimeout(() => {
        title.textContent = featured.title;
        description.textContent = featured.description;

        banner.style.backgroundImage =
            `linear-gradient(to right, #071326 15%, rgba(7,19,38,0.5)), url("${featured.poster}")`;

const videoId = trailerIds[featured.title];

if (videoId) {
    trailerFrame.src =
        "https://www.youtube-nocookie.com/embed/" +
        videoId +
        "?autoplay=1&mute=1&loop=1&playlist=" +
        videoId +
        "&controls=0&playsinline=1";
} else {
    trailerFrame.src = "";
}
        title.style.opacity = "1";
        description.style.opacity = "1";
    }, 500);

    document.getElementById("featuredWatch").onclick = function() {
        openMovieDetails(featured.title, featured.video, featured.genre);
    };
}


document.getElementById("featuredTitle").textContent = featured.title;
document.getElementById("featuredDescription").textContent = featured.description;

document.getElementById("featuredMovie").style.backgroundImage =
    `linear-gradient(to right, #071326 15%, rgba(7,19,38,0.5)), url("${featured.poster}")`;

document.getElementById("featuredWatch").onclick = function() {
    openMovieDetails(featured.title, featured.video, featured.genre);
};
const trailerButton = document.getElementById("trailerButton");
const trailerContainer = document.getElementById("trailerContainer");
const trailerFrame = document.getElementById("trailerFrame");

// Add verified YouTube trailer IDs here as we collect them.
const trailerIds = {
    "Big Buck Bunny": "YE7VzlLtp-4",
    "Elephants Dream": "TLkA0RELQ1g",
    "Sintel": "eRsGyueVLvQ",
    "Frozen": "QpYMGqMPYlY",
    "Encanto": "a6h3pj76rQY",
    "Spider-Man: Into the Spider-Verse": "g4Hbz2jLxvQ",
    "Spider-Man: Across the Spider-Verse": "cqGjhVJWtEg",
    "The Super Mario Bros. Movie": "TnGl01FkMMo",
"WALL-E": "alIq_wG9FNk",
"Up": "HWEW_qTLSEE",
"Toy Story": "4KPTXpQehio",
"Finding Nemo": "OgiyW8cgTK4",
"Ratatouille": "niD-jahFURU",
"Brave": "SJdtPSruy48",
"Moana": "LKFuXETZUsI",
"The Incredibles": "SOKY7XyOHTA",
"Coco": "awzWdtCezDo",
"Zootopia": "jWM0ct-OLsM",
"The Lego Movie": "fZ_J8p5R9d0",
};
showFeaturedMovie();

setInterval(() => {
    featuredIndex = (featuredIndex + 1) % dailyFeaturedMovies.length;
    showFeaturedMovie();
}, 8000);

trailerButton.addEventListener("click", function() {
    const title = document.querySelector("#movieDetails h1")
        .textContent.trim();

    const videoId = trailerIds[title];

    if (!videoId) {
        alert("A trailer has not been added for " + title + " yet.");
        return;
    }

    trailerFrame.src =
        "https://www.youtube-nocookie.com/embed/" + videoId;

    trailerContainer.style.display = "block";

    trailerContainer.scrollIntoView({
        behavior: "smooth"
    });
});
const cinemaButton = document.getElementById("cinemaButton");
const cinemaContainer = document.getElementById("cinemaPlayer");

cinemaButton.addEventListener("click", async function() {
    try {
        if (!document.fullscreenElement) {
            await cinemaContainer.requestFullscreen();
        } else {
            await document.exitFullscreen();
        }
    } catch (error) {
        alert("Cinema Mode could not be opened.");
    }
});

document.addEventListener("fullscreenchange", function() {
    cinemaButton.textContent = document.fullscreenElement
        ? "EXIT CINEMA MODE"
        : "CINEMA MODE";
});
</script>

</body>
</html>
"""

class Website(BaseHTTPRequestHandler):
    def login_page(self):
        connection = get_database()
        cursor = connection.cursor()
        cursor.execute("SELECT profile_name, username, avatar FROM users")
        profiles = cursor.fetchall()
        connection.close()
        from html import escape

        profile_options = ""

        for profile_name, username, avatar in profiles:
            profile_options += (
                f'<option value="{escape(username, quote=True)}">'
                f'{escape(avatar)} {escape(profile_name)}</option>'
            )

        html = """        <html>
        <head>
            <title>MUCYO MOVIES - Login</title>
            <style>
                body {
                    background: #111;
                    color: white;
                    font-family: Arial;
                    text-align: center;
                    padding-top: 100px;
                }
                .login {
                    background: #222;
                    padding: 35px;
                    width: 300px;
                    margin: auto;
                    border-radius: 15px;
                }
                input, button {
                    padding: 12px;
                    margin: 10px;
                    width: 85%;
                }
                button {
                    background: red;
                    color: white;
                    border: none;
                    cursor: pointer;
                }
.watch-button {
    background: #e50914;
    color: white;
    border: none;
    padding: 17px 30px;
    border-radius: 8px;
    font-size: 18px;
    font-weight: bold;
    cursor: pointer;
    margin-top: 20px;
    width: 250px;
    transition: 0.3s;
}

.watchlist-button {
    display: inline-block;
    background: #e50914;
    color: white;
    border: none;
    padding: 10px 15px;
    margin: 8px 0;
    border-radius: 6px;
    cursor: pointer;
    font-weight: bold;
}

.watchlist-button:hover {
    background: #b20710;
}
.watch-button:hover {
    background: #ff1e2d;
    transform: scale(1.05);
    box-shadow: 0 0 15px #e50914;
}
.watch-button {
    transition: all 0.3s ease;
}

.watch-button:hover {
    background: #ff1e2d;
    transform: scale(1.05);
    box-shadow: 0 0 15px #e50914;
}

#movieDetails {
    display: none;
    position: fixed !important;
    inset: 0 !important;
    width: 100vw !important;
    height: 100vh !important;
    background: #101010 !important;
    z-index: 9999999 !important;
    overflow-y: auto !important;
    box-sizing: border-box !important;
}


.details-content {
    max-width: 1200px;
    margin: 30px auto;
}

.movie-details-layout {
    display: flex;
    align-items: flex-start;
    gap: 40px;
    width: 100%;
}

.details-poster-box {
    flex: 0 0 350px;
}

c

.details-information {
    flex: 1;
    color: white;
    padding: 15px;
}

.details-information h1 {
    font-size: 38px;
    color: white;
}

.details-information p {
    color: #ccc;
    line-height: 1.8;
}

.details-genres span {
    display: inline-block;
    background: #292929;
    padding: 10px 18px;
    border-radius: 20px;
    margin: 8px;
}

.details-extra {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
    background: #202020;
    padding: 20px;
    border-radius: 12px;
}
.details-content {
    background: #222;
    color: white;
    max-width: 600px;
    margin: 30px auto;
    padding: 25px;
    border-radius: 15px;
}

.details-content img {
    width: 180px;
    max-width: 100%;
    border-radius: 10px;
}

.close-details {
    background: #e50914;
    color: white;
    padding: 10px;
    border: none;
    cursor: pointer;
    float: right;
}
.details-popup {
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.9);
    z-index: 9999;
    overflow-y: auto;
    padding: 30px 15px;
}

.details-content {
    background: #222;
    color: white;
    max-width: 600px;
    margin: 30px auto;
    padding: 25px;
    border-radius: 15px;
}

.details-content img {
    width: 180px;
    max-width: 100%;
    border-radius: 10px;
}

.close-details {
    background: #e50914;
    color: white;
    padding: 10px;
    border: none;
    cursor: pointer;
    float: right;
}

.details-popup {
    display: none;
    position: fixed;
    inset: 0;
    z-index: 999999;
    background: #101010;
    color: white;
    overflow-y: auto;
    padding: 30px;
    box-sizing: border-box;
}

.details-content {
    max-width: 1400px;
    margin: 20px auto;
    position: relative;
}

.movie-details-layout {
    display: flex !important;
    flex-direction: row !important;
    align-items: flex-start;
    gap: 45px;
    width: 100%;
}

.details-poster-box {
    flex: 0 0 440px;
    width: 440px;
}

.details-poster-box img {
    display: block;
    width: 100%;
    height: 620px;
    object-fit: cover;
    border-radius: 15px;
}

.details-information {
    flex: 1;
    min-width: 0;
    padding-top: 10px;
}
.details-poster-box img {
    width: 440px;
    max-width: 100%;
    border-radius: 15px;
}

.details-information {
    flex: 1;
    padding-top: 10px;
}

.details-information h1 {
    font-size: 42px;
    margin-bottom: 15px;
}

.details-information p {
    color: #ccc;
    line-height: 1.8;
}

.details-genres span {
    display: inline-block;
    background: #292929;
    padding: 10px 18px;
    border-radius: 25px;
    margin: 10px 5px 20px 0;
}

.close-details {
    float: right;
    background: #e50914;
    color: white;
    border: none;
    padding: 12px 20px;
    cursor: pointer;
    border-radius: 8px;
}

.download-button {
    display: inline-block;
    background: #292929;
    color: white;
    text-decoration: none;
    padding: 17px 25px;
    border: 1px solid #555;
    border-radius: 8px;
    margin-left: 10px;
    font-size: 16px;
    font-weight: bold;
    transition: 0.3s;
}

.download-button:hover {
    background: #444;
    border-color: #e50914;
}
.details-extra {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    background: #202020;
    margin-top: 30px;
    border-radius: 12px;
    padding: 15px;
    gap: 15px;
}

.details-extra small {
    color: #999;
}

@media (max-width: 750px) {
    .details-popup {
        padding: 15px 10px;
    }

    .movie-details-layout {
        flex-direction: column;
        gap: 20px;
    }

    .details-poster-box {
        width: 100%;
        flex: none;
    }

    .details-poster-box img {
        width: 100%;
        max-width: 300px;
        height: 420px;
    }

    .details-information {
        width: 100%;
        box-sizing: border-box;
        padding: 10px;
    }

    .details-information h1 {
        font-size: 28px;
    }

    .details-extra {
        grid-template-columns: repeat(2, 1fr);
    }

    .watch-button {
        width: 100%;
    }
}
  </style>         
  </head>
        <body>
<div class="login">
    <h1>MUCYO MOVIES</h1>
    <h3>Choose your profile</h3>

    <form method="POST" action="/login">
        <select name="username" required>
            <option value="">Select your profile</option>
            PROFILE_OPTIONS
        </select>

        <input name="password" type="password"
               placeholder="Your password" required>

        <button type="submit">ENTER MUCYO MOVIES</button>
    </form>

    <h3>Add a new profile</h3>

    <form method="POST" action="/register">
        <input name="profile_name" placeholder="Profile name" required>
<h3>Choose your avatar</h3>

<div class="avatar-options">
    <label><input type="radio" name="avatar" value="🎬" checked> 🎬</label>
    <label><input type="radio" name="avatar" value="🦁"> 🦁</label>
    <label><input type="radio" name="avatar" value="🐼"> 🐼</label>
    <label><input type="radio" name="avatar" value="🚀"> 🚀</label>
    <label><input type="radio" name="avatar" value="🦊"> 🦊</label>
    <label><input type="radio" name="avatar" value="⭐"> ⭐</label>
</div>
        <input name="new_username" placeholder="Choose username" required>
        <input name="new_password" type="password"
               placeholder="Choose password (8+ characters)" required>
        <button type="submit">ADD PROFILE</button>
    </form>
</div>
        </body>
        </html>
        """
        html = html.replace("PROFILE_OPTIONS", profile_options)
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))
   
    def account_page(self, token, message=""):
        username = sessions.get(token)

        connection = get_database()
        cursor = connection.cursor()
        cursor.execute(
            "SELECT profile_name, avatar FROM users WHERE username = ?",
            (username,)
        )
        profile = cursor.fetchone()
        connection.close()

        if not profile:
            self.send_error(404, "Profile not found")
            return

        from html import escape

        profile_name = escape(profile[0])
        avatar = escape(profile[1] or "🎬")
        safe_username = escape(username)
        safe_message = escape(message)

        avatars = ["🎬", "🦁", "🐼", "🚀", "🦊", "⭐"]
        avatar_choices = ""
        for choice in avatars:
            checked = "checked" if choice == (profile[1] or "🎬") else ""
            avatar_choices += (
                f'<label class="avatar-choice">'
                f'<input type="radio" name="avatar" value="{choice}" {checked} required>'
                f'<span>{choice}</span></label>'
            )

        page = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>My Account - MUCYO MOVIES</title>
<style>
* {{ box-sizing: border-box; }}
body {{
    margin: 0; padding: 35px 16px; background: #080808;
    color: white; font-family: Arial, sans-serif;
}}
.account {{ max-width: 850px; margin: auto; }}
h1 {{ color: #e50914; text-align: center; }}
.subtitle {{ color: #aaa; text-align: center; }}
.profile-card, .settings-card {{
    background: #1b1b1b; border: 1px solid #333;
    border-radius: 14px; padding: 25px; margin: 20px 0;
}}
.profile-card {{ text-align: center; }}
.avatar-big {{ font-size: 70px; }}
.settings-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 18px;
}}
input[type=text], input[type=password] {{
    width: 100%; padding: 12px; margin: 10px 0 15px;
    background: #101010; color: white; border: 1px solid #555;
    border-radius: 6px;
}}
button {{
    background: #e50914; color: white; border: 0;
    border-radius: 6px; padding: 12px 18px; cursor: pointer;
    font-weight: bold;
}}
button:hover {{ background: #b20710; }}
.avatar-options {{ display: flex; flex-wrap: wrap; gap: 12px; margin: 12px 0 18px; }}
.avatar-choice {{ cursor: pointer; font-size: 28px; }}
.avatar-choice input {{ accent-color: #e50914; }}
.message {{ background: #17351f; color: #b9f6c5; padding: 12px; border-radius: 6px; }}
a {{ color: white; text-decoration: none; }}
.actions {{ display: flex; justify-content: space-between; gap: 12px; flex-wrap: wrap; }}
.home-link {{ background: #333; padding: 12px 18px; border-radius: 6px; }}
</style>
</head>
<body>
<main class="account">
    <h1>MUCYO MOVIES</h1>
    <p class="subtitle">Manage your personal account</p>
    {f'<p class="message">{safe_message}</p>' if safe_message else ''}
    <section class="profile-card">
        <div class="avatar-big">{avatar}</div>
        <h2>{profile_name}</h2>
        <p>Username: {safe_username}</p>
    </section>
    <div class="settings-grid">
        <section class="settings-card">
            <h2>Change profile details</h2>
            <form method="POST" action="/account/update-profile">
                <label for="profile_name">Profile name</label>
                <input id="profile_name" type="text" name="profile_name"
                       value="{profile_name}" maxlength="40" required>
                <p>Choose your avatar</p>
                <div class="avatar-options">{avatar_choices}</div>
                <button type="submit">SAVE PROFILE</button>
            </form>
        </section>
        <section class="settings-card">
            <h2>Change password</h2>
            <form method="POST" action="/account/change-password">
                <label for="current_password">Current password</label>
                <input id="current_password" type="password" name="current_password"
                       autocomplete="current-password" required>
                <label for="new_password">New password (at least 8 characters)</label>
                <input id="new_password" type="password" name="new_password"
                       autocomplete="new-password" minlength="8" required>
                <label for="confirm_password">Confirm new password</label>
                <input id="confirm_password" type="password" name="confirm_password"
                       autocomplete="new-password" minlength="8" required>
                <button type="submit">UPDATE PASSWORD</button>
            </form>
        </section>
    </div>
    <div class="actions">
        <a class="home-link" href="/">HOME</a>
        <a href="/logout"><button type="button">LOG OUT</button></a>
    </div>
</main>
</body>
</html>
"""
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))

    def logout_page(self):
        self.send_response(303)
        self.send_header("Set-Cookie", "session=; Max-Age=0; Path=/; HttpOnly")
        self.send_header("Location", "/")
        self.end_headers()


    def do_POST(self):
        from urllib.parse import parse_qs

        length = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(length).decode()
        form = parse_qs(data)
        if self.path == "/watchlist/add":
            cookie = self.headers.get("Cookie", "")
            token = ""

            for item in cookie.split(";"):
                if item.strip().startswith("session="):
                    token = item.strip().split("=", 1)[1]

            if token not in sessions:
                self.send_error(401, "Please log in first.")
                return

            username = sessions[token]
            movie_title = form.get("movie_title", [""])[0].strip()

            if not movie_title or len(movie_title) > 200:
                self.send_error(400, "Invalid movie title.")
                return

            connection = get_database()
            cursor = connection.cursor()

            cursor.execute(
                "INSERT OR IGNORE INTO watchlist (username, movie_title) VALUES (?, ?)",
                (username, movie_title)
            )

            connection.commit()
            connection.close()

            self.send_response(303)
            self.send_header("Location", "/watchlist")
            self.end_headers()
            return

        if self.path == "/watchlist/remove":
            cookie = self.headers.get("Cookie", "")
            token = ""

            for item in cookie.split(";"):
                if item.strip().startswith("session="):
                    token = item.strip().split("=", 1)[1]

            if token not in sessions:
                self.send_error(401, "Please log in first.")
                return

            username = sessions[token]
            movie_title = form.get("movie_title", [""])[0].strip()

            connection = get_database()
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM watchlist WHERE username = ? AND movie_title = ?",
                (username, movie_title)
            )

            connection.commit()
            connection.close()

            self.send_response(303)
            self.send_header("Location", "/watchlist")
            self.end_headers()
            return
        if self.path == "/register":
            profile_name = form.get("profile_name", [""])[0].strip()
            avatar = form.get("avatar", ["🎬"])[0]
            username = form.get("new_username", [""])[0].strip()
            password = form.get("new_password", [""])[0]

            if not profile_name or not username or len(password) < 8:
                self.send_error(400, "Complete all fields. Password must be at least 8 characters.")
                return

            salt = secrets.token_hex(16)
            password_hash = hashlib.pbkdf2_hmac(
                "sha256", password.encode(), salt.encode(), 200000
            ).hex()

            connection = get_database()
            cursor = connection.cursor()

            avatar = form.get("avatar", ["🎬"])[0]

            try:
                cursor.execute(
                    "INSERT INTO users (profile_name, username, password_hash, salt, avatar) VALUES (?, ?, ?, ?, ?)",
                    (profile_name, username, password_hash, salt, avatar)
                )
                connection.commit()
            except sqlite3.IntegrityError:
                connection.close()
                self.send_error(409, "Username already exists.")
                return
            connection.close()
            self.send_response(303)
            self.send_header("Location", "/profiles")
            self.end_headers()
            return

        if self.path == "/login":
            username = form.get("username", [""])[0].strip()
            password = form.get("password", [""])[0]

            connection = get_database()
            cursor = connection.cursor()
            cursor.execute(
                "SELECT profile_name, password_hash, salt FROM users WHERE username = ?",
                (username,)
            )
            user = cursor.fetchone()
            connection.close()

            # Keep the original account working once.
            if user is None and username == "mucyo" and password == "1234":
                salt = secrets.token_hex(16)
                password_hash = hashlib.pbkdf2_hmac(
                    "sha256", password.encode(), salt.encode(), 200000
                ).hex()

                connection = get_database()
                cursor = connection.cursor()
                cursor.execute(
                    "INSERT OR IGNORE INTO users (profile_name, username, password_hash, salt) VALUES (?, ?, ?, ?)",
                    ("Mucyo", username, password_hash, salt)
                )
                connection.commit()
                connection.close()

                user = ("Mucyo", password_hash, salt)

            if user:
                expected_hash = hashlib.pbkdf2_hmac(
                    "sha256", password.encode(), user[2].encode(), 200000
                ).hex()

                if secrets.compare_digest(expected_hash, user[1]):
                    token = secrets.token_urlsafe(32)
                    sessions[token] = username

                    self.send_response(303)
                    self.send_header(
                        "Set-Cookie",
                        f"session={token}; HttpOnly; SameSite=Strict; Path=/"
                    )
                    self.send_header("Location", "/")
                    self.end_headers()
                    return

            self.send_error(401, "Wrong username or password.")
            return

        # Account settings require an active login session.
        cookie = self.headers.get("Cookie", "")
        token = ""
        for item in cookie.split(";"):
            if item.strip().startswith("session="):
                token = item.strip().split("=", 1)[1]

        username = sessions.get(token)
        if self.path in ("/account/update-profile", "/account/change-password"):
            if not username:
                self.send_error(401, "Please log in first.")
                return

            connection = get_database()
            cursor = connection.cursor()

            if self.path == "/account/update-profile":
                profile_name = form.get("profile_name", [""])[0].strip()
                avatar = form.get("avatar", ["🎬"])[0]
                allowed_avatars = {"🎬", "🦁", "🐼", "🚀", "🦊", "⭐"}

                if not profile_name or len(profile_name) > 40 or avatar not in allowed_avatars:
                    connection.close()
                    self.send_error(400, "Enter a profile name and choose a valid avatar.")
                    return

                cursor.execute(
                    "UPDATE users SET profile_name = ?, avatar = ? WHERE username = ?",
                    (profile_name, avatar, username)
                )
                connection.commit()
                connection.close()
                self.send_response(303)
                self.send_header("Location", "/profiles?updated=profile")
                self.end_headers()
                return

            if self.path == "/account/change-password":
                current_password = form.get("current_password", [""])[0]
                new_password = form.get("new_password", [""])[0]
                confirm_password = form.get("confirm_password", [""])[0]

                cursor.execute(
                    "SELECT password_hash, salt FROM users WHERE username = ?",
                    (username,)
                )
                credentials = cursor.fetchone()

                if not credentials:
                    connection.close()
                    self.send_error(404, "Account not found.")
                    return

                current_hash = hashlib.pbkdf2_hmac(
                    "sha256", current_password.encode(),
                    credentials[1].encode(), 200000
                ).hex()

                if not secrets.compare_digest(current_hash, credentials[0]):
                    connection.close()
                    self.send_error(403, "Current password is incorrect.")
                    return

                if len(new_password) < 8 or new_password != confirm_password:
                    connection.close()
                    self.send_error(400, "New passwords must match and contain at least 8 characters.")
                    return

                new_salt = secrets.token_hex(16)
                new_hash = hashlib.pbkdf2_hmac(
                    "sha256", new_password.encode(), new_salt.encode(), 200000
                ).hex()
                cursor.execute(
                    "UPDATE users SET password_hash = ?, salt = ? WHERE username = ?",
                    (new_hash, new_salt, username)
                )
                connection.commit()
                connection.close()
                self.send_response(303)
                self.send_header("Location", "/profiles?updated=password")
                self.end_headers()
                return

        self.send_error(404, "Page not found.")

    def do_GET(self):
        cookie = self.headers.get("Cookie", "")
        token = ""

        for item in cookie.split(";"):
            if item.strip().startswith("session="):
                token = item.strip().split("=", 1)[1]
        if self.path == "/watchlist":
            if token not in sessions:
                self.login_page()
                return

            username = sessions[token]
            connection = get_database()
            cursor = connection.cursor()

            cursor.execute(
                "SELECT movie_title FROM watchlist WHERE username = ?",
                (username,)
            )
            movies = cursor.fetchall()
            connection.close()

            watchlist_html = """
            <html>
            <head>
                <title>My Watchlist - MUCYO MOVIES</title>
                <style>
                    body {
                        background: #080808;
                        color: white;
                        font-family: Arial;
                        padding: 30px;
                    }
                    h1 { color: #e50914; }
                    a { color: white; }
                    .movie {
                        background: #222;
                        padding: 15px;
                        margin: 12px 0;
                        border-radius: 8px;
                    }
                </style>
            </head>
            <body>
                <h1>MY WATCHLIST</h1>
                <a href="/">HOME</a>
            """

            from html import escape

            for movie in movies:
                movie_title = escape(movie[0])
                watchlist_html += f"""
                    <div class="movie">
                        <h3>{movie_title}</h3>
                        <form method="POST" action="/watchlist/remove">
                            <input type="hidden" name="movie_title"
                                   value="{movie_title}">
                            <button type="submit">REMOVE</button>
                        </form>
                    </div>
                """

            watchlist_html += """
            </body>
            </html>
            """

            self.send_response(200)
            self.send_header(
                "Content-Type", "text/html; charset=utf-8"
            )
            self.end_headers()
            self.wfile.write(watchlist_html.encode())
            return
        if self.path == "/logout":
            self.logout_page()
            return

        if self.path.startswith("/profiles"):
            if token not in sessions:
                self.login_page()
            else:
                from urllib.parse import urlparse, parse_qs
                query = parse_qs(urlparse(self.path).query)
                message = ""
                if query.get("updated") == ["profile"]:
                    message = "Your profile details have been updated."
                elif query.get("updated") == ["password"]:
                    message = "Your password has been changed."
                self.account_page(token, message)
            return            
        if self.path.startswith("/posters/"):
            filename = os.path.basename(self.path)
            filepath = os.path.join(
                os.path.dirname(__file__), "posters", filename
            )

            if not os.path.isfile(filepath):
                self.send_error(404, "Poster not found")
                return

            self.send_response(200)
            self.send_header("Content-Type", "image/jpeg")
            self.end_headers()

            with open(filepath, "rb") as poster:
                self.wfile.write(poster.read())

            return

        if self.path.startswith("/videos/"):
            filename = os.path.basename(self.path)
            filepath = os.path.join(
                os.path.dirname(__file__), "videos", filename
            )
            print("VIDEO PATH:", filepath)
            if not os.path.isfile(filepath):
                self.send_error(404, "Video not found")
                return

            file_size = os.path.getsize(filepath)
            range_header = self.headers.get("Range")

            if range_header:
                start, end = range_header.replace("bytes=", "").split("-")
                start = int(start)
                end = int(end) if end else file_size - 1
                end = min(end, file_size - 1)

                self.send_response(206)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Accept-Ranges", "bytes")
                self.send_header(
                    "Content-Range",
                    f"bytes {start}-{end}/{file_size}"
                )
                self.send_header("Content-Length", str(end - start + 1))
                self.end_headers()

                with open(filepath, "rb") as video:
                    video.seek(start)
                    self.wfile.write(video.read(end - start + 1))
            else:
                self.send_response(200)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Length", str(file_size))
                self.end_headers()

                with open(filepath, "rb") as video:
                    self.wfile.write(video.read())

            return

        
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode())

port = int(os.environ.get("PORT", 8000))
server = HTTPServer(("0.0.0.0", port), Website)

print("MUCYO MOVIES is running!")
server.serve_forever()
