"""The Analyst (Capital Unwrapped character), locked 12 Dec 2026 as version D1.
analyst(expr, s=size, hair="curly", outfit="sweater", glasses="round") returns an SVG string.
Run: python scripts/analyst.py OUTDIR  -> the 15 faces as 600 px SVGs."""
import json, pathlib
P = pathlib.Path('/home/claude/cu-kit/project')
INK='#121212'; RED='#C8322A'; YEL='#FFD23F'; BLUE='#2F6FB3'; PAPER='#F7F5F0'; MUTED='#55524B'; NAVY='#1F2A44'

def analyst(expr='calm', hair='part', outfit='tie', glasses='round', skin='#F0D2B4', s=200, haircol=INK, sw=None, curl=13):
    sw = sw or RED
    o=[f'<svg aria-hidden="true" width="{s}" height="{s}" viewBox="0 0 200 200">']
    # long hair behind head
    if hair=='bob':
        o.append(f'<path d="M52 90 Q48 40 100 36 Q152 40 148 90 L150 128 Q130 136 128 120 L72 120 Q70 136 50 128 Z" fill="{haircol}"/>')
    # body
    if outfit in ('sweater','sweater_tie'):
        o.append(f'<path d="M40 200 Q40 140 100 140 Q160 140 160 200 Z" fill="{sw}" stroke="{INK}" stroke-width="4"/>')
        if outfit=='sweater_tie':
            o.append(f'<path d="M80 141 L100 168 L120 141 Z" fill="#fff" stroke="{INK}" stroke-width="3"/><path d="M100 150 L95 158 L100 168 L105 158 Z" fill="{RED}" stroke="{INK}" stroke-width="2"/><path d="M86 141 L100 150 L114 141" fill="none" stroke="{INK}" stroke-width="2.5"/>')
        else:
            o.append(f'<path d="M82 141 Q100 154 118 141" fill="none" stroke="{INK}" stroke-width="3.5"/><path d="M84 141 L100 150 L116 141" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
    else:
        o.append(f'<path d="M40 200 Q40 140 100 140 Q160 140 160 200 Z" fill="#fff" stroke="{INK}" stroke-width="4"/>')
        if outfit in ('tie','blazer'):
            o.append(f'<path d="M100 146 L91 160 L100 198 L109 160 Z" fill="{RED}" stroke="{INK}" stroke-width="2.5"/>')
        o.append(f'<path d="M80 140 L100 156 L120 140" fill="none" stroke="{INK}" stroke-width="3.5"/>')
        if outfit=='blazer':
            o.append(f'<path d="M42 200 Q42 146 84 141 L96 200 Z" fill="{NAVY}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/><path d="M158 200 Q158 146 116 141 L104 200 Z" fill="{NAVY}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>')
    # head
    o.append(f'<circle cx="100" cy="86" r="45" fill="{skin}" stroke="{INK}" stroke-width="4"/>')
    if hair=='part':
        o.append(f'<path d="M57 80 Q58 38 100 38 Q142 38 143 80 Q124 58 92 62 Q70 64 57 80 Z" fill="{haircol}"/>')
    elif hair=='short':
        o.append(f'<path d="M58 72 Q62 40 100 40 Q138 40 142 72 Q120 56 100 56 Q80 56 58 72 Z" fill="{haircol}"/>')
    elif hair=='curly':
        pts=[(59,62),(72,46),(90,38),(108,37),(126,44),(141,62),(82,51),(100,47),(118,51)]
        if curl>13: pts=[(54,72),(58,54),(70,38),(88,30),(106,28),(124,34),(140,50),(146,70),(82,46),(100,42),(118,46)]
        for cx,cy in pts:
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{curl}" fill="{haircol}"/>')
    elif hair=='bald':
        o.append(f'<path d="M56 96 Q54 78 60 70 L64 96 Z M144 96 Q146 78 140 70 L136 96 Z" fill="{haircol}"/>')
    elif hair=='bob':
        o.append(f'<path d="M56 84 Q56 40 100 40 Q144 40 144 84 Q130 60 112 60 Q90 70 56 84 Z" fill="{haircol}"/>')
    # glasses
    if glasses=='round':
        o.append(f'<circle cx="82" cy="90" r="13" fill="#fff" stroke="{INK}" stroke-width="3.5"/><circle cx="118" cy="90" r="13" fill="#fff" stroke="{INK}" stroke-width="3.5"/><path d="M95 90 L105 90" stroke="{INK}" stroke-width="3.5"/>')
    elif glasses=='square':
        o.append(f'<rect x="68" y="80" width="27" height="21" rx="3" fill="#fff" stroke="{INK}" stroke-width="3.5"/><rect x="105" y="80" width="27" height="21" rx="3" fill="#fff" stroke="{INK}" stroke-width="3.5"/><path d="M95 89 L105 89" stroke="{INK}" stroke-width="3.5"/>')
    else:
        o.append(f'<circle cx="82" cy="90" r="11" fill="#fff" stroke="{INK}" stroke-width="2.5"/><circle cx="118" cy="90" r="11" fill="#fff" stroke="{INK}" stroke-width="2.5"/>')
    L=dict(stroke=INK)
    def line(d,w=3.5): return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    if expr=='calm':
        o.append(f'<circle cx="82" cy="91" r="3.5" fill="{INK}"/><circle cx="118" cy="91" r="3.5" fill="{INK}"/>'+line('M88 113 Q100 121 112 113'))
    elif expr=='shocked':
        o.append(f'<circle cx="82" cy="90" r="5.5" fill="{INK}"/><circle cx="118" cy="90" r="5.5" fill="{INK}"/>'+line('M70 70 Q82 63 94 70 M106 70 Q118 63 130 70')+f'<ellipse cx="100" cy="117" rx="7" ry="10" fill="{INK}"/><path d="M152 56 Q159 70 152 75 Q145 70 152 56 Z" fill="{BLUE}"/>')
    elif expr=='smug':
        o.append(f'<path d="M74 91 L90 91" stroke="{INK}" stroke-width="4" stroke-linecap="round"/><path d="M110 91 L126 91" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'+line('M106 72 Q118 64 130 70')+line('M72 74 L94 76')+line('M90 115 Q104 118 114 109'))
    elif expr=='worried':
        o.append(f'<circle cx="82" cy="92" r="4" fill="{INK}"/><circle cx="118" cy="92" r="4" fill="{INK}"/>'+line('M72 76 L92 70 M108 70 L128 76')+line('M86 117 Q93 112 100 117 Q107 122 114 117')+f'<path d="M48 70 Q55 84 48 89 Q41 84 48 70 Z" fill="{BLUE}"/>')
    elif expr=='thinking':
        o.append(f'<circle cx="86" cy="87" r="3.5" fill="{INK}"/><circle cx="122" cy="87" r="3.5" fill="{INK}"/>'+line('M72 72 L92 72 M108 68 Q118 64 128 70')+line('M92 115 L110 113')+f'<text x="150" y="58" font-family="Anton" font-size="30" fill="{RED}">?</text>')
    elif expr=='laughing':
        o.append(line('M75 92 Q82 84 89 92 M111 92 Q118 84 125 92')+f'<path d="M84 108 Q100 108 116 108 Q114 128 100 128 Q86 128 84 108 Z" fill="{INK}"/><path d="M90 120 Q100 116 110 120 Q106 127 100 127 Q94 127 90 120 Z" fill="{RED}"/>')
    elif expr=='angry':
        o.append(f'<circle cx="82" cy="92" r="4" fill="{INK}"/><circle cx="118" cy="92" r="4" fill="{INK}"/>'+line('M70 70 L94 78 M106 78 L130 70',4.5)+line('M88 119 Q100 111 112 119'))
    elif expr=='excited':
        o.append(f'<circle cx="82" cy="90" r="6" fill="{INK}"/><circle cx="118" cy="90" r="6" fill="{INK}"/><circle cx="84" cy="88" r="2" fill="#fff"/><circle cx="120" cy="88" r="2" fill="#fff"/>'+line('M70 70 Q82 62 94 70 M106 70 Q118 62 130 70')+f'<path d="M84 108 Q100 110 116 108 Q114 130 100 130 Q86 130 84 108 Z" fill="{INK}"/><path d="M88 110 L112 110 L111 115 L89 115 Z" fill="#fff"/>')
    elif expr=='sad':
        o.append(f'<circle cx="82" cy="93" r="3.5" fill="{INK}"/><circle cx="118" cy="93" r="3.5" fill="{INK}"/>'+line('M72 78 L92 72 M108 72 L128 78')+line('M88 120 Q100 110 112 120')+f'<path d="M76 104 Q80 114 76 118 Q72 114 76 104 Z" fill="{BLUE}"/>')
    elif expr=='confused':
        o.append(f'<circle cx="82" cy="92" r="3.5" fill="{INK}"/><circle cx="118" cy="89" r="4.5" fill="{INK}"/>'+line('M72 76 L92 76 M106 70 Q118 60 130 68')+line('M88 116 Q94 111 100 116 Q106 121 112 116')+f'<text x="148" y="58" font-family="Anton" font-size="30" fill="{RED}">?</text><text x="40" y="66" font-family="Anton" font-size="22" fill="{RED}">?</text>')
    elif expr=='skeptical':
        o.append(f'<circle cx="88" cy="91" r="3.5" fill="{INK}"/><circle cx="124" cy="91" r="3.5" fill="{INK}"/>'+line('M70 80 L94 80',4.5)+line('M106 70 Q118 64 130 70')+line('M94 117 L112 113'))
    elif expr=='money':
        o.append(f'<text x="82" y="99" text-anchor="middle" font-family="Anton" font-size="22" fill="#1E8E4E">$</text><text x="118" y="99" text-anchor="middle" font-family="Anton" font-size="22" fill="#1E8E4E">$</text>'+line('M70 70 Q82 64 94 70 M106 70 Q118 64 130 70')+f'<path d="M84 108 Q100 110 116 108 Q114 126 100 126 Q86 126 84 108 Z" fill="{INK}"/><path d="M88 110 L112 110 L111 114 L89 114 Z" fill="#fff"/>')
    elif expr=='wink':
        o.append(line('M75 92 Q82 86 89 92')+f'<circle cx="118" cy="91" r="4" fill="{INK}"/>'+line('M72 76 L92 78 M106 70 Q118 64 130 70')+line('M88 112 Q102 122 114 110'))
    elif expr=='terrified':
        o.append(f'<circle cx="82" cy="90" r="2.2" fill="{INK}"/><circle cx="118" cy="90" r="2.2" fill="{INK}"/>'+line('M70 66 Q82 58 94 66 M106 66 Q118 58 130 66')+f'<rect x="86" y="108" width="28" height="16" rx="5" fill="{INK}"/><path d="M88 116 L112 116" stroke="#fff" stroke-width="2.5"/><path d="M95 109 L95 123 M100 109 L100 123 M105 109 L105 123" stroke="#fff" stroke-width="1.5"/><path d="M152 56 Q159 70 152 75 Q145 70 152 56 Z M48 62 Q55 76 48 81 Q41 76 48 62 Z" fill="{BLUE}"/>')
    elif expr=='bored':
        o.append(f'<circle cx="82" cy="93" r="3.5" fill="{INK}"/><circle cx="118" cy="93" r="3.5" fill="{INK}"/>'+line('M70 89 L94 89 M106 89 L130 89',3.5)+line('M90 117 L110 117')+f'<text x="148" y="60" font-family="Anton" font-size="20" fill="{BLUE}">z</text><text x="158" y="44" font-family="Anton" font-size="15" fill="{BLUE}">z</text>')
    o.append('</svg>'); return ''.join(o)


LOCKED = dict(hair='curly', outfit='sweater', glasses='round')
FACES = ['calm','excited','laughing','wink','smug','money','thinking','confused','skeptical','bored','worried','sad','shocked','terrified','angry']
if __name__ == '__main__':
    import pathlib, sys
    d = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'faces'); d.mkdir(parents=True, exist_ok=True)
    for i, e in enumerate(FACES, 1):
        svg = analyst(e, s=600, **LOCKED).replace('<svg aria-hidden="true"', '<svg xmlns="http://www.w3.org/2000/svg"')
        (d / f'{i:02d}-{e}.svg').write_text(svg)
