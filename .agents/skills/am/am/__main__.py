import sys

from am import load, view

view({label: part for path in sys.argv[1:] for label, part in load(path).items()})
