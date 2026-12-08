#!/usr/bin/env python3
"""Compare audited PowerPoint exports under one brief and common human rubric."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re


CLASSES = ('native-indicators', 'mixed', 'raster-only', 'vector-picture-only', 'unknown')
MAX_SCORE = 5


def mapping(value, name):
    if not isinstance(value, dict):
        raise ValueError(f'{name} must be an object.')
    return value


def sequence(value, name):
    if not isinstance(value, list) or not value:
        raise ValueError(f'{name} must be a nonempty array.')
    return value


def line(value, name):
    if not isinstance(value, str) or not value.strip() or len(value.strip().splitlines()) != 1:
        raise ValueError(f'{name} must be nonempty single-line text.')
    return value.strip()


def integer(value, name, minimum=0, maximum=None):
    if type(value) is not int or value < minimum or (maximum is not None and value > maximum):
        raise ValueError(f'{name} is outside the permitted integer range.')
    return value


def key(value, name):
    token = line(value, name)
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', token):
        raise ValueError(f'{name} must use letters, digits, hyphens, or underscores.')
    return token


def unique_pairs(items):
    result = {}
    for name, value in items:
        if name in result:
            raise ValueError(f'Duplicate JSON key: {name!r}.')
        result[name] = value
    return result


def read_json(path):
    return mapping(json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=unique_pairs), path.name)


def read_brief(raw):
    brief = mapping(raw, 'brief')
    name = line(brief.get('title'), 'brief title')
    brief_id = key(brief.get('id'), 'brief id')
    requirements = [line(value, 'requirement') for value in sequence(brief.get('requirements'), 'requirements')]
    return brief_id, name, requirements


def read_rubric(raw):
    criteria = {}
    for value in sequence(raw, 'criteria'):
        item = mapping(value, 'criterion')
        criterion_id = key(item.get('id'), 'criterion id')
        if criterion_id in criteria:
            raise ValueError(f'Duplicate criterion: {criterion_id}')
        label = line(item.get('label'), 'criterion label')
        weight = integer(item.get('weight'), 'criterion weight', 1, 100)
        standard = line(item.get('criterion'), 'criterion description')
        criteria[criterion_id] = (label, weight, standard)
    if sum(value[1] for value in criteria.values()) != 100:
        raise ValueError('Criterion weights must total exactly 100.')
    return criteria


def read_inventory(directory, filename):
    filename = line(filename, 'inventory filename')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*\.json', filename):
        raise ValueError('Use a sibling JSON audit filename.')
    source = directory / filename
    if source.resolve().parent != directory:
        raise ValueError('Use an inventory file in the same folder as the review.')
    audit = read_json(source)
    if audit.get('schema') != 'pptx-editability-v1':
        raise ValueError(f'{filename} must be a PPTX editability audit.')
    count = integer(audit.get('slide_count'), 'audit slide count', 1)
    slides = sequence(audit.get('slides'), 'audit slides')
    classes = Counter()
    for number, raw in enumerate(slides, 1):
        slide = mapping(raw, 'audit slide')
        if integer(slide.get('number'), 'slide number', 1) != number:
            raise ValueError(f'{filename} must list consecutive slides in presentation order.')
        category = line(slide.get('category'), 'slide category')
        if category not in CLASSES:
            raise ValueError(f'{filename} contains an unsupported slide category.')
        classes[category] += 1
    summary = mapping(audit.get('summary'), 'audit summary')
    expected_summary = {category: classes[category] for category in CLASSES}
    if set(summary) != set(CLASSES) or any(
        integer(summary[category], 'summary count') != expected_summary[category] for category in CLASSES
    ) or count != len(slides):
        raise ValueError(f'{filename} slide counts do not reconcile. Regenerate its audit.')
    return line(audit.get('file'), 'audit file'), count, expected_summary


def read_scores(raw, criteria, count):
    scores = {}
    for criterion_id, item in mapping(raw, 'scores').items():
        if criterion_id not in criteria:
            raise ValueError(f'Unknown scored criterion: {criterion_id}')
        score = mapping(item, 'score')
        value = integer(score.get('score'), 'review score', 0, MAX_SCORE)
        reason = line(score.get('evidence'), 'review evidence')
        slides = [integer(number, 'evidence slide number', 1, count)
                  for number in sequence(score.get('slides'), 'evidence slides')]
        if len(set(slides)) != len(slides):
            raise ValueError('Each evidence slide number must be unique within its score.')
        scores[criterion_id] = (value, reason, slides)
    return scores


def candidates(raw, directory, brief_id, criteria):
    results = []
    ids = set()
    filenames = set()
    for item in sequence(raw, 'candidates'):
        item = mapping(item, 'candidate')
        candidate_id = key(item.get('id'), 'candidate id')
        label = line(item.get('label'), 'candidate label')
        if candidate_id in ids or label.casefold() in {entry[0].casefold() for entry in results}:
            raise ValueError(f'Duplicate candidate: {candidate_id}')
        if key(item.get('brief_id'), 'candidate brief id') != brief_id:
            raise ValueError(f'{label} must use the shared brief revision {brief_id}.')
        file, count, summary = read_inventory(directory, item.get('inventory'))
        if file in filenames:
            raise ValueError(f'Each candidate must have a distinct export filename: {file}')
        scores = read_scores(item.get('scores'), criteria, count)
        results.append((label, file, count, summary, scores))
        ids.add(candidate_id)
        filenames.add(file)
    if len(results) < 2:
        raise ValueError('Supply at least two candidates.')
    return results


def md(value):
    return re.sub(r'([\\`*_{}\[\]<>|])', r'\\\1', value)


def weighted(scores, criteria):
    if len(scores) != len(criteria):
        return f'Pending ({len(criteria) - len(scores)} unscored)'
    numerator = sum(scores[name][0] * item[1] for name, item in criteria.items())
    whole, remainder = divmod(numerator, MAX_SCORE)
    return f'{whole}.{remainder * 2}/100'


def compare(path):
    data = read_json(path)
    brief_id, name, requirements = read_brief(data.get('brief'))
    criteria = read_rubric(data.get('criteria'))
    reports = candidates(data.get('candidates'), path.resolve().parent, brief_id, criteria)
    lines = ['# PowerPoint export comparison', '', f'- Shared brief: {md(name)} ({md(brief_id)})',
             '- Review scale: 0 = unmet, 5 = fully met. Scores use the same criteria and weights for every export.',
             '', '## Brief requirements', '']
    lines.extend(f'- {md(requirement)}' for requirement in requirements)
    lines.extend(('', '## Package observations', '',
                  '| Export | Slides | Native indicators | Mixed | Raster-only | Vector pictures | Unknown |',
                  '| --- | ---: | ---: | ---: | ---: | ---: | ---: |'))
    for label, file, count, summary, _ in reports:
        quantities = ' | '.join(str(summary[kind]) for kind in CLASSES)
        lines.append(f'| {md(label)} ({md(file)}) | {count} | {quantities} |')
    lines.extend(('', '## Shared reviewer rubric', '',
                  '| Criterion | Weight | Review requirement |', '| --- | ---: | --- |'))
    for label, weight, standard in criteria.values():
        lines.append(f'| {md(label)} | {weight}% | {md(standard)} |')
    lines.extend(('', '## Reviewer scores and evidence', '',
                  '| Export | Criterion | Score | Evidence |', '| --- | --- | ---: | --- |'))
    for label, _, _, _, scores in reports:
        for criterion_id, (criterion, _, _) in criteria.items():
            if criterion_id in scores:
                value, reason, slides = scores[criterion_id]
                evidence = 'Slides ' + ', '.join(map(str, slides)) + '. ' + md(reason)
                score = f'{value}/{MAX_SCORE}'
            else:
                score, evidence = 'Pending', 'Review against the shared criterion.'
            lines.append(f'| {md(label)} | {md(criterion)} | {score} | {evidence} |')
    lines.extend(('', '## Weighted review', ''))
    for label, _, _, _, scores in reports:
        lines.append(f'- {md(label)}: {weighted(scores, criteria)}')
    lines.extend(('', 'Package observations are structural indicators. Reviewer scores reflect the supplied evidence for these files.'))
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review', type=Path)
    args = parser.parse_args()
    try:
        print(compare(args.review))
    except (OSError, ValueError, UnicodeError, RecursionError) as error:
        parser.exit(2, f'Error: {error}\n')


if __name__ == '__main__':
    main()
