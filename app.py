
import base64
import json
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


# ============================================================
# NEON BEAT - app.py
# ============================================================

st.set_page_config(
    page_title="NEON BEAT",
    page_icon="🎧",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      #MainMenu, footer, header {visibility: hidden;}
      .block-container {
          padding-top: .35rem;
          padding-bottom: .2rem;
          max-width: 100%;
      }
      iframe {
          border: 0 !important;
      }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 1. 음악 파일 설정 및 검색
# ============================================================

APP_DIR = Path(__file__).resolve().parent

TRACKS = {
    "phonk": {
        "title": "GHOST KILLA",
        "genre": "PHONK",
        "filename": "cloudsystem-ghost-killa-phonk-60s-654128.mp3",
        "keywords": ("ghost", "killa", "phonk"),
        "bpm": 129.0,
        "offset": 0.20,
        "lane_seed": 0,
        "description": "강한 베이스와 빠른 비트",
    },

    "metal": {
        "title": "STRAWBERRY CANDY",
        "genre": "POWERFUL METAL",
        "filename": "strawberry_candy-action-music-powerful-metal-651391.mp3",
        "keywords": ("strawberry", "candy", "metal"),
        "bpm": 129.0,
        "offset": 0.15,
        "lane_seed": 1,
        "description": "강렬한 기타 사운드와 에너지 넘치는 메탈",
    },

    "spring": {
        "title": "SPRING HAS ARRIVED",
        "genre": "ORCHESTRAL",
        "filename": "danyvin-spring-has-arrived-654313.mp3",
        "keywords": ("spring", "arrived"),
        "bpm": 136.0,
        "offset": 0.30,
        "lane_seed": 2,
        "description": "밝고 웅장한 오케스트라",
    },
}


def normalize_filename(value):
    return re.sub(r"[^a-z0-9]", "", value.casefold())


def get_music_directories():

    directories = []

    possible_roots = [
        APP_DIR,
        APP_DIR.parent
    ]

    for root in possible_roots:

        if not root.is_dir():
            continue

        try:

            for child in root.iterdir():

                if (
                    child.is_dir()
                    and child.name.casefold() == "music"
                ):

                    resolved = child.resolve()

                    if resolved not in directories:
                        directories.append(resolved)

        except OSError:
            pass

        resolved_root = root.resolve()

        if resolved_root not in directories:
            directories.append(resolved_root)

    return directories


def discover_mp3_files():

    found = {}

    for folder in get_music_directories():

        if not folder.is_dir():
            continue

        try:

            for path in folder.rglob("*"):

                if not path.is_file():
                    continue

                if path.suffix.casefold() != ".mp3":
                    continue

                excluded = {
                    ".git",
                    ".venv",
                    "venv",
                    "__pycache__"
                }

                if any(
                    part.casefold() in excluded
                    for part in path.parts
                ):
                    continue

                resolved = path.resolve()

                found[str(resolved).casefold()] = resolved

        except (OSError, PermissionError):
            continue

    return sorted(
        found.values(),
        key=lambda path: (
            0 if path.parent.name.casefold() == "music" else 1,
            len(str(path))
        )
    )


def find_track_file(track_info, available_files):

    wanted = normalize_filename(
        track_info["filename"]
    )

    # 1. 정확한 파일명 검색

    for path in available_files:

        if normalize_filename(path.name) == wanted:
            return path

    # 2. 주요 단어로 다시 검색

    keywords = tuple(
        normalize_filename(word)
        for word in track_info["keywords"]
    )

    for path in available_files:

        actual = normalize_filename(path.stem)

        if all(word in actual for word in keywords):
            return path

    return None


# MP3 검색 실행

available_mp3 = discover_mp3_files()

music_paths = {
    track_id: find_track_file(info, available_mp3)
    for track_id, info in TRACKS.items()
}

missing_tracks = [
    track_id
    for track_id, path in music_paths.items()
    if path is None
]


# 파일을 찾지 못한 경우

if missing_tracks:

    st.title("NEON BEAT")

    st.error(
        "음악 파일을 찾지 못했습니다."
    )

    st.markdown("**현재 app.py 위치**")
    st.code(str(APP_DIR))

    st.markdown("**검색한 폴더**")

    for folder in get_music_directories():
        st.code(str(folder))

    st.markdown("**찾지 못한 파일**")

    for track_id in missing_tracks:
        st.write(
            TRACKS[track_id]["filename"]
        )

    st.markdown("**실제로 발견한 MP3 파일**")

    if available_mp3:

        for path in available_mp3:

            try:
                display_path = path.relative_to(APP_DIR)
            except ValueError:
                display_path = path

            st.write(str(display_path))

    else:

        st.warning(
            "실행 중인 GitHub 저장소에서 "
            "MP3 파일을 찾지 못했습니다. "
            "GitHub에 음악 파일이 업로드되어 있는지 확인하세요."
        )

    st.stop()


# 실제 음원 데이터 읽기

audio_data = {}
invalid_tracks = []

for track_id, path in music_paths.items():

    try:

        raw = path.read_bytes()

        if not raw:

            invalid_tracks.append(
                TRACKS[track_id]["filename"] + " (빈 파일)"
            )

            continue

        # Git LFS 포인터 파일인지 확인

        if raw.startswith(
            b"version https://git-lfs.github.com/spec/v1"
        ):

            invalid_tracks.append(
                TRACKS[track_id]["filename"]
                + " (Git LFS 포인터 파일)"
            )

            continue

        # MP3 데이터인지 기본 확인

        valid_mp3 = (
            raw.startswith(b"ID3")
            or (
                len(raw) > 1
                and raw[0] == 0xFF
                and (raw[1] & 0xE0) == 0xE0
            )
        )

        if not valid_mp3:

            invalid_tracks.append(
                TRACKS[track_id]["filename"]
                + " (MP3 형식이 아닐 수 있음)"
            )

            continue

        audio_data[track_id] = (
            base64.b64encode(raw).decode("ascii")
        )

    except OSError as error:

        invalid_tracks.append(
            TRACKS[track_id]["filename"]
            + f" ({error})"
        )


if invalid_tracks:

    st.title("NEON BEAT")

    st.error("음원 데이터를 읽을 수 없습니다.")

    for item in invalid_tracks:
        st.write(item)

    st.stop()


# ============================================================
# 2. 게임 화면 HTML
# ============================================================

HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="ko">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1,
maximum-scale=1, user-scalable=no, viewport-fit=cover">

<title>NEON BEAT</title>

<style>

:root {
    --bg:#090d1d;
    --panel:#18223b;
    --cyan:#52eaff;
    --purple:#bd75ff;
    --pink:#ff4e91;
    --yellow:#ffe45c;
    --muted:#a9b8d4;
}

* {
    box-sizing:border-box;
    -webkit-tap-highlight-color:transparent;
}

body {
    margin:0;
    min-height:100vh;
    padding:env(safe-area-inset-top) 0 env(safe-area-inset-bottom);
    background:
        radial-gradient(ellipse at 50% 0%,#183252 0%,transparent 55%),
        var(--bg);
    color:white;
    font-family:Arial,sans-serif;
    text-align:center;
    user-select:none;
    -webkit-user-select:none;
}

button,select {
    font:inherit;
}

button {
    border:0;
    cursor:pointer;
    touch-action:manipulation;
}

header {
    padding:14px 10px 5px;
}

h1 {
    margin:5px;
    color:var(--cyan);
    font-size:clamp(30px,8vw,43px);
    letter-spacing:4px;
    text-shadow:0 0 20px #52eaff77;
}

h2 {
    margin:8px 0 16px;
}

.small {
    color:var(--muted);
    font-size:12px;
    line-height:1.6;
}

.app {
    width:min(94%,560px);
    margin:auto;
    padding-bottom:24px;
}

.panel {
    margin:12px auto;
    padding:16px;
    background:linear-gradient(145deg,#1c2946,#141e35);
    border:1px solid #304465;
    border-radius:18px;
    box-shadow:0 10px 35px #0004;
}

#gameArea,
#resultScreen {
    display:none;
}

.field-title {
    display:block;
    margin:14px 0 7px;
    color:var(--muted);
    font-size:13px;
    text-align:left;
}

select,
.main-button,
.secondary {
    width:100%;
    min-height:45px;
    padding:10px;
    border-radius:10px;
    font-size:14px;
}

select {
    color:white;
    background:#263653;
    border:1px solid #405474;
}

.main-button {
    margin-top:11px;
    background:var(--cyan);
    color:#07101c;
    font-weight:bold;
}

.main-button:disabled {
    opacity:.4;
    cursor:not-allowed;
}

.secondary {
    background:#35445f;
    color:white;
}

.song-card {
    margin-top:12px;
    padding:13px;
    background:#101a30;
    border:1px solid #304465;
    border-radius:12px;
    text-align:left;
}

.song-card b {
    color:var(--cyan);
    font-size:16px;
}

.song-card p {
    margin:5px 0;
    color:var(--muted);
    font-size:12px;
}

.song-meta {
    display:flex;
    flex-wrap:wrap;
    gap:7px;
    margin-top:9px;
}

.pill {
    padding:5px 8px;
    background:#263653;
    border:1px solid #405474;
    border-radius:20px;
    color:#cfe6ff;
    font-size:10px;
}

.status {
    min-height:20px;
    margin-top:9px;
    color:var(--muted);
    font-size:12px;
    line-height:1.5;
    overflow-wrap:anywhere;
}

.chart-info {
    margin-top:11px;
    padding:11px;
    background:#101a30;
    border:1px solid #304465;
    border-radius:10px;
    color:var(--muted);
    text-align:left;
    font-size:12px;
    line-height:1.8;
}

.chart-info strong {
    color:var(--cyan);
}

.stats {
    display:grid;
    grid-template-columns:repeat(4,1fr);
    gap:6px;
    margin:11px 0;
}

.stat {
    padding:9px 3px;
    background:var(--panel);
    border:1px solid #304465;
    border-radius:9px;
    color:var(--muted);
    font-size:10px;
}

.stat b {
    display:block;
    margin-top:4px;
    color:var(--cyan);
    font-size:clamp(15px,4.6vw,21px);
}

.fever-label {
    display:flex;
    justify-content:space-between;
    color:var(--muted);
    font-size:10px;
}

.fever-wrap {
    height:10px;
    margin:7px 0 11px;
    overflow:hidden;
    background:#263653;
    border:1px solid #405474;
    border-radius:20px;
}

.fever-fill {
    width:0;
    height:100%;
    background:linear-gradient(90deg,#52eaff,#bd75ff,#ff4e91);
    transition:width .12s;
}

#message {
    min-height:32px;
    margin:8px 0;
    color:var(--cyan);
    font-size:21px;
    font-weight:bold;
}

#game {
    position:relative;
    display:grid;
    grid-template-columns:repeat(4,1fr);
    width:100%;
    height:clamp(330px,55svh,520px);
    min-height:330px;
    overflow:hidden;
    background:#10182d;
    border:2px solid var(--cyan);
    border-radius:8px;
    touch-action:pan-y;
}

.lane {
    position:relative;
    overflow:hidden;
    border-right:1px solid #36435e;
}

.lane:last-of-type {
    border-right:0;
}

.lane.flash {
    background:#52eaff33;
}

.note {
    position:absolute;
    top:0;
    left:10%;
    width:80%;
    height:17px;
    border-radius:7px;
    box-shadow:0 0 14px currentColor;
    pointer-events:none;
}

.note.hold {
    left:20%;
    width:60%;
    border-bottom:4px solid white;
}

.note.holding {
    filter:brightness(1.4);
}

.note-head {
    position:absolute;
    left:0;
    bottom:0;
    width:100%;
    height:7px;
    background:white;
}

#hitline {
    position:absolute;
    bottom:82px;
    left:0;
    width:100%;
    border-top:3px solid white;
    z-index:3;
}

