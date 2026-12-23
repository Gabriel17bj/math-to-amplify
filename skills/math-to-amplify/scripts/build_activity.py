#!/usr/bin/env python3
"""활동 명세(activity.json) → Amplify Classroom 화면 JSON + 검토·복사 페이지(HTML)

쓰는 법:  python3 build_activity.py activity.json --out 결과폴더
결과:     screens.json   화면 배열(편집기에 넣는 원본)
          검토와 복사.html  교사가 내용을 확인하고 화면을 하나씩 복사하는 페이지
오류가 하나라도 있으면 파일을 만들지 않고 종료 코드 1로 끝난다. 명세 꼴은 references/spec.md.

화면 JSON의 꼴과 CL 패턴 일부는 amplify-activities 스킬(MIT, (c) 2026 violindrumplay-oss)에서 가져와 고쳤다.
표준 라이브러리만 쓴다.
"""
import argparse, ast, html, json, math, operator, os, re, sys, uuid

ERR, WARN = [], []
err, warn = ERR.append, WARN.append
uid = lambda: str(uuid.uuid4())

# ───────────────────────── 값 계산(검산용). eval을 쓰지 않고 허용한 연산만 ─────────────────────────
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
       ast.USub: operator.neg, ast.UAdd: operator.pos}
FUN = {'sqrt': math.sqrt, 'sin': math.sin, 'cos': math.cos, 'tan': math.tan, 'ln': math.log, 'log': math.log10,
       'exp': math.exp, 'abs': abs, 'factorial': math.factorial, 'comb': math.comb, 'perm': math.perm,
       'log2': math.log2, 'asin': math.asin, 'acos': math.acos, 'atan': math.atan, 'gcd': math.gcd,
       'min': min, 'max': max}


def calc(src, env=None):
    env = {'pi': math.pi, 'e': math.e, **(env or {})}

    def go(n):
        if isinstance(n, ast.Expression):
            return go(n.body)
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return n.value
        if isinstance(n, ast.Name) and n.id in env:
            return env[n.id]
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
            return OPS[type(n.op)](go(n.operand))
        if isinstance(n, ast.BinOp):
            a, b = go(n.left), go(n.right)
            if isinstance(n.op, ast.Pow):
                if abs(b) > 200:
                    raise ValueError('지수가 너무 큼')
                return a ** b
            if type(n.op) in OPS:
                return OPS[type(n.op)](a, b)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in FUN and not n.keywords:
            return FUN[n.func.id](*map(go, n.args))
        raise ValueError(f'쓸 수 없는 식: {ast.dump(n)[:60]}')
    v = go(ast.parse(str(src).replace('^', '**'), mode='eval'))
    if isinstance(v, complex) or not math.isfinite(v):
        raise ValueError('실수 값이 아님')
    return v


def num(v):
    s = f'{v:.9f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


# ───────────────────────── 글: **굵게**, `LaTeX`, 줄바꿈 = 새 문단 ─────────────────────────
UNI = [(r'\^\{\\circ\}|\^\\circ|\\circ|\\degree', '°'), (r'\\cdots|\\ldots|\\dots', '⋯'), (r'\\cap(?![a-z])', '∩'),
       (r'\\cup(?![a-z])', '∪'), (r'\\Leftrightarrow', '⇔'), (r'\\Rightarrow', '⇒'), (r'\\subset(?![a-z])', '⊂'),
       (r'\\notin', '∉'), (r'\\in(?![a-z])', '∈'), (r'\\varnothing|\\emptyset', '∅'), (r'\\triangle', '△'),
       (r'\\therefore', '∴'), (r'\\because', '∵'), (r'\\perp', '⊥'), (r'\\parallel', '∥'),
       (r'\\[dt]frac', r'\\frac'), (r'\\displaystyle|\\limits', ''), (r'\\[,;:!]', ' '), (r'\\q?quad', ' ')]
BAD = re.compile(r'\\(text|begin|end|mathrm|mathbf|mathbb|boldsymbol|bf|rm|overrightarrow|underbrace|overbrace|array|'
                 r'subseteq|supset|exists|forall|xrightarrow|stackrel|substack|binom|tag)(?![A-Za-z])')
HAN = re.compile('[ㄱ-ㅎ가-힣]')


def tex(s, where):
    for a, b in UNI:
        s = re.sub(a, b, s)
    s = s.strip()
    m = BAD.search(s)
    if m:
        err(f'{where}: 수식에서 `\\{m.group(1)}`는 Amplify 메모에 안 보임 → 다른 꼴로: {s[:50]}')
    if HAN.search(s):
        err(f'{where}: 수식 안에 한글이 있음 → 한글은 역따옴표 밖으로: {s[:50]}')
    if s.count('{') != s.count('}'):
        err(f'{where}: 수식의 중괄호 짝이 안 맞음: {s[:50]}')
    if len(re.findall(r'\\left(?![a-z])', s)) != len(re.findall(r'\\right(?![a-z])', s)):
        err(f'{where}: \\left 와 \\right 의 수가 다름: {s[:50]}')
    return s


def clean(s, where):
    """글 전체를 다듬고 살핀다. 반환값은 같은 표기의 글"""
    s = str(s or '').strip('\n')
    if s.count('`') % 2:
        err(f'{where}: 역따옴표(`) 짝이 안 맞음: {s[:50]}')
        return s
    if re.search(r'(?<!\\)\$', re.sub(r'`[^`]*`', '', s)):
        err(f'{where}: 수식은 $…$ 가 아니라 역따옴표 `…` 로 감쌈: {s[:50]}')
    for b in re.findall(r'\*\*(.+?)\*\*', s):
        if '`' in b:
            err(f'{where}: 굵게(**) 안에 수식이 있음 → 수식을 굵게 밖으로: {b[:40]}')
    bare = re.sub(r'`[^`]*`', '', s)
    if re.search(r'\\[a-zA-Z]+|[A-Za-z0-9]\^|_\{', bare):
        err(f'{where}: 역따옴표 밖에 수식이 있음: {bare[:60]}')
    return re.sub(r'`([^`]*)`', lambda m: '`' + tex(m.group(1), where) + '`', s)


