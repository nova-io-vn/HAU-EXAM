from pathlib import Path
import time
import uno
from com.sun.star.beans import PropertyValue
from com.sun.star.document.MacroExecMode import NEVER_EXECUTE

root=Path(__file__).parent
def prop(k,v):
 p=PropertyValue();p.Name=k;p.Value=v;return p
local=uno.getComponentContext()
resolver=local.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver',local)
ctx=None
for _ in range(40):
 try:ctx=resolver.resolve('uno:socket,host=127.0.0.1,port=20020;urp;StarOffice.ComponentContext');break
 except Exception:time.sleep(.5)
if ctx is None:raise RuntimeError('Local document renderer did not start')
desktop=ctx.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop',ctx)
source=root.parent/'2255010017_Đinh Quốc Bảo_2027_DA_CHINH_SUA.docx'
doc=desktop.loadComponentFromURL(uno.systemPathToFileUrl(str(source)),'_blank',0,(prop('Hidden',True),prop('MacroExecutionMode',NEVER_EXECUTE)))
if doc is None:raise RuntimeError('Could not open report')
try:
 import re
 paragraphs=doc.Text.createEnumeration()
 while paragraphs.hasMoreElements():
  item=paragraphs.nextElement()
  if item.supportsService('com.sun.star.text.Paragraph') and re.match(r'^\[\d+\]\s',item.String):
   item.ParaAdjust=0;item.ParaFirstLineIndent=0
 styles=doc.StyleFamilies.getByName('ParagraphStyles')
 for name in styles.getElementNames():
  if name.startswith('Contents '):
   st=styles.getByName(name);st.CharFontName='Times New Roman';st.CharHeight=12;st.CharColor=0
 for marker,style in [('@@HAU_TOC@@',None),('@@HAU_FIGURES@@','FigureCaption'),('@@HAU_TABLES@@','TableCaption')]:
  search=doc.createSearchDescriptor();search.SearchString=marker
  found=doc.findFirst(search)
  if found is None:continue
  cursor=found.getText().createTextCursorByRange(found);cursor.String=''
  index=doc.createInstance('com.sun.star.text.ContentIndex')
  index.Title='';index.CreateFromOutline=(style is None);index.CreateFromMarks=False
  index.Level=3 if style is None else 1
  if style is not None:uno.invoke(index.LevelParagraphStyles,'replaceByIndex',(0,uno.Any('[]string',(style,))))
  found.getText().insertTextContent(cursor,index,False)
  if style is not None:
   info=index.getPropertySetInfo()
   print('INDEX_STYLE_PROPERTIES',[p.Name for p in info.getProperties() if 'Style' in p.Name or 'CreateFrom' in p.Name],flush=True)
   if info.hasPropertyByName('CreateFromLevelParagraphStyles'):index.CreateFromLevelParagraphStyles=True
   if info.hasPropertyByName('CreateFromParagraphStyles'):index.CreateFromParagraphStyles=True
   uno.invoke(index.LevelParagraphStyles,'replaceByIndex',(0,uno.Any('[]string',(style,))))
   print('INDEX_STYLE_VALUE',index.LevelParagraphStyles.getByIndex(0),flush=True)
 indexes=doc.getDocumentIndexes();print('INDEXES',indexes.getCount(),flush=True)
 for _ in range(2):
  doc.getTextFields().refresh()
  for i in range(indexes.getCount()):indexes.getByIndex(i).update()
 doc.store()
 target=root/'updated-fields.pdf'
 doc.storeToURL(uno.systemPathToFileUrl(str(target)),(prop('FilterName','writer_pdf_Export'),prop('Overwrite',True)))
 print('SAVED',source,flush=True);print('PDF',target,flush=True)
finally:
 doc.close(True)
 desktop.terminate()
