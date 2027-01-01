"""(30 Dec 2026) The record pre_albert.py writes before the opening approval lists what was there when it ran: voice/lines.json and every other file of the
video folder, the voice and pictures git ignores."""
import pathlib, subprocess, sys
T = pathlib.Path(__file__).resolve().parent; R = T.parent
sys.path.insert(0, str(R / 'scripts')); sys.path.insert(0, str(R / 'pipeline/qa'))
import pre_albert


def git(cwd, *a): return subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=cwd, capture_output=True, text=True)


def test_the_opening_record_changes_when_any_input_changes(tmp_path):
    v = tmp_path / 'content/v'
    names = ['script.md', 'claims.yaml', 'brief.md', 'outline.md', 'metadata.json', 'voice/lines.json', 'research/own.py', 'visuals/hook_page.py',
             'voice/hook_mix.wav', 'voice/body.wav', 'visuals/bg.jpg']
    for n in names: (v / n).parent.mkdir(parents=True, exist_ok=True); (v / n).write_text('1\n')
    git(tmp_path, 'init', '-q'); (tmp_path / '.git/info/exclude').write_text('*.wav\n*.jpg\n'); git(tmp_path, 'add', '-A'); git(tmp_path, 'commit', '-qm', 'x')
    def record():
        out = pre_albert.save_record(v, tmp_path / 'f.mp4', 'opening', 't', True, pre_albert.judged(v, 'opening'))
        return [l for l in out.read_text().split('```')[0].splitlines() if l.startswith(('- input ', '- stamp '))]
    was = record()
    assert any(l.startswith('- input voice/lines.json: ') for l in was), was
    assert record() == was      # the record itself, in audits/, is not one of its inputs
    for n in names:
        (v / n).write_text('2\n'); assert record() != was, n
        (v / n).write_text('1\n')
    assert pre_albert.judged(v, 'render') == []


if __name__ == '__main__':
    import pytest
    sys.exit(pytest.main([__file__, '-q']))