#target {
    position:absolute;
    bottom:67px;
    display:grid;
    grid-template-columns:repeat(4,1fr);
    width:100%;
    z-index:4;
}

.target {
    height:30px;
    margin:0 10%;
    border:2px solid white;
    border-radius:7px;
}

#effects {
    position:absolute;
    inset:0;
    z-index:8;
    pointer-events:none;
}

.hit-ring {
    position:absolute;
    width:25px;
    height:25px;
    border:3px solid var(--fx-color);
    border-radius:50%;
    transform:translate(-50%,-50%) scale(.3);
    animation:ringOut .42s ease-out forwards;
}

.hit-label {
    position:absolute;
    transform:translate(-50%,-50%);
    font-size:14px;
    font-weight:900;
    animation:labelOut .62s ease-out forwards;
}

@keyframes ringOut {
    to {
        transform:translate(-50%,-50%) scale(2.7);
        opacity:0;
    }
}

@keyframes labelOut {
    0% {opacity:0;translate:0 8px}
    20% {opacity:1}
    100% {opacity:0;translate:0 -34px}
}

body.fever-active #game {
    border-color:var(--purple);
    box-shadow:0 0 26px #bd75ff88;
}

body.fever-active h1 {
    color:#d9a8ff;
}

.keys {
    display:grid;
    grid-template-columns:repeat(4,1fr);
    gap:7px;
    margin:10px 0;
}

