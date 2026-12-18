"""Compatibility entry point: actual Eventforge film dialogue authoring."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools/ashfall_devkit/scene'))
from film_dialogue import main
if __name__=='__main__':main()
