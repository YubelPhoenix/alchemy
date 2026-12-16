"""Path-sensitive reader for Ashfall scene C: which lines are shown, by whom, under which flag conditions.

It is not a C compiler. It reads the forms the scene code uses (Event_SetMessageId and the Show/Ask commands
that advance the message cursor, GameFlag_Get/Set/Clear, IF_FLAG_SET trigger rows, static helpers) and keeps,
for every point it reaches, the set of flag conditions under which that point can run, as a disjunction of
conjunctions of literals (DNF). A condition it cannot read becomes an opaque literal: it never proves anything.

A literal is (key, value). Keys are canonical flags (hex number, or "<file>:<name>" for scene/area temporary
flags whose meaning is local to a scene) or "?<text>" for an opaque condition.
"""
import re
from collections import defaultdict
from pathlib import Path

CAP = 96  # most terms kept in one DNF (see _absorb)

TRUE = frozenset([frozenset()])
FALSE = frozenset()


def _term_key(term):
    # Widening at CAP must choose the same retained terms across hash seeds.
    return len(term), tuple(sorted(term))


def _absorb(terms):
    terms = sorted(set(terms), key=_term_key)
    out = []
    for t in terms:
        if not any(o <= t for o in out):
            out.append(t)
    if len(out) > CAP:
        # Past CAP terms the rest merge into one term holding only the literals they share: the reach widens
        # (sound for implications and proofs that a line is earned) instead of losing paths.
        rest = out[CAP - 1:]
        shared = frozenset.intersection(*rest)
        out = out[:CAP - 1]
        if not any(o <= shared for o in out):
            out = [o for o in out if not shared <= o] + [shared]
    return frozenset(out)


def AND(a, b):
    if a == b:
        return a
    # Preserve the smaller disjunction when a Cartesian product exceeds the
    # path budget. Each widened group still contains its common guard term.
    # Widening unrelated incoming conditions cannot erase that guard.
    def conjunctions(left, right):
        for ta in left:
            for tb in right:
                t = ta | tb
                if not any((k, not v) in t for k, v in t):
                    yield t

    if len(a) * len(b) <= CAP:
        return _absorb(conjunctions(a, b))
    if len(a) < len(b) or (len(a) == len(b) and sorted(map(_term_key, a)) < sorted(map(_term_key, b))):
        a, b = b, a
    groups = []
    for tb in sorted(b, key=_term_key):
        terms = list(conjunctions(a, (tb,)))
        if terms:
            groups.append(_absorb(terms))
    if sum(map(len, groups)) <= CAP:
        return _absorb(t for group in groups for t in group)
    # Allocate at least one term per satisfiable guard, with no global
    # widening after partitioning. Absorption can only remove redundancy.
    if not groups:
        return FALSE
    # Public callers normally supply bounded DNFs. If a caller supplies an
    # unbounded operand, retain the older conservative overflow behavior.
    if len(groups) > CAP:
        return _absorb(t for group in groups for t in group)
    budget, remainder = divmod(CAP, len(groups))
    out = []
    for i, group in enumerate(groups):
        ordered = sorted(group, key=_term_key)
        n = budget + (i < remainder)
        if len(ordered) > n:
            ordered = ordered[:n - 1] + [frozenset.intersection(*ordered[n - 1:])]
        out.extend(ordered)
    return _absorb(out)


def OR(a, b):
    return _absorb(list(a) + list(b))


def NOT(a):
    res = TRUE
    for term in sorted(a, key=_term_key):
        clause = frozenset(frozenset([(k, not v)]) for k, v in term)
        if not term:
            return FALSE
        res = AND(res, clause)
        if not res:
            return FALSE
    return res


def lit(key, value=True):
    return frozenset([frozenset([(key, value)])])


def force(dnf, key, value):
    """The paths after a flag is set (value True) or cleared: the flag now has that value on every path."""
    return _absorb([frozenset(l for l in t if l[0] != key) | {(key, value)} for t in dnf])


def implies(dnf, key, value=True, closure=None):
    """True when every path holds (key, value), directly or through a literal that implies it."""
    if not dnf:
        return True
    for t in dnf:
        if (key, value) in t:
            continue
        if closure and value and any(l[1] and key in closure.get(l[0], ()) for l in t):
            continue
        return False
    return True


def paths_without(dnf, key, closure=None):
    return [t for t in dnf if (key, True) not in t and not (closure and any(l[1] and key in closure.get(l[0], ()) for l in t))]


# ---------------------------------------------------------------------------------------------------------------
TOKEN = re.compile(r'0x[0-9A-Fa-f]+|\d+|[A-Za-z_]\w*|&&|\|\||==|!=|<=|>=|->|\+\+|--|<<|>>|[^\s\w]')
SHOW = {'Event_ShowMessage', 'Event_ShowMessageAndWait', 'Event_ShowMessageThenWait', 'FieldEvent_ShowMessageThenWait',
        'Event_OpenMessage', 'Event_ShowMessageAndWaitFar', 'Event_ShowMessageThenWaitFar', 'FieldMessage_ShowAtActor',
        'FieldMessage_ShowAtActorFar'}
