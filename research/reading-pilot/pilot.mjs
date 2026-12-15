const PASSAGE_SHA256 = '4061b6a0acbae1d44797803eccb62b4b67848a0c0522683e2343f20bfc65589e';
const FONTS = [
    { id: 'inter', path: './Inter-Regular.ttf', sha256: '40d692fce188e4471e2b3cba937be967878f631ad3ebbbdcd587687c7ebe0c82' },
    { id: 'sans', path: './EvenTypeSans-1.2.0-Regular.woff2', sha256: 'c8d0fccf11f1761f802ffd9b7ecfd6a36f8c6f2e7b2ac80e8c2ca38d5f016b8c' },
    { id: 'focus', path: './EvenTypeFocus-1.2.0-Regular.woff2', sha256: '132aab5fa8fd31352d8958be3d00716b725f7f0ea1fe166e618603ccb0b3b799' },
    { id: 'steady', path: './EvenTypeSteady-1.2.0-Regular.woff2', sha256: '1ccf8d2469fe7eb411bdfb564fe5558fb2b5a6668870cfcbbbb6bbb5fdebc68f' },
];
async function studyRequest(action, payload = {}) {
    const response = await fetch(new URL('./study.php', import.meta.url), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action, ...payload }),
    });
    if (!response.ok) throw new Error(`Study request failed: ${response.status}`);
    return response.json();
}

async function fetchBytes(path) {
    const response = await fetch(new URL(path, import.meta.url));
    if (!response.ok) throw new Error(`Unable to load ${path}`);
    return response.arrayBuffer();
}

async function digest(bytes) {
    const hash = await crypto.subtle.digest('SHA-256', bytes);
    return [...new Uint8Array(hash)].map(byte => byte.toString(16).padStart(2, '0')).join('');
}

async function loadFont(font) {
    const bytes = await fetchBytes(font.path);
    if (await digest(bytes) !== font.sha256) throw new Error(`Font hash mismatch: ${font.id}`);
    return new FontFace(`pilot-${font.id}`, bytes).load();
}

const byId = id => document.getElementById(id);
const setup = byId('setup');
const task = byId('task');
const heading = byId('heading');
const read = byId('read');
const reading = byId('reading');
const passage = byId('passage');
const finish = byId('finish');
const answers = byId('answers');
const complete = byId('complete');
const status = byId('status');
const saveMessage = byId('save-message');
const retrySave = byId('retry-save');

let slot;
let results;
let trials;
let trialIndex;
let startedAt = null;
let interruptions;
let readingMs;
let readingViewport;

function showTrial() {
    heading.textContent = trialIndex === 0 ? 'Practice' : `Passage ${trialIndex} of ${FONTS.length}`;
    answers.hidden = true;
    read.hidden = false;
    read.disabled = false;
    heading.focus();
}

setup.addEventListener('submit', async event => {
    event.preventDefault();
    if (!setup.reportValidity()) return;
    if (window.innerWidth < 680) {
        status.textContent = 'The reading area needs a wider browser window.';
        return;
    }
    const start = setup.querySelector('button');
    start.disabled = true;
    status.textContent = 'Checking study files…';

    try {
        const bytes = await fetchBytes('./passages.json');
        if (await digest(bytes) !== PASSAGE_SHA256) throw new Error('Passage hash mismatch');
        const passages = JSON.parse(new TextDecoder().decode(bytes));
        const faces = await Promise.all(FONTS.map(loadFont));
        for (const face of faces) document.fonts.add(face);
        status.textContent = 'Starting the study…';
        const assignment = await studyRequest('start');
        setup.hidden = true;
        status.textContent = '';
        if (assignment.completed) {
            showComplete('This browser session has already submitted its responses.');
            return;
        }
        slot = assignment.assignment;
        const measured = assignment.schedule.map(({ condition, passage }) => ({
            font: FONTS[condition],
            stimulus: passages[passage],
        }));
        trials = [{ font: FONTS[0], stimulus: passages[FONTS.length] }, ...measured];
        results = [];
        trialIndex = 0;
        setup.hidden = true;
        task.hidden = false;
        status.textContent = '';
        showTrial();
    } catch (error) {
        setup.hidden = false;
        status.textContent = 'The study could not start. Please retry.';
        console.error(error);
        start.disabled = false;
    }
});