.key {
    height:clamp(58px,9svh,72px);
    border:1px solid #516785;
    border-radius:10px;
    background:#263653;
    color:white;
    font-size:23px;
    font-weight:bold;
    touch-action:none;
}

.key.pressed {
    background:var(--cyan);
    color:#07101c;
    box-shadow:0 0 18px var(--cyan);
}

.game-controls {
    display:grid;
    grid-template-columns:1fr 1fr;
    gap:8px;
}

.game-controls button {
    min-height:44px;
}

.result-score {
    margin:18px 0 5px;
    color:var(--cyan);
    font-size:clamp(35px,10vw,55px);
    font-weight:bold;
}

.result-detail {
    color:var(--muted);
    font-size:13px;
    line-height:2;
}

.result-rank {
    margin:16px;
    color:var(--yellow);
    font-size:30px;
    font-weight:bold;
}

@media(max-width:380px) {
    .panel {
        padding:13px;
    }

    #game {
        height:48svh;
        min-height:310px;
    }

    .key {
        height:55px;
    }
}

</style>
</head>


<body>

<header>
    <h1>NEON BEAT</h1>
    <p class="small">RHYTHM SYSTEM · MUSIC EDITION</p>
</header>

<audio id="audio" preload="metadata"></audio>

<main class="app">


<!-- =====================================
     음악 선택 화면
===================================== -->

<section id="menu" class="panel">

    <h2>🎵 SELECT MUSIC</h2>

    <label class="field-title" for="song">
        플레이할 음악 선택
    </label>

    <select id="song">
        <option value="phonk">GHOST KILLA · PHONK</option>
        <option value="metal">STRAWBERRY CANDY · METAL</option>
        <option value="spring">SPRING HAS ARRIVED · ORCHESTRAL</option>
    </select>

    <div class="song-card">

        <b id="songName">GHOST KILLA</b>

        <p id="songDescription">
            음악 설명
        </p>

        <div class="song-meta">
            <span class="pill" id="songDuration">
                길이 확인 중
            </span>

            <span class="pill" id="songBpm">
                BPM
            </span>

            <span class="pill" id="songChartCount">
                차트 준비 중
            </span>
        </div>

    </div>

    <div id="musicStatus" class="status">
        음악을 준비하고 있습니다.
    </div>

    <button id="previewBtn" class="secondary" style="margin-top:8px" disabled>
        ▶ 음악 미리 듣기
    </button>

    <label class="field-title" for="difficulty">
        난이도
    </label>

    <select id="difficulty">
        <option value="easy">EASY · 넓은 판정</option>
        <option value="normal" selected>NORMAL · 기본 판정</option>
        <option value="hard">HARD · 좁은 판정</option>
        <option value="expert">EXPERT · 정밀 판정</option>
    </select>

    <label class="field-title" for="duration">
        플레이 구간
    </label>

    <select id="duration">
        <option value="full" selected>곡 전체 플레이</option>
        <option value="30">30초 테스트</option>
        <option value="60">60초 테스트</option>
        <option value="90">90초 테스트</option>
    </select>

    <div id="chartInfo" class="chart-info">
        <strong>CHART</strong><br>
        음악별 차트가 준비됩니다.
    </div>

    <button id="startBtn" class="main-button" disabled>
        GAME START ▶
    </button>

    <p class="small">
        PC: D / F / J / K
        <br>
        모바일: 아래 버튼 터치
    </p>

    <p class="small">
        BEST SCORE:
        <b id="best" style="color:var(--cyan)">0</b>
    </p>

</section>


<!-- =====================================
     게임 화면
===================================== -->

<section id="gameArea">

    <div class="stats">

        <div class="stat">
            SCORE
            <b id="score">0</b>
        </div>

        <div class="stat">
            COMBO
            <b id="combo">0</b>
        </div>

        <div class="stat">
            MULTIPLIER
            <b id="multiplier">x1.00</b>
        </div>

        <div class="stat">
            TIME
            <b id="time">00:00</b>
        </div>

    </div>

    <div class="fever-label">
        <span id="feverLabel">FEVER GAUGE</span>
        <span id="feverValue">0%</span>
    </div>

    <div class="fever-wrap">
        <div id="feverFill" class="fever-fill"></div>
    </div>

    <p id="message">READY!</p>

    <div id="game">

        <div class="lane"></div>
        <div class="lane"></div>
        <div class="lane"></div>
        <div class="lane"></div>

        <div id="hitline"></div>

        <div id="target">
            <div class="target"></div>
            <div class="target"></div>
            <div class="target"></div>
            <div class="target"></div>
        </div>

        <div id="effects"></div>

    </div>

    <div class="keys">
        <button class="key" data-lane="0">D</button>
        <button class="key" data-lane="1">F</button>
        <button class="key" data-lane="2">J</button>
        <button class="key" data-lane="3">K</button>
    </div>

    <div class="game-controls">
        <button id="pauseBtn" class="secondary">Ⅱ 일시정지</button>
        <button id="menuBtn" class="secondary">메뉴로</button>
    </div>

</section>


<!-- =====================================
     결과 화면
===================================== -->

