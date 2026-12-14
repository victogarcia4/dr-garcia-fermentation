"""Build the timed English master and study audio. KOKORO_DIR contains Kokoro v1 weights."""
from pathlib import Path
import os
import json
import numpy as np
import soundfile as sf
import subprocess
import imageio_ffmpeg
import hashlib
from kokoro_onnx import Kokoro
os.chdir(Path(__file__).resolve().parent)
Path('cache').mkdir(exist_ok=True)
model = Path(os.environ['KOKORO_DIR'])
k = Kokoro(str(model/'kokoro-v1.0.onnx'), str(model/'voices-v1.0.bin'))
voice = 'af_heart'
assert voice in k.get_voices()
scenes = [
    ('Fermentation', 'Energy from glucose', [
        'What makes yogurt tangy and bread dough rise?',
        'Bacteria and yeast can both get energy from sugar without using oxygen.',
        'The difference lies in what happens to the electrons, and to the carbon.']),
    ('Glycolysis', 'Cytosol', [
        'Start with one glucose molecule. Each gold sphere represents a carbon atom.',
        'Glycolysis splits the six carbons into two molecules of pyruvate.',
        'The cell spends two ATP and makes four, for a net gain of two.',
        'Two molecules of NAD⁺ accept electrons, forming two NADH.']),
    ('Aerobic respiration', 'Oxygen as the final acceptor', [
        'With aerobic respiration, a human cell can extract much more energy from glucose.',
        'In mitochondria, electrons travel down a transport chain to oxygen, forming water.',
        'A proton gradient drives ATP synthesis.',
        'Including glycolysis, the total is about 30 to 32 ATP per glucose.']),
    ('Recycling NAD⁺', 'The electron carrier', [
        'What happens if the respiratory chain cannot recycle NADH fast enough?',
        'Glycolysis needs a fresh supply of NAD⁺ to keep accepting electrons.',
        'Fermentation transfers electrons from NADH to an organic molecule, restoring NAD⁺.',
        'This lets glycolysis keep making ATP without oxygen.']),
    ('Lactic acid fermentation', 'Lactic acid bacteria and muscle', [
        'Some yogurt bacteria use a pathway called homolactic fermentation.',
        'Each pyruvate accepts electrons from NADH and becomes lactate.',
        'All six carbons remain in two lactate molecules. No carbon dioxide is released in this pathway.',
        'Lactic acid gives yogurt its tang. Human muscles can also form lactate, even when oxygen is available.']),
    ('Alcoholic fermentation', 'Baker’s yeast', [
        'In baker’s yeast, the carbon takes a different route.',
        'Each pyruvate releases carbon dioxide, leaving a two-carbon molecule called acetaldehyde.',
        'Acetaldehyde accepts electrons from NADH and becomes ethanol, regenerating NAD⁺.',
        'One glucose yields two ethanol molecules and two carbon dioxide molecules. The gas makes bread dough rise.']),
    ('Anaerobic respiration', 'A different bacterial pathway', [
        'Does every cell without oxygen rely on fermentation?',
        'Some bacteria use an electron transport chain in their cell membrane, even without oxygen.',
        'In anaerobic respiration, a substance such as nitrate can accept the electrons instead.',
        'The energy yield varies with the organism and the electron acceptor.']),
    ('Compare the pathways', 'Per glucose molecule', [
        'The two fermentation pathways shown here each yield two net ATP, all from glycolysis.',
        'Lactate retains three carbons. Ethanol retains two, and the third leaves as carbon dioxide.',
        'Yeast can also respire, and some bacteria make ethanol.',
        'To identify a pathway, ask where the electrons go and how the cell makes ATP.'])]
experiments = [
    'If a cell cannot recycle NADH by any route, its supply of NAD⁺ runs low. Glycolysis stalls at the step that needs this electron acceptor, so ATP production from glycolysis stops.',
    'Without oxygen, a yeast cell can still transfer electrons to acetaldehyde. This forms ethanol and restores NAD⁺. The carbon dioxide is released one step earlier, when pyruvate becomes acetaldehyde.',
    'Some bacteria can use nitrate as a final electron acceptor. They conserve energy through a membrane electron transport chain. This is anaerobic respiration. The ATP yield depends on the pathway.']


def speak(s):
    for a, b in [('NAD⁺', 'N A D plus'), ('NADH', 'N A D H'), ('ADP', 'A D P'), ('ATP', 'A T P'), ('CoA', 'Co A'), ('30 to 32', 'thirty to thirty two')]:
        s = s.replace(a, b)
    file = Path('cache/'+hashlib.sha256((voice+s).encode()).hexdigest()[:14]+'.wav')
    if not file.exists():
        x, sr = k.create(s, voice=voice, lang='en-us', speed=1.02)
        assert sr == 24000
        x = x/max(.01, np.max(abs(x)))*.83
        sf.write(file, x, sr)
    return sf.read(file, dtype='float32')[0]


def stamp(t):
    ms = round(t*1000)
    return f'00:{ms//60000:02}:{ms//1000 % 60:02}.{ms % 1000:03}'


parts = []
cues = []
chapters = []
n = 0


def add(x):
    global n
    parts.append(x)
    n += len(x)


def delay(t): add(np.zeros(int(24000*t), np.float32))


for i, (title, loc, lines) in enumerate(scenes):
    chapter = dict(title=title, loc=loc, start=n/24000, lines=[])
    delay(.65 if i else 1)
    for s in lines:
        start = n/24000
        x = speak(s)
        add(x)
        end = n/24000
        print(round(start, 2), round(end-start, 1), s, flush=True)
        chapter['lines'].append([start, end, s])
        import textwrap
        chunks = textwrap.wrap(s, 39, break_long_words=False)
        if len(chunks) > 2:
            j = min(range(1, len(s)), key=lambda j: abs(j-len(s)/2) if s[j] == ' ' else 999)
            chunks = [s[:j], s[j+1:]]
        else:
            chunks = [s]
        t = start
        for ix, a in enumerate(chunks):
            stop = end+.14 if ix == len(chunks)-1 else start+(end-start)*len(a)/len(s)
            if len(a) > 41:
                mid = min([j for j, c in enumerate(a) if c == ' '], key=lambda j: abs(j-len(a)/2))
                a = a[:mid]+'\n'+a[mid+1:]
            cues.append(f'{stamp(t)} --> {stamp(stop)}\n' +
                        a)
            t = stop
        delay(.38)
    delay(.52)
    chapter['end'] = n/24000
    chapters.append(chapter)
delay(4)
sf.write('cache/voice.wav', np.concatenate(parts), 24000)
Path('cache/scenes.json').write_text(json.dumps(chapters, indent=2))
Path('../app/data.js').write_text('const chapters=' +
                                  json.dumps(chapters)+';\nconst cases='+json.dumps(experiments)+';\n')
Path('../app/media/English.vtt').write_text('WEBVTT\n\n'+'\n\n'.join(cues)+'\n', encoding='utf8')
for i, s in enumerate(experiments):
    x = np.concatenate([np.r_[speak(a+'.'), np.zeros(9000)] for a in s[:-1].split('. ')])
    sf.write(f'cache/case{i}.wav', x, 24000)
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-loglevel', 'error', '-y', '-i',
                   f'cache/case{i}.wav', f'../app/media/case{i}.mp3'], check=True)
