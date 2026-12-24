from village import resolve
import unicodedata
def norm(s):return re.sub(r"[\s#_\-\u200b-\u200f\ufeff]","",unicodedata.normalize("NFKC",s)).casefold()
import re,html,json,os,time,subprocess,urllib.parse as url
from pathlib import Path
base='https://www.madmap.co.kr/maps/'
def get(u):
 time.sleep(.6)
 return subprocess.check_output(['curl','-fsSL','--max-time','24','--retry','2',u]).decode()
def clean(s):return html.unescape(re.sub('<[^>]+>','',re.sub('<!--.*?-->','',s,flags=re.S))).replace('\xa0',' ').strip()
def cards(s):
 for item in s.split('class="ma-item _post_item_wrap"')[1:]:
  item=item.split('class="title title-block">',1)
  ident=re.search(r'class="post_link_wrap[^>]*?idx=(\d+)',item[0])
  image=re.search(r'url\(&quot;(https://cdn.imweb.me/[^&]+)&quot;',item[0])
  if not ident or len(item)<2:continue
  t=item[1].split('</div>')[0]
  region=re.search(r'<span[^>]*>(.*?)</span>',t,re.S)
  title=clean(t.split('</span>',1)[-1])
  yield dict(id=ident[1],img=image[1] if image else '',title=title,region=clean(region[1]).strip('[]') if region else '')
def detail(s,d):
 body=re.split(r'class=[\x27"]board_txt_area',s)[1].split('>',1)[1].split('<div class="file_area"')[0]
 t=clean(re.sub(r'</(?:p|div|h\d)>|<br[^>]*>','\n',body))
 t=re.sub(r'[\u200b-\u200f\ufeff]','',t)
 y=re.search(r'제작\s*(?:연월|년도|연도|시기|일|년|월)\s*[:：]?\s*[-–]?\s*((?:19|20)\d\d)',t) or re.search(r'(?:^|\s)((?:19|20)\d\d)\s*[.년/-]\s*\d{1,2}',t[:480])
 org=re.search(r'(?:^|\n)[ \t]*(?:(?:제작(?:\s*기관|한\s*곳|처)?|Produce)[ \t]*[:：]|(?:project\s+)?(?:direct(?:ed)?(?:\s*&\s*designed)?|made|produced)\s+by\b[ \t]*[:：]?)[ \t]*([^,\n]{1,70})',t,re.I)
 loc=re.search(r'LOCATION[ \t:：]*([^\n]{1,60})',t,re.I)
 d['locality']=re.split('KEYWORD',loc[1])[0].strip() if loc else ''
 tags=[clean(x)[:80] for x in re.findall(r"""<span[^>]*class=["'][^"']*\bmmChip6\b[^"']*["'][^>]*>(.*?)</span>""",body,re.S) if norm(clean(x))]
 text=norm(t+' '+d['title'])
 d.update(year=int(y[1]) if y else None,org=org[1].strip() if org else '',keys=list(dict.fromkeys([k for k in keywords if norm(k) in text]+tags)))
 return d
keywords=json.load(open('keywords.json'))
def run():
 old={d['id']:d for d in json.loads(Path('data.json').read_text())} if Path('data.json').exists() else {}
 out={}; fix=json.load(open('locations.json'))
 for page in range(1,201):
  s=get(base+'?page='+str(page))
  rows=list(cards(s))
  if not rows or not any(d['id'] not in out for d in rows):raise ValueError('목록 확인 필요')
  for d in rows:
   i=d['id']
   if i in old and old[i].get('v')==3 and old[i].get('checked',0)>time.time()-86400:
    d={**old[i],**d}
   else:
    detail(get(base+'?bmode=view&idx='+i),d);d['checked']=time.time();d['v']=3
   if 'locality' in d or not d.get('area') or i in fix or d.get('area')=='개별 지정' or d.get('areaTitle')!=d['title']:
    d['area'],d['point']=resolve(d,fix)
   d['areaTitle']=d['title']
   d.pop('locality',None)
   d['source']='통계청 SGIS 행정동 경계 기반 대표점 · https://github.com/vuski/admdongkor ver20261001' if d['area'] and i not in fix else ''
   if d['point'] is not None:
    lat,lon=d['point']
    if not (-90<=lat<=90 and -180<=lon<=180):raise ValueError(i)
   out[i]=d
  if page==1:
   count=re.search(r'MAP ARCHIVE\s*<em>([0-9,]+)',s)
   if not count:raise ValueError('글 수 확인 필요')
   total=int(count[1].replace(',',''))
  if len(out)>=total:break
  if not re.search(r'[?&]page='+str(page+1)+r'\b',s):break
 if len(out)<total or len(out)<len(old)*.8:raise ValueError('목록 급감 확인 필요')
 Path('data.json').write_text(json.dumps(list(out.values()),ensure_ascii=False))
if __name__=='__main__':run()
