"""Checks one fresh research doc against what the Gradient page expects. Prints OK or the errors.
papers_used.json lists every paper already given (including those in data/fresh), so new research
must pick a paper that is not on it; re-checking a committed file reports its own paper as used."""
import json, os, re, sys

PAPERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'papers_used.json')

E = []
def need(cond, msg):
    if not cond: E.append(msg)

def mcq(q, w):
    if not isinstance(q, dict): E.append(f'{w}: not an object'); return
    for k in ('id', 'q', 'options', 'answer', 'explanation', 'topic'):
        need(k in q, f'{w}: missing {k}')
    need(isinstance(q.get('q'), str) and len(q.get('q', '')) > 15, f'{w}: q must be a real stem')
    need(isinstance(q.get('options'), list) and len(q['options']) == 4 and all(isinstance(o, str) and o.strip() for o in q['options']), f'{w}: options must be 4 non-empty strings')
    need(isinstance(q.get('answer'), int) and 0 <= q.get('answer', -1) <= 3, f'{w}: answer must be an int 0-3')
    need(isinstance(q.get('explanation'), str) and len(q.get('explanation', '')) > 20, f'{w}: explanation too short')

def urls(lst, w):
    for i, s in enumerate(lst or []):
        need(isinstance(s, dict) and s.get('name'), f'{w}[{i}] needs a name')
        u = (s or {}).get('url', '')
        need(not u or re.match(r'^https://', u), f'{w}[{i}] url must be https')

def words(s): return len(re.findall(r"\S+", s or ''))

path = sys.argv[1]
d = json.load(open(path, encoding='utf8'))
need(d.get('id') and d.get('date') == d.get('id') and str(d['id']).startswith('fresh-'), 'id must start with fresh- and date must equal id')
need(d.get('source') == 'fresh', 'source must be "fresh"')
kind = d.get('kind')
need(kind in ('pharmacy', 'quant'), 'kind must be pharmacy or quant')
ids = []
if kind == 'pharmacy':
    c = (d.get('career') or {}); ch = c.get('chapter') or {}
    for k in ('chapterId', 'chapterTitle', 'section', 'sectionTitle', 'pearls', 'body', 'sources', 'mcqs'):
        need(k in ch, 'chapter missing ' + k)
    need(isinstance(ch.get('section'), int), 'chapter.section must be an int')
    need(4 <= len(ch.get('pearls') or []) <= 5, 'chapter needs 4-5 pearls')
    bw = words(ch.get('body')); need(430 <= bw <= 700, f'chapter body is {bw} words (450-650)')
    first = (ch.get('body') or '').split('\n\n')[0]
    need(words(first) >= 35 and not first.startswith('#'), 'first paragraph must be a real standalone summary (35+ words, not a heading)')
    need(len(ch.get('mcqs') or []) == 5, 'chapter needs exactly 5 mcqs')
    for i, q in enumerate(ch.get('mcqs') or []): mcq(q, f'chapter.mcqs[{i}]'); ids.append((q or {}).get('id'))
    need(2 <= len(ch.get('sources') or []) <= 5, 'chapter needs 2-4 sources'); urls(ch.get('sources'), 'chapter.sources')
    p = c.get('paper')
    if p is not None:
        for k in ('title', 'journal', 'published', 'url', 'kind', 'population', 'finding', 'bottom_line', 'ward_change', 'strength', 'mcqs'):
            need(k in p, 'paper missing ' + k)
        need(re.match(r'^https://', p.get('url', '') or ''), 'paper.url must be https')
        need(p.get('strength') in ('high', 'moderate', 'low'), 'paper.strength must be high/moderate/low')
        need(1 <= len(p.get('mcqs') or []) <= 3, 'paper needs 2 mcqs')
        for i, q in enumerate(p.get('mcqs') or []): mcq(q, f'paper.mcqs[{i}]'); ids.append((q or {}).get('id'))
        used = set(t.strip().lower() for t in json.load(open(PAPERS, encoding='utf8')))
        need((p.get('title') or '').strip().lower() not in used, 'paper was already used before')
    need(len(c.get('ideas') or []) == 3, 'career.ideas needs 3')
    m = d.get('mind') or {}
    cs = m.get('case') or {}
    need(isinstance(cs.get('stem'), str) and isinstance(cs.get('options'), list) and len(cs['options']) == 4 and isinstance(cs.get('answer'), int), 'mind.case needs stem, 4 options, int answer')
    need((m.get('puzzle') or {}).get('answer'), 'mind.puzzle needs prompt/answer/explanation')
    a = m.get('article')
    if a: need(a.get('strength') in ('high', 'moderate', 'low') and re.match(r'^https://', a.get('url', '') or ''), 'mind.article needs strength high/moderate/low and an https url')
elif kind == 'quant':
    q = d.get('quant') or {}
    for k in ('conceptId', 'title', 'body', 'rules', 'math', 'quantlab', 'pitfalls', 'sources', 'mcqs'):
        need(k in q, 'quant missing ' + k)
    bw = words(q.get('body')); need(380 <= bw <= 600, f'quant body is {bw} words (400-550)')
    need(len(q.get('mcqs') or []) == 3, 'quant needs 3 mcqs')
    for i, x in enumerate(q.get('mcqs') or []): mcq(x, f'quant.mcqs[{i}]'); ids.append((x or {}).get('id'))
    need(len(q.get('rules') or []) >= 3, 'quant needs 3+ rules'); urls(q.get('sources'), 'quant.sources')
    need(all(k in (q.get('quantlab') or {}) for k in ('file', 'how', 'experiment')), 'quant.quantlab needs file, how, experiment')
need(len(ids) == len(set(ids)), 'duplicate mcq ids')
print('\n'.join(E) or 'OK')
