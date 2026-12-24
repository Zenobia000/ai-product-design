"""把 .pen 設計稿轉成 React 元件。用法：python tools/pen2react.py ../prodvigator-daybreak_v2.pen
會覆寫 src/generated/，手動修改請放在其他資料夾。"""
import collections, hashlib, json, math, pathlib, re, shutil, sys

doc = json.load(open(sys.argv[1], encoding='utf-8'))
out = pathlib.Path(__file__).resolve().parent.parent / 'src' / 'generated'
shutil.rmtree(out, ignore_errors=True)
(out / 'screens').mkdir(parents=True)


def kids(n):
    ch = n.get('children')
    return [c for c in ch if c.get('enabled') is not False] if isinstance(ch, list) else []


def color(v):
    return f'var(--{v[1:]})' if v.startswith('$') else v


def pascal(s):
    return ''.join(p[:1].upper() + p[1:] for p in re.split(r'[^A-Za-z0-9]+', s) if p)


def background(f):
    if isinstance(f, str):
        return {'background': color(f)}
    if not isinstance(f, dict) or f.get('enabled') is False:
        return {}
    if f['type'] == 'color':
        return {'background': color(f['color'])}
    if f['type'] == 'image':
        return {'background': f"url('/{f['url']}') center / {'contain' if f.get('mode') == 'fit' else 'cover'} no-repeat"}
    stops = ', '.join(f"{color(c['color'])} {round(c['position'] * 100, 1)}%" for c in f['colors'])
    if f.get('gradientType') == 'radial':
        size, c = f.get('size', {}), f.get('center', {})
        return {'background': f"radial-gradient(ellipse {size.get('width', 1) * 50}% {size.get('height', 1) * 50}% at "
                              f"{c.get('x', .5) * 100}% {c.get('y', .5) * 100}%, {stops})"}
    return {'background': f"linear-gradient({(360 - f.get('rotation', 0)) % 360}deg, {stops})"}


def shadows(n):
    e = n.get('effect')
    css, extra = [], {}
    for x in e if isinstance(e, list) else [e] if e else []:
        if x.get('enabled') is False:
            continue
        if x['type'] == 'shadow':
            o = x.get('offset', {})
            inset = 'inset ' if x.get('shadowType') == 'inner' else ''
            css.append(f"{inset}{o.get('x', 0)}px {o.get('y', 0)}px {x.get('blur', 0)}px {x.get('spread', 0)}px {color(x['color'])}")
        elif x['type'] in ('glass', 'background_blur'):
            extra['backdropFilter'] = f"blur({x.get('blur', x.get('radius', 0))}px)"
    return css, extra


def box(n, parent):
    """尺寸與定位。parent 是父層的排版方向：row / column / none。"""
    s = {}
    absolute = parent == 'none' or n.get('layoutPosition') == 'absolute'
    if absolute:
        s.update(position='absolute', left=n.get('x', 0), top=n.get('y', 0))
    for dim, main in (('width', 'row'), ('height', 'column')):
        v = n.get(dim)
        if isinstance(v, (int, float)):
            s[dim] = round(v, 2)
        elif isinstance(v, str) and v.startswith('fill_container'):
            if absolute:
                s[dim] = '100%'
            elif parent == main:
                s.update(flex='1 1 0')
                s['minWidth' if main == 'row' else 'minHeight'] = 0
            else:
                s['alignSelf'] = 'stretch'
    if not absolute:
        s.setdefault('position', 'relative')
        if 'flex' not in s:
            s['flexShrink'] = 0
    if n.get('opacity') is not None:
        s['opacity'] = n['opacity']
    if n.get('rotation'):
        s.update(transform=f"rotate({round(-n['rotation'], 3)}deg)", transformOrigin='0 0')
    return s


def decorate(n, s):
    s.update(background(n.get('fill')))
    r = n.get('cornerRadius')
    if r is not None:
        s['borderRadius'] = ' '.join(f'{v}px' for v in r) if isinstance(r, list) else r
    css, extra = shadows(n)
    s.update(extra)
    st, w = n.get('stroke'), n.get('strokeWidth', 1)
    if isinstance(st, str):
        c = color(st)
        if isinstance(w, dict):
            sides = {'top': '0 {}px', 'bottom': '0 -{}px', 'left': '{}px 0', 'right': '-{}px 0'}
            css += [f"inset {sides[k].format(v)} 0 0 {c}" for k, v in w.items() if v]
        elif n.get('strokeDash'):
            s['outline'] = f'{w}px dashed {c}'
            s['outlineOffset'] = -w if n.get('strokeAlignment') != 'outer' else 0
        elif n.get('strokeAlignment') == 'outer':
            css.append(f'0 0 0 {w}px {c}')
        else:
            css.append(f'inset 0 0 0 {w}px {c}')
    if css:
        s['boxShadow'] = ', '.join(css)


def style(s):
    return 'style={{' + ', '.join(f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in s.items()) + '}}'


icons_used = collections.defaultdict(set)


