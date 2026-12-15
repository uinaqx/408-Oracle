"""Assemble two portable, self-contained video packages and check byte identity."""
import zipfile,hashlib,sys,shutil,json
from pathlib import Path
from story import OUT, KIT, TEMP

def sha(data):return hashlib.sha256(data).hexdigest()

def package(label,inputs):
    files=[p.relative_to(OUT).as_posix() for p in inputs]
    assert len(set(files))==len(files)
    arch=TEMP/f'408-{label}.zip'
    digests={}
    with zipfile.ZipFile(arch,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name in files:
            path=OUT/name
            digests[name]=sha(path.read_bytes())
            z.write(path,name)
        z.writestr('SHA256SUMS.txt',''.join(f'{digest}  {name}\n' for name,digest in digests.items()))
    with zipfile.ZipFile(arch) as z:
        assert all(sha(z.read(name))==digests[name] for name in files)
        assert not z.testzip()
        assert all('/.' not in name and not name.startswith(('/','.')) for name in z.namelist())
        if 'voice/408-timeline.json' in files:
            assert len(json.loads(z.read('voice/408-timeline.json'))['cues'])==127
    target=OUT/arch.name
    shutil.move(arch,target)
    print(f'{label} validated {len(digests)} inputs, {target.stat().st_size/1e6:.2f} MB',flush=True)
    return target

def main():
    TEMP.mkdir(exist_ok=True,parents=True)
    voices=sorted(p for p in KIT.iterdir() if p.is_file() and not p.name.startswith('.'))
    assert len(voices)==17,[f.name for f in voices]
    basics=[OUT/'先读我.txt',OUT/'index.html',OUT/'408-cover.png',OUT/'408-proxy.mp4']
    hires=[OUT/'408-captioned.mp4',OUT/'408-master.mp4']
    tables=sorted(p for p in (OUT/'evidence').iterdir() if p.is_file() and not p.name.startswith('.'))
    assert len(list((OUT/'evidence').glob('*.csv')))==10
    research=package('evidence',tables)
    small=package('voice-kit',basics+voices)
    all_in=package('complete',basics+hires+voices+tables)
    (OUT/'SHA256SUMS.txt').write_text(''.join(f'{sha(p.read_bytes())}  {p.relative_to(OUT).as_posix()}\n' for p in [small,all_in,research]+basics+hires+voices+tables))
    assert small.stat().st_size<35_000_000
    assert all_in.stat().st_size<100_000_000
if __name__=='__main__':main()
