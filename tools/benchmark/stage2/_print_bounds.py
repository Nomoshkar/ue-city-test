import json

for f in ['low_visible_building_bounds.json', 'hero_visible_building_bounds.json', 'visible_building_bounds.json']:
    print('===', f)
    for e in json.load(open('tools/benchmark/stage2/' + f)):
        mb = e.get('main_bounds') or {}
        bb = e.get('base_bounds') or {}
        print('%-18s main size=%s min=%s' % (
            e['key'],
            [round(x) for x in mb.get('size_cm', [])],
            [round(x) for x in mb.get('min_cm', [])],
        ))
        if bb:
            print('%-18s base size=%s min=%s' % (
                '', [round(x) for x in bb.get('size_cm', [])] if bb else [],
                [round(x) for x in bb.get('min_cm', [])] if bb else []))
