"""12~13번 커버 스타일을 따르는 썸네일을 로컬에서 그린다(이미지 생성 AI 없음).

저장소 맨 위에서 실행: python tools/make_velog_thumbnails_v2.py [--force]
이미 있는 PNG는 덮어쓰지 않는다. 다시 그리려면 --force를 붙인다.
"""
import pathlib
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'velog-thumbnails'
CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
W, H = 1731, 909
INK, SUB, GRAY = '#18263a', '#565f6e', '#8a929d'


def text(x, y, s, size, fill=INK, weight=700, anchor='start', extra=''):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{s}</text>')


def rect(x, y, w, h, fill='#fff', r=18, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'


def path(d, color, w=5, extra=''):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round" {extra}/>')


def dots(x, y, cols, rows, c, gap=29):
    return ''.join(f'<circle cx="{x+i*gap}" cy="{y+j*gap}" r="2.6" fill="{c}" opacity=".55"/>'
                   for i in range(cols) for j in range(rows))


def window(title):
    lights = ''.join(f'<circle cx="{1041+i*31}" cy="211" r="10" fill="{c}"/>'
                     for i, c in enumerate(['#ef6b6b', '#ecc94b', '#4fbf72']))
    return (rect(1000, 175, 606, 552, '#fdfdfc', 26, 'filter="url(#big)"')
            + '<path d="M1000 244V201a26 26 0 0 1 26-26H1580a26 26 0 0 1 26 26V244z" fill="var(--pale)"/>'
            + lights + text(1345, 222, title, 30, INK, 700, 'middle'))


def clock(cx, cy, r, color, hands):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{color}" stroke-width="5"/>' + path(hands, color)


def art_newsletter(a):
    """늦는 예약과 바깥 시계가 중복 확인을 거쳐 한 번만 발행되는 구조."""
    s = window('NEWSLETTER / DAILY')
    s += rect(1043, 276, 240, 164, '#fff', 20, 'filter="url(#small)"')
    s += rect(1323, 276, 240, 164, '#fff', 20, f'filter="url(#small)" stroke="{a}" stroke-width="4"')
    s += clock(1163, 335, 35, GRAY, 'M1163 313V335L1179 345') + text(1163, 418, '늦는 예약', 32, SUB, 700, 'middle')
    s += clock(1443, 335, 35, a, 'M1443 313V335L1427 345')
    s += f'<circle cx="1475" cy="361" r="16" fill="{a}"/>' + path('M1468 361l5 5 9-10', '#fff', 4)
    s += text(1443, 418, '바깥 시계', 32, INK, 700, 'middle')
    s += path('M1163 440V468Q1163 480 1175 480H1303V504', GRAY, 4, 'stroke-dasharray="3 10"')
    s += path('M1443 440V468Q1443 480 1431 480H1303V506M1293 497l10 11 10-11', a, 4)
    s += rect(1143, 516, 320, 84, '#fff', 18, 'filter="url(#small)"')
    s += path('M1180 543h20M1180 558h20M1180 573h20', a, 5) + text(1322, 570, '중복 확인', 32, INK, 700, 'middle')
    s += path('M1303 603V632M1293 623l10 11 10-11', a, 4)
    return s + rect(1133, 643, 340, 60, a, 30) + text(1303, 684, '하루 한 번만 발행', 32, '#fff', 700, 'middle')


def art_helpdesk(a):
    """AI 답변과 담당자 전달이 양쪽에 놓인 '넘기기 시소'."""
    s = window('HELPDESK / ROUTING')
    s += rect(1193, 268, 220, 74, '#fff', 18, 'filter="url(#small)"')
    s += path('M1222 291h36a7 7 0 0 1 7 7v14a7 7 0 0 1-7 7h-21l-11 10v-10h-4a7 7 0 0 1-7-7v-14a7 7 0 0 1 7-7z', a, 4)
    s += text(1335, 316, '문의', 32, INK, 700, 'middle')
    s += path('M1303 342V360M1303 360Q1303 374 1270 374H1180Q1163 374 1163 388V425M1303 360Q1303 374 1336 374H1426Q1443 374 1443 388V425', GRAY, 4)
    s += '<g transform="rotate(4 1303 574)">'
    for cx, label in ((1163, 'AI 답변'), (1443, '담당자')):
        s += rect(cx-108, 408, 216, 152, '#fff', 20, 'filter="url(#small)"') + text(cx, 540, label, 32, INK, 700, 'middle')
    s += rect(1131, 438, 64, 50, 'var(--pale)', 13, f'stroke="{INK}" stroke-width="4.5"')
    s += path('M1163 438V426', INK, 4.5) + f'<circle cx="1163" cy="423" r="5" fill="{a}"/>'
    s += f'<circle cx="1151" cy="461" r="5" fill="{INK}"/><circle cx="1175" cy="461" r="5" fill="{INK}"/>'
    s += f'<circle cx="1443" cy="440" r="17" fill="#fff" stroke="{INK}" stroke-width="4.5"/>'
    s += path('M1409 493q0-28 34-28t34 28z', INK, 4.5)
    s += rect(1045, 566, 516, 14, a, 7) + '</g>'
    s += f'<path d="M1303 582L1341 634H1265z" fill="{INK}"/>'
    return s + rect(1143, 648, 320, 58, a, 29) + text(1303, 688, '기준은 회사가', 32, '#fff', 700, 'middle')


def person(cx, cy, color, k=1.0):
    return (f'<circle cx="{cx}" cy="{cy}" r="{15*k}" fill="#fff" stroke="{color}" stroke-width="4.5"/>'
            + path(f'M{cx-29*k} {cy+46*k}q0-{24*k} {29*k}-{24*k}t{29*k} {24*k}z', color, 4.5))


def art_casting(a):
    """배우에서 감독·동료로 이어지는 관계와, 연락 전 '같은 사람?' 확인."""
    s = window('CASTING / GRAPH')
    s += path('M1265 352L1163 462', a, 6) + path('M1341 352L1443 462', GRAY, 5, 'stroke-dasharray="3 12"')
    s += rect(1193, 264, 220, 100, '#fff', 20, f'filter="url(#small)" stroke="{a}" stroke-width="4"')
    s += person(1243, 298, a) + text(1335, 326, '배우', 32, INK, 700, 'middle')
    for cx, label in ((1163, '감독'), (1443, '동료')):
        s += rect(cx-110, 446, 220, 110, '#fff', 20, 'filter="url(#small)"') + person(cx-56, 484, INK)
        s += text(cx+34, 513, label, 32, INK, 700, 'middle')
    s += path('M1163 560V588Q1163 600 1175 600H1431Q1443 600 1443 588V560M1303 600V628M1293 619l10 11 10-11', a, 4)
    return s + rect(1133, 640, 340, 60, a, 30) + text(1303, 681, '정말 같은 사람?', 32, '#fff', 700, 'middle')


def art_research(a):
    """한 질문을 네 갈래로 나눠 조사하고 하나의 표로 합치는 구조."""
    s = window('RESEARCH / TEAM')
    s += rect(1193, 264, 220, 70, '#fff', 18, 'filter="url(#small)"') + text(1303, 310, '직무 하나', 32, INK, 700, 'middle')
    xs = (1087, 1231, 1375, 1519)
    s += path('M1303 334V362M1087 394V374Q1087 362 1099 362H1507Q1519 362 1519 374V394M1231 362V394M1375 362V394', GRAY, 4)
    for cx, label in zip(xs, ('미국', '유럽', '일본', '한국')):
        s += rect(cx-62, 394, 124, 130, '#fff', 18, 'filter="url(#small)"')
        s += f'<circle cx="{cx-4}" cy="433" r="17" fill="var(--pale)" stroke="{a}" stroke-width="4.5"/>' + path(f'M{cx+9} 446l13 13', a, 5)
        s += text(cx, 504, label, 30, INK, 700, 'middle')
    s += path('M1087 528V550Q1087 562 1099 562H1507Q1519 562 1519 550V528M1231 528V562M1375 528V562M1303 562V610M1293 601l10 11 10-11', a, 4)
    return s + rect(1123, 624, 360, 62, a, 31) + text(1303, 666, '합치고, 출처 확인', 32, '#fff', 700, 'middle')


def art_hitl(a):
    """AI 평가가 멈춤을 거쳐 사람에게 가고, 사람의 수정에도 한도가 있는 구조."""
    s = window('REVIEW / APPROVAL')
    s += rect(1043, 280, 220, 170, '#fff', 20, 'filter="url(#small)"')
    s += rect(1119, 318, 68, 52, 'var(--pale)', 13, f'stroke="{INK}" stroke-width="4.5"') + path('M1153 318V305', INK, 4.5)
    s += f'<circle cx="1153" cy="302" r="5" fill="{a}"/><circle cx="1140" cy="343" r="5" fill="{INK}"/><circle cx="1166" cy="343" r="5" fill="{INK}"/>'
    s += text(1153, 424, 'AI 평가', 32, INK, 700, 'middle')
    s += rect(1343, 280, 220, 170, '#fff', 20, f'filter="url(#small)" stroke="{a}" stroke-width="4"')
    s += person(1453, 322, a) + text(1453, 424, '사람 승인', 32, INK, 700, 'middle')
    s += path('M1271 365H1333M1323 355l11 10-11 10', GRAY, 4)
    s += path('M1453 454V496M1443 487l10 11 10-11', a, 4)
    s += rect(1043, 508, 520, 84, '#fff', 18, 'filter="url(#small)"')
    s += rect(1076, 546, 34, 27, a, 6) + path('M1083 546v-9a10 10 0 0 1 20 0v9', a, 4.5)
    s += text(1335, 562, '수정은 1단계까지', 32, INK, 700, 'middle')
    s += path('M1303 596V628M1293 619l10 11 10-11', a, 4)
    return s + rect(1123, 642, 360, 60, a, 30) + text(1303, 683, '이유를 남기고 확정', 32, '#fff', 700, 'middle')


ITEMS = [
    dict(slug='2026-12-28-newsletter-agents', tag='14 / NEWSLETTER AGENTS', a='#2f6db3', pale='#dfeaf6',
         t=('내일 아침에도', '정말 올까?'), sub='뉴스레터 에이전트 2개의 일주일 발행 기록', art=art_newsletter),
    dict(slug='2026-12-28-helpdesk-agents', tag='15 / HELPDESK AGENTS', a='#c05a2b', pale='#f8e6da',
         t=('AI가 답할 것,', '사람이 받을 것'), sub='문의 라우터에서 직원 HR 에이전트까지', art=art_helpdesk),
    dict(slug='2027-01-02-graphrag-casting-board', tag='16 / GRAPHRAG', a='#a8324a', pale='#f6e1e5',
         t=('그 사람이 정말', '그 사람일까?'), sub='그래프로 평판 물을 사람을 찾는 캐스팅 보드', art=art_casting),
    dict(slug='2027-01-02-deep-research-team', tag='17 / DEEP RESEARCH', a='#3f7d3a', pale='#e2efdf',
         t=('AI 넷이 하면', '정말 더 나을까?'), sub='글로벌 직무를 나눠 조사하는 에이전트 팀', art=art_research),
    dict(slug='2027-01-02-hitl-performance-review', tag='18 / HUMAN IN THE LOOP', a='#8f6212', pale='#f5ead2',
         t=('승인하는 사람은', '누가 확인할까?'), sub='위험한 건만 멈추는 인사평가 에이전트', art=art_hitl),
]


def svg(i):
    a = i['a']
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="--pale:{i['pale']}">
<defs><filter id="big" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="8" stdDeviation="13" flood-color="{INK}" flood-opacity=".17"/></filter>
<filter id="small" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="{INK}" flood-opacity=".15"/></filter></defs>
<rect width="{W}" height="{H}" fill="#f8f7f3"/><g font-family="'Noto Sans KR', 'Malgun Gothic', sans-serif">'''
    s += rect(63, 39, 1605, 9, a, 0) + '<circle cx="1287" cy="446" r="356" fill="var(--pale)"/>'
    s += dots(1410, 96, 9, 8, a) + dots(1430, 597, 9, 7, a)
    s += rect(83, 113, 88, 75, a, 13) + text(127, 168, 'AI', 47, '#fff', 700, 'middle') + text(200, 167, 'AI 도전 일지', 49)
    s += text(83, 270, i['tag'], 38, a, 700, extra='letter-spacing="5"')
    s += text(78, 432, i['t'][0], 122, INK, 800, extra='letter-spacing="-4"')
    s += text(78, 578, i['t'][1], 122, INK, 800, extra='letter-spacing="-4"')
    s += rect(83, 635, 158, 12, a, 4) + text(84, 722, i['sub'], 41, SUB, 500, extra='letter-spacing="-.5"')
    s += rect(63, 826, 1605, 1.5, '#5d6673', 0)
    s += text(63, 868, 'AIFFEL · AI AGENT 3', 28, SUB, 500, extra='letter-spacing="4"')
    s += text(1671, 868, i['slug'][:10].replace('-', '.'), 28, SUB, 500, 'end', 'letter-spacing="3"')
    return s + i['art'](a) + '</g></svg>'


def render(i, tmp):
    png = OUT / f"{i['slug']}.png"
    if png.exists() and '--force' not in sys.argv:
        return f'건너뜀(이미 있음): {png.name}'
    page = tmp / f"{i['slug']}.html"
    page.write_text('<!doctype html><meta charset="utf-8"><style>html,body{margin:0;overflow:hidden}svg{display:block}</style>'
                    + svg(i), encoding='utf-8')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
                    f"--user-data-dir={tmp / ('p-' + i['slug'])}", '--force-device-scale-factor=1',
                    f'--window-size={W},{H}', f'--screenshot={png}', page.as_uri()],
                   capture_output=True, timeout=50, check=True)
    return f'저장: {png.name}'


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='velog-', ignore_cleanup_errors=True) as td, ThreadPoolExecutor(2) as ex:
        for r in ex.map(lambda i: render(i, pathlib.Path(td)), ITEMS):
            print(r)
