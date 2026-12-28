from pathlib import Path
import pymupdf as pdf, hashlib,json,re,unicodedata
R=Path(__file__).resolve().parent
paths=sorted((R.parents[1]/'demo/Giao-Trinh-PTIT').rglob('*.pdf'))
ids=[3,15,20,25,30,35,40,45,50,55,60,65,70,75,80,100,105,120,125,130,140,150,185,190]
def page(d,n):return ' '.join(unicodedata.normalize('NFC',d[n-1].get_text()).split())
if __name__=='__main__':
 for i in ids:
  d=pdf.open(paths[i]);n=len(d)//3+1
  print(i,page(d,n)[30:100])
