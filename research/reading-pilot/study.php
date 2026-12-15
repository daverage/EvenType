<?php
declare(strict_types=1);

const PROTOCOL = 'eventype-reading-pilot-v2';
const PASSAGE_SHA256 = '4061b6a0acbae1d44797803eccb62b4b67848a0c0522683e2343f20bfc65589e';
const STUDY_FONTS = [
    'inter' => 'Inter-Regular.ttf',
    'sans' => 'EvenTypeSans-1.2.0-Regular.woff2',
    'focus' => 'EvenTypeFocus-1.2.0-Regular.woff2',
    'steady' => 'EvenTypeSteady-1.2.0-Regular.woff2',
];

function respond(int $status, array $payload): void {
    http_response_code($status);
    echo json_encode($payload, JSON_THROW_ON_ERROR);
    exit;
}

function requireValue(bool $ok): void {
    if (!$ok) {
        throw new InvalidArgumentException('Invalid study submission.');
    }
}

function isStudyList($value): bool {
    if (!is_array($value)) {
        return false;
    }
    $index = 0;
    foreach ($value as $key => $_) {
        if ($key !== $index++) {
            return false;
        }
    }
    return true;
}

function schedule(int $slot): array {
    $orderShift = intdiv($slot - 1, 4);
    $passageShift = ($slot - 1) % 4;
    $schedule = [];
    foreach ([0, 1, 3, 2] as $offset) {
        $condition = ($offset + $orderShift) % 4;
        $schedule[] = [
            'condition' => $condition,
            'passage' => ($condition + $passageShift) % 4,
        ];
    }
    return $schedule;
}

function studyStore(callable $operation): array {
    $configuredDirectory = getenv('EVENTYPE_PILOT_DATA_DIR');
    $directory = $configuredDirectory ? realpath($configuredDirectory) : false;
    $root = realpath($_SERVER['DOCUMENT_ROOT'] ?? '');
    if ($directory === false || $root === false || !is_dir($directory) || $directory === $root
        || strpos($directory, rtrim($root, DIRECTORY_SEPARATOR) . DIRECTORY_SEPARATOR) === 0
        || strpos(__DIR__, rtrim($directory, DIRECTORY_SEPARATOR) . DIRECTORY_SEPARATOR) === 0
        || $directory === __DIR__) {
        throw new RuntimeException('Configure a dedicated study data directory outside the document root.');
    }

    $lock = fopen($directory . '/study.lock', 'c');
    if ($lock === false || !flock($lock, LOCK_EX)) {
        throw new RuntimeException('Cannot lock the study data.');
    }
    $path = $directory . '/results.json';
    try {
        $state = is_file($path)
            ? json_decode(file_get_contents($path), true, 512, JSON_THROW_ON_ERROR)
            : ['protocol' => PROTOCOL, 'remainingSlots' => [], 'sessions' => []];
        if (($state['protocol'] ?? null) !== PROTOCOL) {
            throw new RuntimeException('Unexpected study data format.');
        }
        $result = $operation($state);
        $json = json_encode($state, JSON_THROW_ON_ERROR | JSON_PRETTY_PRINT) . "\n";
        $temp = tempnam($directory, '.study-');
        if ($temp === false) {
            throw new RuntimeException('Cannot prepare study data.');
        }
        try {
            if (file_put_contents($temp, $json) !== strlen($json) || !rename($temp, $path)) {
                throw new RuntimeException('Cannot save study data.');
            }
        } finally {
            if (is_file($temp)) {
                unlink($temp);
            }
        }
        return $result;
    } finally {
        fclose($lock);
    }
}