def inline(s):
    out = []
    for p in re.split(r'(`[^`]+`|\*\*[^*]+\*\*)', s):
        if not p:
            continue
        if p[0] == '`':
            out.append({'type': 'mq', 'content': [{'type': 'text', 'text': p[1:-1]}]})
        elif p[:2] == '**':
            out.append({'type': 'text', 'text': p[2:-2], 'marks': [{'type': 'strong'}]})
        else:
            out.append({'type': 'text', 'text': p})
    return out


def doc(s, attrs=True):
    rows = []
    for line in s.split('\n'):
        d = {'type': 'paragraph'}
        if attrs:
            d['attrs'] = {'alignment': 'left'}
        if line.strip():
            d['content'] = inline(line)
        rows.append(d)
    return {'type': 'doc', 'content': rows}


def cl(s):
    """CL 문자열: 굵게는 안 되고, 역슬래시는 두 번, 큰따옴표는 쓸 수 없음"""
    s = s.replace('**', '')
    s = re.sub(r'"([^"]*)"', r'‘\1’', s).replace('"', '’')
    return '"' + s.replace('\\', '\\\\').replace('${', '$ {') + '"'


# ───────────────────────── 컴포넌트 ─────────────────────────
PREFIX = ''
SEEN = set()


def name(a):
    a = PREFIX + a
    if a in SEEN:
        err(f'이름이 겹침: {a}')
    SEEN.add(a)
    return a


def note(text='', script='', role=''):
    d = {'text': '', 'background': {'type': 'blank'}, 'noteType': 'note', 'id': uid(),
         'doc': json.dumps(doc(text), ensure_ascii=False, separators=(',', ':'))}
    if script:
        d['script'] = script
    return {'exhibit/text': d, '_view': {'k': 'note', 'text': text, 'role': role}}


def text_in(alias, peer, skip=False):
    """skip: 채점 칸과 한 화면에 있는 글 칸. 대시보드 판정에서 빼지 않으면 다 맞아도 ✓ 대신 ●가 뜬다"""
    return {'input/text': {**({'script': 'readOnly: true'} if skip else {}), 'showPeerResponses': bool(peer), 'shouldShowUploadAudioButton': False,
                           'shouldShowUploadImageButton': True, 'shouldShowTypeMathButton': True,
                           'shouldShowLargeBoxButton': True, 'shouldShowTextFormattingButton': False,
                           'id': uid(), 'alias': alias}, '_view': {'k': 'text', 'peer': bool(peer)}}


def math_in(alias, correct):
    return {'input/expression': {'showPeerResponses': False, 'explainResponse': False, 'id': uid(), 'alias': alias,
                                 'script': 'correct: ' + correct}, '_view': {'k': 'math'}}


def choice_in(alias, items, right):
    ids = [uid() for _ in items]
    return {'multiple-choice': {'choices': {i: {'id': i, 'text': t} for i, t in zip(ids, items)}, 'choiceIds': ids,
                                'multipleChoiceType': 'simple', 'showExplanation': False, 'showPeerResponses': False,
                                'randomizeChoices': False, 'answerKey': {'choiceIds': {ids[right]: True}},
                                'id': uid(), 'alias': alias}, '_view': {'k': 'choice', 'items': items, 'right': right}}


def image(url, alt):
    return {'exhibit/image': {'alt': alt, 'img': url, 'id': uid()}, '_view': {'k': 'image', 'url': url, 'alt': alt}}


def sketch(alias):
    return {'sketch': {'version': 2, 'background': {'type': 'graph'},
                       'calculatorState': {'version': 11, 'randomSeed': uuid.uuid4().hex, 'graph': {
                           'viewport': {'xmin': -10, 'xmax': 10, 'ymin': -10, 'ymax': 10}, 'showGrid': False, 'showXAxis': False,
                           'showYAxis': False, 'userLockedViewport': True}, 'expressions': {'list': []}},
                       'enabledTools': {'points': False, 'line': True, 'pencil': True, 'math': True, 'text': True},
                       'isColorPickerEnabled': True, 'isClearEnabled': True, 'isEraserEnabled': True,
                       'aspectRatio': '16:9', 'id': uid(), 'alias': alias}, '_view': {'k': 'sketch'}}


# ───────────────────────── 그래프(조작 패널) ─────────────────────────
COLORS = ['#c74440', '#2d70b3', '#388c46', '#6042a6', '#fa7e19']
VAR = re.compile(r'[A-Za-z](_\{[A-Za-z0-9]+\})?$')


def top_comma(s):
    d = 0
    for i, c in enumerate(s):
        d += (c in '([{') - (c in ')]}')
        if c == ',' and d == 0:
            return i
    return -1


def fit(l):
    """괄호에 \\left \\right를 붙인다(이미 있으면 그대로)"""
    l = re.sub(r'(?<!\\left)(?<!\\right)(?<!\\)([()\[\]])', lambda m: ('\\left' if m[1] in '([' else '\\right') + m[1], l)
    return re.sub(r'(?<!\\left)(?<!\\right)\\([{}])', lambda m: ('\\left' if m[1] == '{' else '\\right') + '\\' + m[1], l)


def glat(l, where):
    if re.search(r'\\ne(?![a-z])|\\neq', l):
        err(f'{where}: 그래프 식에 \\ne 를 쓰면 안 그려짐 → 부등식 두 개로: {l}')
    if re.search(r'\\(le|ge|cdot|pi)(?=[A-Za-z])(?!ft|q)', l):
        err(f'{where}: 명령 뒤에 빈칸이 없음(\\le b 처럼): {l}')
    if re.search(r'\d\s*(\\left)?\[', l) and '_' not in l:
        err(f'{where}: 수 바로 뒤의 [ 는 오류 → \\cdot 을 넣음: {l}')
    if HAN.search(l):
        err(f'{where}: 그래프 식에 한글이 있음(label에 씀): {l}')
    return fit(l)