ASK3 = {'Event_AskYesNoAndShowResponse', 'Event_AskYesNo', 'Event_AskYesNoAndShowResponseFar'}
READ = {'GameFlag_Get', 'GameFlag_GetFar', 'Event_GetFlag'}
SETF = {'GameFlag_Set', 'GameFlag_SetFar', 'Event_SetFlag'}
CLRF = {'GameFlag_Clear', 'GameFlag_ClearFar', 'Event_ClearFlag'}
PARTY = {'ACTOR_PARTY_LEADER': 'Isaac', 'ACTOR_GARET': 'Garet', 'ACTOR_IVAN': 'Ivan', 'ACTOR_MIA': 'Mia',
         'ACTOR_JENNA': 'Jenna', 'ACTOR_SHEBA': 'Sheba', '0': 'Isaac', '1': 'Garet', '2': 'Ivan', '3': 'Mia'}
KEYWORDS = {'if', 'else', 'while', 'for', 'do', 'switch', 'case', 'default', 'return', 'break', 'continue', 'goto',
            'sizeof', 'static', 'const', 'struct', 'enum', 'typedef', 'union', 'inline', 'volatile', 'extern'}


ORIGINAL_BUILD = re.compile(r'\b(UBFIX|BUGFIX|NONMATCHING|MODERN|__GNUC__ *>)')


def preprocess(text):
    """Keep one branch of each #if: the original build's (#else of UBFIX, BUGFIX and the like), else the first."""
    out, stack = [], []   # stack of [keeping_now, taken_branch]
    for line in text.split('\n'):
        m = re.match(r'\s*#\s*(ifdef|ifndef|if|elif|else|endif)\b(.*)', line)
        if m:
            kw, rest = m.groups()
            outer = all(k for k, _ in stack)
            if kw in ('if', 'ifdef', 'ifndef'):
                fix = bool(ORIGINAL_BUILD.search(rest)) and kw != 'ifndef'
                keep = not fix
                stack.append([keep, keep])
            elif kw == 'elif' and stack:
                stack[-1][0] = not stack[-1][1]
                stack[-1][1] = stack[-1][1] or stack[-1][0]
            elif kw == 'else' and stack:
                stack[-1][0] = not stack[-1][1]
                stack[-1][1] = True
            elif kw == 'endif' and stack:
                stack.pop()
            out.append('')
            continue
        out.append(line if all(k for k, _ in stack) else '')
    return '\n'.join(out)


def strip(text):
    text = preprocess(text)
    text = re.sub(r'/\*.*?\*/', lambda m: '\n' * m.group().count('\n'), text, flags=re.S)
    text = re.sub(r'//[^\n]*', '', text)
    text = re.sub(r'"(?:[^"\\\n]|\\.)*"', '""', text)
    text = re.sub(r"'(?:[^'\\\n]|\\.)*'", '0', text)
    # Preprocessor lines (continuations included) carry no statements.
    return re.sub(r'^[ \t]*#(?:[^\n]*\\\n)*[^\n]*', lambda m: '\n' * m.group().count('\n'), text, flags=re.M)


def tokenize(text):
    toks, line = [], 1
    pos = 0
    for m in TOKEN.finditer(text):
        line += text.count('\n', pos, m.start())
        pos = m.start()
        toks.append((m.group(), line))
    return toks


def inline_includes(path, seen=None):
    seen = seen or set()
    text = path.read_text(errors='replace')

    def repl(m):
        inc = path.parent / m.group(1)
        if inc.suffix == '.inc' and inc.exists() and inc not in seen:
            seen.add(inc)
            return inline_includes(inc, seen)
        return m.group(0)
    return re.sub(r'^[ \t]*#include "([^"]+)"', repl, text, flags=re.M)


# ---------------------------------------------------------------------------------------------------------------
class Flags:
    """Flag names to canonical keys, from the shared headers and each scene's own #defines."""
    TEMP = re.compile(r'FLAG_(SCENE|AREA|PLACE)_TEMP_')

    def __init__(self, root):
        self.value, self.alias = {}, {}
        for p in [*(root / 'games/tbs/include').rglob('*.h')]:
            self._read(p.read_text(errors='replace'), self.value, self.alias)
        self.name_of = {}
        for n, v in self.value.items():
            self.name_of.setdefault(v, n)

    @staticmethod
    def _read(text, value, alias):
        for n, v in re.findall(r'^\s*#define\s+(FLAG_\w+)\s+\(?(0x[0-9A-Fa-f]+|\d+)\)?\s*(?://.*)?$', text, re.M):
            value[n] = int(v, 0)
        for n, v in re.findall(r'\b(FLAG_\w+)\s*=\s*(0x[0-9A-Fa-f]+|\d+)', text):
            value.setdefault(n, int(v, 0))
        for n, v in re.findall(r'^\s*#define\s+(FLAG_\w+)\s+\(?(FLAG_\w+)\)?\s*(?://.*)?$', text, re.M):
            alias[n] = v

    def local(self, text):
        value, alias = {}, {}
        self._read(text, value, alias)
        return value, alias

    def key(self, name, local=None, fname=''):
        lv, la = local or ({}, {})
        seen = set()
        n = name
        while n not in seen:
            seen.add(n)
            if self.TEMP.match(n):
                return f'{fname}:{name}'
            if n in lv:
                return hex(lv[n])
            if n in self.value:
                return hex(self.value[n])
            if n in la:
                n = la[n]
            elif n in self.alias:
                n = self.alias[n]
            else:
                break
        return name

    def label(self, key):
        if key.startswith('0x'):
            return self.name_of.get(int(key, 16), key)
        return key.split(':', 1)[-1]