read.addEventListener('click', () => {
    if (window.innerWidth < 680) {
        status.textContent = 'Widen the browser window before starting the passage.';
        return;
    }
    status.textContent = '';
    read.disabled = true;
    const { font, stimulus } = trials[trialIndex];
    passage.textContent = stimulus.text;
    passage.style.fontFamily = `pilot-${font.id}`;
    interruptions = new Set();
    requestAnimationFrame(() => {
        if (document.hidden || !document.hasFocus()) {
            status.textContent = 'Return to this window before showing the passage.';
            read.disabled = false;
            return;
        }
        read.hidden = true;
        reading.hidden = false;
        finish.disabled = false;
        readingViewport = { width: innerWidth, height: innerHeight, pixelRatio: devicePixelRatio };
        startedAt = performance.now();
        passage.focus({ preventScroll: true });
    });
});

function markInterruption(reason) {
    if (startedAt !== null) interruptions.add(reason);
}

document.addEventListener('visibilitychange', () => {
    if (document.hidden) markInterruption('hidden');
});
window.addEventListener('blur', () => markInterruption('blur'));
window.addEventListener('resize', () => markInterruption('resize'));

finish.addEventListener('click', () => {
    readingMs = performance.now() - startedAt;
    startedAt = null;
    finish.disabled = true;
    reading.hidden = true;
    passage.textContent = '';
    showQuestions();
});

function showQuestions() {
    const { stimulus } = trials[trialIndex];
    answers.replaceChildren();
    stimulus.questions.forEach((question, index) => {
        const group = document.createElement('fieldset');
        const title = document.createElement('legend');
        title.textContent = question.q;
        group.append(title);

        const rotation = (slot - 1 + index + trialIndex) % question.choices.length;
        const options = question.choices.map((_, offset) => (offset + rotation) % question.choices.length);
        for (const option of [...options, -1]) {
            const label = document.createElement('label');
            const input = document.createElement('input');
            input.type = 'radio';
            input.name = `question-${index}`;
            input.value = option;
            input.required = true;
            label.append(input, option === -1 ? ' Unsure' : ` ${question.choices[option]}`);
            group.append(label);
        }
        answers.append(group);
    });
    answers.append(byId('ratings').content.cloneNode(true));
    const next = document.createElement('button');
    next.className = 'ey-btn';
    next.textContent = trialIndex === trials.length - 1 ? 'Complete pilot' : 'Next passage';
    answers.append(next);
    answers.hidden = false;
    answers.querySelector('input').focus();
}

answers.addEventListener('submit', event => {
    event.preventDefault();
    const { font, stimulus } = trials[trialIndex];
    const data = new FormData(answers);
    if (trialIndex > 0) {
        const selections = stimulus.questions.map((_, index) => Number(data.get(`question-${index}`)));
        results.push({
            position: trialIndex,
            condition: font.id,
            fontSha256: font.sha256,
            passage: stimulus.id,
            readingMs,
            selections,
            comfort: Number(data.get('comfort')),
            effort: Number(data.get('effort')),
            interruptions: [...interruptions],
            viewport: readingViewport,
        });
    }
    trialIndex++;
    if (trialIndex < trials.length) {
        showTrial();
    } else {
        showComplete('Saving your responses…');
        saveResults();
    }
});

function showComplete(message) {
    task.hidden = true;
    complete.hidden = false;
    saveMessage.textContent = message;
    complete.querySelector('h2').focus();
}

async function saveResults() {
    retrySave.hidden = true;
    saveMessage.textContent = 'Saving your responses…';
    try {
        const result = await studyRequest('save', { trials: results });
        if (!result.saved) throw new Error('Study server did not confirm the save.');
        saveMessage.textContent = 'Your responses have been saved. Thank you.';
    } catch (error) {
        saveMessage.textContent = 'Your responses could not be saved. Keep this tab open and try again.';
        retrySave.hidden = false;
        retrySave.focus();
        console.error(error);
    }
}

retrySave.addEventListener('click', saveResults);
