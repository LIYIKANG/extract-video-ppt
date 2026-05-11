import cv2
import os
import urllib.request

MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')

MODELS = {
    'edsr': {
        'filename': 'EDSR_x4.pb',
        'url': 'https://github.com/Saafke/EDSR_Tensorflow/raw/master/models/EDSR_x4.pb',
        'scale': 4,
    },
    'lapsrn': {
        'filename': 'LapSRN_x4.pb',
        'url': 'https://github.com/fannymonori/TF-LapSRN/raw/master/export/LapSRN_x4.pb',
        'scale': 4,
    },
    'espcn': {
        'filename': 'ESPCN_x4.pb',
        'url': 'https://github.com/fannymonori/TF-ESPCN/raw/master/export/ESPCN_x4.pb',
        'scale': 4,
    },
}

def _progress_hook(count, block_size, total_size):
    if total_size > 0:
        pct = min(int(count * block_size * 100 / total_size), 100)
        print(f'\r[Download] {pct}%', end='', flush=True)

def _download_model(name):
    info = MODELS[name]
    os.makedirs(MODEL_DIR, exist_ok=True)
    path = os.path.join(MODEL_DIR, info['filename'])
    if not os.path.exists(path):
        print(f'[SR] Downloading model {info["filename"]} (~150MB, first time only)...')
        urllib.request.urlretrieve(info['url'], path, reporthook=_progress_hook)
        print('\n[SR] Model download complete.')
    return path

def upscale(img, scale=4, model_name='edsr'):
    """AI 4x super resolution via DNN. Falls back to bicubic on failure."""
    try:
        sr = cv2.dnn_superres.DnnSuperResImpl_create()
        path = _download_model(model_name)
        sr.readModel(path)
        sr.setModel(model_name, MODELS[model_name]['scale'])
        return sr.upsample(img)
    except Exception as e:
        print(f'[SR] Fallback to bicubic: {e}')
        h, w = img.shape[:2]
        return cv2.resize(img, (w * scale, h * scale), interpolation=cv2.INTER_CUBIC)
