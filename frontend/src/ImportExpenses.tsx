import { useRef, useState } from 'react';
import axios from 'axios';
import { Download, FileUp, X } from 'lucide-react';
import base from './styles.module.css';
import extra from './profile-import.module.css';
const s = {...base, ...extra};

type Props = { close:()=>void; onImported:()=>Promise<void> };
const columns = ['name','category','supplier','amount','frequency','nextDate','active','note','workStage','allocation','documentsReceived'];
const aliases:Record<string,string> = {'название':'name','категория':'category','поставщик':'supplier','сумма':'amount','периодичность':'frequency','дата':'nextDate','следующая оплата':'nextDate','активен':'active','примечание':'note','этап работ':'workStage','культура или участок':'allocation','документы получены':'documentsReceived'};
const sample = '\uFEFFname;category;supplier;amount;frequency;nextDate;active;note\r\nДизельное топливо;Топливо;ООО Нефтеснаб;35000;monthly;2027-01-15;true;Для техники\r\nКорма;Корма;ООО Агрокорм;12000;quarterly;2027-02-01;true;\r\n';

function parseCsv(text:string): string[][] {
  const firstLine = text.split(/\r?\n/,1)[0];
  const delimiter = firstLine.includes(';') ? ';' : ',';
  const rows:string[][] = []; let row:string[] = []; let cell = ''; let quoted = false; let endedQuote = false;
  for (let i=0; i<text.length; i++) {
    const c = text[i];
    if (quoted) { if (c === '"') { if (text[i+1] === '"') { cell += '"'; i++; } else { quoted = false; endedQuote = true; } } else cell += c; }
    else if (c === '"') { if (cell || endedQuote) throw new Error('Некорректные кавычки в CSV.'); quoted = true; }
    else if (c === delimiter) { row.push(cell); cell=''; endedQuote=false; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && text[i+1] === '\n') i++; row.push(cell); if (row.some(value=>value.trim())) rows.push(row); row=[]; cell=''; endedQuote=false; }
    else { if (endedQuote && !/\s/.test(c)) throw new Error('Некорректный текст после кавычек в CSV.'); if (!endedQuote) cell+=c; }
  }
  if (quoted) throw new Error('В CSV не закрыты кавычки.');
  row.push(cell); if (row.some(value=>value.trim())) rows.push(row);
  return rows;
}
function decode(text:string, extension:string): Record<string,unknown>[] {
  const clean = text.replace(/^\uFEFF/, '');
  if (extension === 'json') { const data:unknown = JSON.parse(clean); if (!Array.isArray(data)) throw new Error('JSON должен содержать массив расходов.'); return data; }
  const rows = parseCsv(clean);
  if (rows.length < 2) throw new Error('Добавьте в CSV заголовок и хотя бы один расход.');
  const header = rows[0].map(value=>aliases[value.trim().toLowerCase()]||value.trim());
  if (new Set(header).size !== header.length || header.some(value=>!columns.includes(value))) throw new Error('Проверьте названия столбцов CSV по образцу.');
  if (['name','category','amount','frequency','nextDate'].some(field=>!header.includes(field))) throw new Error('В CSV отсутствуют обязательные столбцы. Скачайте образец.');
  return rows.slice(1).map((values,index)=>{
    if (values.length !== header.length) throw new Error(`Строка ${index+2}: неверное число столбцов.`);
    const item:Record<string,unknown> = {};
    header.forEach((key,i)=>{ item[key]=values[i].trim(); });
    if (item.active === '' || item.active === undefined) item.active=true;
    else if (item.active === 'true' || item.active === '1') item.active=true;
    else if (item.active === 'false' || item.active === '0') item.active=false;
    else throw new Error(`Строка ${index+2}: active должен быть true или false.`);
    if (item.documentsReceived === '' || item.documentsReceived === undefined) item.documentsReceived=false;
    else if (item.documentsReceived === 'true' || item.documentsReceived === '1') item.documentsReceived=true;
    else if (item.documentsReceived === 'false' || item.documentsReceived === '0') item.documentsReceived=false;
    else throw new Error(`Строка ${index+2}: documentsReceived должен быть true или false.`);
    return item;
  });
}
async function decodeXlsx(file:File) {
  const ExcelJS=(await import('exceljs')).default;const workbook=new ExcelJS.Workbook();
  const buffer=await file.arrayBuffer();await workbook.xlsx.load(buffer as unknown as Parameters<typeof workbook.xlsx.load>[0]);
  const sheet=workbook.worksheets[0];if(!sheet || sheet.rowCount<2)throw new Error('Добавьте в первый лист заголовки и расходы.');
  if(sheet.rowCount>1001 || sheet.columnCount>30)throw new Error('Допускается до 1000 расходов и 30 столбцов.');
  const width=sheet.getRow(1).cellCount;
  const lines:string[]=[];
  for(let i=1;i<=sheet.rowCount;i++) {const row=sheet.getRow(i);const values:string[]=[];for(let col=1;col<=width;col++) {const value=row.getCell(col).value;if(value instanceof Date) values.push(value.toISOString().slice(0,10));else if(value===null || value===undefined)values.push('');else if(typeof value==='object')throw new Error(`Строка ${i}: формулы и сложные значения не поддерживаются.`);else values.push(String(value));}if(values.some(value=>value.trim()))lines.push(values.map(value=>'"'+value.replace(/"/g,'""')+'"').join(';'));}
  return decode(lines.join('\n'),'csv');
}
export default function ImportExpenses({close,onImported}:Props) {
  const [file,setFile]=useState<File|null>(null); const [error,setError]=useState(''); const [busy,setBusy]=useState(false); const [done,setDone]=useState(''); const input=useRef<HTMLInputElement>(null);
  const download=()=>{const url=URL.createObjectURL(new Blob([sample],{type:'text/csv;charset=utf-8'})); const a=document.createElement('a'); a.href=url; a.download='agro-expenses-example.csv'; a.click(); URL.revokeObjectURL(url);};
  const submit=async()=>{
    if (!file) {setError('Выберите файл для импорта.');return;}
    if (file.size > 1024*1024) {setError('Размер файла не должен превышать 1 МБ.');return;}
    setBusy(true);setError('');setDone('');
    try {
      const extension=file.name.split('.').pop()?.toLowerCase(); if(extension!=='csv'&&extension!=='json'&&extension!=='xlsx') throw new Error('Поддерживаются файлы CSV, JSON и XLSX.');
      const expenses=extension==='xlsx'?await decodeXlsx(file):decode(await file.text(),extension);
      if(expenses.length<1||expenses.length>1000) throw new Error('Файл должен содержать от 1 до 1000 расходов.');
      const result=await axios.post<{count:number}>('/api/expenses/import',{expenses});
      setDone(`Добавлено расходов: ${result.data.count}.`);setFile(null); if(input.current) input.current.value=''; await onImported();
    } catch(e) {setError(axios.isAxiosError(e)?e.response?.data?.message || 'Не удалось выполнить импорт.':e instanceof Error?e.message:'Не удалось прочитать файл.');}
    finally {setBusy(false);}
  };
  return <div className={s.overlay} onMouseDown={()=>{if(!busy)close()}}><div className={s.modal} role="dialog" aria-modal="true" aria-labelledby="import-title" onMouseDown={e=>e.stopPropagation()}>
    <div className={s.modalHead}><div><h2 id="import-title">Импорт расходов</h2><p>Добавьте расходы из файла Excel, CSV или JSON.</p></div><button type="button" className={s.iconButton} onClick={close} disabled={busy} aria-label="Закрыть"><X/></button></div>
    <div className={s.importInfo}><strong>Как подготовить файл</strong><p>Скачайте образец и заполните его. Обязательны название, категория, сумма, периодичность и дата. Для CSV используйте кодировку UTF-8; разделитель — точка с запятой или запятая.</p><button type="button" className={s.importDownload} onClick={download}><Download size={16}/> Скачать образец CSV</button></div>
    <p className={s.importHint}>Периодичность: <code>monthly</code>, <code>quarterly</code> или <code>yearly</code>. Дата: <code>ГГГГ-ММ-ДД</code>. Доступные категории перечислены в форме добавления расхода. Существующие записи не заменяются.</p>
    <label className={s.filePicker}><FileUp size={20}/><span>{file?file.name:'Выберите файл XLSX, CSV или JSON'}</span><input ref={input} type="file" accept=".xlsx,.csv,.json,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,text/csv,application/json" onChange={e=>{setFile(e.target.files?.[0]||null);setError('');setDone('');}}/></label>
    {error&&<div className={s.error} role="alert">{error}</div>}{done&&<div className={s.profileNotice} role="status">{done}</div>}
    <div className={s.modalActions}><button type="button" className={s.secondary} onClick={close} disabled={busy}>Закрыть</button><button type="button" className={s.primary} onClick={()=>void submit()} disabled={busy || !file}>{busy?'Импортируем...':'Импортировать'}</button></div>
  </div></div>;
}