def graph(alias, g, where, start=None):
    try:
        (x0, x1), (y0, y1) = g['x'], g['y']
        x0, x1, y0, y1 = map(float, (x0, x1, y0, y1))
    except Exception:
        err(f'{where}: graph에 "x":[왼쪽,오른쪽], "y":[아래,위] 범위가 있어야 함')
        return note('')
    sliders, info = g.get('sliders', []), g.get('info', [])
    calcs, info = [d['calc'] for d in info if d.get('calc')], [] if g.get('hide_info') else info
    panel = bool(sliders or info)
    H = y1 - y0
    W = (x1 - x0) / (0.52 if panel else 1)
    if g.get('square'):
        # 화면 칸은 가로:세로 1.34. 모자라는 쪽을 넓혀 원·직각이 찌그러지지 않게 함
        if W < 1.34 * H:
            add = (1.34 * H * (0.52 if panel else 1) - (x1 - x0)) / 2
            x0, x1, W = x0 - add, x1 + add, 1.34 * H
        else:
            add = (W / 1.34 - H) / 2
            y0, y1, H = y0 - add, y1 + add, W / 1.34
    xmax = x0 + W
    L, view = [], {'k': 'graph', 'sliders': [], 'info': []}
    ex = lambda latex, **k: L.append({'type': 'expression', 'id': str(len(L) + 1), 'latex': latex, **k})
    hard = lambda s: {'hardMin': True, 'hardMax': True, 'min': num(s['min']), 'max': num(s['max']), 'step': num(s['step'])}
    for s in sliders:
        v = s.get('var', '')
        if not VAR.match(v) or v in ('e', 'r', 't', 'x', 'y', 'i'):
            err(f'{where}: 슬라이더 이름 "{v}"은 못 씀(한 글자 또는 a_{{1}} 꼴, e r t x y i 제외)')
        for k in ('min', 'max', 'step', 'value'):
            if not isinstance(s.get(k), (int, float)):
                err(f'{where}: 슬라이더 {v}에 {k}(수)가 없음')
                return note('')
        if not s['min'] <= s['value'] <= s['max'] or s['step'] <= 0:
            err(f'{where}: 슬라이더 {v}의 처음 값이나 간격이 범위와 안 맞음')
        ex(f"{v}={num(s['value'])}", hidden=True, slider=hard(s))
        view['sliders'].append(f"{s.get('label', v)} ({num(s['min'])} ~ {num(s['max'])}, 간격 {num(s['step'])})")
    for c in calcs:
        ex(glat(c, where), hidden=True)
    for d in g.get('define', []):
        ex(glat(d, where), hidden=True)
    for n, d in enumerate(g.get('draw', [])):
        l = glat(d['latex'], where)
        k = {'color': d.get('color', COLORS[n % 5]), 'dragMode': 'NONE'}
        m = re.fullmatch(r'\\left\((.*)\\right\)(.*)', l, re.S)
        c = top_comma(m[1].replace('\\left', '').replace('\\right', '')) if m and not d.get('curve') else -1
        if c >= 0:   # 점: 흰 패널 위에 그려지므로 수학 영역 밖이면 지움
            X = m[1].replace('\\left', '').replace('\\right', '')[:c]
            if panel:
                l += fit('\\{%s\\le %s\\}' % (X, num(x1)))
            k['pointSize'] = str(d.get('size', 12))
        if d.get('style') in ('dashed', 'dotted'):
            k['lineStyle'] = d['style'].upper()
        if d.get('width'):
            k['lineWidth'] = str(d['width'])
        if d.get('label'):
            k.update(label=d['label'], showLabel=True, labelOrientation=d.get('at', 'above'))
        ex(l, **k)
        view.setdefault('draw', []).append(d['latex'])
    if panel:
        a, P = x1, xmax - x1
        ex(f'{num(a)}\\le x\\le {num(a + W)}\\left\\{{{num(y0 - H)}\\le y\\le {num(y1 + H)}\\right\\}}',
           color='#ffffff', dragMode='NONE', fillOpacity='1', lineOpacity='0')
        ex(f'x={num(a)}', color='#cccccc', dragMode='NONE', lineWidth='1')
        pt = lambda x, y, **k: ex(f'\\left({x},{num(round(y, 4))}\\right)', **k)
        lab = dict(showLabel=True, dragMode='NONE', pointSize='1', labelOrientation='right')
        left = num(round(a + 0.04 * P, 4))
        if sliders:
            pt(left, y1 - 0.0315 * H, color='#000000', label='◀▶ 점을 끌어 조절', **lab)
        t1, t2 = a + 0.5 * P, a + 0.93 * P
        Y = y1 - 0.0315 * H
        for i, s in enumerate(sliders):
            Y = y1 - (0.1005 + 0.0766 * i) * H
            col, v = s.get('color', COLORS[i % 5]), s['var']
            sc = (t2 - t1) / (s['max'] - s['min'])
            ex(f'y={num(round(Y, 4))}\\left\\{{{num(round(t1, 4))}\\le x\\le {num(round(t2, 4))}\\right\\}}', color=col,
               dragMode='NONE', lineStyle='DASHED', lineOpacity='0.4', lineWidth='2')
            pt(left, Y, color=col, label=f"{s.get('label', v)} = ${{{v}}}", **lab)
            pt(f'{num(round(t1 - s["min"] * sc, 4))}+{num(round(sc, 4))}{v}', Y, color=col, dragMode='X', pointSize='14')
        if info:
            base = Y - 0.0644 * H
            ex(f'y={num(round(base, 4))}\\left\\{{x\\ge {num(a)}\\right\\}}', color='#dddddd', dragMode='NONE', lineWidth='1')
            for j, d in enumerate(info):
                if len(re.sub(r'\$\{.*?\}', '00', d['label'])) > 24:
                    warn(f'{where}: 패널 글이 김(24자 넘음) → 잘릴 수 있음: {d["label"]}')
                pt(left, base - (0.0304 + 0.0608 * j) * H, color='#000000', label=d['label'], **lab)
                view['info'].append(d['label'])
        if len(sliders) * 0.0766 + len(info) * 0.0608 > 0.8:
            err(f'{where}: 조작·정보 줄이 너무 많아 패널을 넘침')
    st = {'version': 11, 'randomSeed': uuid.uuid4().hex,
          'graph': {'viewport': {'xmin': round(x0, 4), 'xmax': round(xmax, 4), 'ymin': round(y0, 4), 'ymax': round(y1, 4)},
                    **{k: g.get('axes', True) for k in ('showGrid', 'showXAxis', 'showYAxis', 'xAxisNumbers', 'yAxisNumbers')},
                    'polarNumbers': False, 'userLockedViewport': True, 'squareAxes': False},
          'expressions': {'list': L}}
    return {'input/graph': {'exhibitMode': True, 'id': uid(), 'alias': alias, 'calculatorState': st,
                            'script': 'readOnly: true'}, '_view': view}


