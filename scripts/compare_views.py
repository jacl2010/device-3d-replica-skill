"""Build a local side-by-side and overlay viewer for a matched pair of images."""
import argparse
import base64
from pathlib import Path


def image_uri(path):
    data = path.read_bytes()
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        mime = 'image/png'
    elif data.startswith(b'\xff\xd8\xff'):
        mime = 'image/jpeg'
    elif data.startswith(b'RIFF') and data[8:12] == b'WEBP':
        mime = 'image/webp'
    else:
        raise ValueError(f'仅支持 PNG、JPEG、WebP 文件。请检查 {path}')
    return f'data:{mime};base64,' + base64.b64encode(data).decode('ascii')


PAGE = """<!doctype html>
<html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>实物与模型对照</title>
<style>
body{margin:2vw;background:#f4f4f2;color:#232425;font:15px system-ui,sans-serif}
header{display:flex;align-items:center;flex-wrap:wrap;gap:1em;margin-bottom:1em}
button{font:inherit;border:1px solid #bbb;border-radius:8px;background:white;padding:.45em .9em;cursor:pointer}
label{display:flex;gap:.6em;align-items:center}input{accent-color:#126a68;width:24vw}
main{display:grid;grid-template-columns:1fr 1fr;gap:12px}
figure{margin:0;position:relative;min-width:0;background:#dededb}
img{display:block;width:100%;height:75vh;object-fit:contain}
figcaption{position:absolute;top:0;left:0;padding:.3em .6em;color:white;background:#222c}
.overlay{grid-template-columns:1fr}.overlay figure{grid-area:1/1}
.overlay figcaption{display:none}.overlay figure+figure{opacity:var(--mix)}
p{line-height:1.6}strong{color:#973c16}
@media(max-width:700px){main{grid-template-columns:1fr}main:not(.overlay) img{height:35vh}}
</style>
<header><b>实物与模型对照</b><button id="pair">并排查看</button>
<label>参考图<input type="range" min="0" max="100" value="50" aria-label="模型不透明度">模型</label>
<button id="flip">切换单图</button><output aria-live="polite"></output></header>
<main><figure><img src="@REF@" alt="参考图"><figcaption>参考图</figcaption></figure>
<figure><img src="@MODEL@" alt="模型"><figcaption>模型</figcaption></figure></main>
<p><strong></strong>先对照固定轮廓，再拖动滑块检查独立细节。滑块数值仅代表模型不透明度。</p>
<script>
const board=document.querySelector('main'), slider=document.querySelector('input')
const statusText=document.querySelector('output')
function overlay(value){
 slider.value=value
 board.classList.add('overlay')
 board.style.setProperty('--mix',value/100)
 statusText.textContent='模型 '+value+'%'
}
slider.oninput=()=>overlay(Number(slider.value))
document.querySelector('#flip').onclick=()=>overlay(slider.valueAsNumber>=50?0:100)
document.querySelector('#pair').onclick=()=>{
 board.classList.remove('overlay')
 slider.value=50
 statusText.textContent=''
}
window.addEventListener('load',()=>{
 const [a,b]=document.images
 const note=document.querySelector('strong')
 if(!a.naturalWidth||!b.naturalWidth)note.textContent='有图片未能解码，先检查原文件。'
 else if(a.naturalWidth*b.naturalHeight!==b.naturalWidth*a.naturalHeight)
  note.textContent='画幅比例不同，已等比显示。请先匹配渲染画幅和取景再判断偏差。'
})
</script></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('reference', 'render', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != '.html':
        parser.error('请指定新的 .html 输出文件。')
    try:
        page = PAGE.replace('@REF@', image_uri(args.reference)).replace('@MODEL@', image_uri(args.render))
        with args.output.open('x', encoding='utf-8') as file:
            file.write(page)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(args.output.resolve())


if __name__ == '__main__':
    main()
