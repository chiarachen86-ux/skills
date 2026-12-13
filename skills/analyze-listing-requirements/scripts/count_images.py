"""Read a JSON mapping of folder IDs to image names, or one list of names."""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import PurePath

def natural(name):
    return [int(t) if t.isdecimal() else t.casefold() for t in re.split(r'(\d+)', name)]

CATEGORIES = ('原图', '首图', '场景图', '人物场景图', '礼品图', '尺寸图',
              '产品细节图', '产品前后对比图', '前后展示图', '产品特点图',
              '品种选择图', '风格选择图', '花语图', '字体选择图', '如何定制图', '植物选择图')
ALIASES = {name: name for name in CATEGORIES}
ALIASES.update({'选植物择图': '植物选择图', '字体选择': '字体选择图',
                '植物选择': '植物选择图', '品种选择': '品种选择图',
                '产品场景图': '场景图', '人宠场景图': '人物场景图',
                '照片风格选择图': '风格选择图', '风格选择': '风格选择图',
                '礼品盒图': '礼品图', '礼物图': '礼品图',
                '细节图': '产品细节图', '前后对比图': '产品前后对比图',
                '特点图': '产品特点图', '定制说明图': '如何定制图',
                'chooseyourplant': '植物选择图', 'chooseplant': '植物选择图',
                'plantmeanings': '花语图', 'languageofflowers': '花语图',
                'sizechart': '尺寸图', 'fontoptions': '字体选择图',
                'original': '原图', 'originalimage': '原图',
                'mainimage': '首图', 'heroimage': '首图',
                'scene': '场景图', 'lifestyle': '场景图',
                'peoplescene': '人物场景图', 'personscene': '人物场景图',
                'giftimage': '礼品图', 'productdetails': '产品细节图',
                'beforeafter': '产品前后对比图', 'frontback': '前后展示图',
                'productfeatures': '产品特点图', 'breedoptions': '品种选择图',
                'styleoptions': '风格选择图', 'photostyleoptions': '风格选择图',
                'howtocustomize': '如何定制图', 'howtopersonalize': '如何定制图'})

def classify(name):
    stem = re.sub(r'[\s_\-–—]+', '', PurePath(name).stem.casefold())
    stem = re.sub(r'(?:\d+|\(\d+\)|（\d+）)$', '', stem)
    # Exact labels also cover English aliases after separator normalization.
    if stem in ALIASES:
        return ALIASES[stem]
    # Product prefixes are common. Prefer specific Chinese labels over labels
    # contained within them, but leave files with conflicting labels unclassified.
    hits = [(label, kind) for label, kind in ALIASES.items()
            if re.search(r'[\u4e00-\u9fff]', label) and label in stem]
    specific = [(label, kind) for label, kind in hits
                if not any(label != other and label in other for other, _ in hits)]
    kinds = {kind for _, kind in specific}
    return next(iter(kinds)) if len(kinds) == 1 else None

def summarize(names):
    counts = Counter(names)
    rows, gaps, series = [], [], defaultdict(dict)
    categories = dict.fromkeys(CATEGORIES, 0)
    unclassified = {}
    for name, copies in counts.items():
        suffix = PurePath(name).suffix
        stem = name.removesuffix(suffix)
        kind = classify(name)
        if kind:
            categories[kind] += copies
        else:
            unclassified[name] = copies
        match = re.fullmatch(r'(.*?)(\(\d+\)|（\d+）|\d+)', stem)
        if not match:
            rows.append([name, copies])
            continue
        prefix, token = match.groups()
        digits = token.strip('()（）')
        left, right = token.split(digits)
        width = len(digits) if digits.startswith("0") and len(digits)>1 else 0
        series[prefix+left, right+suffix, width][int(digits)] = name
    for (prefix, ending, width), items in series.items():
        def label(n):
            return prefix + str(n).zfill(width) + ending
        def span(a, b):
            return label(a) if a == b else label(a) + ' 至 ' + label(b)
        start = prev = None
        for n in sorted(items):
            name = items[n]
            if prev is not None and n > prev + 1:
                gaps.append(span(prev+1, n-1))
            if start is not None and (n != prev+1 or counts[name] > 1):
                rows.append([span(start, prev), prev-start+1])
                start = None
            if counts[name] > 1:
                rows.append([name, counts[name]])
            elif start is None:
                start = n
            prev = n
        if start is not None:
            rows.append([span(start, prev), prev-start+1])
    assert sum(n for _, n in rows) == len(names)
    originals = categories['原图']
    return dict(categories=categories, unclassified=unclassified, rows=sorted(rows, key=lambda row:natural(row[0])), total=len(names),
                originals=originals, excluding_originals=len(names)-originals,
                gaps=sorted(gaps, key=natural), duplicates={k:v for k,v in counts.items() if v>1})

def report(data):
    single = isinstance(data, list)
    groups = {'single': data} if single else data
    folders = {key: summarize(names) for key, names in groups.items()}
    summary = {'文件夹数': len(folders)}
    for category in CATEGORIES:
        summary[category] = sum(f['categories'][category] for f in folders.values())
    result = folders['single'] if single else {'folders': folders}
    result['summary'] = summary
    return result

if __name__ == "__main__":
    print(json.dumps(report(json.load(sys.stdin)), ensure_ascii=False))