<section id="resultScreen" class="panel">

    <h2>🏆 RESULT</h2>

    <div id="resultScore" class="result-score">0</div>

    <p>FINAL SCORE</p>

    <div id="resultDetails" class="result-detail"></div>

    <div id="rank" class="result-rank">
        C RANK
    </div>

    <button id="retryBtn" class="main-button">
        다시 플레이
    </button>

    <button id="resultMenuBtn" class="secondary" style="margin-top:8px">
        곡 선택으로
    </button>

</section>

</main>


<script>

'use strict';


// ==========================================
// 3. 음악 데이터 연결
// ==========================================

const AUDIO_BASE64 = __AUDIO_DATA__;

const AUDIO_URLS = {};

const $ = id => document.getElementById(id);

const audio = $('audio');

const lanes = [
    ...document.querySelectorAll('.lane')
];

const keyButtons = [
    ...document.querySelectorAll('.key')
];

const KEY_MAP = {
    d:0,
    f:1,
    j:2,
    k:3
};

const COLORS = [
    '#ff4e91',
    '#52eaff',
    '#bd75ff',
    '#ffe45c'
];

const TRAVEL_SECONDS = 1.65;

const FEVER_SECONDS = 10;

const CHORD_WINDOW = 0.12;

const WINDOWS = {

    easy: {
        perfect:.09,
        great:.17,
        good:.25
    },

    normal: {
        perfect:.06,
        great:.12,
        good:.19
    },

    hard: {
        perfect:.045,
        great:.09,
        good:.145
    },

    expert: {
        perfect:.032,
        great:.068,
        good:.11
    }

};


const GAME_TRACKS = {

    phonk: {
        title:'GHOST KILLA',
        genre:'PHONK',
        description:'강한 베이스와 빠른 리듬',
        bpm:129,
        offset:.20,
        seed:0,
        srcKey:'phonk'
    },

    metal: {
        title:'STRAWBERRY CANDY',
        genre:'POWERFUL METAL',
        description:'강렬한 기타 사운드와 메탈 리듬',
        bpm:129,
        offset:.15,
        seed:1,
        srcKey:'metal'
    },

    spring: {
        title:'SPRING HAS ARRIVED',
        genre:'ORCHESTRAL',
        description:'밝고 웅장한 오케스트라',
        bpm:136,
        offset:.30,
        seed:2,
        srcKey:'spring'
    }

};


// ==========================================
// 4. 게임 변수
// ==========================================

let mode = 'menu';

let track = null;

let musicReady = false;

let currentObjectUrl = null;

let loadToken = 0;

let chart = [];

let activeNotes = [];

let chartIndex = 0;

let animationId = 0;

let playDuration = 0;

let score = 0;

let combo = 0;

let maxCombo = 0;

let chordSuccess = 0;

let feverTriggers = 0;

let feverGauge = 0;

let feverUntil = 0;

let counts = {
    perfect:0,
    great:0,
    good:0,
    miss:0
};

let holds = new Map();

let pressed = Array.from(
    {length:4},
    () => new Set()
);


// ==========================================
// 5. 기본 함수
// ==========================================

function formatTime(seconds) {

    const value = Math.max(
        0,
        Math.floor(seconds || 0)
    );

    return (
        String(Math.floor(value / 60)).padStart(2,'0')
        + ':'
        + String(value % 60).padStart(2,'0')
    );

}


function message(text, color='#52eaff') {

    $('message').textContent = text;

    $('message').style.color = color;

}


function showScreen(name) {

    $('menu').style.display =
        name === 'menu' ? 'block' : 'none';

    $('gameArea').style.display =
        name === 'game' ? 'block' : 'none';

    $('resultScreen').style.display =
        name === 'result' ? 'block' : 'none';

}


function getWindows() {

    return WINDOWS[$('difficulty').value]
        || WINDOWS.normal;

}


function multiplier() {

    if (combo >= 100) return 1.5;
    if (combo >= 50) return 1.35;
    if (combo >= 25) return 1.2;
    if (combo >= 10) return 1.1;

    return 1;

}


function feverActive() {

    return audio.currentTime < feverUntil;

}


function updateHud() {

    $('score').textContent =
        score.toLocaleString();

    $('combo').textContent = combo;

    $('multiplier').textContent =
        'x' + multiplier().toFixed(2);

    $('feverFill').style.width =
        feverGauge + '%';

    $('feverValue').textContent =
        Math.round(feverGauge) + '%';

    $('feverLabel').textContent =
        feverActive()
        ? '⚡ FEVER ACTIVE'
        : 'FEVER GAUGE';

    document.body.classList.toggle(
        'fever-active',
        feverActive()
    );

}


function bestKey() {

    return (
        'neon-beat-best-'
        + track.id
        + '-'
        + $('difficulty').value
    );

}


function getBest() {

    try {
        return Number(
            localStorage.getItem(bestKey()) || 0
        );
    } catch(error) {
        return 0;
    }

}


function saveBest() {

    try {

        if (score > getBest()) {

            localStorage.setItem(
                bestKey(),
                String(score)
            );

        }

    } catch(error) {}

    $('best').textContent =
        getBest().toLocaleString();

}


// ==========================================
// 6. 음악 데이터 변환 및 재생 준비
// ==========================================

function getAudioUrl(trackId) {

    if (AUDIO_URLS[trackId]) {
        return AUDIO_URLS[trackId];
    }

    const encoded = AUDIO_BASE64[trackId];

    if (!encoded) {
        throw new Error(
            '음악 데이터가 없습니다: ' + trackId
        );
    }

    const binary = atob(encoded);

    const bytes = new Uint8Array(binary.length);

    for (let i = 0; i < binary.length; i++) {

        bytes[i] = binary.charCodeAt(i);

    }

    const blob = new Blob(
        [bytes],
        {type:'audio/mpeg'}
    );

    const url = URL.createObjectURL(blob);

    AUDIO_URLS[trackId] = url;

    return url;

}


// ==========================================
// 7. 박자 기반 노트 차트 생성
// ==========================================

