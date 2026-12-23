"""Audio-only format selection for ZMRD|HAUS Connect; no credentials in plugin URLs."""
from urllib.parse import urlsplit
import re


def select_audio(data, *, mp4_only=False):
    if not isinstance(data, dict):
        return None
    candidates = []
    for row in data.get('adaptiveFormats') or []:
        if not isinstance(row, dict):
            continue
        mime = str(row.get('type') or row.get('mimeType') or '').split(';', 1)[0].lower()
        url = row.get('url')
        if mime not in ('audio/mp4', 'audio/webm') or (mp4_only and mime != 'audio/mp4') or not isinstance(url, str):
            continue
        p = urlsplit(url)
        # Only the existing authenticated loopback ResourceProxy is allowed.
        if p.scheme != 'http' or p.hostname != '127.0.0.1' or p.username or p.password or not re.fullmatch(r'/[a-f0-9]{48}/[a-f0-9]{64}', p.path):
            continue
        try:
            rate = int(row.get('bitrate') or 0)
        except (ValueError, TypeError):
            rate = 0
        track = row.get('audioTrack')
        default = track.get('audioIsDefault', True) if isinstance(track, dict) else True
        candidates.append(((bool(default), mime == 'audio/mp4', rate), url, mime))
    if not candidates:
        return None
    _, url, mime = max(candidates, key=lambda x: x[0])
    return {'url': url, 'mime': mime, 'title': str(data.get('title') or ''),
            'artist': str(data.get('author') or ''), 'duration': data.get('lengthSeconds') or 0}
