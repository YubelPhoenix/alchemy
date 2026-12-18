"""Let each test file run on its own."""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))      # environmentforge, atmosphere: a file run alone finds them too
