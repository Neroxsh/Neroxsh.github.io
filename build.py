"""Build the Pages entry point. Run python web/build.py publication after copying static files."""
from pathlib import Path
import sys,re,base64,io
from PIL import Image
root=Path(__file__).parent
html=(root/'index.html').read_text('utf8')
html=re.sub('<link rel="stylesheet" href="styles.css[^"]*">',lambda m:'<style>'+(root/'styles.css').read_text('utf8')+'</style>',html)
def script(m):
    code=(root/m[1]).read_text('utf8').replace('</script','<\\/script')
    return '<script>'+code+'</script>'
def image(m):
    f=root/m[2]
    data=f.read_bytes()
    mime={'.svg':'svg+xml','.png':'png','.webp':'webp','.jpg':'jpeg'}[f.suffix]
    if len(data)>120000 and f.suffix in ('.png','.jpg'):
        im=Image.open(f)
        im.thumbnail((1050,850))
        buf=io.BytesIO()
        im.save(buf,'WEBP',quality=86)
        data=buf.getvalue()
        mime='webp'
    return m[1]+'="data:image/'+mime+';base64,'+base64.b64encode(data).decode()+'"'
html=re.sub('<script src="([^"?]+)(?:[?][^"]*)?"></script>',script,html)
html=re.sub('(src|poster)="(public/[^"]+[.](?:png|webp|jpg|svg))"',image,html)
html=html.replace('preload="metadata"','preload="none"')
out=Path(sys.argv[1])
if out.resolve()==root.resolve():raise ValueError('Use a separate output directory')
(out/'index.html').write_text(html,'utf8')
