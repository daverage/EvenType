'use strict';

const byId = id => document.getElementById(id);
const editor = byId('styles');
const status = byId('status');
const sample = byId('sample');
const file = byId('profile-file');
const pairMode = document.body.dataset.mode === 'pair';
const original = pairMode ? 0 : 22;
const minimum = pairMode ? -128 : 0;
const maximum = pairMode ? 0 : 30;
const defaultProfile = pairMode
    ? { Regular: -64, Italic: 0, Bold: 0, BoldItalic: 0 }
    : { Regular: 16, Italic: 18, Bold: 16, BoldItalic: 18 };
const controls = new Map();
const protocol = pairMode ? 'eventype-steady-wa-v1' : 'eventype-steady-spacing-v1';
const fileLabel = pairMode ? 'wa-kerning' : 'spacing';

function tableChecksum(view, offset, length) {
    let checksum = 0;
    for (let index = 0; index < length; index += 4) {
        let word = 0;
        for (let byte = 0; byte < 4; byte++) {
            word <<= 8;
            if (index + byte < length) word |= view.getUint8(offset + index + byte);
        }
        checksum = (checksum + word) >>> 0;
    }
    return checksum;
}

function interpolate(from, to, proportion) {
    return Math.round(from + (to - from) * proportion);
}

function createFont(source, factor) {
    const base = pairMode && factor === original ? source.originalTtf : source.ttf;
    const bytes = Uint8Array.from(atob(base), character => character.charCodeAt(0));
    if (factor === original) return bytes;
    const view = new DataView(bytes.buffer);
    const tables = {};
    for (let index = 0; index < view.getUint16(4); index++) {
        const entry = 12 + index * 16;
        const tag = String.fromCharCode(...bytes.subarray(entry, entry + 4));
        tables[tag] = { entry, offset: view.getUint32(entry + 8), length: view.getUint32(entry + 12) };
    }

    if (pairMode) {
        const { head, GPOS } = tables;
        view.setInt16(GPOS.offset + source.pairOffset, factor);
        updateChecksums(view, head, [GPOS]);
        return bytes;
    }

    const { head, hhea, hmtx, 'OS/2': os2 } = tables;
    const advanceCount = view.getUint16(hhea.offset + 34);
    let maxAdvance = 0;
    let minRightBearing = Infinity;
    let totalAdvance = 0;
    let nonzero = 0;
    let repeatedAdvance;
    for (let index = 0; index < source.widths16.length; index++) {
        const metric = hmtx.offset + Math.min(index, advanceCount - 1) * 4;
        const released = index < advanceCount ? view.getUint16(metric) : repeatedAdvance;
        if (index === advanceCount - 1) repeatedAdvance = released;
        const narrower = source.widths16[index];
        const midpoint = source.widths18?.[index];
        let advance = interpolate(narrower, released, (factor - 16) / 6);
        if (midpoint !== undefined && factor >= 16 && factor <= 22) {
            advance = factor <= 18
                ? interpolate(narrower, midpoint, (factor - 16) / 2)
                : interpolate(midpoint, released, (factor - 18) / 4);
        }
        advance = released === 0 ? 0 : Math.max(1, advance);
        if (index < advanceCount) {
            view.setUint16(metric, advance);
        } else if (view.getUint16(metric) !== advance) {
            throw new Error('Shared horizontal metrics cannot represent this spacing.');
        }
        maxAdvance = Math.max(maxAdvance, advance);
        if (source.extents[index] !== null) {
            minRightBearing = Math.min(minRightBearing, advance - source.extents[index]);
        }
        if (advance > 0) {
            totalAdvance += advance;
            nonzero++;
        }
    }

    view.setUint16(hhea.offset + 10, maxAdvance);
    view.setInt16(hhea.offset + 14, minRightBearing);
    view.setInt16(os2.offset + 2, Math.round(totalAdvance / nonzero));
    updateChecksums(view, head, [hhea, hmtx, os2]);
    return bytes;
}