function generateChart(info, duration) {

    const beat = 60 / info.bpm;

    const raw = [];

    let beatIndex = 0;

    let serial = 0;

    for (
        let time = info.offset;
        time < duration - 0.45;
        time += beat
    ) {

        const lane =
            (beatIndex * 3 + info.seed) % 4;

        const group = 'note-' + serial++;

        const isHold =
            beatIndex > 0
            && beatIndex % 16 === 8;

        const holdDuration = Math.min(
            beat * 1.4,
            duration - time - 0.15
        );


        // HOLD 노트

        if (
            isHold
            && holdDuration > beat * 0.8
        ) {

            raw.push({

                time,
                lane,
                type:'hold',
                duration:holdDuration,
                group:'hold-' + beatIndex,
                state:'pending',
                el:null

            });

        }


        // TAP 노트

        else {

            raw.push({

                time,
                lane,
                type:'tap',
                duration:0,
                group,
                state:'pending',
                el:null

            });

        }


        // 동시 입력 CHORD

        if (
            beatIndex > 0
            && beatIndex % 12 === 6
            && time + beat < duration - 0.3
        ) {

            const otherLane =
                (lane + 2) % 4;

            const chord =
                'chord-' + beatIndex;

            const first = raw[raw.length - 1];

            if (
                first.time === time
                && first.type === 'tap'
            ) {

                first.group = chord;

            }

            raw.push({

                time,
                lane:otherLane,
                type:'tap',
                duration:0,
                group:chord,
                state:'pending',
                el:null

            });

        }


        // 반 박자 보충 노트

        if (beatIndex % 4 === 2) {

            const offTime = time + beat / 2;

            if (offTime < duration - 0.3) {

                raw.push({

                    time:offTime,

                    lane:(lane + 1 + info.seed) % 4,

                    type:'tap',

                    duration:0,

                    group:'note-' + serial++,

                    state:'pending',

                    el:null

                });

            }

        }

        beatIndex++;

    }

    return raw.sort(
        (a,b) => a.time - b.time || a.lane - b.lane
    );

}


// ==========================================
// 8. 음악 선택 및 로드
// ==========================================

function updateChartInfo() {

    if (!track) return;

    const generated = generateChart(
        track,
        audio.duration || 60
    );

    const holdsCount = generated.filter(
        note => note.type === 'hold'
    ).length;

    const chordGroups = new Set(
        generated
            .filter(note => note.group.startsWith('chord-'))
            .map(note => note.group)
    ).size;

    $('songChartCount').textContent =
        generated.length + ' NOTES';

    $('chartInfo').innerHTML =

        '<strong>CHART</strong><br>'
        + generated.length + ' notes · '
        + holdsCount + ' HOLD · '
        + chordGroups + ' CHORD<br>'
        + '음악 BPM을 기준으로 생성한 차트입니다. '
        + '실제 박자와 약간 차이가 있을 수 있습니다.';

}


function selectTrack() {

    if (
        mode === 'playing'
        || mode === 'paused'
    ) {
        return;
    }

    mode = 'menu';

    const token = ++loadToken;

    audio.pause();

    audio.removeAttribute('src');

    audio.load();

    if (currentObjectUrl) {

        URL.revokeObjectURL(currentObjectUrl);

        currentObjectUrl = null;

    }

    track = GAME_TRACKS[$('song').value];

    musicReady = false;

    $('startBtn').disabled = true;

    $('previewBtn').disabled = true;

    $('previewBtn').textContent =
        '▶ 음악 미리 듣기';

    $('songName').textContent =
        track.title;

    $('songDescription').textContent =
        track.description + ' · ' + track.genre;

    $('songBpm').textContent =
        '약 ' + track.bpm + ' BPM';

    $('songDuration').textContent =
        '길이 확인 중';

    $('musicStatus').textContent =
        '음악 데이터를 준비하고 있습니다.';

    $('best').textContent =
        getBest().toLocaleString();


    audio.onloadedmetadata = () => {

        if (token !== loadToken) return;

        musicReady =
            Number.isFinite(audio.duration)
            && audio.duration > 0;

        $('songDuration').textContent =
            '길이 ' + formatTime(audio.duration);

        $('musicStatus').textContent =
            musicReady
            ? '✓ 음악 로드 완료'
            : '음악 길이를 확인하지 못했습니다.';

        $('startBtn').disabled = !musicReady;

        $('previewBtn').disabled = !musicReady;

        updateChartInfo();

    };


    audio.onerror = () => {

        if (token !== loadToken) return;

        musicReady = false;

        $('startBtn').disabled = true;

        $('previewBtn').disabled = true;

        const code =
            audio.error
            ? audio.error.code
            : 'UNKNOWN';

        $('musicStatus').textContent =
            '브라우저 음원 읽기 오류: ' + code;

    };


    try {

        currentObjectUrl =
            getAudioUrl(track.srcKey);

        audio.src = currentObjectUrl;

        audio.load();

    } catch(error) {

        $('musicStatus').textContent =
            '음악 준비 실패: ' + error.message;

    }

}


$('song').addEventListener(
    'change',
    selectTrack
);


$('difficulty').addEventListener(
    'change',
    () => {

        if (track) {

            $('best').textContent =
                getBest().toLocaleString();

        }

    }
);


// ==========================================
// 9. 음악 미리 듣기
// ==========================================

$('previewBtn').addEventListener(
    'click',
    async () => {

        if (!musicReady) return;

        if (mode === 'preview') {

            audio.pause();

            audio.currentTime = 0;

            mode = 'menu';

            $('previewBtn').textContent =
                '▶ 음악 미리 듣기';

            return;

        }

        if (mode !== 'menu') return;

        try {

            audio.currentTime = 0;

            mode = 'preview';

            await audio.play();

            $('previewBtn').textContent =
                '■ 미리 듣기 중지';

        } catch(error) {

            mode = 'menu';

            $('musicStatus').textContent =
                '미리 듣기 재생에 실패했습니다.';

        }

    }
);


audio.addEventListener(
    'ended',
    () => {

        if (mode === 'preview') {

            mode = 'menu';

            $('previewBtn').textContent =
                '▶ 음악 미리 듣기';

        } else if (mode === 'playing') {

            finishGame();

        }

    }
);


// ==========================================
// 10. 입력 및 노트 초기화
// ==========================================

