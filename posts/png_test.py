from pathlib import Path
from PIL import Image
from random import Random
import string

im = Image.new("RGB", (256, 256))
im.putdata([(x,y,160) for y in range(256) for x in range(256)])
base = im.tobytes()
def decode(raw):
    def read(i,j):
        return bytes(sum((raw[k+h]&1)<<(7-h) for h in range(8))
                     for k in range(8*i,8*j,8))
    if read(0,3) != b"LSB":
        return None
    n = int.from_bytes(read(3,5),"big")
    return read(5,5+n) if (5+n)*8 <= len(raw) else None

rng = Random(115)
for label, msg in [('original',None),('short',b'GAME ON!'),
                   ('repeat',b'GAME ON!'*1024),
                   ('mixed',''.join(rng.choices(string.ascii_letters,k=8192)).encode())]:
    data = bytearray(base)
    if msg:
        p = Path(label+'.txt')
        p.write_bytes(msg)
        packet = b'LSB'+len(msg).to_bytes(2,'big')+p.read_bytes()
        for i in range(len(packet)*8):
            data[i] = (data[i]&254) | ((packet[i//8]>>(7-i%8))&1)
    path = Path(label+'.png')
    Image.frombytes('RGB',im.size,bytes(data)).save(path,compress_level=6)
    with Image.open(path) as saved:
        raw = saved.tobytes()
    result = decode(raw)
    assert result == msg
    delta = [abs(a-b) for a,b in zip(base,raw)]
    assert max(delta)<=1
    print(label,path.stat().st_size,sum(delta),max(delta),repr(result[:8]) if msg else 'no marker', 'PASS')
    if msg:
        Image.frombytes('RGB',im.size,bytes(v*255 for v in delta)).save(label+'-diff.png')
