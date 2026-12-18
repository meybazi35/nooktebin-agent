import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from knowledge_dashboard import build_dashboard, render_markdown

class KnowledgeDashboardTestsundefined