function clearInputs() {

    for (let i = 0; i < 4; i++) {

        pressed[i].clear();

        keyButtons[i].classList.remove('pressed');

    }

}


function clearGame() {

    stopLoop();

    for (const note of activeNotes) {

        if (note.el) {
            note.el.remove();
        }

    }

    activeNotes = [];

    holds.clear();

    clearInputs();

    $('effects').innerHTML = '';

}


// ==========================================
// 11. 게임 시작
// ==========================================

async function startGame() {

    if (!musicReady || !track) return;

    stopLoop();

    audio.pause();

    clearGame();

    const selected = $('duration').value;

    playDuration =

        selected === 'full'

        ? audio.duration

        : Math.min(
            Number(selected),
            audio.duration
        );


    chart = generateChart(
        track,
        playDuration
    );

    chartIndex = 0;

    score = 0;

    combo = 0;

    maxCombo = 0;

    chordSuccess = 0;

    feverTriggers = 0;

    feverGauge = 0;

    feverUntil = 0;

    counts = {
        perfect:0,
        great:0,
        good:0,
        miss:0
    };

    mode = 'playing';

    showScreen('game');

    $('time').textContent =
        formatTime(playDuration);

    message('READY!');

    updateHud();

    try {

        audio.currentTime = 0;

        await audio.play();

        if (mode !== 'playing') {

            audio.pause();

            return;

        }

        gameLoop();

    } catch(error) {

        mode = 'menu';

        showScreen('menu');

        $('musicStatus').textContent =
            '음악 재생에 실패했습니다.';

    }

}


// ==========================================
// 12. 노트 생성 및 삭제
// ==========================================

function spawnNote(note) {

    const element =
        document.createElement('div');

    element.className =
        note.type === 'hold'
        ? 'note hold'
        : 'note';

    element.style.background =
        COLORS[note.lane];

    element.style.color =
        COLORS[note.lane];

    note.el = element;

    lanes[note.lane].appendChild(element);

    activeNotes.push(note);

}


function removeNote(note) {

    if (note.el) {
        note.el.remove();
    }

    activeNotes = activeNotes.filter(
        item => item !== note
    );

    if (holds.get(note.lane) === note) {

        holds.delete(note.lane);

    }

}


// ==========================================
// 13. 타격 이펙트
// ==========================================

function hitEffect(lane, label, color) {

    const rect =
        $('game').getBoundingClientRect();

    const x =
        (lane + .5) * rect.width / 4;

    const y =
        rect.height - 82;

    const ring =
        document.createElement('div');

    ring.className = 'hit-ring';

    ring.style.left = x + 'px';

    ring.style.top = y + 'px';

    ring.style.setProperty(
        '--fx-color',
        color
    );

    $('effects').appendChild(ring);


    const text =
        document.createElement('div');

    text.className = 'hit-label';

    text.textContent = label;

    text.style.left = x + 'px';

    text.style.top = (y - 22) + 'px';

    text.style.color = color;

    $('effects').appendChild(text);


    setTimeout(
        () => {
            ring.remove();
            text.remove();
        },
        700
    );


    lanes[lane].classList.add('flash');

    setTimeout(
        () => lanes[lane].classList.remove('flash'),
        90
    );

}


// ==========================================
// 14. 판정 및 점수
// ==========================================

function addJudgement(type) {

    counts[type]++;

    if (type === 'miss') {

        combo = 0;

        feverGauge = Math.max(
            0,
            feverGauge - 10
        );

        message(
            'MISS',
            '#ff4e91'
        );

    } else {

        combo++;

        maxCombo = Math.max(
            maxCombo,
            combo
        );

        const base = {
            perfect:1000,
            great:700,
            good:400
        }[type];

        const fever =
            feverActive() ? 1.5 : 1;

        score += Math.round(
            base * multiplier() * fever
            + Math.min(combo, 50) * 2
        );

        if (!feverActive()) {

            feverGauge = Math.min(

                100,

                feverGauge
                + (
                    type === 'perfect'
                    ? 5
                    : type === 'great'
                    ? 3
                    : 1
                )

            );

        }

        message(
            type.toUpperCase() + '!',
            type === 'perfect'
            ? '#52eaff'
            : type === 'great'
            ? '#bd75ff'
            : '#ffe45c'
        );

    }


    // FEVER 발동

    if (
        feverGauge >= 100
        && !feverActive()
    ) {

        feverGauge = 0;

        feverUntil =
            audio.currentTime + FEVER_SECONDS;

        feverTriggers++;

        message(
            'FEVER START!',
            '#bd75ff'
        );

    }

    updateHud();

}


// ==========================================
// 15. 동시 노트 CHORD
// ==========================================

function registerChord(note) {

    if (!note.group.startsWith('chord-')) {
        return;
    }

    const members = chart.filter(
        item => item.group === note.group
    );

    if (
        members.length < 2
        || !members.every(item => item.state === 'hit')
    ) {
        return;
    }

    const times = members.map(
        item => item.hitTime
    );

    if (
        Math.max(...times) - Math.min(...times)
        <= CHORD_WINDOW
        && !note.groupAwarded
    ) {

        note.groupAwarded = true;

        chordSuccess++;

        score += Math.round(
            250 * multiplier()
            * (feverActive() ? 1.5 : 1)
        );

        message(
            'CHORD BONUS!',
            '#ffe45c'
        );

        updateHud();

    }

}


// ==========================================
// 16. HOLD 노트
// ==========================================

function completeHold(note) {

    if (note.state !== 'holding') return;

    note.state = 'completed';

    holds.delete(note.lane);

    // 롱노트 종료 성공 판정
    counts.perfect++;

    score += Math.round(
        500 * multiplier()
        * (feverActive() ? 1.5 : 1)
    );

    hitEffect(
        note.lane,
        'HOLD COMPLETE',
        '#bd75ff'
    );

    removeNote(note);

    updateHud();

}


function breakHold(note) {

    if (
        note.state !== 'holding'
        && note.state !== 'pausedHold'
    ) {
        return;
    }

    note.state = 'broken';

    holds.delete(note.lane);

    addJudgement('miss');

    hitEffect(
        note.lane,
        'HOLD BREAK',
        '#ff4e91'
    );

    removeNote(note);

}


