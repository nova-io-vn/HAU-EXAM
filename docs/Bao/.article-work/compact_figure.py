from pathlib import Path
import sys
sys.path.insert(0, 'D:/Exam/docs/Bao/.article-work/python-deps')
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

out=Path('D:/Exam/docs/Bao/HAU_RAG_Compact/figures/method-overview.pdf')
c=canvas.Canvas(str(out),pagesize=(346,243))
c.setTitle('HAU Exam implemented retrieval and validation paths')
def box(x,y,w,h,lines,bg='#f1f5f9'):
    c.setFillColor(HexColor(bg)); c.setStrokeColor(HexColor('#64748b')); c.setLineWidth(.5)
    c.roundRect(x,y,w,h,3,fill=1,stroke=1)
    c.setFillColor(HexColor('#172033')); c.setFont('Times-Roman',9)
    top=y+h/2+(len(lines)-1)*5-3
    for i,line in enumerate(lines): c.drawCentredString(x+w/2,top-i*10,line)
def arrow(x1,y1,x2,y2):
    import math
    c.setStrokeColor(HexColor('#475569')); c.setFillColor(HexColor('#475569')); c.setLineWidth(.65)
    c.line(x1,y1,x2,y2)
    angle=math.atan2(y2-y1,x2-x1)
    p=c.beginPath(); p.moveTo(x2,y2)
    p.lineTo(x2-4*math.cos(angle-.45),y2-4*math.sin(angle-.45))
    p.lineTo(x2-4*math.cos(angle+.45),y2-4*math.sin(angle+.45)); p.close(); c.drawPath(p,fill=1,stroke=0)
box(74,211,198,27,['Source document and requested concepts'])
for x,lines in [(3,['Coverage selector','Gain minus redundancy']),(120,['Hash-cosine retrieval','Evidence condition']),(237,['Hash-cosine retrieval','Audited condition'])]:
    arrow(173,211,x+53,190)
    box(x,151,106,39,lines)
    arrow(x+53,151,x+53,139)
box(3,102,106,37,['Structured generation','Standard validation'])
box(120,102,106,37,['Structured generation','Evidence contract'])
box(237,102,106,37,['Structured generation','Evidence contract'])
arrow(56,102,56,43); arrow(173,102,173,43); arrow(290,102,290,90)
box(237,55,106,35,['With / without evidence','Rotated options'])
arrow(290,55,290,43)
box(3,16,340,27,['Persisted AI result and trace; independent faculty review'],bg='#eaf2fa')
c.setFont('Times-Italic',8); c.setFillColor(HexColor('#475569'))
c.drawString(5,3,'Three separate paths; joint coverage-by-audit comparison is not yet implemented.')
c.save()
print(out)
