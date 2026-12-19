"""Verified, reusable editorial photography for the ten December articles."""
from pathlib import Path
import json

EDITORIAL_PHOTOS = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
PHOTO_CAPTIONS = {
    'fa': 'عکس مرجع', 'tr': 'Temsili fotoğraf', 'ar': 'صورة مرجعية',
    'ru': 'Фото для иллюстрации', 'zh': '参考照片', 'it': 'Foto di riferimento',
    'de': 'Beispielfoto',
}
