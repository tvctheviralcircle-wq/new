# Transcribe audio with word timestamps (faster-whisper small int8).
# usage: python3 transcribe.py <model_dir> <wav16k> <out.json> [prompt]
import sys, json, soundfile as sf
from faster_whisper import WhisperModel
model_dir, wav, out = sys.argv[1:4]; prompt = sys.argv[4] if len(sys.argv) > 4 else None
a, sr = sf.read(wav, dtype='float32')
m = WhisperModel(model_dir, device='cpu', compute_type='int8', cpu_threads=4)
segs, _ = m.transcribe(a, language='en', beam_size=5, word_timestamps=True, condition_on_previous_text=False, vad_filter=False, initial_prompt=prompt)
res = [{'start': s.start, 'end': s.end, 'text': s.text, 'words': [{'w': w.word, 's': w.start, 'e': w.end} for w in s.words]} for s in segs]
json.dump(res, open(out, 'w'), indent=0); print(len(res), 'segments')
