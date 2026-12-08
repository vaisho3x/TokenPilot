"""Opt-in status line installer; preserves other settings and backs up originals."""
import argparse, json, pathlib, shutil, sys, os, tempfile

def configure(path, replace=False):
    path = pathlib.Path(path)
    data = json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else {}
    if not isinstance(data, dict): raise ValueError('Settings must be a JSON object')
    script = pathlib.Path(__file__).resolve().with_name('live_meter.py')
    # Forward slashes work with Python on Windows; quote both paths for shell use.
    import shlex
    def quote(s):
        if os.name == 'nt':
            if any(c in s for c in '"%\r\n!$`'): raise ValueError('Unsupported shell character in path')
            return '"'+s+'"'
        return shlex.quote(s)
    command = quote(pathlib.Path(sys.executable).as_posix())+' '+quote(script.as_posix())
    desired = {'type':'command','command':command,'padding':0}
    if data.get('statusLine') == desired: return 'Already enabled'
    if 'statusLine' in data and not replace: raise ValueError('Existing statusLine preserved. Use --replace only if you want to replace it.')
    path.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    if path.exists():
        fd, name = tempfile.mkstemp(prefix='settings.tokenpilot-',suffix='.bak',dir=path.parent); os.close(fd)
        backup = pathlib.Path(name); shutil.copy2(path, backup)
    data['statusLine'] = desired
    fd, name = tempfile.mkstemp(dir=path.parent); os.close(fd)
    try:
        pathlib.Path(name).write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
        if path.exists(): shutil.copymode(path,name)
        os.replace(name,path)
    finally:
        if os.path.exists(name): os.unlink(name)
    return 'Enabled. Backup: '+str(backup) if backup else 'Enabled. New settings file created.'

if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('--enable',action='store_true',required=True); p.add_argument('--replace',action='store_true'); p.add_argument('--settings',type=pathlib.Path,default=pathlib.Path.home()/'.claude'/'settings.json'); a=p.parse_args()
    try: print(configure(a.settings,a.replace))
    except (ValueError,OSError) as e: p.exit(1,str(e)+'\n')