# ───────────────────────── 문항 채점 ─────────────────────────
SCORE = []     # (표시 이름, 제출 조건, 정답 조건)
KEY = []       # 정답표


def between(e, v, tol):
    return f'{e} > {num(v - tol)} and {e} < {num(v + tol)}'


def answer_cond(alias, a, where):
    """답 하나의 정답 조건(CL)과 보여 줄 정답"""
    kind = a.get('type', 'number')
    if kind == 'number':
        v = calc(a['answer'])
        if 'verify' not in a:
            err(f'{where}: verify(문제 조건에서 다시 계산한 식)가 없음 → 검산을 건너뛸 수 없음')
        else:
            w = calc(a['verify'])
            if abs(v - w) > 1e-7 * max(1, abs(v)):
                err(f'{where}: 검산 불일치! 정답 {num(v)} ≠ 검산 {num(w)}')
        tol = float(a.get('tolerance', max(abs(v) * 1e-6, 1e-6)))
        c = between(f'numericValue({alias}.latex)', v, tol)
        if a.get('strict'):   # 26x 를 26으로 읽는 것을 막음(계수·기울기를 묻는 칸)
            f = f'simpleFunction({alias}.latex,"x").evaluateAt'
            c += f' and {f}(1) = {f}(2)'
        return f'({c})', a.get('show') or (f'`{num(v)}`' if abs(v - round(v, 6)) < 1e-9 else f"{a['answer']}")
    if kind == 'expression':
        vs = a.get('vars', ['x'])
        if len(vs) != 1:
            err(f'{where}: 식 답은 문자 하나만 지원함 → 계수를 나누어 물음')
            return '(false)', ''
        got = []
        for p in (2, 3, 5, -4, 7, -1, 11, 0.5):
            try:
                v = calc(a['answer'], {vs[0]: p})
                if 'verify' in a and abs(v - calc(a['verify'], {vs[0]: p})) > 1e-6 * max(1, abs(v)):
                    err(f'{where}: 검산 불일치! {vs[0]}={p}에서 값이 다름')
                got.append(between(f'simpleFunction({alias}.latex,"{vs[0]}").evaluateAt({num(p)})', v, max(abs(v) * 1e-6, 1e-6)))
            except (ValueError, ZeroDivisionError):
                continue
            if len(got) == 5:
                break
        if 'verify' not in a:
            err(f'{where}: verify(다른 방법으로 얻은 같은 식)가 없음')
        if len(got) < 3:
            err(f'{where}: 식을 견줄 점이 모자람')
        return '(' + ' and '.join(got) + ')', a.get('show') or a['answer']
    err(f'{where}: 모르는 답 종류 {kind}')
    return '(false)', ''