def arc(n, s):
    w, h = n['width'], n['height']
    start, sweep = n.get('startAngle', 0), n.get('sweepAngle', 360)
    inner = n.get('innerRadius', 0)
    cx, cy = w / 2, h / 2

    def pt(a, k):
        return f'{cx + cx * k * math.cos(math.radians(a)):.2f} {cy - cy * k * math.sin(math.radians(a)):.2f}'

    sweep = max(min(sweep, 359.99), -359.99)
    large, cw = int(abs(sweep) > 180), int(sweep < 0)
    d = f'M {pt(start, 1)} A {cx} {cy} 0 {large} {cw} {pt(start + sweep, 1)}'
    fill = n.get('fill')
    stroke = n.get('stroke')
    if inner:
        d += f' L {pt(start + sweep, inner)} A {cx * inner} {cy * inner} 0 {large} {1 - cw} {pt(start, inner)} Z'
    elif isinstance(fill, str):
        d += f' L {cx} {cy} Z'
    paint = color(fill) if isinstance(fill, str) else 'none'
    line = f' stroke="{color(stroke)}" strokeWidth={{{n.get("strokeWidth", 1)}}}' if isinstance(stroke, str) else ''
    return f'<svg {style(s)} viewBox="0 0 {w} {h}" overflow="visible"><path d="{d}" fill="{paint}"{line} /></svg>'


def render(n, parent, shared, used, depth):
    pad = '  ' * depth
    key = sig(n)
    if key in shared and depth > 2:
        used.add(shared[key])
        return f'{pad}<{shared[key]} />'
    t = n['type']
    s = box(n, parent)
    if t == 'text':
        c = n.get('content', '')
        c = c if isinstance(c, str) else ''.join(x.get('content', '') for x in c)
        if isinstance(n.get('fill'), str):
            s['color'] = color(n['fill'])
        s.update(fontFamily=f"'{n.get('fontFamily', 'Noto Sans TC')}', sans-serif", fontSize=n.get('fontSize', 14))
        weight = n.get('fontWeight', 'normal')
        s['fontWeight'] = 400 if weight == 'normal' else int(weight)
        if n.get('letterSpacing'):
            s['letterSpacing'] = n['letterSpacing']
        if n.get('lineHeight'):
            s['lineHeight'] = n['lineHeight']
        if n.get('textAlign'):
            s['textAlign'] = n['textAlign']
        s['whiteSpace'] = 'pre-wrap' if n.get('textGrowth', '').startswith('fixed') else 'pre'
        return f'{pad}<div {style(s)}>{{{json.dumps(c, ensure_ascii=False)}}}</div>'
    if t == 'icon':
        name = pascal(n['icon'])
        icons_used['cur'].add(name)
        s.update(color=color(n['fill']) if isinstance(n.get('fill'), str) else 'currentColor')
        return f'{pad}<{name}Icon size={{{n.get("width", 16)}}} {style(s)} />'
    if t == 'path':
        vb = ' '.join(map(str, n.get('viewBox', [0, 0, 24, 24])))
        return (f'{pad}<svg {style(s)} viewBox="{vb}" fill="none"><path d="{n["geometry"]}" stroke="{color(n["stroke"])}" '
                f'strokeWidth={{{n.get("strokeWidth", 1)}}} strokeLinecap="round" strokeLinejoin="round" /></svg>')
    if t == 'ellipse':
        if 'sweepAngle' in n or n.get('innerRadius'):
            return pad + arc(n, s)
        decorate(n, s)
        s['borderRadius'] = '50%'
        return f'{pad}<div {style(s)} />'
    decorate(n, s)
    if t == 'rectangle':
        return f'{pad}<div {style(s)} />'
    layout = {'vertical': 'column', 'none': 'none'}.get(n.get('layout'), 'row')
    if layout != 'none':
        s.update(display='flex', flexDirection=layout)
        if n.get('gap'):
            s['gap'] = n['gap']
        align = {'center': 'center', 'end': 'flex-end'}.get(n.get('alignItems'), 'flex-start')
        s['alignItems'] = align
        j = n.get('justifyContent')
        if j:
            s['justifyContent'] = {'end': 'flex-end', 'space_between': 'space-between'}.get(j, j)
    else:
        for dim, pos in (('width', 'x'), ('height', 'y')):
            if dim not in n:
                s[dim] = max((c.get(pos, 0) + (c.get(dim) if isinstance(c.get(dim), (int, float)) else 0) for c in kids(n)), default=0)
    p = n.get('padding')
    if p is not None:
        s['padding'] = ' '.join(f'{v}px' for v in p) if isinstance(p, list) else p
    if n.get('clip'):
        s['overflow'] = 'hidden'
    inner = '\n'.join(render(c, layout, shared, used, depth + 1) for c in kids(n))
    name = json.dumps(n.get('name', ''), ensure_ascii=False)
    return f'{pad}<div data-name={{{name}}} {style(s)}>\n{inner}\n{pad}</div>' if inner else f'{pad}<div {style(s)} />'


