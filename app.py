
import base64
import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


# =====================================================
# 1. STREAMLIT 기본 설정
# =====================================================

st.set_page_config(
    page_title="NEON BEAT",
    page_icon="🎧",
    layout="centered"
)

st.markdown(
    """
    <style>
    #MainMenu, footer, header {
        visibility: hidden;
    }

    .block-container {
        padding: .4rem .3rem 0 .3rem;
        max-width: 100%;
    }

    iframe {
        border: 0 !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 2. 음악 파일 설정
# =====================================================

ROOT = Path(__file__).resolve().parent

TRACKS = {

    "phonk": {
        "title": "GHOST KILLA",
        "genre": "PHONK",
        "filename": "cloudsystem-ghost-killa-phonk-60s-654128.mp3",
        "bpm": 129,
        "description": "강한 베이스와 빠른 비트"
    },

    "metal": {
        "title": "STRAWBERRY CANDY",
        "genre": "POWERFUL METAL",
        "filename": "strawberry_candy-action-music-powerful-metal-651391.mp3",
        "bpm": 129,
        "description": "강렬하고 빠른 메탈 음악"
    },

    "spring": {
        "title": "SPRING HAS ARRIVED",
        "genre": "ORCHESTRAL",
        "filename": "danyvin-spring-has-arrived-654313.mp3",
        "bpm": 136,
        "description": "밝고 웅장한 오케스트라 음악"
    }

}


# =====================================================
# 3. 음악 파일 찾기
# =====================================================

def find_audio_file(filename):

    folders = [
        ROOT / "music",
        ROOT / "Music",
        ROOT
    ]

    # 정확한 파일명 검색
    for folder in folders:

        path = folder / filename

        if path.is_file():
            return path

    # 대소문자 차이까지 검색
    for folder in folders:

        if not folder.is_dir():
            continue

        try:

            for path in folder.iterdir():

                if (
                    path.is_file()
                    and path.name.casefold() == filename.casefold()
                ):

                    return path

        except OSError:
            continue

    return None


# =====================================================
# 4. 음악 파일 읽기
# =====================================================

audio_data = {}
missing_files = []

for track_id, info in TRACKS.items():

    path = find_audio_file(info["filename"])

    if path is None:

        missing_files.append(info["filename"])

        continue

    try:

        music_bytes = path.read_bytes()

        if not music_bytes:

            missing_files.append(
                info["filename"] + " (빈 파일)"
            )

            continue

        audio_data[track_id] = (
            base64.b64encode(music_bytes)
            .decode("ascii")
        )

    except OSError as error:

        missing_files.append(
            info["filename"] + f" ({error})"
        )


# =====================================================
# 5. 음악 파일 오류 확인
# =====================================================

if missing_files:

    st.title("NEON BEAT")

    st.error(
        "음악 파일을 불러오지 못했습니다."
    )

    st.write(
        "다음 파일이 GitHub에 있는지 확인해 주세요."
    )

    for filename in missing_files:

        st.write("❌", filename)

    st.code(
        "NEON_BEAT/\n"
        "├── app.py\n"
        "└── music/\n"
        "    ├── cloudsystem-ghost-killa-phonk-60s-654128.mp3\n"
        "    ├── strawberry_candy-action-music-powerful-metal-651391.mp3\n"
        "    └── danyvin-spring-has-arrived-654313.mp3",
        language="text"
    )

    st.stop()


# =====================================================
# 6. 게임 HTML / CSS / JAVASCRIPT
# =====================================================

HTML = r'''
<!DOCTYPE html>
<html lang="ko">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1,
maximum-scale=1, user-scalable=no">

<title>NEON BEAT</title>

<style>

:root {
    --bg: #090d1d;
    --panel: #17223b;
    --cyan: #55eaff;
    --purple: #bd78ff;
    --pink: #ff548e;
    --yellow: #ffe36b;
    --muted: #a8b7d0;
}

* {
    box-sizing: border-box;
    -webkit-tap-highlight-color: transparent;
}

body {
    margin: 0;
    padding: 10px 0;
    min-height: 100vh;
    background:
        radial-gradient(
            ellipse at 50% 0%,
            #183554,
            transparent 58%
        ),
        var(--bg);

    color: white;
    font-family: Arial, sans-serif;
    text-align: center;
    user-select: none;
}

button, select {
    font: inherit;
}

button {
    border: none;
    cursor: pointer;
    touch-action: manipulation;
}

.wrap {
    width: min(96%, 560px);
    margin: auto;
}

h1 {
    margin: 5px;
    color: var(--cyan);
    font-size: 40px;
    letter-spacing: 4px;
    text-shadow: 0 0 20px #55eaff77;
}

.sub {
    color: var(--muted);
    font-size: 11px;
    letter-spacing: 3px;
}

.panel {
    margin: 12px 0;
    padding: 16px;
    border: 1px solid #304665;
    border-radius: 17px;
    background: linear-gradient(
        145deg,
        #1b2945,
        #131d34
    );
    box-shadow: 0 10px 30px #0004;
}

h2 {
    margin: 5px 0 15px;
}

.label {
    display: block;
    text-align: left;
    color: var(--muted);
    font-size: 12px;
    margin: 14px 0 6px;
}

select, .btn {
    width: 100%;
    min-height: 44px;
    padding: 10px;
    border-radius: 10px;
}

select {
    background: #253653;
    color: white;
    border: 1px solid #465d7d;
}

.btn {
    margin-top: 10px;
    background: var(--cyan);
    color: #081321;
    font-weight: bold;
}

.btn.secondary {
    background: #344763;
    color: white;
}

.btn:disabled {
    opacity: .4;
}

.songbox {
    margin-top: 12px;
    padding: 13px;
    text-align: left;
    border-radius: 11px;
    background: #0e192d;
    border: 1px solid #304665;
}

.songbox strong {
    color: var(--cyan);
}

.songbox p {
    color: var(--muted);
    font-size: 12px;
}

.status {
    min-height: 22px;
    margin: 10px 0;
    color: var(--muted);
    font-size: 12px;
    overflow-wrap: anywhere;
}

.small {
    color: var(--muted);
    font-size: 11px;
}

#gameScreen,
#resultScreen {
    display: none;
}

.stats {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
    margin: 8px 0;
}

.stat {
    padding: 9px 2px;
    background: #17243d;
    border: 1px solid #304665;
    border-radius: 9px;
    color: var(--muted);
    font-size: 10px;
}

.stat b {
    display: block;
    margin-top: 4px;
    color: var(--cyan);
    font-size: 18px;
}

.feverline {
    display: flex;
    justify-content: space-between;
    color: var(--muted);
    font-size: 10px;
    margin: 8px 0 5px;
}

.feverbar {
    height: 9px;
    background: #293a57;
    border-radius: 20px;
    overflow: hidden;
}

#feverFill {
    height: 100%;
    width: 0%;
    background: linear-gradient(
        90deg,
        var(--cyan),
        var(--purple),
        var(--pink)
    );
}

#judgement {
    height: 32px;
    margin: 8px;
    color: var(--cyan);
    font-size: 21px;
    font-weight: bold;
}

#field {
    position: relative;
    display: grid;
    grid-template-columns: repeat(4, 1fr);

    height: clamp(340px, 53svh, 500px);

    overflow: hidden;
    border: 2px solid var(--cyan);
    border-radius: 8px;
    background: #10182c;
}

.lane {
    position: relative;
    overflow: hidden;
    border-right: 1px solid #34445f;
}

.lane:last-child {
    border: 0;
}

.lane.flash {
    background: #55eaff38;
}

.note {
    position: absolute;
    top: 0;
    left: 11%;
    width: 78%;
    height: 18px;
    border-radius: 7px;
    box-shadow: 0 0 13px currentColor;
    z-index: 2;
}

.note.hold {
    left: 22%;
    width: 56%;
    border-bottom: 4px solid white;
}

.note-head {
    position: absolute;
    bottom: 0;
    left: 0;
    width: 100%;
    height: 7px;
    background: white;
}

#hitLine {
    position: absolute;
    left: 0;
    bottom: 80px;
    width: 100%;
    border-top: 3px solid white;
    z-index: 4;
}

#targets {
    position: absolute;
    bottom: 65px;
    left: 0;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    z-index: 5;
    pointer-events: none;
}

.target {
    height: 29px;
    margin: 0 11%;
    border: 2px solid white;
    border-radius: 7px;
    background: #ffffff16;
}

#effects {
    position: absolute;
    inset: 0;
    z-index: 8;
    pointer-events: none;
    overflow: hidden;
}

.effect {
    position: absolute;
    transform: translate(-50%, -50%);
    font-weight: bold;
    white-space: nowrap;
    animation: pop .55s ease-out forwards;
}

@keyframes pop {
    0% {
        opacity: 0;
        translate: 0 8px;
    }

    20% {
        opacity: 1;
    }

    100% {
        opacity: 0;
        translate: 0 -30px;
    }
}

.keys {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 7px;
    margin: 9px 0;
}

.key {
    height: 62px;
    border-radius: 10px;
    border: 1px solid #4c6483;
    background: #263854;
    color: white;
    font-size: 23px;
    font-weight: bold;
    touch-action: none;
}

.key.active {
    background: var(--cyan);
    color: #071321;
    box-shadow: 0 0 16px var(--cyan);
}

.controls {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
}

.controls .btn {
    margin: 0;
}

#resultScore {
    font-size: 48px;
    color: var(--cyan);
    font-weight: bold;
    margin: 16px 0 4px;
}

#rank {
    font-size: 30px;
    color: var(--yellow);
    font-weight: bold;
    margin: 16px 0;
}

.resultlines {
    color: var(--muted);
    font-size: 13px;
    line-height: 2;
}

body.fever #field {
    border-color: var(--purple);
    box-shadow: 0 0 24px #bd78ff88;
}

@media(max-width:370px) {
    .key {
        height: 55px;
    }
}

</style>

</head>

<body>

<div class="wrap">

<header>

    <h1>NEON BEAT</h1>

    <p class="sub">
        RHYTHM SYSTEM · MUSIC EDITION
    </p>

</header>

<audio id="audio" preload="auto"></audio>


<!-- ===================================
     음악 선택 화면
=================================== -->

<section id="menuScreen" class="panel">

    <h2>🎵 SELECT MUSIC</h2>

    <label class="label" for="songSelect">
        음악 선택
    </label>

    <select id="songSelect">

        <option value="phonk">
            GHOST KILLA · PHONK
        </option>

        <option value="metal">
            STRAWBERRY CANDY · METAL
        </option>

        <option value="spring">
            SPRING HAS ARRIVED · ORCHESTRAL
        </option>

    </select>

    <div class="songbox">

        <strong id="songTitle">
            GHOST KILLA
        </strong>

        <p id="songDesc">
            음악 설명
        </p>

    </div>

    <p id="loadStatus" class="status">
        음악을 불러오는 중...
    </p>

    <button
        id="previewBtn"
        class="btn secondary"
        disabled
    >
        ▶ 음악 미리 듣기
    </button>

    <label class="label" for="difficulty">
        난이도
    </label>

    <select id="difficulty">

        <option value="easy">
            EASY · 넓은 판정
        </option>

        <option value="normal" selected>
            NORMAL · 기본 판정
        </option>

        <option value="hard">
            HARD · 좁은 판정
        </option>

        <option value="expert">
            EXPERT · 정밀 판정
        </option>

    </select>

    <label class="label" for="playLength">
        플레이 구간
    </label>

    <select id="playLength">

        <option value="full" selected>
            곡 전체
        </option>

        <option value="30">
            30초 테스트
        </option>

        <option value="60">
            60초 테스트
        </option>

        <option value="90">
            90초 테스트
        </option>

    </select>

    <button id="startBtn" class="btn" disabled>
        GAME START ▶
    </button>

    <p class="small">
        PC: D / F / J / K 키
        <br>
        모바일: 아래 버튼 터치
    </p>

</section>


<!-- ===================================
     게임 화면
=================================== -->

<section id="gameScreen">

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
            <b id="multi">x1.00</b>
        </div>

        <div class="stat">
            TIME
            <b id="time">00:00</b>
        </div>

    </div>


    <div class="feverline">

        <span id="feverText">
            FEVER GAUGE
        </span>

        <span id="feverPct">
            0%
        </span>

    </div>

    <div class="feverbar">
        <div id="feverFill"></div>
    </div>


    <div id="judgement">
        READY!
    </div>


    <div id="field">

        <div class="lane"></div>
        <div class="lane"></div>
        <div class="lane"></div>
        <div class="lane"></div>

        <div id="hitLine"></div>

        <div id="targets">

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


    <div class="controls">

        <button id="pauseBtn" class="btn secondary">
            Ⅱ 일시정지
        </button>

        <button id="menuBtn" class="btn secondary">
            메뉴로
        </button>

    </div>

</section>


<!-- ===================================
     결과 화면
=================================== -->

<section id="resultScreen" class="panel">

    <h2>🏆 RESULT</h2>

    <div id="resultScore">
        0
    </div>

    <div class="small">
        FINAL SCORE
    </div>

    <div
        class="resultlines"
        id="resultDetails"
    ></div>

    <div id="rank">
        C RANK
    </div>

    <button id="retryBtn" class="btn">
        다시 플레이
    </button>

    <button
        id="resultMenuBtn"
        class="btn secondary"
    >
        곡 선택으로
    </button>

</section>

</div>


<script>

'use strict';


// ==========================================
// 7. 음악 데이터 연결
// ==========================================

const AUDIO_DATA = __AUDIO_JSON__;

const TRACKS = {

    phonk: {
        title: 'GHOST KILLA',
        genre: 'PHONK',
        bpm: 129,
        description: '강한 베이스와 빠른 비트'
    },

    metal: {
        title: 'STRAWBERRY CANDY',
        genre: 'POWERFUL METAL',
        bpm: 129,
        description: '강렬한 에너지의 메탈 음악'
    },

    spring: {
        title: 'SPRING HAS ARRIVED',
        genre: 'ORCHESTRAL',
        bpm: 136,
        description: '밝고 웅장한 오케스트라 음악'
    }

};


const $ = id => document.getElementById(id);

const audio = $('audio');

const lanes = [
    ...document.querySelectorAll('.lane')
];

const keyButtons = [
    ...document.querySelectorAll('.key')
];

const keyMap = {
    d: 0,
    f: 1,
    j: 2,
    k: 3
};

const laneColors = [
    '#ff548e',
    '#55eaff',
    '#bd78ff',
    '#ffe36b'
];

const SPEED = 390;

const HIT_BOTTOM = 80;

const JUDGEMENT = {

    easy: {
        perfect: .095,
        great: .17,
        good: .25
    },

    normal: {
        perfect: .065,
        great: .12,
        good: .19
    },

    hard: {
        perfect: .045,
        great: .09,
        good: .145
    },

    expert: {
        perfect: .032,
        great: .068,
        good: .11
    }

};


// ==========================================
// 8. 게임 변수
// ==========================================

let selectedId = 'phonk';

let currentObjectUrl = null;

let mode = 'menu';

let chart = [];

let activeNotes = [];

let spawnIndex = 0;

let animationId = 0;

let score = 0;

let combo = 0;

let maxCombo = 0;

let feverGauge = 0;

let feverUntil = 0;

let chordCount = 0;

let feverCount = 0;

let counts = {
    perfect: 0,
    great: 0,
    good: 0,
    miss: 0
};

let activeHolds = new Map();

let pressed = [
    new Set(),
    new Set(),
    new Set(),
    new Set()
];

let totalDuration = 0;


// ==========================================
// 9. 화면 전환
// ==========================================

function showScreen(name) {

    $('menuScreen').style.display =
        name === 'menu' ? 'block' : 'none';

    $('gameScreen').style.display =
        name === 'game' ? 'block' : 'none';

    $('resultScreen').style.display =
        name === 'result' ? 'block' : 'none';

}


function formatTime(value) {

    const n = Math.max(
        0,
        Math.floor(value)
    );

    return (
        String(Math.floor(n / 60)).padStart(2, '0')
        + ':'
        + String(n % 60).padStart(2, '0')
    );

}


function showMessage(text, color = '#55eaff') {

    $('judgement').textContent = text;

    $('judgement').style.color = color;

}


// ==========================================
// 10. 점수 표시
// ==========================================

function getMultiplier() {

    if (combo >= 100) return 1.5;
    if (combo >= 50) return 1.35;
    if (combo >= 25) return 1.2;
    if (combo >= 10) return 1.1;

    return 1;

}


function updateHud() {

    $('score').textContent =
        score.toLocaleString();

    $('combo').textContent = combo;

    $('multi').textContent =
        'x' + getMultiplier().toFixed(2);

    $('feverFill').style.width =
        feverGauge + '%';

    $('feverPct').textContent =
        Math.round(feverGauge) + '%';

    $('feverText').textContent =
        audio.currentTime < feverUntil
        ? '⚡ FEVER ACTIVE'
        : 'FEVER GAUGE';

    document.body.classList.toggle(
        'fever',
        audio.currentTime < feverUntil
    );

}


// ==========================================
// 11. 음악 파일 재생 준비
// ==========================================

function getAudioUrl(id) {

    const raw = atob(AUDIO_DATA[id]);

    const bytes = new Uint8Array(raw.length);

    for (let i = 0; i < raw.length; i++) {

        bytes[i] = raw.charCodeAt(i);

    }

    const blob = new Blob(
        [bytes],
        { type: 'audio/mpeg' }
    );

    return URL.createObjectURL(blob);

}


function selectSong() {

    if (
        mode === 'playing'
        || mode === 'paused'
    ) {
        return;
    }

    audio.pause();

    if (currentObjectUrl) {

        URL.revokeObjectURL(currentObjectUrl);

        currentObjectUrl = null;

    }

    selectedId = $('songSelect').value;

    const info = TRACKS[selectedId];

    $('songTitle').textContent =
        info.title;

    $('songDesc').textContent =
        info.description
        + ' · 초기 차트 기준 '
        + info.bpm
        + ' BPM';

    $('loadStatus').textContent =
        '음악 파일 준비 중...';

    $('startBtn').disabled = true;

    $('previewBtn').disabled = true;

    $('previewBtn').textContent =
        '▶ 음악 미리 듣기';

    try {

        currentObjectUrl =
            getAudioUrl(selectedId);

        audio.src = currentObjectUrl;

        audio.load();

    } catch (error) {

        $('loadStatus').textContent =
            '음악 데이터 오류: ' + error.message;

    }

}


// 음악 로드 성공

audio.addEventListener(
    'loadedmetadata',
    () => {

        $('loadStatus').textContent =
            '✓ 음악 로드 완료 · '
            + formatTime(audio.duration);

        $('startBtn').disabled = false;

        $('previewBtn').disabled = false;

    }
);


// 음악 로드 실패

audio.addEventListener(
    'error',
    () => {

        $('loadStatus').textContent =
            '음악 재생 오류: MP3 파일을 읽지 못했습니다.';

        $('startBtn').disabled = true;

        $('previewBtn').disabled = true;

    }
);


$('songSelect').addEventListener(
    'change',
    selectSong
);


// ==========================================
// 12. 음악 미리 듣기
// ==========================================

$('previewBtn').addEventListener(
    'click',
    async () => {

        if (mode !== 'menu') return;

        if (!audio.paused) {

            audio.pause();

            audio.currentTime = 0;

            $('previewBtn').textContent =
                '▶ 음악 미리 듣기';

            return;

        }

        try {

            audio.currentTime = 0;

            await audio.play();

            $('previewBtn').textContent =
                '■ 미리 듣기 중지';

        } catch (error) {

            $('loadStatus').textContent =
                '미리 듣기를 시작하지 못했습니다.';

        }

    }
);


audio.addEventListener(
    'ended',
    () => {

        if (mode === 'playing') {

            finishGame();

        }

        $('previewBtn').textContent =
            '▶ 음악 미리 듣기';

    }
);


// ==========================================
// 13. 노트 차트 생성
// ==========================================

function makeChart(duration, bpm, trackId) {

    const beat = 60 / bpm;

    const chart = [];

    const patterns = {

        phonk: [
            0,2,1,3,0,1,2,3,
            1,3,0,2,1,0,3,2
        ],

        metal: [
            0,1,2,3,2,0,3,1,
            0,2,1,3,2,1,0,3
        ],

        spring: [
            0,1,3,2,0,2,1,3,
            2,0,1,3,1,2,0,3
        ]

    };

    const pattern = patterns[trackId];

    let serial = 0;

    for (let beatNo = 0; ; beatNo++) {

        const time = 1.2 + beatNo * beat;

        if (time >= duration - 0.5) {
            break;
        }

        const lane =
            pattern[beatNo % pattern.length];

        const special = beatNo % 16;


        // 동시 노트

        if (special === 8) {

            const otherLane =
                (lane + 2) % 4;

            const group =
                'chord-' + serial++;

            chart.push({

                time,
                lane,
                type: 'tap',
                duration: 0,
                group,
                state: 'pending',
                el: null

            });

            chart.push({

                time,
                lane: otherLane,
                type: 'tap',
                duration: 0,
                group,
                state: 'pending',
                el: null

            });

        }


        // 롱노트

        else if (
            (special === 4 || special === 12)
            && time + beat * 1.5 < duration - 0.2
        ) {

            chart.push({

                time,
                lane,
                type: 'hold',
                duration: beat * 1.5,
                group: 'n-' + serial++,
                state: 'pending',
                el: null

            });

        }


        // 기본 노트

        else {

            chart.push({

                time,
                lane,
                type: 'tap',
                duration: 0,
                group: 'n-' + serial++,
                state: 'pending',
                el: null

            });

        }


        // 추가 리듬 노트

        if (
            beatNo % 8 === 6
            && time + beat * .5 < duration - .5
        ) {

            chart.push({

                time: time + beat * .5,

                lane: (lane + 1 + beatNo % 2) % 4,

                type: 'tap',

                duration: 0,

                group: 'n-' + serial++,

                state: 'pending',

                el: null

            });

        }

    }

    return chart.sort(
        (a,b) => a.time - b.time || a.lane - b.lane
    );

}


// ==========================================
// 14. 게임 초기화
// ==========================================

function clearField() {

    for (const lane of lanes) {

        lane.querySelectorAll('.note')
            .forEach(note => note.remove());

    }

    $('effects').innerHTML = '';

    activeNotes = [];

    activeHolds.clear();

    pressed.forEach(set => set.clear());

    keyButtons.forEach(
        button => button.classList.remove('active')
    );

}


async function startGame() {

    if (
        !audio.src
        || !Number.isFinite(audio.duration)
    ) {
        return;
    }

    stopLoop();

    clearField();

    const chosen = $('playLength').value;

    totalDuration =

        chosen === 'full'

        ? audio.duration

        : Math.min(
            Number(chosen),
            audio.duration
        );


    chart = makeChart(

        totalDuration,

        TRACKS[selectedId].bpm,

        selectedId

    );

    spawnIndex = 0;

    score = 0;

    combo = 0;

    maxCombo = 0;

    feverGauge = 0;

    feverUntil = 0;

    chordCount = 0;

    feverCount = 0;

    counts = {
        perfect: 0,
        great: 0,
        good: 0,
        miss: 0
    };

    mode = 'playing';

    showScreen('game');

    updateHud();

    $('time').textContent =
        formatTime(totalDuration);

    showMessage('READY!');

    audio.currentTime = 0;

    try {

        await audio.play();

        if (mode !== 'playing') {

            audio.pause();

            return;

        }

        gameLoop();

    } catch (error) {

        mode = 'menu';

        showScreen('menu');

        $('loadStatus').textContent =
            '음악 재생에 실패했습니다.';

    }

}


// ==========================================
// 15. 노트 생성 및 제거
// ==========================================

function createNote(note) {

    const element =
        document.createElement('div');

    element.className =
        'note' +
        (note.type === 'hold' ? ' hold' : '');

    element.style.color =
        laneColors[note.lane];

    element.style.background =
        laneColors[note.lane];

    if (note.type === 'hold') {

        const head =
            document.createElement('div');

        head.className = 'note-head';

        element.appendChild(head);

    }

    lanes[note.lane].appendChild(element);

    note.el = element;

    activeNotes.push(note);

}


function removeNote(note) {

    if (note.el) {

        note.el.remove();

    }

    activeNotes =
        activeNotes.filter(
            item => item !== note
        );

    if (
        activeHolds.get(note.lane) === note
    ) {

        activeHolds.delete(note.lane);

    }

}


// ==========================================
// 16. 타격 효과
// ==========================================

function hitEffect(lane, text, color) {

    const field = $('field');

    const effect =
        document.createElement('div');

    effect.className = 'effect';

    effect.textContent = text;

    effect.style.color = color;

    effect.style.left =
        ((lane + .5) * field.clientWidth / 4)
        + 'px';

    effect.style.top =
        (field.clientHeight - 105) + 'px';

    $('effects').appendChild(effect);

    setTimeout(
        () => effect.remove(),
        600
    );

    lanes[lane].classList.add('flash');

    setTimeout(
        () => lanes[lane].classList.remove('flash'),
        90
    );

}


// ==========================================
// 17. 노트 판정
// ==========================================

function getWindows() {

    return JUDGEMENT[$('difficulty').value];

}


function addJudgement(type) {

    counts[type]++;

    if (type === 'miss') {

        combo = 0;

        feverGauge = Math.max(
            0,
            feverGauge - 10
        );

        showMessage('MISS', '#ff547e');

    } else {

        combo++;

        maxCombo = Math.max(
            maxCombo,
            combo
        );

        const base = {
            perfect: 1000,
            great: 700,
            good: 400
        }[type];

        const fever =
            audio.currentTime < feverUntil ? 1.5 : 1;

        score += Math.round(

            base * getMultiplier() * fever
            + Math.min(combo, 50) * 2

        );

        if (audio.currentTime >= feverUntil) {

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

        showMessage(

            type.toUpperCase() + '!',

            type === 'perfect'
            ? '#55eaff'
            : '#bd78ff'

        );

    }


    // FEVER 활성화

    if (
        feverGauge >= 100
        && audio.currentTime >= feverUntil
    ) {

        feverGauge = 0;

        feverUntil =
            audio.currentTime + 10;

        feverCount++;

        showMessage(
            'FEVER START!',
            '#bd78ff'
        );

    }

    updateHud();

}


function judgeTap(note) {

    const delta = Math.abs(
        audio.currentTime - note.time
    );

    const windows = getWindows();

    if (delta > windows.good) {

        showMessage(
            note.time > audio.currentTime
            ? 'TOO EARLY'
            : 'TOO LATE',
            '#ffe36b'
        );

        return;

    }

    const type =

        delta <= windows.perfect

        ? 'perfect'

        : delta <= windows.great

        ? 'great'

        : 'good';


    note.state = 'hit';


    // 롱노트 시작

    if (note.type === 'hold') {

        note.state = 'holding';

        activeHolds.set(
            note.lane,
            note
        );

        note.startJudgement = type;

        showMessage(
            'HOLD!',
            '#bd78ff'
        );

        hitEffect(
            note.lane,
            'HOLD',
            '#bd78ff'
        );

    }


    // 일반 노트

    else {

        addJudgement(type);

        hitEffect(
            note.lane,
            type.toUpperCase(),
            type === 'perfect'
            ? '#55eaff'
            : '#bd78ff'
        );

        checkChord(note);

        removeNote(note);

    }

}


// ==========================================
// 18. 동시 노트 판정
// ==========================================

function checkChord(note) {

    if (!note.group.startsWith('chord-')) {
        return;
    }

    const members = chart.filter(
        item => item.group === note.group
    );

    const completed = members.every(
        item => item.state === 'hit'
    );

    if (completed) {

        const times = members.map(
            item => item.hitTime
        );

        if (
            Math.max(...times)
            - Math.min(...times)
            <= .12
        ) {

            chordCount++;

            score += 300;

            showMessage(
                'CHORD BONUS!',
                '#ffe36b'
            );

            updateHud();

        }

    }

}


// ==========================================
// 19. 레인 입력 처리
// ==========================================

function hitLane(lane) {

    if (mode !== 'playing') {
        return;
    }

    if (activeHolds.has(lane)) {
        return;
    }

    let candidate = null;

    let best = Infinity;


    for (const note of chart) {

        if (
            note.lane !== lane
            || note.state !== 'pending'
        ) {
            continue;
        }

        const delta = Math.abs(
            note.time - audio.currentTime
        );

        if (delta < best) {

            best = delta;

            candidate = note;

        }

    }


    if (!candidate) {

        showMessage(
            'NO NOTE',
            '#8494ae'
        );

        return;

    }


    if (best > getWindows().good) {

        showMessage(

            candidate.time > audio.currentTime
            ? 'TOO EARLY'
            : 'TOO LATE',

            '#ffe36b'

        );

        return;

    }


    candidate.hitTime =
        audio.currentTime;

    judgeTap(candidate);

}


// ==========================================
// 20. 롱노트 완료 및 실패
// ==========================================

function finishHold(note) {

    if (note.state !== 'holding') {
        return;
    }

    note.state = 'done';

    removeNote(note);

    addJudgement('perfect');

    hitEffect(
        note.lane,
        'HOLD COMPLETE',
        '#bd78ff'
    );

}


function breakHold(note) {

    if (
        note.state !== 'holding'
        && note.state !== 'pausedHold'
    ) {
        return;
    }

    note.state = 'broken';

    removeNote(note);

    addJudgement('miss');

    hitEffect(
        note.lane,
        'HOLD BREAK',
        '#ff547e'
    );

}


// ==========================================
// 21. 키보드 및 모바일 터치
// ==========================================

function inputDown(lane, source) {

    if (pressed[lane].has(source)) {
        return;
    }

    const wasEmpty =
        pressed[lane].size === 0;

    pressed[lane].add(source);

    keyButtons[lane].classList.add('active');

    if (
        !wasEmpty
        || mode !== 'playing'
    ) {
        return;
    }


    const hold = activeHolds.get(lane);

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

    if (pressed[lane].size === 0) {

        keyButtons[lane].classList.remove('active');

        const hold =
            activeHolds.get(lane);

        if (
            hold
            && hold.state === 'holding'
            && audio.currentTime
                < hold.time + hold.duration - .07
        ) {

            breakHold(hold);

        }

    }

}


// 모바일 멀티터치

keyButtons.forEach(button => {

    const lane =
        Number(button.dataset.lane);

    button.addEventListener(
        'pointerdown',
        event => {

            event.preventDefault();

            try {

                button.setPointerCapture(
                    event.pointerId
                );

            } catch (error) {}

            inputDown(
                lane,
                'p' + event.pointerId
            );

        }
    );


    const release = event => {

        inputUp(
            lane,
            'p' + event.pointerId
        );

    };

    button.addEventListener(
        'pointerup',
        release
    );

    button.addEventListener(
        'pointercancel',
        release
    );

    button.addEventListener(
        'lostpointercapture',
        release
    );

});


// PC 키보드

document.addEventListener(
    'keydown',
    event => {

        if (event.repeat) {
            return;
        }

        const lane =
            keyMap[event.key.toLowerCase()];

        if (lane === undefined) {
            return;
        }

        if (mode === 'playing') {

            event.preventDefault();

            inputDown(
                lane,
                'k' + lane
            );

        }

    }
);


document.addEventListener(
    'keyup',
    event => {

        const lane =
            keyMap[event.key.toLowerCase()];

        if (lane !== undefined) {

            inputUp(
                lane,
                'k' + lane
            );

        }

    }
);


// ==========================================
// 22. 게임 진행
// ==========================================

function renderFrame() {

    const now = audio.currentTime;

    const fieldHeight =
        $('field').clientHeight;

    const hitY =
        fieldHeight - HIT_BOTTOM;

    const travel =
        hitY / SPEED;


    // 다가오는 노트 생성

    while (

        spawnIndex < chart.length

        && chart[spawnIndex].time - now <= travel

    ) {

        const upcoming =
            chart[spawnIndex++];

        if (
            upcoming.time - now
            < -getWindows().good
        ) {

            upcoming.state = 'missed';

            addJudgement('miss');

        } else {

            createNote(upcoming);

        }

    }


    // 노트 이동 및 판정

    for (
        let i = activeNotes.length - 1;
        i >= 0;
        i--
    ) {

        const note = activeNotes[i];


        // 일시정지 후 HOLD 재입력 시간 초과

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

            removeNote(note);

            continue;

        }


        // HOLD 진행

        if (note.state === 'holding') {

            if (
                now >= note.time + note.duration
            ) {

                finishHold(note);

                continue;

            }

            const remaining =
                note.time + note.duration - now;

            const bodyHeight = Math.max(
                10,
                remaining * SPEED
            );

            const top =
                hitY - bodyHeight;

            note.el.style.height =
                bodyHeight + 'px';

            note.el.style.transform =
                `translate3d(0,${top}px,0)`;

        }


        // 일반 노트 및 대기 중 HOLD

        else {

            const y =
                hitY - (note.time - now) * SPEED;

            if (note.type === 'hold') {

                const height =
                    note.duration * SPEED;

                note.el.style.height =
                    height + 'px';

                note.el.style.transform =
                    `translate3d(0,${y-height}px,0)`;

            } else {

                note.el.style.transform =
                    `translate3d(0,${y-9}px,0)`;

            }

        }

    }


    $('time').textContent =
        formatTime(totalDuration - now);

    if (
        feverUntil > 0
        && now >= feverUntil
    ) {

        feverUntil = 0;

    }

    updateHud();

}


// ==========================================
// 23. 게임 루프
// ==========================================

function gameLoop() {

    if (mode !== 'playing') {
        return;
    }

    renderFrame();

    if (
        audio.ended
        || audio.currentTime >= totalDuration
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
// 24. 일시정지 및 재개
// ==========================================

function pauseGame() {

    if (mode === 'playing') {

        audio.pause();

        stopLoop();

        mode = 'paused';


        for (const hold of activeHolds.values()) {

            hold.state = 'pausedHold';

            hold.resumeDeadline = Infinity;

        }


        pressed.forEach(
            set => set.clear()
        );

        keyButtons.forEach(
            button => button.classList.remove('active')
        );

        $('pauseBtn').textContent =
            '▶ 계속하기';

        showMessage(
            'PAUSED',
            '#ffe36b'
        );

    }


    else if (mode === 'paused') {

        audio.play().then(() => {

            if (mode !== 'paused') {

                audio.pause();

                return;

            }

            mode = 'playing';

            for (const hold of activeHolds.values()) {

                hold.resumeDeadline =
                    audio.currentTime + .8;

            }

            $('pauseBtn').textContent =
                'Ⅱ 일시정지';

            gameLoop();

            showMessage('PLAY!');

        }).catch(() => {

            showMessage(
                '재생 오류',
                '#ff547e'
            );

        });

    }

}


// ==========================================
// 25. 결과 화면
// ==========================================

function finishGame() {

    if (mode !== 'playing') {
        return;
    }

    mode = 'result';

    audio.pause();

    stopLoop();


    // 미처 판정하지 못한 노트는 MISS 처리

    for (const note of chart) {

        if (
            note.state === 'pending'
            || note.state === 'holding'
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

    activeHolds.clear();


    const total = chart.length;

    const accuracy = total

        ? (
            (
                counts.perfect
                + counts.great * .7
                + counts.good * .4
            ) / total
        ) * 100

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

        + `동시 노트 성공: ${chordCount}<br>`

        + `FEVER 발동: ${feverCount}`;


    $('rank').textContent =

        accuracy >= 95

        ? 'S RANK 🏆'

        : accuracy >= 85

        ? 'A RANK'

        : accuracy >= 70

        ? 'B RANK'

        : 'C RANK';


    showScreen('result');

}


// ==========================================
// 26. 메뉴로 돌아가기
// ==========================================

function returnMenu() {

    stopLoop();

    audio.pause();

    clearField();

    mode = 'menu';

    document.body.classList.remove('fever');

    showScreen('menu');

    selectSong();

}


// ==========================================
// 27. 버튼 연결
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
    returnMenu
);

$('retryBtn').addEventListener(
    'click',
    startGame
);

$('resultMenuBtn').addEventListener(
    'click',
    returnMenu
);


// 처음 실행

selectSong();

</script>

</body>
</html>
'''


# =====================================================
# 28. Python 음악 데이터를 JavaScript에 전달
# =====================================================

game_html = HTML.replace(
    "__AUDIO_JSON__",
    json.dumps(audio_data)
)


# =====================================================
# 29. Streamlit 게임 화면 실행
# =====================================================

components.html(
    game_html,
    height=1450,
    scrolling=True
)
