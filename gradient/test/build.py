"""Builds test/out/index.html: the real page plus an in-memory runtime seeded with the
curricula in ../data and a small synthetic research backlog. Run after every page edit:
    python3 gradient/test/build.py
Tests then load out/index.html with Playwright (see core.js)."""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
data = lambda n: json.load(open(os.path.join(ROOT, 'data', n + '.json'), encoding='utf8'))

def mcq(i, slot, answer=1, topic='Topic'):
    return {'id': f'{slot}{i}', 'q': f'{slot.title()} question {i}?', 'options': ['A1', 'B1', 'C1', 'D1'],
            'answer': answer, 'explanation': f'Because {slot} {i}.', 'topic': topic}

def research_morning(date, ch, sec, qid):
    """Shaped like the mornings the old research agent wrote (all sections present)."""
    ay = data('ayat')['items'][int(date[-2:]) % 30]
    return {
        'date': date, 'source': 'agent', 'headline': f'Research morning {date}',
        'career': {
            'paper': {'title': f'Paper {date}', 'journal': 'J', 'published': 'Nov 2026', 'url': 'https://example.org/p',
                      'kind': 'trial', 'population': 'Adults', 'finding': 'Finding.', 'bottom_line': 'Bottom line.',
                      'ward_change': 'Ward change.', 'strength': 'moderate', 'mcqs': [mcq(1, 'paper')]},
            'chapter': {'chapterId': ch, 'chapterTitle': f'Chapter {ch}', 'section': sec, 'sectionTitle': f'Section {ch}.{sec}',
                        'minutes': 12, 'body': f'Opening paragraph for {ch}.{sec}.\n\n## More\nSecond paragraph.',
                        'pearls': ['Pearl one.', 'Pearl two.', 'Pearl three.'], 'sources': [{'name': 'Guideline', 'url': 'https://example.org/g'}],
                        'mcqs': [mcq(i, 'c', answer=i % 4, topic=f'{ch} topic') for i in range(1, 6)]},
            'ideas': [{'title': 'Idea', 'body': 'Body.'}]},
        'presence': data('presence')['techniques'][0],
        'mind': {'article': None, 'exercise': {'title': 'Ex', 'minutes': 5, 'steps': ['s'], 'why': 'w'},
                 'puzzle': {'prompt': f'Puzzle {date}', 'answer': 'A', 'explanation': 'E'},
                 'case': {'stem': f'Case {date}', 'options': ['a', 'b', 'c', 'd'], 'answer': 2, 'explanation': 'e', 'seconds': 90}},
        'spirit': {'ayah': {k: ay[k] for k in ('surah', 'surahNo', 'ayahNo', 'text', 'url')}, 'tafsir': ay['tafsir'],
                   'faida': 'فائدة قصيرة.', 'verification': 'bank'},
        'quant': {'conceptId': qid, 'title': f'Quant {qid}', 'minutes': 10, 'body': f'Quant opening {qid}.\n\nMore.',
                  'rules': ['Rule one'], 'math': 'x = y', 'quantlab': {'file': 'src/quantlab/labels.py', 'how': 'How.', 'experiment': 'Exp.'},
                  'pitfalls': ['Pitfall'], 'sources': [], 'mcqs': [mcq(i, 'q', answer=(i + 1) % 4, topic='Quant') for i in range(1, 4)]},
    }

backlog = [('2026-11-01', 'ch03', 3, 'q04'), ('2026-11-02', 'ch03', 4, 'q05'), ('2026-11-03', 'ch04', 1, 'q06')]
seed = {
    'curriculum/syllabus': data('syllabus'), 'curriculum/presence': data('presence'),
    'curriculum/adhkar': data('adhkar'), 'curriculum/ayat': data('ayat'),
    'curriculum/charisma': data('charisma'), 'curriculum/quant': data('quant'),
    'me/profile': {'about': 'Hospital clinical pharmacist in Saudi Arabia.', 'goals': {}},
    'me/progress': {'queue': {'chapter': [d for d, *_ in backlog], 'quant': [d for d, *_ in backlog]},
                    'used': {}, 'lessons': 0, 'body': 3, 'eye': 2, 'tech': 12, 'nextDrill': 'eye', 'ayat': []},
}
for d, ch, sec, q in backlog:
    seed['mornings/' + d] = research_morning(d, ch, sec, q)

page = open(os.path.join(ROOT, 'gradient.html'), encoding='utf8').read()
lines = '\n'.join(f'window.__fake.seed({json.dumps(k)}, {json.dumps(v, ensure_ascii=False)});' for k, v in seed.items())
seedjs = '<script>' + lines.replace('</', '<\\/') + '\nif(window.__extraSeed) window.__extraSeed();</script>'
html = ('<!doctype html><html><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '</head><body><script src="fake-claude.js"></script>' + seedjs + page + '</body></html>')
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(html)
shutil.copy(os.path.join(ROOT, 'games.js'), os.path.join(OUT, 'games.js'))
shutil.copy(os.path.join(HERE, 'fake-claude.js'), os.path.join(OUT, 'fake-claude.js'))
print('built', os.path.join(OUT, 'index.html'))