// ==========================================
// 17. 노트 입력 판정
// ==========================================

function judgeNote(note) {

    const delta = Math.abs(
        audio.currentTime - note.time
    );

    const windows = getWindows();

    if (delta > windows.good) {
        return false;
    }

    const result =

        delta <= windows.perfect

        ? 'perfect'

        : delta <= windows.great

        ? 'great'

        : 'good';


    note.hitTime = audio.currentTime;

    note.state = 'hit';

    addJudgement(result);

    hitEffect(
        note.lane,
        result.toUpperCase(),
        result === 'perfect'
        ? '#52eaff'
        : result === 'great'
        ? '#bd75ff'
        : '#ffe45c'
    );


    if (note.type === 'hold') {

        note.state = 'holding';

        holds.set(
            note.lane,
            note
        );

    } else {

        registerChord(note);

        removeNote(note);

    }

    return true;

}


function hitLane(lane) {

    if (
        mode !== 'playing'
        || holds.has(lane)
    ) {
        return;
    }

    let candidate = null;

    let nearest = Infinity;


    for (const note of activeNotes) {

        if (
            note.lane !== lane
            || note.state !== 'pending'
        ) {
            continue;
        }

        const delta = Math.abs(
            note.time - audio.currentTime
        );

        if (delta < nearest) {

            nearest = delta;

            candidate = note;

        }

    }


    if (!candidate) {

        message(
            'NO NOTE',
            '#8796b5'
        );

        return;

    }


    if (!judgeNote(candidate)) {

        message(
            candidate.time > audio.currentTime
            ? 'TOO EARLY'
            : 'TOO LATE',
            '#ffe45c'
        );

    }

}


// ==========================================
// 18. PC 및 모바일 입력
// ==========================================

function inputDown(lane, source) {

    if (pressed[lane].has(source)) {
        return;
    }

    const wasEmpty =
        pressed[lane].size === 0;

    pressed[lane].add(source);

    keyButtons[lane].classList.add('pressed');

    if (
        !wasEmpty
        || mode !== 'playing'
    ) {
        return;
    }


    const hold = holds.get(lane);

    // 일시정지 후 롱노트 재입력

    if (
        hold
        && hold.state === 'pausedHold'
    ) {

        hold.state = 'holding';

        hold.resumeDeadline = Infinity;

        return;

    }

    if (!hold) {
        hitLane(lane);
    }

}


function inputUp(lane, source) {

    if (!pressed[lane].has(source)) {
        return;
    }

    pressed[lane].delete(source);

    if (pressed[lane].size !== 0) {
        return;
    }

    keyButtons[lane].classList.remove('pressed');

    if (mode !== 'playing') {
        return;
    }


    const hold = holds.get(lane);

    if (
        hold
        && hold.state === 'holding'
    ) {

        if (
            audio.currentTime
            >= hold.time + hold.duration - .06
        ) {

            completeHold(hold);

        } else {

            breakHold(hold);

        }

    }

}


// 키보드

document.addEventListener(
    'keydown',
    event => {

        if (
            event.repeat
            || event.target.matches('input,select,textarea')
        ) {
            return;
        }

        const lane =
            KEY_MAP[event.key.toLowerCase()];

        if (
            lane === undefined
            || mode !== 'playing'
        ) {
            return;
        }

        event.preventDefault();

        inputDown(
            lane,
            'keyboard-' + lane
        );

    }
);


document.addEventListener(
    'keyup',
    event => {

        const lane =
            KEY_MAP[event.key.toLowerCase()];

        if (lane !== undefined) {

            inputUp(
                lane,
                'keyboard-' + lane
            );

        }

    }
);


// 모바일 멀티터치

keyButtons.forEach(button => {

    const lane =
        Number(button.dataset.lane);

    button.addEventListener(
        'pointerdown',
        event => {

            if (
                event.pointerType === 'mouse'
                && event.button !== 0
            ) {
                return;
            }

            event.preventDefault();

            try {
                button.setPointerCapture(event.pointerId);
            } catch(error) {}

            inputDown(
                lane,
                'pointer-' + event.pointerId
            );

        }
    );


    const release = event => {

        inputUp(
            lane,
            'pointer-' + event.pointerId
        );

    };

    button.addEventListener('pointerup', release);

    button.addEventListener('pointercancel', release);

    button.addEventListener('lostpointercapture', release);

});


// ==========================================
// 19. 노트 이동 및 게임 진행
// ==========================================

function renderFrame() {

    const now = audio.currentTime;

    const fieldHeight =
        $('game').clientHeight;

    const hitY =
        fieldHeight - 82;

    const pxPerSecond =
        (hitY + 24) / TRAVEL_SECONDS;


    // 화면에 노트 생성

    while (

        chartIndex < chart.length

        && chart[chartIndex].time - now
            <= TRAVEL_SECONDS

    ) {

        spawnNote(
            chart[chartIndex++]
        );

    }


    // 생성된 노트 이동 및 판정

    for (
        let i = activeNotes.length - 1;
        i >= 0;
        i--
    ) {

        const note = activeNotes[i];


        // 일시정지 후 HOLD 재입력 제한 시간 초과

        if (
            note.state === 'pausedHold'
            && now > note.resumeDeadline
        ) {

            breakHold(note);

            continue;

        }


        // 노트 놓침

        if (
            note.state === 'pending'
            && now > note.time + getWindows().good
        ) {

            note.state = 'missed';

            addJudgement('miss');

            // HOLD 시작과 유지 판정을 모두 실패 처리

            if (note.type === 'hold') {
                addJudgement('miss');
            }

            removeNote(note);

            continue;

        }


        // 롱노트 표시

        if (note.type === 'hold') {

            let top;
            let height;

            if (note.state === 'holding') {

                const remaining = Math.max(
                    0,
                    note.time + note.duration - now
                );

                height = Math.max(
                    8,
                    remaining * pxPerSecond
                );

                top = hitY - height;


                if (
                    now >= note.time + note.duration
                ) {

                    if (pressed[note.lane].size > 0) {

                        completeHold(note);

                    } else {

                        breakHold(note);

                    }

                    continue;

                }

            } else {

                const startY =
                    hitY - (note.time - now) * pxPerSecond;

                height = Math.max(
                    8,
                    note.duration * pxPerSecond
                );

                top = startY - height;

            }

            note.el.style.height =
                height + 'px';

            note.el.style.transform =
                `translate3d(0,${top}px,0)`;

            note.el.classList.toggle(
                'holding',
                note.state === 'holding'
            );

        }


        // 일반 노트 표시

        else {

            const y =
                hitY - (note.time - now) * pxPerSecond;

            note.el.style.transform =
                `translate3d(0,${y-9}px,0)`;

        }

    }


    $('time').textContent =
        formatTime(playDuration - now);

    updateHud();

}


