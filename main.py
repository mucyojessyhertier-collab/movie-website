

from http.server import HTTPServer, BaseHTTPRequestHandler
import os
import hashlib
import secrets

sessions = {}

html = """
<!DOCTYPE html>
<html>
<head>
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
    background: linear-gradient(145deg, #14243d, #071326);
    width: 220px;
    padding: 12px;
    border-radius: 15px;
    transition: transform 0.35s ease, box-shadow 0.35s ease;
    cursor: pointer;
    border: 1px solid rgba(77, 166, 255, 0.15);
    box-shadow: 0 5px 18px rgba(0,0,0,0.5);
    overflow: hidden;
}

.movie:hover {
    transform: translateY(-10px) scale(1.04);
    border-color: #4da6ff;
    box-shadow: 0 0 25px rgba(77,166,255,0.45);
}

.movie img {
    width: 100%;
    height: 300px;
    object-fit: cover;
    border-radius: 10px;
    transition: transform 0.4s ease;
}

.movie:hover img {
    transform: scale(1.05);
}

.movie h3 {
    font-size: 16px;
    color: white;
    margin: 12px 0;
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
    font-size: 16px;
}

.movie button {
    width: 100%;
    padding: 10px;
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
    min-height: 380px;
    margin: 30px 0;
    padding: 50px;
    display: flex;
    align-items: center;
    background: linear-gradient(
        to right,
        #071326 15%,
        rgba(7, 19, 38, 0.5)
    );
    background-size: cover;
    background-position: center;
    border-radius: 15px;
    box-shadow: 0 0 25px rgba(0, 140, 255, 0.3);
}

.featured-content {
    max-width: 550px;
}

.featured-label {
    color: #35aaff;
    font-weight: bold;
    letter-spacing: 3px;
}

.featured-content h1 {
    font-size: 42px;
    margin: 15px 0;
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
</style>
</head>

<body>

<header>
    <div class="logo">MUCYO MOVIES</div>
    <nav>
        <a href="#">Home</a>
        <a href="#movies">Movies</a>
        <a href="#player">Watch</a>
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
    <div class="featured-content">
        <span class="featured-label">MOVIE OF THE DAY</span>
        <h1 id="featuredTitle">Featured Movie</h1>
        <p id="featuredDescription">Discover today's featured movie.</p>
        <button id="featuredWatch" class="watch-button">
            WATCH NOW
        </button>
    </div>
</section>
<section id="featuredMovie" class="featured-movie">
    <div class="featured-content">
        <span class="featured-label">⭐ MOVIE OF THE DAY</span>
        <h1 id="featuredTitle">Big Buck Bunny</h1>
        <p id="featuredDescription">
            Discover today's featured movie!
        </p>
        <button id="featuredWatch" class="watch-button">
            WATCH NOW
        </button>
    </div>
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
        <video id="videoPlayer" controls width="100%">
            <source id="videoSource" src="" type="video/mp4">
            Your browser does not support HTML5 video.
        </video>
    </div>

    <h2 class="recommendation-title">YOU MAY ALSO LIKE</h2>
    <div id="similarMovies" class="movies"></div>

</div>

<footer>
    © 2026 MUCYO MOVIES. All Rights Reserved.
</footer>

<script>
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
alert("PLAYMOVIE FUNCTION IS RUNNING!");
    const player = document.getElementById("videoPlayer");
alert(player ? "VIDEO PLAYER FOUND" : "VIDEO PLAYER NOT FOUND");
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

        source.src = videoUrl;
        player.load();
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
}function playMovie(videoUrl) {
    const player = document.getElementById("videoPlayer");
    const source = document.getElementById("videoSource");

    source.src = videoUrl;
    player.load();
    player.play();
    player.scrollIntoView({ behavior: "smooth" });
}
const dailyFeaturedMovies = [
    {
        title: "Big Buck Bunny",
        description: "A fun animated adventure.",
        genre: "animation",
        video: "https://www.w3schools.com/html/mov_bbb.mp4",
        poster: "https://upload.wikimedia.org/wikipedia/commons/c/c5/Big_buck_bunny_poster_big.jpg"
    },
    {
        title: "Elephants Dream",
        description: "Explore a mysterious animated world.",
        genre: "animation",
        video: "https://storage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4",
        poster: "https://upload.wikimedia.org/wikipedia/commons/0/0c/ElephantsDreamPoster.jpg"
    },
    {
        title: "Sintel",
        description: "A young woman's journey through a fantasy world.",
        genre: "adventure",
        video: "https://storage.googleapis.com/gtv-videos-bucket/sample/Sintel.mp4",
        poster: "https://upload.wikimedia.org/wikipedia/commons/8/8f/Sintel_poster.jpg"
    }
];

const today = new Date();
const dayNumber = Math.floor(
    Date.UTC(today.getFullYear(), today.getMonth(), today.getDate()) /
    86400000
);

const featured = dailyFeaturedMovies[
    dayNumber % dailyFeaturedMovies.length
];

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
const playerSection = document.querySelector(".player-section");

cinemaButton.addEventListener("click", async function() {
    try {
        if (!document.fullscreenElement) {
            await playerSection.requestFullscreen();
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
                <h3>Login to continue</h3>
                <form method="POST" action="/login">
                    <input name="username" placeholder="Username" required>
                    <input name="password" type="password" placeholder="Password" required>
                    <button type="submit">LOGIN</button>
                </form>
            </div>
        </body>
        </html>
        """
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(html.encode())
   

    def logout_page(self):
        self.send_response(303)
        self.send_header("Set-Cookie", "session=; Max-Age=0; Path=/; HttpOnly")
        self.send_header("Location", "/")
        self.end_headers()

    def do_POST(self):
        if self.path == "/login":
            length = int(self.headers.get("Content-Length", 0))
            data = self.rfile.read(length).decode()
            from urllib.parse import parse_qs
            form = parse_qs(data)

            username = form.get("username", [""])[0]
            password = form.get("password", [""])[0]

            if username == "mucyo" and password == "1234":
                token = secrets.token_urlsafe(32)
                sessions[token] = username

                self.send_response(303)
                self.send_header("Set-Cookie", f"session={token}; HttpOnly; SameSite=Strict; Path=/")
                self.send_header("Location", "/")
                self.end_headers()
            else:
                               self.send_error(401, "Wrong username or password")

    def do_GET(self):
        cookie = self.headers.get("Cookie", "")
        token = ""

        for item in cookie.split(";"):
            if item.strip().startswith("session="):
                token = item.strip().split("=", 1)[1]

        if token not in sessions:
            self.login_page()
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
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(html.encode())

port = int(os.environ.get("PORT", 8000))
server = HTTPServer(("0.0.0.0", port), Website)

print("MUCYO MOVIES is running!")
server.serve_forever()
