"""Reproduce R417 actual source map renders outside the checkout."""
import argparse
from pathlib import Path
import sys
p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
sys.path.insert(0,str(a.root.resolve()/'tools/qa/map_graphics'))
import viewer
project=viewer.Project(a.root);a.output.mkdir(parents=True,exist_ok=False)
for i in [196,216,225,230]:
    im,missing=project.render(i)
    if missing:raise ValueError(f'Row {i} missing render resources: {missing}')
    im.save(a.output/f'map-{i}.png')
