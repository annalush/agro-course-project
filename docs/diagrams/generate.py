from html import escape
from pathlib import Path

ROOT=Path(__file__).parent

class Svg:
    def __init__(self,title,width=1400,height=800):
        self.width=width;self.height=height
        self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',f'<title>{escape(title)}</title>','<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 Z" fill="#466853"/></marker></defs>','<rect width="100%" height="100%" fill="#fff"/>']
        self.text(45,55,title,28,True)
    def text(self,x,y,value,size=17,bold=False,anchor='start'):
        lines=value.split('\n');self.parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{"700" if bold else "400"}" fill="#21372a">'+''.join(f'<tspan x="{x}" dy="{0 if i==0 else size+6}">{escape(line)}</tspan>' for i,line in enumerate(lines))+'</text>')
    def box(self,x,y,w,h,label,fill='#edf4eb',size=18):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="#52765a" stroke-width="2"/>');lines=label.split('\n');self.text(x+w/2,y+h/2-((len(lines)-1)*(size+6))/2+6,label,size,True,'middle')
    def circle(self,x,y,r,label,end=False):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="#52765a" stroke-width="{4 if end else 2}"/>');self.text(x,y+r+24,label,15,False,'middle')
    def diamond(self,x,y,r,label):
        self.parts.append(f'<path d="M{x},{y-r} L{x+r},{y} L{x},{y+r} L{x-r},{y} Z" fill="#fff" stroke="#52765a" stroke-width="2"/>');self.text(x,y+6,'×',24,True,'middle');self.text(x,y+r+24,label,15,False,'middle')
    def line(self,x1,y1,x2,y2,label='',lx=None,ly=None):
        self.parts.append(f'<path d="M{x1},{y1} L{x2},{y2}" fill="none" stroke="#466853" stroke-width="2" marker-end="url(#arrow)"/>')
        if label:self.text(lx if lx is not None else (x1+x2)/2,ly if ly is not None else (y1+y2)/2-8,label,14,False,'middle')
    def path(self,points,label='',lx=0,ly=0):
        coords=' '.join(('M' if i==0 else 'L')+str(x)+','+str(y) for i,(x,y) in enumerate(points))
        self.parts.append(f'<path d="{coords}" fill="none" stroke="#466853" stroke-width="2" marker-end="url(#arrow)"/>')
        if label:self.text(lx,ly,label,14,False,'middle')
    def save(self,name):
        (ROOT/name).write_text(''.join(self.parts)+'</svg>',encoding='utf-8')

def idef_context():
    d=Svg('IDEF0 A-0 — учёт и анализ регулярных расходов');d.box(485,300,430,150,'A-0\nУчитывать и анализировать\nрегулярные расходы',size=20)
    d.line(50,370,480,370,'Данные расходов, поставщиков и оплат',265,355)
    d.line(700,145,700,295,'Регламенты, бюджет и права доступа',700,125)
    d.line(920,370,1345,370,'Учёт, история оплат, аналитика',1130,355)
    d.line(700,690,700,455,'Сотрудник, руководитель, ИС и БД',700,720)
    d.text(45,760,'ICOM: вход — слева; управление — сверху; выход — справа; механизм — снизу.',16);d.save('idef0-a-minus-0.svg')

def idef_decomposition(name,title,labels):
    d=Svg(title);xs=[110,515,920]
    for x,label in zip(xs,labels):d.box(x,310,300,150,label,size=17)
    if name=='idef0-a0.svg':
        d.line(25,385,105,385,'Ввод',58,370);d.line(415,385,510,385,'Расходы',460,370);d.line(820,385,915,385,'Оплаты',867,370);d.line(1225,385,1375,385,'Отчёты',1300,370)
        d.path([(410,330),(445,330),(445,250),(900,250),(900,330),(915,330)],'Данные расходов',680,235)
        d.path([(25,520),(470,520),(470,430),(510,430)],'Данные оплаты',240,505)
    else:
        d.line(25,385,105,385,'Оплата',58,370);d.line(415,385,510,385,'Проверка',460,370);d.line(820,385,915,385,'Платёж',867,370);d.line(1225,385,1375,385,'Остаток',1300,370)
    for x in xs:
        d.line(x+150,175,x+150,305);d.line(x+150,670,x+150,465)
    d.text(700,135,'Управление: правила учёта, периодичность и права доступа',18,False,'middle')
    d.text(700,715,'Механизмы: сотрудник, руководитель, приложение и база данных',18,False,'middle')
    d.save(name)

def mindmap():
    d=Svg('Ментальная карта — область регулярных расходов');d.box(525,335,350,110,'АгроУчёт\nрегулярные расходы')
    blocks=[(60,120,'Пользователи','Сотрудник; руководитель'),(530,120,'Функции','Учёт; оплата; аналитика'),(1000,120,'Данные','Расход; платёж; категории'),(60,570,'Процессы','Регистрация; оплата; отчёт'),(530,570,'Источники','Поставщик; CSV / XLSX / JSON'),(1000,570,'Ограничения','Права; периодичность; точность')]
    for x,y,a,b in blocks:
        d.box(x,y,340,100,a+'\n'+b,size=15);d.line(700,335 if y<335 else 445,x+170,y+105 if y<335 else y-5)
    d.save('mind-map.svg')

