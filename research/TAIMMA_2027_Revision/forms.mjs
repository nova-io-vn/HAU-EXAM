import fs from 'node:fs/promises'
import {Workbook,SpreadsheetFile,FileBlob} from '@oai/artifact-tool'
const dir='outputs/379_pilot'
await fs.mkdir(dir,{recursive:true})
const read=async p=>JSON.parse(await fs.readFile(p,'utf8'))
const tasks=await read('tasks.json'),t=tasks[9],pilot=await read('pilot.json')
const options=['Dùng ngay','Sửa nhẹ','Sửa nhiều','Loại','Chưa rõ']
const fields=['Đáp án tự giải','Số đáp án đúng','Đúng kiến thức','Nhiễu hợp lý','Rõ nghĩa','Đúng chủ đề','Độ khó','Căn cứ','Quyết định','Phút chấm','Phút sửa','Trang và lý do']
const scales=[null,['0','1','2','3','4','?'],...Array(4).fill(['0','1','2','?']),['Dễ','Vừa','Khó','?'],['Đủ','Một phần','Không thấy','Mâu thuẫn','?'],options]
const rows=pilot.result.map((q,i)=>['P0'+(i+1),q.question,...q.options.map(o=>o.content)])
async function sheet(w,name,head,lines,widths,start,valid=[]){
 const s=w.worksheets.add(name),n=lines.length+1
 const r=s.getRangeByIndexes(0,0,n,head.length)
 r.values=[head,...lines.map(x=>head.map((_,i)=>x[i]??null))]
 r.format.wrapText=true;r.format.rowHeight=92
 widths.forEach((v,i)=>s.getRangeByIndexes(0,i,n,1).format.columnWidth=v)
 const h=s.getRangeByIndexes(0,0,1,head.length)
 h.format.fill='#133753';h.format.font={bold:true,color:'#FFFFFF'};h.format.rowHeight=38
 if(start<head.length) s.getRangeByIndexes(1,start,n-1,head.length-start).format.fill='#E2F4F0'
 valid.forEach((values,i)=>{if(values)s.getRangeByIndexes(1,start+i,n-1,1).dataValidation={rule:{type:'list',values}}})
 s.freezePanes.freezeRows(1)
}
async function save(w,file){
 const path=dir+'/'+file+'.xlsx'
 await (await SpreadsheetFile.exportXlsx(w)).save(path)
 const check=await SpreadsheetFile.importXlsx(await FileBlob.load(path))
 if(!check.worksheets.getItemAt(0).getRange('A2').values[0][0])throw Error(file)
 console.log(file)
}
for(let i=1;i<=6;i++){
 const w=Workbook.create(),blind=i<=3,final=i===6
 const refs=blind?[]:final?['TH1','TH2']:['GV1','GV2','GV3']
 const head=['Mã','Câu hỏi','A','B','C','D',...refs,...fields]
 const order=[[2,0,1],[1,2,0],[0,2,1]][i-1]||[0,1,2]
 await sheet(w,'Phiếu thử',head,order.map(j=>rows[j]),[11,42,26,26,26,26,...refs.map(()=>28),16,13,13,13,13,13,14,18,17,12,12,40],6+refs.length,scales)
 await sheet(w,'Quy trình',['Bước','Hướng dẫn'],[
 ['Phạm vi','Ba câu thử. Chỉ dùng để kiểm tra quy trình, không gộp vào thí nghiệm chính.'],
 ['Nguồn',t.file+' • trang PDF '+t.pages.join('–')],
 ['Thực hiện',blind?'Tự giải từng câu. Chưa xem khóa AI hay nhãn của đồng nghiệp.':'Ghép theo mã, không ghép theo số dòng. Nhập nhận xét từng bản vào cột tương ứng. Ghi lý do phân xử.'],
 ['Ghi điểm','0 sai hoặc không đạt, 1 cần sửa, 2 đạt, ? chưa đủ bằng chứng. Ghi tất cả chữ cái đúng.'],
 ['Hoàn thành','Chỉ dùng ngay khi câu đúng, duy nhất, rõ, sát chủ đề, mức vừa và nhiễu đạt. Ghi số phút thực đo.']
 ],[20,78],2)
 await save(w,blind?'01_GV'+i:final?'03_Tac_gia':'02_TH'+(i-3))
}
const w=Workbook.create()
await sheet(w,'Học liệu',['Mã','Tài liệu','Trang PDF','Nhiệm vụ','Đơn vị cách trắng','SHA-256'],tasks.map(x=>[x.id,x.file,x.pages.join('–'),x.topic,x.words,x.sha256]),[10,47,14,42,16,46],6)
await save(w,'00_Hoc_lieu')