def problem(p, no, where, label):
    """문항 하나 → (컴포넌트들, 교사 팁). 답 → 피드백 메모까지"""
    out, tips = [], {}
    prompt = clean(p.get('prompt'), where)
    if not prompt:
        err(f'{where}: prompt(발문)가 없음')
    sol, hint = clean(p.get('solution'), where + ' 풀이'), clean(p.get('hint'), where + ' 힌트')
    if not sol:
        err(f'{where}: solution(풀이)이 없음')
    if not hint:
        err(f'{where}: hint(힌트)가 없음')
    head = f"🧩 **{label}**\n{prompt}"
    if re.search(r'그림|(다음|위|아래|오른쪽|왼쪽|주어진) (그래프|도형|표)', prompt) and not (p.get('figure') or p.get('graph')):
        warn(f'{where}: 발문이 그림·그래프를 가리키는데 figure나 graph가 없음')
    if re.search(r'전개|인수분해', prompt) and any(a.get('type') == 'expression' for a in p.get('answers', [])):
        warn(f'{where}: 전개·인수분해는 문제의 식을 그대로 써도 정답이 됨 → 계수를 묻는 꼴로 바꾸기')
    if p.get('sketch'):
        pass
    if 'choices' in p:
        ch = [clean(c, where + ' 보기') for c in p['choices']]
        r = p.get('answer')
        if not isinstance(r, int) or not 1 <= r <= len(ch):
            err(f'{where}: 객관식 answer는 정답 보기의 번호(1부터)')
            r = 1
        if not p.get('verify_note'):
            err(f'{where}: 객관식에는 verify_note(다른 보기가 왜 아닌지)가 있어야 함')
        marks = '①②③④⑤⑥⑦⑧'
        if any('`' in c for c in ch):     # 보기 단추에는 수식이 안 들어가므로 보기 글은 메모에
            head += '\n\n' + '\n'.join(f'{marks[i]} {c}' for i, c in enumerate(ch))
            items = [marks[i] for i in range(len(ch))]
        else:
            items = [f'{marks[i]} {c}' for i, c in enumerate(ch)]
        a = name(f'ans{no}')
        out += [note(head), choice_in(a, items, r - 1)]
        out.append(note('', f'hidden: not({a}.submitted)\ncontent:\n  when {a}.matchesKey ' + cl(f'✅ 정답이에요!\n📝 풀이: {sol}')
                        + '\n  otherwise ' + cl(f'🤔 다시 생각해 보세요.\n💡 힌트: {hint}'), role=f'제출 뒤: ✅ 풀이 / 🤔 힌트 — {hint}'))
        SCORE.append((label, f'{a}.submitted', f'{a}.matchesKey'))
        shown = f'{marks[r - 1]} {ch[r - 1]}'
    elif p.get('answers'):
        out.append(note(head))
        conds, subs, shown, als = [], [], [], []
        for j, a in enumerate(p['answers'], 1):
            w = f'{where} 답 {j}'
            al = name(f'ans{no}_{j}')
            try:
                c, s = answer_cond(al, a, w)
            except Exception as x:
                err(f'{w}: 답을 계산할 수 없음({x}): {a.get("answer")}')
                c, s = '(false)', ''
            lb = clean(a.get('label', '답 ='), w)
            out += [note(lb), math_in(al, c[1:-1])]
            conds.append(c), subs.append(f'{al}.submitted'), als.append(al)
            shown.append((lb + ' ' if len(p['answers']) > 1 else '') + clean(s, w))
        ok, sub = ' and '.join(conds), ' and '.join(subs)
        out.append(note('', f'hidden: not({sub})\ncontent:\n  when {ok} ' + cl(f'✅ 정답이에요!\n📝 풀이: {sol}')
                        + f'\n  when {als[-1]}.submitCount >= 2 ' + cl(f'🤔 아직 아니에요. 풀이를 보고 어디서 달라졌는지 찾아보세요.\n📝 풀이: {sol}')
                        + '\n  otherwise ' + cl(f'🤔 다시 생각해 보세요.\n💡 힌트: {hint}'),
                        role=f'제출 뒤: ✅ 풀이 / 🤔 힌트 → 두 번째부터 풀이 — 힌트: {hint}'))
        SCORE.append((label, sub, ok))
        shown = ', '.join(shown)
    else:     # 서술형: 채점하지 않고 모범 답안 공개
        a = name(f'ans{no}')
        out += [note(head), text_in(a, False), note('', f'hidden: not({a}.submitted)\ncontent: ' + cl(f'📘 모범 답안과 비교해 보세요.\n{sol}'),
                                                   role='제출 뒤: 📘 모범 답안')]
        shown = '(서술형 · 교사가 확인)'
    tips['teacher-moves'] = f'힌트: {hint}' + (f"\n발문: {clean(p['ask'], where)}" if p.get('ask') else '') \
        + (f"\n출처: {clean(p['source'], where)}" if p.get('source') else '')
    tips['sample-responses'] = f'정답: {shown}\n풀이: {sol}' + (f"\n{clean(p['verify_note'], where)}" if p.get('verify_note') else '')
    KEY.append((label, shown, sol, p.get('source', '')))
    return out, tips


# ───────────────────────── 화면 ─────────────────────────
STEPS = []


def screen(title, left, right=None, tips=None, cw=None, todo=None):
    rows = lambda c: {'linearlayout': {'mainType': 'rows', 'components': [{k: v for k, v in x.items() if k != '_view'} for x in c]}}
    tips = {k: v for k, v in (tips or {}).items() if v}
    s = {'type': 'two-column', 'id': uid(), 'title': title,
         'teacherTips': {k: {'schemaKey': 'document', 'version': 3, 'content': doc(v, False)} for k, v in tips.items()},
         'root': {'linearlayout': {'mainType': 'columns', 'components': [rows(left)] + ([rows(right)] if right else [])}},
         'alignment': 'default', 'columnWidth': cw or ('two-third' if right else 'one-third')}
    STEPS.append({'step': s, 'title': title, 'left': [x['_view'] for x in left], 'right': [x['_view'] for x in right or []],
                  'tips': tips, 'todo': todo})


def many(n, i):
    return f' ({i}/{n})' if n > 1 else ''


