"""Sentence-aware pagination for plain English dialogue (not menus or control-heavy text).

Preserves words and punctuation. Fit a complete sentence on one page whenever
possible; split overlong sentences at a clause boundary or balanced continuation.
Explicit presentation/control codes are never silently moved by the generator.
"""
import re
from functools import lru_cache

SENTENCE = re.compile(r'[.!?][\"\')\]]*$')
CLAUSE = re.compile(r'[,;:][\"\')\]]*$')
END = re.compile(r'\{end_(?:wait|now|keep)\}$')

def plain_body(text):
    body = END.sub('', text)
    body = body.replace(r'\n', ' ').replace('{page_break}', ' ')
    return ' '.join(body.split()) if '{' not in body and '}' not in body else None

def paginate(text, width=27, rows=3):
    words = text.split()
    if any(len(w) > width for w in words):
        raise ValueError(f'word wider than {width} columns')
    n = len(words)
    if not n: return ''
    @lru_cache(None)
    def layouts(i, j, remaining):
        if i == j: return (0, ())
        if not remaining: return None
        best = None
        for k in range(i+1, j+1):
            line = ' '.join(words[i:k])
            if len(line)>width: break
            tail = layouts(k, j, remaining-1)
            if tail is None: continue
            # Prefer compact, readable lines, not a trailing single word.
            score = 35 + (width-len(line))**2/20 + (24 if k==j and k-i==1 and j-i>0 and i>0 else 0) + tail[0]
            cand = (score,(line,)+tail[1])
            if best is None or cand<best: best=cand
        return best
    @lru_cache(None)
    def solve(i):
        if i==n: return (0,())
        best=None
        for j in range(i+1,min(n,i+width*rows)+1):
            if len(' '.join(words[i:j]))>width*rows: break
            fit=layouts(i,j,rows)
            if fit is None: continue
            # Never prefer a needless mid-sentence break to a complete sentence.
            boundary=0 if j==n or SENTENCE.search(words[j-1]) else 2000 if CLAUSE.search(words[j-1]) else 4000
            # For a long sentence, avoid leaving a tiny continuation on the next page.
            orphan=500 if len(fit[1])==1 and len(' '.join(words[i:j]))<14 and (i>0 and not SENTENCE.search(words[i-1])) else 0
            tail=solve(j)
            cand=(100+fit[0]+boundary+orphan+tail[0],(r'\n'.join(fit[1]),)+tail[1])
            if best is None or cand<best: best=cand
        return best
    return '{page_break}'.join(solve(0)[1])

def sentence_end(text):
    """Catalogue quotes are escaped; punctuation before a closing quote ends a sentence."""
    return bool(SENTENCE.search(text.rstrip().replace(r'\"', '"')))

def issues(text, width=27, rows=3):
    """Only plain paginated prose. Mid-sentence splits are review signals, not proof of defects."""
    if plain_body(text) is None or '{page_break}' not in text: return []
    pages=END.sub('',text).split('{page_break}'); out=[]
    for i,p in enumerate(pages):
        line=p.replace(r'\n',' ').strip()
        if i and not sentence_end(pages[i-1]):
            if len(line.split())<=3 or len(line)<=14: out.append((i+1,'short_continuation'))
            else: out.append((i+1,'sentence_continuation'))
    return out

# Only fixed-width-budget names and nonprinting style controls are covered by
# this guard. Transaction amounts, item names, waits, and streamed messages
# have different native semantics and remain a separate source-review class.
NAME_STYLE = re.compile(r'\{(?:actor_name:\d+|protagonist_name|argument_actor_name(?::\d+)?|possessive_suffix|text_effect:\d+|reset_text_style)\}')
NAME = re.compile(r'\{(?:actor_name:\d+|protagonist_name|argument_actor_name(?::\d+)?)\}')

def named_dialogue_issues(text):
    if not END.search(text) or '{page_break}' not in text or plain_body(text) is not None:
        return []
    body = END.sub('', text)
    pages = body.split('{page_break}')
    if '{' in NAME_STYLE.sub('', body.replace('{page_break}', '')):
        return []
    visible = [NAME_STYLE.sub('', NAME.sub('XXXXXXXX', p)).replace(r'\n', ' ').strip() for p in pages]
    result = []
    for i, line in enumerate(visible):
        if i and line and visible[i-1] and not sentence_end(visible[i-1]):
            if len(line.split()) <= 3 or len(line) <= 14:
                result.append((i+1, 'short_named_continuation'))
    return result