function updateChecksums(view, head, modifiedTables) {
    view.setUint32(head.offset + 8, 0);
    for (const table of [head, ...modifiedTables]) {
        view.setUint32(table.entry + 4, tableChecksum(view, table.offset, table.length));
    }
    view.setUint32(head.offset + 8, (0xB1B0AFBA - tableChecksum(view, 0, view.byteLength)) >>> 0);
}

function save(data, filename, type) {
    const url = URL.createObjectURL(new Blob([data], { type }));
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
}

async function render(style, control) {
    const request = ++control.request;
    const factor = Number(control.slider.value);
    control.output.value = pairMode ? factor + ' units' : factor.toFixed(1) + '%';
    control.download.disabled = true;
    try {
        const bytes = createFont(steadySources[style], factor);
        const face = await new FontFace('SteadyPreview-' + style, bytes).load();
        if (control.request !== request) return;
        if (control.face) document.fonts.delete(control.face);
        document.fonts.add(face);
        control.face = face;
        control.bytes = bytes;
        control.samples.style.fontFamily = face.family;
        control.download.disabled = false;
    } catch (error) {
        if (control.request === request) status.textContent = style + ' preview failed: ' + error.message;
    }
}

for (const [style, initialValue] of Object.entries(defaultProfile)) {
    const card = byId('style-template').content.firstElementChild.cloneNode(true);
    const slider = card.querySelector('input');
    const label = card.querySelector('label');
    const download = card.querySelector('button');
    const control = {
        slider, download, output: card.querySelector('output'),
        samples: card.querySelector('.font-samples'), request: 0,
    };
    const title = style.replace('BoldItalic', 'Bold Italic');
    card.querySelector('h2').textContent = title;
    slider.id = 'spacing-' + style;
    label.htmlFor = slider.id;
    slider.setAttribute('aria-label', title + (pairMode ? ' wa adjustment' : ' letter spacing'));
    control.output.htmlFor = slider.id;
    slider.value = initialValue;
    control.samples.querySelector('.specimen').textContent = sample.value;
    slider.addEventListener('input', () => render(style, control));
    download.addEventListener('click', () => {
        save(control.bytes, 'EvenTypeSteady-' + style + '-' + fileLabel + '-' + slider.value + '.ttf', 'font/ttf');
    });
    controls.set(style, control);
    editor.append(card);
    render(style, control);
}

sample.addEventListener('input', () => {
    for (const { samples } of controls.values()) {
        samples.querySelector('.specimen').textContent = sample.value || sample.defaultValue;
    }
});

function applyProfile(values) {
    for (const [style, control] of controls) {
        control.slider.value = values[style];
        render(style, control);
    }
}

byId('save-profile').addEventListener('click', () => {
    const values = Object.fromEntries([...controls].map(([style, control]) => [style, Number(control.slider.value)]));
    save(JSON.stringify({ protocol, values }, null, 2) + '\n', 'eventype-steady-' + fileLabel + '.json', 'application/json');
});

byId('load-profile').addEventListener('click', () => file.click());
file.addEventListener('change', async () => {
    if (!file.files.length) return;
    try {
        const { protocol: format, values } = JSON.parse(await file.files[0].text());
        if (format !== protocol || !values || ![...controls.keys()].every(style => {
            const value = values[style];
            return typeof value === 'number' && value >= minimum && value <= maximum
                && Number.isInteger(pairMode ? value : value * 10);
        })) throw new Error('Choose a settings file for this Steady editor.');
        applyProfile(values);
        status.textContent = 'Settings loaded.';
    } catch (error) {
        status.textContent = error.message;
    } finally {
        file.value = '';
    }
});

byId('reset').addEventListener('click', () => {
    applyProfile(Object.fromEntries([...controls.keys()].map(style => [style, original])));
    status.textContent = 'Restored 1.2.0 spacing.';
});