def build(A):
    title = A.get('title') or err('title(활동 제목)이 없음') or '활동'
    C = lambda k, w=None: clean(A.get(k), w or k)
    q = C('question', '핵심 질문')
    # 표지
    t = [f"**{A['unit']}**" if A.get('unit') else '']
    if q:
        t += ['🎯 **핵심 질문**', q, '']
    if A.get('idea'):
        t += ['🧭 핵심 아이디어: ' + C('idea'), '']
    if A.get('standard'):
        t += ['**📌 성취기준**', C('standard'), '']
    if A.get('previous'):
        t += ['🔁 **지난 시간**', C('previous')]
    if A.get('intro'):
        t += [C('intro')]
    screen(title, [note('\n'.join(t).strip('\n'))],
           tips={'teacher-moves': clean(A.get('teacher_notes'), '교사 안내')})
    # 1 예상
    if A.get('predict'):
        screen('💭 1단계 · 질문하기: 배우기 전 내 예상', [note('**배우기 전, 내 예상**\n' + C('predict', '예상')), text_in(name('predict'), False)])
    # 2 탐색
    facts, ex = [], A.get('explore', [])
    for i, e in enumerate(ex, 1):
        w = f'탐색 {i}'
        ti = clean(e.get('title', '탐색'), w)
        L = [note(f"🔍 **{ti}**\n{clean(e.get('guide'), w)}"), graph(name(f'graph{i}'), e.get('graph', {}), w)]
        R, samples = [], []
        for x in e.get('questions', []):
            x = x if isinstance(x, dict) else {'q': x}
            n = len(facts) + 1
            facts.append(name(f'fact{n}'))
            R += [note(f"**질문 {n}.** {clean(x['q'], w)}"), text_in(facts[-1], False)]
            if x.get('sample'):
                samples.append(f"질문 {n} 예시: {clean(x['sample'], w)}")
            else:
                warn(f'{w} 질문 {n}: 예시 답(sample)이 없음')
        if len(e.get('questions', [])) > 3:
            warn(f'{w}: 한 화면에 질문이 4개 이상 → 나누기')
        if not R:
            err(f'{w}: questions가 없음')
        screen(f'🔍 2단계 · 탐색하기{many(len(ex), i)}: {ti}', L, R, {'teacher-moves': clean(e.get('ask'), w), 'sample-responses': '\n'.join(samples)})
    # 2 미션
    ms = A.get('missions', [])
    for i, m in enumerate(ms, 1):
        w = f'미션 {i}'
        g = m.get('graph') or (ex[-1].get('graph') if ex else {})
        al = name(f'mg{i}')
        sl = {s.get('var'): s for s in g.get('sliders', [])}
        cond, already = [], True
        for v, val in m.get('target', {}).items():
            if v not in sl:
                err(f'{w}: target의 {v}가 그래프 슬라이더에 없음')
                continue
            s = sl[v]
            k = (val - s['min']) / s['step']
            if abs(k - round(k)) > 1e-6 or not s['min'] <= val <= s['max']:
                err(f'{w}: {v}={val}은 끌어서 맞출 수 없는 값(범위 {s["min"]}~{s["max"]}, 간격 {s["step"]})')
            already &= abs(s['value'] - val) < 1e-9
            cond.append('(' + between(f'{al}.number("{v}")', val, 0.0001) + ')')
        if not cond:
            err(f'{w}: target(맞출 값)이 없음')
        if already:
            warn(f'{w}: 처음부터 미션이 완료된 상태임')
        body, tips = [], {}
        KEYN = len(KEY)
        if m.get('problem'):
            comps, tips = problem(m['problem'], f'm{i}', w, '탐구 실습' + many(len(ms), i))
            comps[0] = note(comps[0]['_view']['text'].replace('🧩 **' + '탐구 실습' + many(len(ms), i) + '**\n', '**문제.** ', 1))
            body = comps
        else:
            err(f'{w}: problem(미션 상태에서 풀 문제)이 없음')
        R = [note('', 'content:\n  when ' + ' and '.join(cond or ['false']) + ' "✅ 미션 완료! 이 상태에서 아래 문제를 풀어 보세요."\n  otherwise "⏳ 아직이에요. 점을 끌어 조건을 맞춰 보세요."',
                  role='조건을 맞추면 ⏳ → ✅ 미션 완료!')] + body
        if m.get('rule', True):
            R += [note('📝 조작하면서 발견한 규칙을 한 문장으로 적어 보세요.'), text_in(name(f'find{i}'), True, True)]
        screen(f"🎯 2단계 · 탐구 실습{many(len(ms), i)}: {clean(m.get('title', ''), w)}".rstrip(': '),
               [note(f"🎯 **탐구 실습** · 직접 조작하며 확인해요\n{clean(m.get('guide'), w)}"), graph(al, {**g, 'hide_info': not m.get('show_info')}, w)], R, tips)
    # 3 개념화
    cs = A.get('concepts', [])
    for i, c in enumerate(cs, 1):
        w = f'개념 질문 {i}'
        c = c if isinstance(c, dict) else {'q': c}
        L = []
        if i == 1 and facts:
            d = ''.join(f'a{j} = when isBlank({f}.content) "(아직 쓰지 않았어요)" otherwise {f}.content\n' for j, f in enumerate(facts))
            L.append(note('', d + 'content: "📌 탐색하기에서 내가 발견한 것\n' + '\n'.join('①②③④⑤⑥⑦⑧'[j % 8] + ' ${a%d}' % j for j in range(len(facts)))
                          + '\n\n👉 위 발견이 아래 질문과 어떻게 연결되는지 생각해 보세요."', role='📌 탐색하기에서 내가 쓴 답이 여기에 모여요'))
        L += [note(f"💡 **개념적 질문 {i}** · 왜 그럴까\n{clean(c['q'], w)}"), text_in(name(f'concept{i}'), True)]
        if not c.get('sample'):
            warn(f'{w}: 예시 답(sample)이 없음')
        screen(f'💡 3단계 · 개념화하기{many(len(cs), i)}', L, None, {'teacher-moves': clean(c.get('ask'), w), 'sample-responses': clean(c.get('sample'), w)})
    if A.get('generalization'):
        g = C('generalization', '일반화')
        a = name('gen')
        screen('✍️ 3단계 · 일반화하기', [note('지금까지 찾은 사실과 이유를 모아 **한 문장의 일반화**로 써 보세요.'), text_in(a, True),
               note('', f'hidden: not({a}.submitted)\ncontent: ' + cl('📘 모범 문장과 비교해 보세요.\n' + g), role='제출 뒤: 📘 ' + g)], None, {'sample-responses': g})
    ds = A.get('debates', [])
    for i, d in enumerate(ds, 1):
        w = f'논쟁 질문 {i}'
        d = d if isinstance(d, dict) else {'q': d}
        screen(f'⚖️ 3단계 · 논쟁적 질문{many(len(ds), i)}',
               [note(f"⚖️ **논쟁적 질문 {i}** · 정답이 하나가 아닐 수 있어요\n{clean(d['q'], w)}\n\n내 입장과 근거를 쓰고, 제출한 뒤 친구들의 생각을 읽어 보세요."),
                text_in(name(f'debate{i}'), True)], None, {'teacher-moves': clean(d.get('ask'), w), 'sample-responses': clean(d.get('sample'), w)})
    # 4 적용
    ps = A.get('problems', [])
    stage = '🧩 4단계 · 적용과 전이' if (ex or cs) else '🧩 문제 풀기'
    for i, p in enumerate(ps, 1):
        w = f'문제 {i}'
        body, tips = problem(p, str(i), w, p.get('label') or f'문제 {i}')
        if p.get('graph'):
            screen(stage + many(len(ps), i), [graph(name(f'pg{i}'), p['graph'], w)], body, tips)
        elif p.get('figure'):
            f = p['figure']
            alt = f.get('alt') or err(f'{w}: figure에 alt(그림 설명)가 없음') or ''
            if f.get('url'):
                screen(stage + many(len(ps), i), [image(f['url'], alt)], body, tips, 'default')
            else:
                screen(stage + many(len(ps), i), body, None, tips, todo={'alt': alt, 'file': f.get('file'), 'where': f.get('where', '')})
        elif p.get('sketch'):
            screen(stage + many(len(ps), i), [note('✏️ 풀이를 써 보세요.'), sketch(name(f'work{i}'))], body, tips, 'default')
        else:
            screen(stage + many(len(ps), i), body, None, tips)
    # 결과
    if len(SCORE) >= 2 and A.get('score', True):
        s = ''
        for i, (_, sub, ok) in enumerate(SCORE, 1):
            s += f'r{i} = when {sub} and {ok} "✅ 정답" when {sub} "❌ 오답" otherwise "⬜ 미제출"\n'
            s += f'k{i} = when {sub} and {ok} 1 otherwise 0\n'
        s += 'score = numericValue("' + '+'.join('${k%d}' % i for i in range(1, len(SCORE) + 1)) + '")\n'
        s += 'content: "' + '\n'.join(f'{i}. {l} : ${{r{i}}}' for i, (l, _, _) in enumerate(SCORE, 1)) + f'\n\n점수: ${{score}} / {len(SCORE)}"'
        screen('📊 자동 채점 결과', [note('📊 **자동 채점 결과**\n❌ 문항은 해당 화면으로 돌아가 다시 풀어 보세요.'),
               note('', s, role='\n'.join(f'{i}. {l} : ✅ / ❌ / ⬜' for i, (l, _, _) in enumerate(SCORE, 1)) + f'\n점수: ○ / {len(SCORE)}')],
               None, {'teacher-moves': '교사 대시보드에서도 문항별 정답(✓)·오답(✗)이 자동으로 표시됩니다.'})
    # 5 성찰
    rs = A.get('reflect', [])
    if rs:
        L = []
        if A.get('predict'):
            L.append(note('', f'p0 = when isBlank({PREFIX}predict.content) "(쓰지 않았어요)" otherwise {PREFIX}predict.content\ncontent: "💭 처음에 내가 한 예상\n${{p0}}"',
                          role='💭 처음에 내가 한 예상이 여기에 보여요'))
        for i, r in enumerate(rs, 1):
            L += [note('🪞 ' + clean(r, f'성찰 {i}')), text_in(name(f'reflect{i}'), False)]
        if q and '`' not in q:
            L.append(note(f'🎯 처음 질문으로 돌아가요: **{q}**'))
        elif q:
            L.append(note(f'🎯 처음 질문으로 돌아가요: {q}'))
        screen('🪞 성찰하기' if not (ex or cs) else '🪞 5단계 · 성찰하기', L)
    return title


