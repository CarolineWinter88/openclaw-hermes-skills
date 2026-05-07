# Image Analysis Without Vision — Full Reference

Complete fallback workflow for when the provider doesn't support multimodal/vision inputs.

## Full Pixel Sampling Scripts

### Average Color
```javascript
var img=document.querySelector('img');
var c=document.createElement('canvas');
c.width=img.naturalWidth; c.height=img.naturalHeight;
var ctx=c.getContext('2d');
ctx.drawImage(img,0,0);
var d=ctx.getImageData(0,0,c.width,c.height).data;
var r=0,g=0,b=0;
for(var i=0;i<d.length;i+=4){r+=d[i];g+=d[i+1];b+=d[i+2]}
var n=d.length/4;
'avg: rgb('+Math.round(r/n)+','+Math.round(g/n)+','+Math.round(b/n)+')'
```

### Corner + Center Colors
```javascript
var img=document.querySelector('img');
var w=img.naturalWidth; var h=img.naturalHeight;
var c=document.createElement('canvas');
c.width=w;c.height=h;
var ctx=c.getContext('2d');
ctx.drawImage(img,0,0);
var d=ctx.getImageData(0,0,w,h).data;
var sample=function(x,y){var i=(y*w+x)*4;return [d[i],d[i+1],d[i+2]];};
var toRgb=function(arr){return 'rgb('+arr.join(',')+')'};
'c1:'+toRgb(sample(0,0))+' c2:'+toRgb(sample(w-1,0))+' c3:'+toRgb(sample(0,h-1))+' c4:'+toRgb(sample(w-1,h-1))+' center:'+toRgb(sample(w/2,h/2))
```

### Dominant Color Clusters (quantized)
```javascript
var img=document.querySelector('img');
var c=document.createElement('canvas');
c.width=Math.min(82,img.naturalWidth);
c.height=Math.min(82,img.naturalHeight);
var ctx=c.getContext('2d');
ctx.drawImage(img,0,0,c.width,c.height);
var d=ctx.getImageData(0,0,c.width,c.height).data;
var colors=[];
for(var i=0;i<d.length;i+=4){
  var key=Math.round(d[i]/32)+','+Math.round(d[i+1]/32)+','+Math.round(d[i+2]/32);
  colors.push(key)
}
var freq={};
colors.forEach(function(c){freq[c]=(freq[c]||0)+1});
var sorted=Object.entries(freq).sort(function(a,b){return b[1]-a[1]}).slice(0,10);
JSON.stringify(sorted)
```

### 20x20 ASCII Grid
```python
from PIL import Image
img = Image.open('<path>').resize((20, 20))
pixels = list(img.getdata())
for y in range(20):
    row = ''
    for x in range(20):
        r, g, b = pixels[y*20+x][:3]
        intensity = (r + g + b) // 3
        if intensity > 200:      row += '▓'
        elif intensity > 150:    row += '▒'
        elif intensity > 100:    row += '░'
        elif intensity > 50:     row += '·'
        else:                    row += ' '
    print(f'{y:2d} {row}')
```

## Advanced OCR Setup

```bash
pip3 install Pillow pytesseract
brew install tesseract
brew install tesseract-lang  # Chinese support
```

Run:
```python
import pytesseract
from PIL import Image
img = Image.open('<path>')
text = pytesseract.image_to_string(img, lang='eng+chi_sim')
print(text if text.strip() else '(no text detected)')
```

## Pitfalls

- `getcolors(maxcolors=10000)` returns None if the region has >10000 colors (photographic content). This itself is diagnostic.
- Chinese OCR requires `brew install tesseract-lang` + `lang='chi_sim'`.
- Image cache path: `~/.hermes/image_cache/img_*.jpg`
- Some providers (like deepseek-v4-flash) don't support any image analysis.
- Always verify OCR quality — false positives are common.
