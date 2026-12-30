"""Offline, reproducible poem-to-melody synthesis using only Python's standard library.
No model, network, speech synthesis, or historical makam claim.
"""
import hashlib
import math
import random
import struct
import wave
from pathlib import Path
from .analysis import scan

SAMPLE_RATE = 22050
SCALE = (0, 2, 3, 5, 7, 8, 10, 12, 14, 15)  # equal-tempered natural minor


def compose_plan(text: str, bpm: int = 84, timbre: str = 'strings'):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not 1 <= len(lines) <= 12:
        raise ValueError('Müzik için 1–12 dolu dize girin.')
    if not 60 <= bpm <= 120:
        raise ValueError('Tempo 60–120 arasında olmalı.')
    if timbre not in ('strings', 'flute'):
        raise ValueError('Geçerli bir ses rengi seçin.')
    scans = [scan(line) for line in lines]
    if any(not line['count'] for line in scans):
        raise ValueError('Her dizede en az bir Türkçe ünlü olmalı.')
    # Hash text + settings so the same request always yields the same musical sketch.
    seed = hashlib.sha256((text.strip() + f'|{bpm}|{timbre}|v1').encode()).hexdigest()
    rng = random.Random(seed)
    beat = 60 / bpm
    notes = []
    cursor = 0.0
    index = 3
    for li, line in enumerate(scans):
        phrase = []
        for si, syllable in enumerate(line['syllables']):
            last = si == line['count'] - 1
            long = syllable['value'] == '-' or last
            duration = beat * (1.0 if long else .5)
            if last:
                index = 0 if li == len(scans) - 1 else 4
            else:
                index = max(1, min(8, index + rng.choice((-2, -1, 0, 1, 2))))
            midi = 62 + SCALE[index]  # D natural minor, equal temperament
            note = {'line': li + 1, 'syllable': syllable['text'], 'length': 'long' if long else 'short',
                    'start': round(cursor, 4), 'duration': round(duration, 4), 'midi': midi,
                    'frequency': round(440 * 2 ** ((midi - 69) / 12), 4)}
            notes.append(note)
            phrase.append(note)
            cursor += duration
        cursor += beat * .75  # audible breath between lines
    duration = round(cursor + .35, 3)
    if duration > 90:
        raise ValueError('Bu metin seçilen tempoda 90 saniyeyi aşıyor. Daha az dize seçin veya tempoyu artırın.')
    return {'id': seed[:32], 'bpm': bpm, 'timbre': timbre, 'duration_seconds': duration,
            'syllable_count': len(notes), 'line_count': len(lines), 'notes': notes,
            'method': 'Kurallı, çevrimdışı enstrümantal melodi; AI veya vokal üretimi değildir.',
            'mapping': 'Her yazı hecesi bir nota: kısa hece yarım vuruş, uzun hece bir vuruş. Dize sonu uzun ve ardından nefes aralığı. Nota yönü metinden türetilen sabit tohumla seçilir.',
            'limitations': 'Hece uzunlukları yazımdan tahmin edilir; doğrulanmış aruz, makam, usul veya anlam-duygu çözümlemesi değildir. Eşit aralıklı doğal minör dizi ve sentetik sesler kullanılır.'}


def render_wav(plan, destination: Path):
    # Notes are monophonic; each slot has a short release and a breath gap.
    frame_count = int(plan['duration_seconds'] * SAMPLE_RATE)
    pcm = bytearray(frame_count * 2)
    for note in plan['notes']:
        start = round(note['start'] * SAMPLE_RATE)
        count = min(int(note['duration'] * .94 * SAMPLE_RATE), frame_count - start)
        freq = note['frequency']
        for i in range(count):
            t = i / SAMPLE_RATE
            release = min(1.0, (count - i) / (SAMPLE_RATE * .045))
            phase = 2 * math.pi * freq * t
            if plan['timbre'] == 'strings':
                envelope = min(1, t / .008) * math.exp(-3 * t / max(note['duration'], .1)) * release
                value = (math.sin(phase) + .35 * math.sin(2 * phase) + .14 * math.sin(3 * phase)) / 1.49
            else:
                envelope = min(1, t / .055) * release
                value = (math.sin(phase + .015 * math.sin(2 * math.pi * 5 * t)) + .09 * math.sin(2 * phase)) / 1.09
            struct.pack_into('<h', pcm, (start + i) * 2, round(16000 * value * envelope))
    temporary = destination.with_suffix('.tmp')
    try:
        with wave.open(str(temporary), 'wb') as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(SAMPLE_RATE)
            output.writeframes(pcm)
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