# ───────────────────────── 끝 점검 ─────────────────────────
def last_check():
    run = 0
    for i, s in enumerate(STEPS, 1):
        view = s['left'] + s['right']
        kinds = [v['k'] for v in view]
        writing = 'text' in kinds and 'graph' not in kinds and 'math' not in kinds and 'choice' not in kinds
        run = run + 1 if writing else 0
        if run == 5:
            warn(f'{i}번 화면까지 글쓰기 화면이 5장 이어짐 → 줄이거나 문제·객관식을 섞기')
        for v in view:
            m = re.search(r'QR|다음 쪽|\d+\s*쪽|위의? 예제|아래 그림|오른쪽 그림|왼쪽 그림', v.get('text', ''))
            if m:
                warn(f'{i}번 화면: 교재에만 있는 말이 남음 "{m.group(0)}"')
    if not 3 <= len(STEPS) <= 20:
        warn(f'화면이 {len(STEPS)}장임(한 차시 권장 8~16장)')


def page(title, steps, tpl):
    data = []
    for s in steps:
        t = s['todo']
        if t and t.get('file') and os.path.exists(t['file']):
            import base64
            ext = os.path.splitext(t['file'])[1].lower().strip('.').replace('jpg', 'jpeg')
            t = {**t, 'src': f'data:image/{ext};base64,' + base64.b64encode(open(t['file'], 'rb').read()).decode()}
        if t:
            t = {k: v for k, v in t.items() if k != 'file'}
        data.append({'title': s['title'], 'left': s['left'], 'right': s['right'], 'tips': s['tips'], 'todo': t,
                     'copy': json.dumps(wrap(s['step']), ensure_ascii=False)})
    blob = json.dumps({'title': title, 'screens': data, 'key': KEY, 'warn': WARN}, ensure_ascii=False).replace('<', '\\u003c')
    kx = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'katex.min.js'), encoding='utf8').read()
    return tpl.replace('__TITLE__', html.escape(title)).replace('__KATEX__', kx.replace('</script', '<\\/script')).replace('__DATA__', blob)


# 파일을 올릴 수 없는 브라우저 도구용: 화면을 짧게 줄여 JS 한 덩어리로(풀면 screens.json과 같은 내용, check로 확인)
UNPACK = r'''const u=()=>crypto.randomUUID();
const il=l=>l.split(/(`[^`]+`|\*\*[^*]+\*\*)/).filter(Boolean).map(p=>p[0]=='`'?{type:'mq',content:[{type:'text',text:p.slice(1,-1)}]}:p.startsWith('**')?{type:'text',text:p.slice(2,-2),marks:[{type:'strong'}]}:{type:'text',text:p});
const dc=(s,a)=>({type:'doc',content:s.split('\n').map(l=>({type:'paragraph',...(a?{attrs:{alignment:'left'}}:{}),...(l.trim()?{content:il(l)}:{})}))});
const mk=c=>{const [k,a,b,x]=c;
if(k=='n')return{'exhibit/text':{text:'',background:{type:'blank'},noteType:'note',id:u(),doc:JSON.stringify(dc(a,1)),...(b?{script:b}:{})}};
if(k=='t')return{'input/text':{showPeerResponses:!!b,shouldShowUploadAudioButton:false,shouldShowUploadImageButton:true,shouldShowTypeMathButton:true,shouldShowLargeBoxButton:true,shouldShowTextFormattingButton:false,id:u(),alias:a,...(x?{script:'readOnly: true'}:{})}};
if(k=='m')return{'input/expression':{showPeerResponses:false,explainResponse:false,id:u(),alias:a,script:b}};
if(k=='g')return{'input/graph':{exhibitMode:true,id:u(),alias:a,calculatorState:{...G[b],randomSeed:u().replace(/-/g,'')},script:'readOnly: true'}};
return JSON.parse(JSON.stringify(a).replace(/@id(\d+)/g,(m,i)=>I[i]||(I[i]=u())))};
const I={};
const rw=c=>({linearlayout:{mainType:'rows',components:c.map(mk)}});
const steps=S.map(([t,c,w,p])=>({type:'two-column',id:u(),title:t,teacherTips:Object.fromEntries(Object.entries(p).map(([k,v])=>[k,{schemaKey:'document',version:3,content:dc(v)}])),root:{linearlayout:{mainType:'columns',components:c.map(rw)}},alignment:'default',columnWidth:w}));
'''