# ---------------------------------------------------------------------------------------------------------------
class Display:
    __slots__ = ('file', 'func', 'line', 'symbol', 'offset', 'speaker', 'dnf', 'kind', 'answer')

    def __init__(self, **kw):
        self.answer = None
        for k, v in kw.items():
            setattr(self, k, v)


class Function:
    def __init__(self, file, name, toks, line):
        self.file, self.name, self.toks, self.line = file, name, toks, line
        self.displays, self.sets, self.clears, self.calls, self.reads = [], [], [], [], []
        self.direct_messages = []   # (symbol, dnf, line): Msg names passed to helpers
        self.context = None         # DNF under which the function runs (from triggers and callers)
        self.triggers = []          # trigger rows that run it
        self.root = False           # nothing in its unit runs it: its context is unknown (TRUE)


class Unit:
    """One scene translation unit (a .c file with its .inc files inlined)."""

    def __init__(self, path, flags, root):
        self.path, self.name = path, path.name
        raw = inline_includes(path)
        self.local = flags.local(raw)
        self.flags = flags
        self.toks = tokenize(strip(raw))
        self.functions = {}
        self.predicates = {}  # helpers whose whole body is `return <flag condition>;`, read in place of their call
        self.triggers = []   # dict(table, kind, subject, cond_dnf, value, line, func or msg)
        self.actor_tables = defaultdict(list)
        self._split()
        self.actor_ids = self._actor_ids()
        # Actors whose template condition a function rewrites at run time: their presence is not static.
        self.dynamic_actors = set(re.findall(r'\[\s*(ACTOR_\w+)\s*-\s*ACTOR_FIRST_PLACED\s*\]\s*\.\s*condition\s*=',
                                             strip(raw)))

    def _actor_ids(self):
        """Values of the ACTOR_ enumerators the unit defines (explicit, chained or implicit increments)."""
        ids = {'ACTOR_FIRST_PLACED': 8, 'ACTOR_PARTY_LEADER': 0, 'ACTOR_GARET': 1, 'ACTOR_IVAN': 2, 'ACTOR_MIA': 3,
               'ACTOR_JENNA': 5, 'ACTOR_SHEBA': 6}
        t = [x[0] for x in self.toks]
        for i, tok in enumerate(t):
            if tok != 'enum':
                continue
            j = i + 1
            while j < len(t) and t[j] != '{' and t[j] != ';':
                j += 1
            if j >= len(t) or t[j] != '{':
                continue
            body, k, d = [], j + 1, 1
            while k < len(t) and d:
                d += t[k] == '{'
                d -= t[k] == '}'
                if d:
                    body.append(t[k])
                k += 1
            prev = None
            for item in ' '.join(body).split(','):
                parts = item.split()
                if not parts or not parts[0].startswith('ACTOR_'):
                    prev = None
                    continue
                name = parts[0]
                if len(parts) >= 3 and parts[1] == '=':
                    expr = parts[2:]
                    val = None
                    if len(expr) == 1:
                        val = int(expr[0], 0) if expr[0][0].isdigit() else ids.get(expr[0])
                    elif len(expr) == 3 and expr[1] == '+':
                        a = int(expr[0], 0) if expr[0][0].isdigit() else ids.get(expr[0])
                        b = int(expr[2], 0) if expr[2][0].isdigit() else ids.get(expr[2])
                        val = a + b if a is not None and b is not None else None
                    prev = val
                else:
                    prev = prev + 1 if prev is not None else None
                if prev is not None:
                    ids.setdefault(name, prev)
        return ids

    def presence(self, actor):
        """Condition under which a placed actor is present, from its template row; None when not static."""
        if actor in self.dynamic_actors:
            return None
        n = self.actor_ids.get(actor)
        if n is None or n < 8 or not self.actor_tables:
            return TRUE if n is not None and n < 8 else None
        out = FALSE
        for rows in self.actor_tables.values():
            if n - 8 < len(rows):
                out = OR(out, rows[n - 8]['dnf'])
        return out if out else None

    def fkey(self, name):
        return self.flags.key(name, self.local, self.name)

    # -- top level ------------------------------------------------------------------------------------------
    def _split(self):
        t, i, n = self.toks, 0, len(self.toks)
        while i < n:
            tok = t[i][0]
            if tok == '{':
                j = self._match(i)
                # Function definition: NAME ( ... ) { with no '=' since the last ';' or '}'.
                k = i - 1
                if k >= 0 and t[k][0] == ')':
                    d, k2 = 0, k
                    while k2 >= 0:
                        if t[k2][0] == ')':
                            d += 1
                        elif t[k2][0] == '(':
                            d -= 1
                            if d == 0:
                                break
                        k2 -= 1
                    name = t[k2 - 1][0] if k2 > 0 else None
                    back = k2 - 1
                    while back >= 0 and t[back][0] not in (';', '}', '='):
                        back -= 1
                    if name and re.match(r'[A-Za-z_]\w*$', name) and name not in KEYWORDS and (back < 0 or t[back][0] != '='):
                        self.functions[name] = Function(self.name, name, t[i + 1:j], t[k2 - 1][1])
                        i = j + 1
                        continue
                # Data table: look back for its declaration.
                back = i - 1
                while back >= 0 and t[back][0] not in (';', '}'):
                    back -= 1
                decl = [x[0] for x in t[back + 1:i]]
                if 'Trigger' in decl and '=' in decl:
                    self._triggers(decl, t[i + 1:j])
                elif 'ActorTemplate' in decl and '=' in decl:
                    self._actors(decl, t[i + 1:j])
                i = j + 1
                continue
            i += 1

    def _match(self, i):
        d = 0
        for j in range(i, len(self.toks)):
            if self.toks[j][0] == '{':
                d += 1
            elif self.toks[j][0] == '}':
                d -= 1
                if d == 0:
                    return j
        return len(self.toks) - 1

    @staticmethod
    def _rows(body):
        rows, cur, d = [], [], 0
        for tok in body:
            if tok[0] == '{':
                d += 1
                if d == 1:
                    cur = []
                    continue
            elif tok[0] == '}':
                d -= 1
                if d == 0:
                    rows.append(cur)
                    continue
            if d >= 1:
                cur.append(tok)
        return rows

    @staticmethod
    def _cols(row):
        cols, cur, d = [], [], 0
        for tok in row:
            if tok[0] in '([':
                d += 1
            elif tok[0] in ')]':
                d -= 1
            if tok[0] == ',' and d == 0:
                cols.append(cur)
                cur = []
            else:
                cur.append(tok)
        cols.append(cur)
        return cols

    def cond_dnf(self, col):
        s = [x[0] for x in col]
        if s in (['CONDITION_ALWAYS'], ['-', '1']):
            return TRUE
        if s[:2] == ['IF_FLAG_SET', '('] and len(s) >= 4 and s[2].startswith('FLAG_'):
            return lit(self.fkey(s[2]), True)
        if len(s) == 1 and s[0].startswith('FLAG_'):
            return lit(self.fkey(s[0]), False)
        if s[:2] == ['FLAG_IN_PARTY', '(']:
            return lit(''.join(s), False)
        return lit('?' + ' '.join(s), True)

    def _triggers(self, decl, body):
        table = next((x for x in reversed(decl) if re.match(r'g\w+|s\w+', x)), '?')
        shadow = defaultdict(lambda: TRUE)   # first matching row wins: later rows need earlier ones' conditions false
        for row in self._rows(body):
            cols = self._cols(row)
            if len(cols) < 4:
                continue
            kind = ' '.join(x[0] for x in cols[0])
            if kind.startswith('-') or kind == 'SCENE_TABLE_END':
                continue
            subject = ' '.join(x[0] for x in cols[1])
            cond = self.cond_dnf(cols[2])
            value = [x[0] for x in cols[3]]
            k = (kind, subject)
            reach = AND(shadow[k], cond)
            shadow[k] = AND(shadow[k], NOT(cond))
            entry = dict(table=table, kind=kind, subject=subject, dnf=reach, line=row[0][1] if row else 0,
                         func=None, msg=None)
            if value[:2] == ['EVENT', '('] and len(value) > 2:
                entry['func'] = value[2]
            elif value[:2] == ['MSGNO', '('] and len(value) > 2:
                entry['msg'] = value[2]
            elif value and value[0].startswith('Msg'):
                entry['msg'] = value[0]
            elif len(value) == 1 and re.match(r'[A-Z]\w+_\w+', value[0]) and not value[0].isupper():
                entry['func'] = value[0]
            self.triggers.append(entry)

    def _actors(self, decl, body):
        table = next((x for x in reversed(decl) if re.match(r'g\w+|s\w+', x)), '?')
        for row in self._rows(body):
            cols = self._cols(row)
            if len(cols) >= 2:
                self.actor_tables[table].append(dict(sprite=' '.join(x[0] for x in cols[0]), dnf=self.cond_dnf(cols[1])))

    # -- conditions -----------------------------------------------------------------------------------------
    def parse_cond(self, toks, env):
        self._ct, self._ci, self._env = toks, 0, env
        try:
            r = self._or()
            if self._ci != len(toks):
                return self._opaque(toks)
            return r
        except (IndexError, ValueError):
            return self._opaque(toks)

    def _opaque(self, toks):
        return lit('?' + ' '.join(x[0] for x in toks)[:120], True)

    def _peek(self):
        return self._ct[self._ci][0] if self._ci < len(self._ct) else None

    def _or(self):
        r = self._and()
        while self._peek() == '||':
            self._ci += 1
            r = OR(r, self._and())
        return r

    def _and(self):
        r = self._unary()
        while self._peek() == '&&':
            self._ci += 1
            r = AND(r, self._unary())
        return r

    def _unary(self):
        if self._peek() == '!':
            self._ci += 1
            return NOT(self._unary())
        if self._peek() == '(':
            start, d = self._ci, 0
            j = self._ci
            while j < len(self._ct):
                if self._ct[j][0] == '(':
                    d += 1
                elif self._ct[j][0] == ')':
                    d -= 1
                    if d == 0:
                        break
                j += 1
            nxt = self._ct[j + 1][0] if j + 1 < len(self._ct) else None
            if nxt in (None, '&&', '||', ')'):
                self._ci += 1
                r = self._or()
                if self._peek() != ')':
                    raise ValueError
                self._ci += 1
                return r
            self._ci = start
        return self._atom()

    def _atom(self):
        start, d = self._ci, 0
        while self._ci < len(self._ct):
            tk = self._ct[self._ci][0]
            if tk in ('(', '['):
                d += 1
            elif tk in (')', ']'):
                if d == 0:
                    break
                d -= 1
            elif d == 0 and tk in ('&&', '||'):
                break
            self._ci += 1
        atom = self._ct[start:self._ci]
        s = [x[0] for x in atom]
        if not s:
            raise ValueError
        val = True
        if len(s) >= 2 and s[-2] in ('==', '!=') and s[-1] in ('0', '1', 'FALSE', 'TRUE'):
            val = (s[-2] == '==') == (s[-1] in ('1', 'TRUE'))
            s = s[:-2]
        if len(s) >= 4 and s[0] in READ and s[1] == '(' and s[-1] == ')':
            inner = s[2:-1]
            if len(inner) == 1 and inner[0].startswith('FLAG_'):
                return lit(self.fkey(inner[0]), val)
            if inner[:2] == ['FLAG_IN_PARTY', '(']:
                return lit(''.join(inner), val)
            return lit('?' + ''.join(inner), val)
        if len(s) == 3 and s[1:] == ['(', ')'] and s[0] in self.predicates:
            return self.predicates[s[0]] if val else NOT(self.predicates[s[0]])
        if len(s) == 1 and s[0] in self._env:
            return self._env[s[0]] if val else NOT(self._env[s[0]])
        return lit('?' + ' '.join(s)[:120], val)

    def find_cursor_helpers(self):
        """Helpers that show lines without choosing them (no Event_SetMessageId): the caller's cursor runs through them.
        Straight-line helpers give their speakers in order; any other helper that shows a line leaves the caller's
        cursor unknown afterwards, so nothing after it is misattributed."""
        self.cursor_helpers = {}
        for name, f in self.functions.items():
            s = [x[0] for x in f.toks]
            shows = []
            for i, tk in enumerate(s):
                if i + 1 < len(s) and s[i + 1] == '(' and (tk in SHOW or tk in ASK3):
                    j = i + 2
                    spk = []
                    while j < len(s) and s[j] not in (',', ')'):
                        spk.append(s[j])
                        j += 1
                    shows.append((' '.join(spk), 'ask' if tk in ASK3 else 'line'))
            if not shows:
                continue
            branchy = any(k in s for k in ('if', 'switch', 'while', 'for', '?')) or 'Event_SkipMessages' in s
            if 'Event_SetMessageId' in s:
                continue
            self.cursor_helpers[name] = None if branchy else shows

    def find_predicates(self, mixed=False):
        for _ in range(3):   # predicates may call earlier predicates
            for name, f in self.functions.items():
                s = [x[0] for x in f.toks]
                if s[:1] == ['return'] and s[-1:] == [';'] and s.count(';') == 1 and any(x in READ for x in s):
                    d = self.parse_cond(f.toks[1:-1], {})
                    if mixed or not any(k.startswith('?') for t in d for k, _ in t):
                        # Keep opaque conditions in the Boolean expression. Discarding
                        # them before negation would incorrectly rule out valid paths.
                        self.predicates[name] = d

    # -- statements -----------------------------------------------------------------------------------------
    def analyse(self, fn, start=TRUE):
        self.fn = fn
        fn.displays, fn.sets, fn.clears, fn.calls, fn.reads, fn.direct_messages = [], [], [], [], [], []
        self.env = {}
        self.gotos = defaultdict(lambda: FALSE)
        self.breaks = []
        st = _State(start, [])
        self._block(fn.toks, 0, len(fn.toks), st)

    def _block(self, t, i, end, st):
        while i < end and st.reach:
            i = self._stmt(t, i, end, st)
        # Statements after a return still parse (labels may revive them).
        while i < end and not st.reach:
            if i + 1 < end and re.match(r'[A-Za-z_]\w*$', t[i][0]) and t[i + 1][0] == ':' and t[i][0] not in KEYWORDS:
                st.reach = self.gotos[t[i][0]]
                i += 2
                return self._block(t, i, end, st)
            i = self._skip_stmt(t, i, end)
        return i

    def _skip_stmt(self, t, i, end):
        tmp = _State(FALSE, [])
        return self._stmt(t, i, end, tmp, dry=True)

    def _paren(self, t, i):
        d = 0
        for j in range(i, len(t)):
            if t[j][0] == '(':
                d += 1
            elif t[j][0] == ')':
                d -= 1
                if d == 0:
                    return j
        return len(t) - 1

    def _brace(self, t, i):
        d = 0
        for j in range(i, len(t)):
            if t[j][0] == '{':
                d += 1
            elif t[j][0] == '}':
                d -= 1
                if d == 0:
                    return j
        return len(t) - 1

    def _stmt(self, t, i, end, st, dry=False):
        tok = t[i][0]
        if tok == '{':
            j = self._brace(t, i)
            self._block(t, i + 1, j, st) if not dry else None
            return j + 1
        if tok == ';':
            return i + 1
        if tok == 'if':
            j = self._paren(t, i + 1)
            cond = self.parse_cond(t[i + 2:j], self.env) if not dry else TRUE
            then = _State(AND(st.reach, cond), [(s, o, AND(c, cond)) for s, o, c in st.cursor])
            k = self._stmt(t, j + 1, end, then, dry)
            if k < end and t[k][0] == 'else':
                els = _State(AND(st.reach, NOT(cond)), [(s, o, AND(c, NOT(cond))) for s, o, c in st.cursor])
                k = self._stmt(t, k + 1, end, els, dry)
            else:
                els = _State(AND(st.reach, NOT(cond)), [(s, o, AND(c, NOT(cond))) for s, o, c in st.cursor])
            st.merge(then, els)
            return k
        if tok in ('while', 'for'):
            j = self._paren(t, i + 1)
            cond = lit('?loop', True)
            if tok == 'while' and not dry:
                cond = self.parse_cond(t[i + 2:j], self.env)
            body = _State(AND(st.reach, cond), list(st.cursor))
            self.breaks.append(FALSE)
            k = self._stmt(t, j + 1, end, body, dry)
            br = self.breaks.pop()
            st.reach = OR(OR(st.reach, body.reach), br)
            st.cursor = [] if body.cursor != st.cursor else st.cursor
            return k
        if tok == 'do':
            body = _State(st.reach, list(st.cursor))
            self.breaks.append(FALSE)
            k = self._stmt(t, i + 1, end, body, dry)
            br = self.breaks.pop()
            if k < end and t[k][0] == 'while':
                k = self._paren(t, k + 1) + 1
                if k < end and t[k][0] == ';':
                    k += 1
            st.reach = OR(body.reach, br)
            st.cursor = body.cursor
            return k
        if tok == 'switch':
            j = self._paren(t, i + 1)
            subject = ' '.join(x[0] for x in t[i + 2:j])
            if t[j + 1][0] != '{':
                return self._stmt(t, j + 1, end, st, dry)
            b = self._brace(t, j + 1)
            self.breaks.append(FALSE)
            base = st.reach
            cur = _State(FALSE, [])
            has_default = False
            k = j + 2
            while k < b:
                if t[k][0] in ('case', 'default'):
                    lab = []
                    m = k + 1
                    while m < b and t[m][0] != ':':
                        lab.append(t[m][0])
                        m += 1
                    has_default |= t[k][0] == 'default'
                    case = lit(f'?case {subject}=={" ".join(lab)}', True) if t[k][0] == 'case' else lit(f'?default {subject}', True)
                    cur.reach = OR(cur.reach, AND(base, case))
                    cur.cursor = cur.cursor or list(st.cursor)
                    k = m + 1
                    continue
                if cur.reach:
                    k = self._stmt(t, k, b, cur, dry)
                else:
                    k = self._skip_stmt(t, k, b)
            br = self.breaks.pop()
            st.reach = OR(OR(br, cur.reach), FALSE if has_default else base)
            st.cursor = []
            return b + 1
        if tok == 'return':
            k = i
            while k < end and t[k][0] != ';':
                k += 1
            if not dry:
                self._expr(t[i + 1:k], st)
            st.reach = FALSE
            return k + 1
        if tok == 'break':
            if self.breaks:
                self.breaks[-1] = OR(self.breaks[-1], st.reach)
            st.reach = FALSE
            return i + 2
        if tok == 'continue':
            st.reach = FALSE
            return i + 2
        if tok == 'goto':
            self.gotos[t[i + 1][0]] = OR(self.gotos[t[i + 1][0]], st.reach)
            st.reach = FALSE
            return i + 3
        if i + 1 < end and re.match(r'[A-Za-z_]\w*$', tok) and t[i + 1][0] == ':' and tok not in KEYWORDS:
            st.reach = OR(st.reach, self.gotos[tok])
            return i + 2
        # Expression or declaration up to ';' at depth 0.
        k, d = i, 0
        while k < end:
            if t[k][0] in '([{':
                d += 1
            elif t[k][0] in ')]}':
                d -= 1
            elif t[k][0] == ';' and d == 0:
                break
            k += 1
        if not dry:
            self._expr(t[i:k], st)
        return k + 1

    def _args(self, t, i):
        """Arguments of the call whose '(' is at i, and the index after ')'."""
        j = self._paren(t, i)
        return self._cols(t[i + 1:j]), j + 1

    def _expr(self, e, st):
        fn = self.fn
        s = [x[0] for x in e]
        # Local boolean taken from flags: x = GameFlag_Get(...) ...;
        if '=' in s:
            eq = s.index('=')
            if eq >= 1 and re.match(r'[A-Za-z_]\w*$', s[eq - 1]) and any(x in READ for x in s[eq + 1:]) and '?' not in s:
                self.env[s[eq - 1]] = self.parse_cond(e[eq + 1:], self.env)
        # The message cursor saved to a local and restored later (gFieldWork->message).
        if 'message' in s and '=' in s:
            eq = s.index('=')
            lhs, rhs = s[:eq], s[eq + 1:]
            if rhs[-3:] == ['->', 'message'][-2:] + [] or rhs[-2:] == ['->', 'message']:
                self.saved = getattr(self, 'saved', {})
                self.saved[lhs[-1]] = list(st.cursor)
                return
            if lhs[-2:] == ['->', 'message']:
                st.cursor = list(getattr(self, 'saved', {}).get(rhs[0], [])) if len(rhs) == 1 else []
                return
        n = len(e)
        idx = 0
        while idx < n:
            tk = s[idx]
            if idx + 1 < n and s[idx + 1] == '(' and re.match(r'[A-Za-z_]\w*$', tk):
                args, nxt = self._args(e, idx + 1)
                line = e[idx][1]
                if tk == 'Event_SetMessageId' and args:
                    st.cursor = self._cursor_from(args[0], st.reach)
                # These shared macros in games/tbs/include/sarah_fight.h
                # set an explicit message, display it, and advance the cursor.
                # SARAH_SAYS temporarily enables her portrait and clears the
                # speaking flag before returning; that is not a story gate.
                elif tk == 'SARAH_ISAAC_SAYS' and len(args) == 1:
                    st.cursor = self._cursor_from(args[0], st.reach)
                    self._show([[('ACTOR_PARTY_LEADER', line)]], st, line, 'line')
                elif tk == 'SARAH_SAYS' and len(args) == 2:
                    st.cursor = self._cursor_from(args[1], st.reach)
                    self._show([args[0]], st, line, 'line')
                    key = self.fkey('FLAG_DARK_SARAH_SPEAKING')
                    st.reach = force(st.reach, key, False)
                    st.cursor = [(sym, off, force(c, key, False)) for sym, off, c in st.cursor]
                elif tk in SHOW and args:
                    self._show(args, st, line, 'line')
                elif tk in ASK3 and args:
                    self._show(args, st, line, 'ask')
                elif tk == 'Event_SkipMessages' and args:
                    try:
                        c = int(' '.join(x[0] for x in args[0]), 0)
                        st.cursor = [(sym, off + c, cnd) for sym, off, cnd in st.cursor]
                    except ValueError:
                        st.cursor = []
                elif tk in SETF | CLRF and args:
                    a = [x[0] for x in args[0]]
                    key = self.fkey(a[0]) if len(a) == 1 and a[0].startswith('FLAG_') else ('?' + ''.join(a))
                    (fn.sets if tk in SETF else fn.clears).append((key, st.reach, line))
                    if not key.startswith('?'):
                        st.reach = force(st.reach, key, tk in SETF)
                        st.cursor = [(sym, off, force(c, key, tk in SETF)) for sym, off, c in st.cursor]
                elif tk in READ:
                    a = [x[0] for x in args[0]] if args else []
                    if len(a) == 1 and a[0].startswith('FLAG_'):
                        fn.reads.append((self.fkey(a[0]), st.reach, line))
                elif tk in self.functions or tk.startswith(fn.name.split('_')[0] + '_'):
                    fn.calls.append((tk, st.reach, line))
                    helper = getattr(self, 'cursor_helpers', {}).get(tk, False)
                    if helper is None:
                        st.cursor = []
                    elif helper:
                        for spk, kind in helper:
                            self._show([[(spk, line)]], st, line, kind)
                    # A helper handed a message: record it as a direct reference under this path.
                    for a in args:
                        for x in a:
                            if x[0].startswith('Msg') and x[0][3:4].isupper():
                                fn.direct_messages.append((x[0], st.reach, line, tk))
                elif tk not in KEYWORDS:
                    for a in args:
                        for x in a:
                            if x[0].startswith('Msg') and x[0][3:4].isupper() and tk not in ('MSGNO',):
                                fn.direct_messages.append((x[0], st.reach, line, tk))
                idx += 1
                continue
            idx += 1

    def _cursor_from(self, arg, reach):
        s = [x[0] for x in arg]
        if '?' in s and ':' in s:
            q = s.index('?')
            c = s.index(':', q)
            cond = self.parse_cond(arg[:q], self.env)
            a, b = [x for x in s[q + 1:c] if x.startswith('Msg')], [x for x in s[c + 1:] if x.startswith('Msg')]
            out = []
            if a:
                out.append((a[0], 0, AND(reach, cond)))
            if b:
                out.append((b[0], 0, AND(reach, NOT(cond))))
            return out
        msgs = [x for x in s if x.startswith('Msg') and x[3:4].isupper()]
        if not msgs and len(s) == 1 and s[0].isdigit():
            return [('#' + s[0], 0, reach)]          # a raw message number (resolved by the catalogue)
        if not msgs:
            return []
        off = 0
        if '+' in s:
            try:
                off = int(s[s.index('+') + 1], 0)
            except (ValueError, IndexError):
                return []
        return [(msgs[0], off, reach)]

    def _show(self, args, st, line, kind):
        spk = ' '.join(x[0] for x in args[0])
        for sym, off, cond in st.cursor:
            d = AND(cond, st.reach)
            if not d:
                continue
            self.fn.displays.append(Display(file=self.name, func=self.fn.name, line=line, symbol=sym, offset=off,
                                            speaker=spk, dnf=d, kind=kind))
            if kind == 'ask':
                for k, ans in ((1, 'yes'), (2, 'no')):
                    dd = Display(file=self.name, func=self.fn.name, line=line, symbol=sym, offset=off + k, speaker=spk,
                                 dnf=d, kind='answer')
                    dd.answer = ans
                    self.fn.displays.append(dd)
        adv = 3 if kind == 'ask' else 1
        st.cursor = [(sym, off + adv, cond) for sym, off, cond in st.cursor]