def strip(n, root=True):
    drop = {'id', 'children'} | ({'x', 'y'} if root and n.get('layoutPosition') != 'absolute' else set())
    return {**{k: v for k, v in n.items() if k not in drop}, 'c': [strip(c, False) for c in kids(n)]}


_sig = {}


def sig(n):
    if n['id'] not in _sig:
        _sig[n['id']] = hashlib.md5(json.dumps(strip(n), sort_keys=True).encode()).hexdigest()
    return _sig[n['id']]


def size(n):
    return 1 + sum(size(c) for c in kids(n))


# 收集畫面
pages = {p['name']: p for p in doc['children']}
screens = []


def heading_texts(n):
    return ([n['content']] if n['type'] == 'text' else []) + [t for c in kids(n) for t in heading_texts(c)]


def collect(n, group):
    head = next((c for c in kids(n) if c.get('name') == 'Step Heading'), None)
    if head:
        texts = heading_texts(head)
        for c in kids(n):
            if c is not head:
                screens.append(dict(node=c, group=group, title=texts[0], note=texts[1] if len(texts) > 1 else ''))
        return
    for c in kids(n):
        collect(c, group)


for region in kids(pages['競品超越版']):
    group = region['name'] if region['name'] in ('0→1 找方向', '1→100 做測試', '1→100 做迭代') else '0→1 找方向'
    collect(region, group)
for page, group in (('页面 1', '工作台版本（另一版）'), ('5W1H 方案探索', '概念書版面提案')):
    for c in kids(pages[page]):
        screens.append(dict(node=c, group=group, title=c['name'], note=''))

# 找出重複出現的區塊，抽成共用元件
count, first = collections.Counter(), {}


def scan(n, d):
    if n['type'] == 'frame' and d > 0 and size(n) >= 6:
        count[sig(n)] += 1
        first.setdefault(sig(n), n)
    for c in kids(n):
        scan(c, d + 1)


for s in screens:
    scan(s['node'], 0)
shared, names = {}, collections.Counter()
for key, num in count.items():
    if num >= 3:
        base = pascal(first[key].get('name', '')) or 'Block'
        if not base[0].isalpha():
            base = 'Block' + base
        names[base] += 1
        shared[key] = f'{base}{names[base]}'


def module(name, body, used, prefix):
    lines = []
    icons = sorted(icons_used.pop('cur', set()))
    local = [i for i in icons if i == 'Figma']  # lucide-react 沒有的品牌圖示
    lines += [f"import {{ {i} as {i}Icon }} from '../../icons'" for i in local]
    lib = [i for i in icons if i not in local]
    if lib:
        lines.append('import { ' + ', '.join(f'{i} as {i}Icon' for i in lib) + " } from 'lucide-react'")
    lines += [f"import {u} from '{prefix}{u}'" for u in sorted(used)]
    return '\n'.join(lines) + f'\n\nexport default function {name}() {{\n  return (\n{body}\n  )\n}}\n'


# 只輸出實際被引用到的共用元件
(out / 'shared').mkdir()
todo, done = [], set()


def emit_screen(i, sc):
    used = set()
    body = render(sc['node'], 'column', shared, used, 2)
    (out / 'screens' / f'Screen{i:02d}.tsx').write_text(module(f'Screen{i:02d}', body, used, '../shared/'), encoding='utf-8')
    todo.extend(used)


for i, sc in enumerate(screens, 1):
    emit_screen(i, sc)
by_name = {v: k for k, v in shared.items()}
parents = {}


def find_parent(n, parent):
    parents.setdefault(sig(n), parent)
    layout = {'vertical': 'column', 'none': 'none'}.get(n.get('layout'), 'row')
    for c in kids(n):
        find_parent(c, layout)


for s in screens:
    find_parent(s['node'], 'column')
while todo:
    name = todo.pop()
    if name in done:
        continue
    done.add(name)
    key, used = by_name[name], set()
    body = render(first[key], parents[key], {k: v for k, v in shared.items() if k != key}, used, 3)
    body = '\n'.join(line[2:] for line in body.split('\n'))
    (out / 'shared' / f'{name}.tsx').write_text(module(name, body, used, './'), encoding='utf-8')
    todo.extend(used)

index = [f"import Screen{i:02d} from './screens/Screen{i:02d}'" for i in range(1, len(screens) + 1)]
index.append('\nexport const screens = [')
for i, sc in enumerate(screens, 1):
    n = sc['node']
    meta = dict(id=n['id'], group=sc['group'], title=sc['title'], note=sc['note'],
                width=n.get('width') if isinstance(n.get('width'), (int, float)) else 1440)
    index.append('  { ' + ', '.join(f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in meta.items()) + f', Component: Screen{i:02d} }},')
index.append(']')
(out / 'index.ts').write_text('\n'.join(index) + '\n', encoding='utf-8')

variables = '\n'.join(f"  --{k}: {v['value']};" for k, v in doc['variables'].items() if isinstance(v['value'], str))
(out / 'variables.css').write_text(f':root {{\n{variables}\n}}\n', encoding='utf-8')
print(f'{len(screens)} screens, {len(done)} shared components')
for sc in screens:
    print(sc['node']['id'], sc['title'])
