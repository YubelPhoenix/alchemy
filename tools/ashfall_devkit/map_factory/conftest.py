"""Share the historical-scope test helper with Map Factory tests."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'qa'))
sys.path.append(str(Path(__file__).resolve().parents[1]))      # environmentforge, atmosphere: a file run alone finds them too