def dfd_context():
    d=Svg('DFD-0 — контекст системы');d.box(520,295,360,150,'0\nАгроУчёт',size=22);d.box(40,175,250,100,'Сотрудник',fill='#fff');d.box(1110,485,250,100,'Руководитель',fill='#fff')
    d.line(295,220,515,320,'Данные расходов, оплат\nи справочников',400,245);d.line(515,400,295,260,'Результаты учёта',405,400)
    d.line(1105,515,885,420,'Запрос аналитики',990,510);d.line(885,325,1105,485,'Данные отчёта',1030,365);d.save('dfd-context.svg')

def dfd_level1():
    d=Svg('DFD-1 — учёт расходов и формирование аналитики',height=900)
    d.box(30,150,220,90,'Сотрудник',fill='#fff');d.box(30,625,220,90,'Руководитель',fill='#fff')
    d.box(450,120,310,110,'1.0\nВести расходы и\nсправочники',size=16);d.box(450,330,310,110,'2.0\nРегистрировать\nоплаты',size=16);d.box(450,610,310,110,'3.0\nГотовить аналитику',size=16)
    d.box(1010,145,290,90,'D1 Категории\nи поставщики',fill='#fff',size=16);d.box(1010,430,290,90,'D2 Расходы\nи платежи',fill='#fff',size=16)
    d.line(255,180,445,170,'Расходы, справочники',350,155);d.line(445,215,255,230,'Результат учёта',350,255);d.line(255,215,445,370,'Данные оплаты',335,315)
    d.line(765,175,1005,185,'Справочники',885,160);d.line(1005,220,765,215,'Данные справочников',885,245);d.line(765,220,1005,445,'Расходы',850,315);d.line(765,385,1005,465,'Оплаты и остаток',885,390);d.line(1005,490,765,430,'Данные расхода',885,490)
    d.line(1005,505,765,650,'История и планы',885,590);d.line(255,670,445,650,'Запрос аналитики',350,635);d.line(445,690,255,705,'Отчёт',350,730);d.save('dfd-level-1.svg')

def bpmn():
    d=Svg('BPMN-1 — регистрация частичной оплаты',width=1600,height=850)
    d.box(25,100,1550,245,'',fill='#fafcf9');d.box(25,345,1550,345,'',fill='#fff');d.text(45,140,'Сотрудник',18,True);d.text(45,385,'Система',18,True)
    d.circle(130,220,24,'Начало');d.box(225,175,205,90,'Ввести сумму\nи дату',size=16);d.box(495,450,210,90,'Проверить данные\nи права доступа',size=16)
    d.diamond(805,495,40,'Данные корректны?');d.box(960,450,215,90,'Сохранить оплату\nи пересчитать долг',size=16);d.diamond(1270,495,40,'Долг погашен?');d.circle(1490,220,25,'Конец',True)
    d.line(155,220,220,220);d.line(430,220,495,450,'Оплата',465,330);d.line(710,495,760,495);d.line(850,495,955,495,'Да',900,480)
    d.line(805,455,805,220,'Нет: исправить ввод',900,310);d.line(800,220,435,220)
    d.line(1180,495,1225,495);d.line(1315,495,1490,245,'Да: новый период',1410,345);d.line(1270,540,1270,635,'Нет: сохранить остаток',1380,590);d.line(1270,635,1490,635);d.line(1490,635,1490,250)
    d.text(45,790,'Круги — события; прямоугольники — задачи; ромбы — исключающие шлюзы; стрелки — поток.',16);d.save('bpmn-payment.svg')

def erd():
    d=Svg('ER-1 — логическая модель данных',height=920)
    d.box(55,120,300,130,'Category\nPK id; name (unique)',size=16);d.box(55,400,300,160,'Supplier\nPK id; name; inn\ncontact; phone; email',size=16)
    d.box(510,250,370,260,'Expense\nPK id; name; amount; frequency\nnext_date; paid_amount; active\nwork_stage; allocation\nFK category_id; FK supplier_ref_id?',size=16)
    d.box(1000,250,345,260,'Payment\nPK id; amount; date\ncycle_date; cycle_planned\nexpense_name; category_name\nFK expense_id?; FK supplier_ref_id?',size=16)
    d.box(55,670,300,110,'Profile\nPK id; company; контакты',size=16);d.box(1000,670,345,110,'Django User / Session\nPK id; пароль (хеш); роль',size=16)
    d.line(355,180,505,310,'1 : N',430,220);d.line(355,480,505,440,'0..1 : N',425,475);d.line(885,355,995,355,'1 : N',940,340);d.line(355,530,995,495,'0..1 : N (поставщик платежа)',690,550)
    d.text(45,865,'? — связь необязательна. Profile и User не связаны с расходом внешними ключами.',16);d.save('er-model.svg')

if __name__=='__main__':
    mindmap();idef_context();idef_decomposition('idef0-a0.svg','IDEF0 A0 — декомпозиция управления расходами',['A1\nВести расходы\nи справочники','A2\nРегистрировать\nоплаты','A3\nАнализировать\nрасходы']);idef_decomposition('idef0-a2.svg','IDEF0 A2 — декомпозиция регистрации оплаты',['A21\nПроверить\nданные оплаты','A22\nЗафиксировать\nфакт оплаты','A23\nПересчитать остаток\nи следующий период']);dfd_context();dfd_level1();bpmn();erd()
