# 지역 대표점 원자료: 통계청 SGIS 행정동 경계, vuski/admdongkor ver20261001 (선별·가공)
# https://github.com/vuski/admdongkor
import re,json
from pathlib import Path
atlas=json.loads(Path('villages.json').read_text())
def resolve(d,overrides):
 i=d['id'];r=d['region'];t=d['title']
 if i in overrides:return ('개별 지정',overrides[i])
 if i in atlas['posts']:
  title,name=atlas['posts'][i]
  if t==title:return name,atlas['points'][name]
 def candidates(text):
  hits=[]
  for name,pt in atlas['points'].items():
   parts=name.split()
   if len(parts)!=3:continue
   prov,city,dong=parts
   if not (prov.startswith(r) or (r=='수원' and city.startswith('수원시')) or (r=='충청' and prov.startswith(('세종','대전'))) or (r=='경상' and prov.startswith(('대구','울산'))) or (r=='전라' and prov.startswith(('전북','전남','광주')))):continue
   if len(dong)<3 or not dong.endswith(('동','읍','면')) or not re.search(r'(?<![가-힣])'+re.escape(dong),text):continue
   hits.append((name,pt))
  return hits
 for text in [d.get('locality',''),t]:
  hits=candidates(text)
  if hits:
   exact=[h for h in hits if h[0].split()[1] in text]
   if len(exact or hits)==1:return (exact or hits)[0]
   break
 return '',None
