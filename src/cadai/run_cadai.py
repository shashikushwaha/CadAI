"""Launch with the CAD environment's DLL paths ahead of other Python installs."""
import os
import sys
from pathlib import Path


def prepare_windows_environment():
    if os.name != 'nt' or os.environ.get('CADAI_LAUNCH_READY') == '1':
        return
    env = os.environ.copy()
    base = sys.base_prefix
    paths = [p for p in env.get('PATH', '').split(os.pathsep) if p]
    conda_root = env.get('CONDA_PREFIX', '')
    def unrelated_python(path):
        normalized = path.lower().replace('/', '\\')
        return ('anaconda' in normalized or 'miniconda' in normalized or 'conda' in normalized
                or (conda_root and normalized.startswith(conda_root.lower().rstrip('\\') + '\\'))
                or (conda_root and normalized == conda_root.lower().rstrip('\\'))
                or ('python' in normalized and not normalized.startswith(base.lower().replace('/', '\\'))))
    paths = [p for p in paths if not unrelated_python(p)]
    env['PATH'] = os.pathsep.join([os.path.dirname(sys.executable), base,
                                  os.path.join(base, 'DLLs'), *paths])
    for key in list(env):
        if key.startswith('CONDA') or key in ('PYTHONHOME', 'PYTHONPATH', '_CE_CONDA', '_CE_M'):
            env.pop(key, None)
    env['CADAI_LAUNCH_READY'] = '1'
    import subprocess
    raise SystemExit(subprocess.call([sys.executable, os.path.abspath(__file__), *sys.argv[1:]], env=env))


if __name__ == '__main__':
    prepare_windows_environment()
    if '--check' in sys.argv:
        import socket
        import cadquery
        import PySide6
        print(f'Python {sys.version.split()[0]}, CadQuery {cadquery.__version__}, PySide6 {PySide6.__version__}')
        raise SystemExit(0)
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from cadai.app import main
    raise SystemExit(main())