class _State:
    __slots__ = ('reach', 'cursor')

    def __init__(self, reach, cursor):
        self.reach, self.cursor = reach, cursor

    def merge(self, a, b):
        self.reach = OR(a.reach, b.reach)
        alts = {}
        # A branch that returned (or broke out) contributes no message position to what follows.
        for s, o, c in (a.cursor if a.reach else []) + (b.cursor if b.reach else []):
            alts[(s, o)] = OR(alts.get((s, o), FALSE), c)
        self.cursor = [(s, o, c) for (s, o), c in alts.items()][:8]


# ---------------------------------------------------------------------------------------------------------------
class SceneModel:
    """Every scene unit, with function contexts resolved from triggers and callers."""

    def __init__(self, root, scene_dir=None, flags=None, files=None, mixed_predicates=False):
        self.root = Path(root)
        self.flags = flags or Flags(self.root)
        scene_dir = Path(scene_dir or self.root / 'games/tbs/src/scene')
        paths = files or sorted(p for p in scene_dir.glob('*.c'))
        self.units = {}
        for p in paths:
            u = Unit(p, self.flags, self.root)
            for n, v in u.local[0].items():
                self.flags.name_of.setdefault(v, n)
                self.flags.value.setdefault(n, v)
            u.find_predicates(mixed=mixed_predicates)
            u.find_cursor_helpers()
            for f in u.functions.values():
                u.analyse(f)
            self.units[u.name] = u
        # Contexts come from triggers and callers; each function is then read again starting from its context, so
        # a flag the event sets is never contradicted by the condition that let it run. Three rounds settle helper
        # chains three calls deep.
        self._contexts(compose=True)
        for _ in range(3):
            for u in self.units.values():
                for f in u.functions.values():
                    u.analyse(f, f.context)
            self._contexts(compose=False)
        for u in self.units.values():
            for f in u.functions.values():
                u.analyse(f, f.context)

    def _contexts(self, compose=True):
        for u in self.units.values():
            entry = defaultdict(lambda: FALSE)
            self.trigger_of = getattr(self, 'trigger_of', {})
            for f in u.functions.values():
                f.triggers, f.root = [], False
            for tr in u.triggers:
                if 'presence' not in tr:
                    tr['presence'] = None
                    if tr['kind'] == 'TRIGGER_TALK' or 'ON_ACTOR' in tr['kind']:
                        tr['presence'] = u.presence(tr['subject'])
                        if tr['presence'] is not None:
                            tr['dnf'] = AND(tr['dnf'], tr['presence'])
                if tr['func'] in u.functions:
                    entry[tr['func']] = OR(entry[tr['func']], tr['dnf'])
                    u.functions[tr['func']].triggers.append(tr)
            callers = defaultdict(list)
            for f in u.functions.values():
                for callee, reach, _ in f.calls:
                    if callee in u.functions and callee != f.name:
                        callers[callee].append((f.name, reach))
            ctx = {}

            def resolve(name, stack=()):
                if name in ctx:
                    return ctx[name]
                if name in stack:
                    return TRUE
                c = entry.get(name, FALSE)
                for caller, reach in callers.get(name, ()):
                    c = OR(c, AND(resolve(caller, stack + (name,)), reach) if compose else reach)
                if not c and name not in entry and not callers.get(name):
                    c = TRUE   # a root nothing in the unit names: an entry point, setup or table callback
                    u.functions[name].root = True
                ctx[name] = c
                return c
            for name, f in u.functions.items():
                f.context = resolve(name)

    def displays(self):
        """Every shown line with its full condition (function context AND path) and its trigger rows."""
        for u in self.units.values():
            for f in u.functions.values():
                for d in f.displays:
                    yield d, d.dnf, f
            for tr in u.triggers:
                if tr['msg']:
                    yield Display(file=u.name, func=f'{tr["table"]}[{tr["kind"]} {tr["subject"]}]', line=tr['line'],
                                  symbol=tr['msg'], offset=0, speaker=tr['subject'], dnf=tr['dnf'],
                                  kind='psynergy' if 'PSYNERGY' in tr['kind'] else 'trigger'), tr['dnf'], None

    def set_sites(self):
        for u in self.units.values():
            for f in u.functions.values():
                for key, reach, line in f.sets:
                    yield key, reach, u.name, f.name, line

    def implications(self, extra=None, external_cleared=None):
        """flag -> flags it implies: B implies A when every place that sets B runs only where A holds."""
        sites = defaultdict(list)
        for key, dnf, *_ in self.set_sites():
            sites[key].append(dnf)
        cleared = {k for u in self.units.values() for f in u.functions.values() for k, *_ in f.clears}
        cleared.update(external_cleared or ())
        imp = {}
        for b, dnfs in sites.items():
            if b.startswith('?'):
                continue
            common = None
            for dnf in dnfs:
                for t in dnf:
                    pos = {k for k, v in t if v and not k.startswith('?') and k != b}
                    common = pos if common is None else common & pos
            if common:
                imp[b] = set(common)
        for b, a in (extra or {}).items():
            imp.setdefault(b, set()).update(a)
        # Transitive closure.
        changed = True
        while changed:
            changed = False
            for b in list(imp):
                add = set()
                for a in imp[b]:
                    add |= imp.get(a, set())
                if not add <= imp[b]:
                    imp[b] |= add
                    changed = True
        # Through a flag that is later cleared the chain still holds (it held when B was set), but a cleared flag
        # itself is not implied afterwards.
        return {b: {a for a in v if a not in cleared} for b, v in imp.items() if b}
