import os
import sys,glob; from faster_whisper import WhisperModel
m=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4,download_root=os.environ.get('WHISPER_CACHE', './cache/whisper'))
for f in [g for a in sys.argv[1:] for g in sorted(glob.glob(a))]:
    s,_=m.transcribe(f,word_timestamps=True,language='en',beam_size=5,condition_on_previous_text=False); print(f[-8:-4],' '.join(f'{w.word.strip()}[{w.start:.2f}-{w.end:.2f} {w.probability:.2f}]' for x in s for w in x.words))
