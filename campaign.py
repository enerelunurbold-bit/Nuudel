"""Mission-based campaign. No wall-clock dependency; seasons advance only on migration."""
QUESTIONS = [
 ('Монгол гэрийн хана, тооныг холбодог модыг юу гэдэг вэ?', ['Унь','Бүс','Хаалга'], 0, 'Унь нь хана, тооныг холбодог.'),
 ('Таван хошуу малын бүрэн жагсаалт аль нь вэ?', ['Хонь, ямаа, адуу, үхэр, сарлаг','Хонь, ямаа, адуу, үхэр, тэмээ','Хонь, ямаа, адуу, тэмээ, илжиг'], 1, 'Таван хошуу мал: хонь, ямаа, адуу, үхэр, тэмээ.'),
 ('Зуны бууцыг юу гэж нэрлэдэг вэ?', ['Өвөлжөө','Намаржаа','Зуслан'], 2, 'Зуслан бол зуны бууц.'),
 ('Ааруул бэлтгэх эцсийн шатанд ямар үйлдэл хийдэг вэ?', ['Хатаах','Хөлдөөх','Шарах'], 0, 'Ааруулыг хэвлэж, хатааж бэлтгэдэг.'),
 ('Монгол Улс хэдэн аймагтай вэ?', ['18','21','24'], 1, 'Монгол Улс 21 аймагтай.'),
 ('Ховд аймгийн алдартай бүтээгдэхүүн аль нь вэ?', ['Улаан буудай','Чацаргана','Тарвас'], 2, 'Ховд тарвасаараа алдартай.'),
 ('Өвлийн бууцыг юу гэдэг вэ?', ['Өвөлжөө','Зуслан','Хаваржаа'], 0, 'Өвөлжөө бол өвлийн бууц.'),
 ('Морин хуур хэдэн чавхдастай вэ?', ['Нэг','Хоёр','Дөрөв'], 1, 'Морин хуур уламжлал ёсоор хоёр чавхдастай.')]
TITLES=['Гэр бүлээ төвхнүүлэх','Малчин болох','Анхны нүүдэл','Үйлдвэрлэл ба захиалга','Нутаг орноор аялах','Нөөц бэлтгэх','Гурав дахь нүүдэл','Жилийн аяллаа дуусгах']
REWARDS=[30000,30000,40000,50000,40000,30000,40000,60000]
def enable(g):
 g.update(campaign=True,stage=1,stage_rewards=[],quiz_answers={},quiz_feedback=None,harvests=0,care_round=0,move_baseline=0,shagai_stage=0)
 return g

def goals(g,stage=None):
 stage=stage or g['stage']; herd=g['herd']; moves=g.get('moves',0)
 from game import PROVINCES
 rows={1:[('Гэрээ угсрах',int(g.get('ger_reward',False)),1),('Гэрээ тохижуулах',len(g['items']),6)],
 2:[('Хоёр төрлийн малтай болох',sum(n>0 for n in herd.values()),2),('Сүү өгөх малтай болох',int(bool(herd['Адуу'] or herd['Үхэр'])),1),('Малаа усалж, өвс өгөх',g.get('care_count',0),1)],
 3:[('Анхны нүүдлээ дуусгах',moves,1)],
 4:[('Цагаан идээ үйлдвэрлэх',g.get('crafted',0),1),('Захиалга баглаж хүргэх',g.get('orders_done',0),1)],
 5:[('Хоёр дахь нүүдлээ дуусгах',moves,2),('Өөр аймагт очих',len(g['visited'])-1,1),('Нутгийн захаас эд зүйл авах',sum(item.split(':')[0]!=str(PROVINCES.index(g['home'])) for item in g.get('regional_owned',[])),1),('Нутагтаа буцах',int(g['place']==g['home']),1)],
 6:[('Өвсний нөөц бэлтгэх',g['hay'],5),('Малын бүтээгдэхүүн дахин цуглуулах',g.get('harvests',0)-g.get('move_baseline',0),1)],
 7:[('Гурав дахь нүүдлээ дуусгах',moves,3)],8:[('Дөрөв дэх нүүдлээ дуусгах',moves,4)]}
 return rows.get(stage,[])

def update(g):
 if not g.get('campaign') or g.get('migration'):return False
 changed=False
 while g['stage']<=8 and all(v>=n for _,v,n in goals(g)):
  previous=g['stage'];g['stage']+=1;g['stage_rewards'].append(previous);g['xp']+=40;changed=True
  if g['stage']==6:g['move_baseline']=g['harvests']
 return changed

def move_ready(g):
 return g['place']==g['home'] and g['stage'] in (3,5,7,8) and g.get('moves',0)<{3:1,5:2,7:3,8:4}[g['stage']]

def answer(g,stage,index):
 if not g.get('campaign') or stage>g['stage'] or not 1<=stage<=8 or stage in g['quiz_answers'] or type(index) is not int or not 0<=index<3:return False
 q,options,correct,explanation=QUESTIONS[stage-1];g['quiz_answers'][stage]=index;g['quiz_feedback']=stage
 if index==correct:g['xp']+=10
 return True

def claim_stage(g,stage):
 if stage not in g.get('stage_rewards',[]):return False
 g['stage_rewards'].remove(stage);g['money']+=REWARDS[stage-1];return True

def return_home(g):
 if g['place']==g['home']:return False
 g['place']=g['home'];return True


def pending_questions(g):
 return [i for i in range(1,min(g['stage'],len(QUESTIONS))+1) if i not in g['quiz_answers']]

def new_questions(g,previous):
 return [i for i in pending_questions(g) if i>previous]
