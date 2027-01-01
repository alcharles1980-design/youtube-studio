"""What is on screen, for the checks: visuals/SCENES.yaml, read by the shared pipeline/render/scene/scene_spec.py. Only the two constants below are this video's."""
import pathlib, sys

BUILDER = 'visuals/v5/build_scenes.py'
HOOK_PARAGRAPHS = 4

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'pipeline/render/scene'))
from scene_spec import load
P, SPEC, HOOK = load(pathlib.Path(__file__).resolve().parent, HOOK_PARAGRAPHS)
