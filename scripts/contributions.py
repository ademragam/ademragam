"""Render a small skyline from GitHub's contribution calendar."""

import argparse
import html
import json
import math
from pathlib import Path
import subprocess


def skyline(calendar, dark=False):
    days = sorted(
        (day for week in calendar['weeks'] for day in week['contributionDays']
         if day['contributionCount'] > 0),
        key=lambda day: day['date'],
    )[-10:]
    unit = max(1, math.ceil(max((day['contributionCount'] for day in days), default=1) / 36))
    total = calendar['totalContributions']
    front, side, roof, window, muted = (
        ('#343d46', '#252c33', '#46525e', '#d8b58a', '#919aa4') if dark else
        ('#e1e5e8', '#c0c8ce', '#edf0f2', '#8a6640', '#59636e')
    )
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="380" height="128" viewBox="0 0 380 128" role="img">',
        f'<title>{total} contributions in the past year</title>',
        f'<desc>A skyline of the ten most recent active days. Each lit window represents about {unit} contribution(s).</desc>',
    ]
    start = (250 - len(days) * 24) / 2
    for index, day in enumerate(days):
        count = day['contributionCount']
        windows = math.ceil(count / unit)
        height = math.ceil(windows / 3) * 7 + 7
        x, y = start + index * 24, 104 - height
        parts.extend([
            f'<g><title>{html.escape(day["date"])}: {count} contributions</title>',
            f'<rect x="{x}" y="{y}" width="18" height="{height}" fill="{front}"/>',
            f'<path d="M{x+18} {y} l5 -3 v{height} l-5 3Z" fill="{side}"/>',
            f'<path d="M{x} {y} l5 -3 h18 l-5 3Z" fill="{roof}"/>',
        ])
        for number in range(windows):
            wx = x + 2 + (number % 3) * 5
            wy = 97 - (number // 3) * 7
            parts.append(f'<rect x="{wx}" y="{wy}" width="3" height="3" fill="{window}"/>')
        parts.append('</g>')
    if not days:
        parts.append(f'<text x="125" y="83" text-anchor="middle" fill="{muted}" font-family="system-ui,sans-serif" font-size="11">quiet here, for now.</text>')
    ink = '#dce1e6' if dark else '#303840'
    parts.extend([
        f'<path d="M18 106H250" stroke="{muted}" stroke-opacity=".25"/>',
        '<g font-family="system-ui,sans-serif" text-anchor="middle">',
        f'<text x="310" y="55" fill="{ink}" font-size="22" font-weight="600">{total:,}</text>',
        f'<text x="310" y="76" fill="{muted}" font-size="11">contributions</text>',
        f'<text x="310" y="93" fill="{muted}" font-size="10">past year</text>',
        '</g></svg>',
    ])
    return chr(10).join(parts) + chr(10)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('username')
    args = parser.parse_args()
    query = 'query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } } } }'
    result = subprocess.check_output([
        'gh', 'api', '--hostname', 'github.com', 'graphql',
        '-f', 'query=' + query, '-f', 'login=' + args.username,
    ], text=True)
    calendar = json.loads(result)['data']['user']['contributionsCollection']['contributionCalendar']
    Path('assets').mkdir(exist_ok=True)
    for dark, filename in [(False, 'contributions.svg'), (True, 'contributions-dark.svg')]:
        Path('assets', filename).write_text(skyline(calendar, dark))


if __name__ == '__main__':
    main()
