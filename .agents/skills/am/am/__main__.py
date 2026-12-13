import argparse

from am import load, view

parser = argparse.ArgumentParser()
parser.add_argument("--tab", default="default")
parser.add_argument("paths", nargs="+")
args = parser.parse_args()
view({label: part for path in args.paths for label, part in load(path).items()}, tab=args.tab)
