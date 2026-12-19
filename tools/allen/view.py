import sys, json
from PIL import Image
# view.py page_number(int) -> /tmp/allen/view/hP{a,b}.jpg crops of the text column from hi-res
p=int(sys.argv[1]); vol=sys.argv[2] if len(sys.argv)>2 else 'v3'
im=Image.open(f'/tmp/allen/hi/{vol}-{p:03d}.png'); w,h=im.size
r=json.load(open('/tmp/scripts/last.json'))
bbs=[x['bbox'] for x in r if x.get('page')==f'{p:03d}']
y0=min(b[1] for b in bbs)-60; y1=max(b[3] for b in bbs)+15
x0=max(0,min(b[0] for b in bbs)-40); x1=min(w,max(b[2] for b in bbs)+40)
mid=(y0+y1)//2
for n,(a,b) in (('a',(y0,mid+30)),('b',(mid-30,y1))):
    c=im.crop((x0,a,x1,b)); c.save(f'/tmp/allen/view/h{p}{n}.png')
print(x0,y0,x1,y1)