def compact():
    graphs, out, ids = [], [], {}
    for s in STEPS:
        cols = []
        for col, views in zip(s['step']['root']['linearlayout']['components'], [s['left'], s['right']]):
            c = []
            for x, v in zip(col['linearlayout']['components'], views):
                k, d = next(iter(x.items()))
                if k == 'exhibit/text':
                    c.append(['n', v['text']] + ([d['script']] if d.get('script') else []))
                elif k == 'input/text':
                    c.append(['t', d['alias'], int(d['showPeerResponses'])] + ([1] if d.get('script') else []))
                elif k == 'input/expression':
                    c.append(['m', d['alias'], d['script']])
                elif k == 'input/graph':
                    g = {a: b for a, b in d['calculatorState'].items() if a != 'randomSeed'}
                    if g not in graphs:
                        graphs.append(g)
                    c.append(['g', d['alias'], graphs.index(g)])
                else:
                    raw = re.sub(r'[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}', lambda m: '@id%d' % ids.setdefault(m[0], len(ids)), json.dumps(x, ensure_ascii=False))
                    c.append(['r', json.loads(raw)])
            cols.append(c)
        out.append([s['title'], cols, s['step']['columnWidth'], s['tips']])
    j = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
    return f'(()=>{{const G={j(graphs)};\nconst S={j(out)};\n{UNPACK}window.__m2a=window.__m2a||{{}};window.__m2a.steps=steps;return window.__m2a.check=(o=>{{let h=0,n=0;const f=v=>{{if(v&&typeof v=="object"){{Object.keys(v).sort().forEach(k=>{{if(k!="id"&&k!="randomSeed"){{f(k);f(v[k])}}}})}}else for(const c of String(v)){{h=(h*31+c.codePointAt(0))%1000000007;n++}}}};f(o);return n+"-"+h}})(steps.map(s=>JSON.parse(JSON.stringify(s).replace(/[0-9a-f]{{8}}(-[0-9a-f]{{4}}){{3}}-[0-9a-f]{{12}}/g,"#"))))}})()'


def fingerprint(steps):
    h = n = 0

    def f(v):
        nonlocal h, n
        if isinstance(v, (dict, list)):
            for k in sorted(v) if isinstance(v, dict) else sorted(range(len(v)), key=str):
                if k not in ('id', 'randomSeed'):
                    f(k), f(v[k])
            return
        for c in {True: 'true', False: 'false'}.get(v, v) if isinstance(v, bool) else num(v) if isinstance(v, float) else str(v):
            h, n = (h * 31 + ord(c)) % 1000000007, n + 1
    f(json.loads(re.sub(r'[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}', '#', json.dumps(steps, ensure_ascii=False))))
    return f'{n}-{h}'


def wrap(step):
    return {'version': 3, 'stepConfig': {'version': 1, 'steps': [step]}, 'licenses': [], 'retailAssetIds': [], 'copyType': 'screen'}


def main():
    global PREFIX
    ap = argparse.ArgumentParser()
    ap.add_argument('spec')
    ap.add_argument('--out', default='.')
    o = ap.parse_args()
    try:
        A = json.load(open(o.spec, encoding='utf8'))
    except json.JSONDecodeError as x:
        sys.exit(f'명세 JSON을 읽을 수 없음: {x} (LaTeX 역슬래시는 \\\\ 두 번)')
    PREFIX = A.get('prefix', '')
    known = {'title', 'unit', 'question', 'idea', 'standard', 'previous', 'intro', 'teacher_notes', 'predict', 'explore', 'missions',
             'concepts', 'generalization', 'debates', 'problems', 'score', 'reflect', 'prefix'}
    for k in A.keys() - known:
        err(f'모르는 항목 "{k}" (오타?)')
    title = build(A)
    last_check()
    for w in WARN:
        print('경고 ', w)
    if ERR:
        for e in ERR:
            print('오류 ', e)
        sys.exit(1)
    os.makedirs(o.out, exist_ok=True)
    json.dump([s['step'] for s in STEPS], open(os.path.join(o.out, 'screens.json'), 'w', encoding='utf8'), ensure_ascii=False)
    open(os.path.join(o.out, 'screens.min.js'), 'w', encoding='utf8').write(compact())
    print('화면 묶음 지문(check):', fingerprint([s['step'] for s in STEPS]))
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'review.html'), encoding='utf8').read()
    f = os.path.join(o.out, re.sub(r'[^\w .\-]', ' ', title).strip() + ' 검토와 복사.html')
    open(f, 'w', encoding='utf8').write(page(title, STEPS, tpl))
    print(f'완료: 화면 {len(STEPS)}장, 자동 채점 {len(SCORE)}문항, 오류 0, 경고 {len(WARN)}')
    for i, s in enumerate(STEPS, 1):
        print(f'  {i:2} {s["title"]}' + ('  ← 그림을 직접 넣어야 함' if s['todo'] else ''))
    print(f)


if __name__ == '__main__':
    main()