function gameLoop() {

    if (mode !== 'playing') {
        return;
    }

    renderFrame();

    if (
        audio.ended
        || audio.currentTime >= playDuration
    ) {

        finishGame();

        return;

    }

    animationId =
        requestAnimationFrame(gameLoop);

}


function stopLoop() {

    if (animationId) {

        cancelAnimationFrame(animationId);

    }

    animationId = 0;

}


// ==========================================
// 20. 일시정지
// ==========================================

function pauseGame() {

    if (mode === 'playing') {

        audio.pause();

        stopLoop();

        mode = 'paused';


        for (const hold of holds.values()) {

            hold.state = 'pausedHold';

            hold.resumeDeadline = Infinity;

        }


        clearInputs();

        $('pauseBtn').textContent =
            '▶ 계속하기';

        message(
            'PAUSED',
            '#ffe45c'
        );

    }


    else if (mode === 'paused') {

        audio.play().then(() => {

            if (mode !== 'paused') {

                audio.pause();

                return;

            }

            mode = 'playing';


            for (const hold of holds.values()) {

                hold.resumeDeadline =
                    audio.currentTime + .8;

            }


            $('pauseBtn').textContent =
                'Ⅱ 일시정지';

            gameLoop();

            message('PLAY!');

        }).catch(() => {

            message(
                '재생을 다시 시작하지 못했습니다.',
                '#ff4e91'
            );

        });

    }

}


// ==========================================
// 21. 결과 화면
// ==========================================

function finishGame() {

    if (mode !== 'playing') {
        return;
    }

    mode = 'result';

    audio.pause();

    stopLoop();


    // 처리하지 못한 노트 판정

    for (const note of chart) {

        if (note.state === 'pending') {

            note.state = 'missed';

            addJudgement('miss');

            if (note.type === 'hold') {
                addJudgement('miss');
            }

        }

        else if (
            note.state === 'holding'
            || note.state === 'pausedHold'
        ) {

            note.state = 'missed';

            addJudgement('miss');

        }

        if (note.el) {
            note.el.remove();
        }

    }


    activeNotes = [];

    holds.clear();

    clearInputs();

    document.body.classList.remove(
        'fever-active'
    );


    // TAP은 1회, HOLD는 시작과 종료 2회 판정

    const possible = chart.reduce(
        (sum, note) => sum + (
            note.type === 'hold' ? 2 : 1
        ),
        0
    );

    const earned =
        counts.perfect
        + counts.great * .7
        + counts.good * .4;

    const accuracy = possible
        ? earned / possible * 100
        : 0;


    $('resultScore').textContent =
        score.toLocaleString();

    $('resultDetails').innerHTML =

        `정확도: <b>${accuracy.toFixed(2)}%</b><br>`

        + `PERFECT ${counts.perfect} · `
        + `GREAT ${counts.great} · `
        + `GOOD ${counts.good} · `
        + `MISS ${counts.miss}<br>`

        + `최대 콤보: ${maxCombo}<br>`

        + `동시 노트 성공: ${chordSuccess}<br>`

        + `FEVER 발동: ${feverTriggers}`;


    $('rank').textContent =

        accuracy >= 95
        ? 'S RANK 🏆'

        : accuracy >= 85
        ? 'A RANK'

        : accuracy >= 70
        ? 'B RANK'

        : 'C RANK';


    saveBest();

    showScreen('result');

}


// ==========================================
// 22. 메뉴로 돌아가기
// ==========================================

function backMenu() {

    audio.pause();

    audio.currentTime = 0;

    clearGame();

    mode = 'menu';

    document.body.classList.remove(
        'fever-active'
    );

    showScreen('menu');

    $('pauseBtn').textContent =
        'Ⅱ 일시정지';

    $('previewBtn').textContent =
        '▶ 음악 미리 듣기';

}


// ==========================================
// 23. 버튼 연결
// ==========================================

$('startBtn').addEventListener(
    'click',
    startGame
);

$('pauseBtn').addEventListener(
    'click',
    pauseGame
);

$('menuBtn').addEventListener(
    'click',
    backMenu
);

$('retryBtn').addEventListener(
    'click',
    startGame
);

$('resultMenuBtn').addEventListener(
    'click',
    backMenu
);

$('song').addEventListener(
    'change',
    selectTrack
);

$('difficulty').addEventListener(
    'change',
    () => {
        if (track) {
            $('best').textContent =
                getBest().toLocaleString();
        }
    }
);


// 브라우저 창이 바뀌면 자동 일시정지

window.addEventListener(
    'blur',
    () => {
        if (mode === 'playing') {
            pauseGame();
        }
    }
);


document.addEventListener(
    'visibilitychange',
    () => {
        if (
            document.hidden
            && mode === 'playing'
        ) {
            pauseGame();
        }
    }
);


// 게임 종료 시 메모리 정리

window.addEventListener(
    'beforeunload',
    () => {

        audio.pause();

        for (const url of Object.values(AUDIO_URLS)) {
            URL.revokeObjectURL(url);
        }

    }
);


// 처음 실행

selectTrack();

</script>
</body>
</html>
'''


# ============================================================
# 3. Python에서 음원 데이터를 JavaScript로 전달
# ============================================================

html = HTML_TEMPLATE.replace(
    "__AUDIO_DATA__",
    json.dumps(audio_data, ensure_ascii=False)
)


# ============================================================
# 4. Streamlit 게임 화면 실행
# ============================================================

components.html(
    html,
    height=1500,
    scrolling=True
)