function validateTrials($submitted, int $slot): array {
    requireValue(isStudyList($submitted) && count($submitted) === 4);
    $bankBytes = file_get_contents(__DIR__ . '/passages.json');
    if ($bankBytes === false || hash('sha256', $bankBytes) !== PASSAGE_SHA256) {
        throw new RuntimeException('Study passage bank changed.');
    }
    $bank = json_decode($bankBytes, true, 512, JSON_THROW_ON_ERROR);
    $fonts = array_keys(STUDY_FONTS);
    $trials = [];
    foreach (schedule($slot) as $index => $planned) {
        $trial = $submitted[$index];
        requireValue(is_array($trial));
        $passage = $bank[$planned['passage']];
        $font = $fonts[$planned['condition']];
        requireValue(($trial['position'] ?? null) === $index + 1
            && ($trial['condition'] ?? null) === $font
            && ($trial['passage'] ?? null) === $passage['id']);

        $hash = hash_file('sha256', __DIR__ . '/' . STUDY_FONTS[$font]);
        requireValue($hash !== false && ($trial['fontSha256'] ?? null) === $hash);
        $ms = $trial['readingMs'] ?? null;
        $comfort = $trial['comfort'] ?? null;
        $effort = $trial['effort'] ?? null;
        requireValue((is_int($ms) || is_float($ms)) && is_finite($ms) && $ms > 0
            && is_int($comfort) && $comfort >= 1 && $comfort <= 5
            && is_int($effort) && $effort >= 1 && $effort <= 5);

        $interruptions = $trial['interruptions'] ?? null;
        requireValue(isStudyList($interruptions) && count($interruptions) <= 3);
        foreach ($interruptions as $flag) {
            requireValue(in_array($flag, ['hidden', 'blur', 'resize'], true));
        }

        $viewport = $trial['viewport'] ?? null;
        requireValue(is_array($viewport));
        $width = $viewport['width'] ?? null;
        $height = $viewport['height'] ?? null;
        $ratio = $viewport['pixelRatio'] ?? null;
        requireValue(is_int($width) && $width > 0 && is_int($height) && $height > 0
            && (is_int($ratio) || is_float($ratio)) && is_finite($ratio) && $ratio > 0);

        $selections = $trial['selections'] ?? null;
        requireValue(isStudyList($selections)
            && count($selections) === count($passage['questions']));
        $responses = [];
        foreach ($passage['questions'] as $questionIndex => $question) {
            $selected = $selections[$questionIndex];
            requireValue(is_int($selected) && $selected >= -1 && $selected < count($question['choices']));
            $responses[] = ['selected' => $selected, 'correct' => $selected === $question['a']];
        }

        $trials[] = [
            'position' => $index + 1,
            'condition' => $font,
            'fontSha256' => $hash,
            'passage' => $passage['id'],
            'words' => count(preg_split('/\s+/u', trim($passage['text']))),
            'readingMs' => $ms,
            'responses' => $responses,
            'comfort' => $comfort,
            'effort' => $effort,
            'interruptions' => array_values(array_unique($interruptions)),
            'viewport' => ['width' => $width, 'height' => $height, 'pixelRatio' => $ratio],
        ];
    }
    return $trials;
}

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    respond(405, ['error' => 'Use POST.']);
}
if (strtolower(trim(explode(';', $_SERVER['CONTENT_TYPE'] ?? '')[0])) !== 'application/json') {
    respond(415, ['error' => 'Send JSON.']);
}

try {
    $bytes = file_get_contents('php://input', false, null, 0, 16385);
    requireValue(is_string($bytes) && strlen($bytes) <= 16384);
    $request = json_decode($bytes, true, 32, JSON_THROW_ON_ERROR);
    requireValue(is_array($request) && in_array($request['action'] ?? null, ['start', 'save'], true));

    session_name('EvenTypePilot');
    if (!session_start([
        'use_strict_mode' => true,
        'use_only_cookies' => true,
        'cookie_httponly' => true,
        'cookie_samesite' => 'Lax',
        'cookie_secure' => !empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off',
    ])) {
        throw new RuntimeException('Unable to start the study session.');
    }

    if ($request['action'] === 'start') {
        // Store the ID first so a retry can find the same assignment after a lost response.
        $id = $_SESSION[PROTOCOL] ??= bin2hex(random_bytes(16));
        session_write_close();
        $result = studyStore(function (array &$state) use ($id): array {
            if (!isset($state['sessions'][$id])) {
                if (!$state['remainingSlots']) {
                    $state['remainingSlots'] = range(1, 16);
                    for ($i = 15; $i > 0; $i--) {
                        $j = random_int(0, $i);
                        [$state['remainingSlots'][$i], $state['remainingSlots'][$j]] =
                            [$state['remainingSlots'][$j], $state['remainingSlots'][$i]];
                    }
                }
                $state['sessions'][$id] = ['assignment' => array_pop($state['remainingSlots'])];
            }
            $record = $state['sessions'][$id];
            return [
                'assignment' => $record['assignment'],
                'schedule' => schedule($record['assignment']),
                'completed' => isset($record['trials']),
            ];
        });
        respond(200, $result);
    }

    $id = $_SESSION[PROTOCOL] ?? null;
    session_write_close();
    if ($id === null) {
        respond(409, ['error' => 'This browser session has expired.']);
    }
    $result = studyStore(function (array &$state) use ($id, $request): array {
        if (!isset($state['sessions'][$id])) {
            return ['saved' => false];
        }
        $record =& $state['sessions'][$id];
        if (!isset($record['trials'])) {
            $record['trials'] = validateTrials($request['trials'] ?? null, $record['assignment']);
            $record['passageSetSha256'] = PASSAGE_SHA256;
            $record['display'] = ['fontSizeCssPx' => 20, 'lineHeight' => 1.6, 'widthCssPx' => 600];
            $record['completedAtUtc'] = gmdate(DATE_ATOM);
        }
        return ['saved' => true];
    });
    respond($result['saved'] ? 200 : 409, $result);
} catch (InvalidArgumentException | JsonException $error) {
    respond(400, ['error' => 'Invalid study request.']);
} catch (Throwable $error) {
    error_log('EvenType reading pilot: ' . $error->getMessage());
    respond(503, ['error' => 'Study storage is unavailable.']);
}
