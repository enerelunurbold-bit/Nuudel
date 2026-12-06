from livestock_market import animal_discount
DAYS_PER_SEASON=10
SEASONS=['Хавар','Зун','Намар','Өвөл']
ITEMS={'Гэр':350000,'Ор':100000,'Зуух':80000,'Ширээ':40000,'Авдар':50000,'Хивс':40000}
ANIMALS={'Хонь':90000,'Ямаа':80000,'Адуу':200000,'Үхэр':150000,'Тэмээ':250000}
PROVINCES='Архангай,Баян-Өлгий,Баянхонгор,Булган,Говь-Алтай,Говьсүмбэр,Дархан-Уул,Дорноговь,Дорнод,Дундговь,Завхан,Орхон,Өвөрхангай,Өмнөговь,Сүхбаатар,Сэлэнгэ,Төв,Увс,Ховд,Хөвсгөл,Хэнтий'.split(',')
def new(name,home,season,culture):
 return dict(name=name,home=home,place=home,start=SEASONS.index(season),day=0,money=1000000,items=[],herd={a:0 for a in ANIMALS},visited=[home],claimed=[],collection=[],regional_owned=[],completed_collections=[],hay=0,products=0,sold=0,xp=0,culture=culture)
def season(g): return SEASONS[(g['start']+(g.get('camp_cycle',0) if g.get('campaign') else g['day']//DAYS_PER_SEASON))%4]
def advance(g,n=1):
 for _ in range(n):
  old=season(g); g['day']+=1
  if season(g)!=old:
   if season(g)=='Хавар':
    for a in ANIMALS: g['herd'][a]+=g['herd'][a]//5
   if season(g)=='Өвөл': g['hay']=max(0,g['hay']-sum(g['herd'].values())//5)
def animal_price(g,item):
 return round(ANIMALS[item]*(1-animal_discount(g['place'],item))/1000)*1000
def buy(g,item):
 if g.get('campaign') and (g['place']!=g['home'] or g.get('migration')):return False
 if item not in ITEMS and item not in ANIMALS:return False
 if item in ITEMS:
  if item in g['items'] or (item!='Гэр' and ('Гэр' not in g['items'] or not g.get('ger_reward',False))): return False
  price=ITEMS[item]
 else:
  if len(g['items'])!=len(ITEMS): return False
  price=animal_price(g,item)
 if g['money']<price:return False
 g['money']-=price
 if item in ITEMS:g['items'].append(item)
 else:g['herd'][item]+=1
 return True
def missions(g):
 from collection import total_owned
 return [('Гэрээ барих',g.get('ger_reward',False),80000),('Гэрээ тохижуулах',len(g['items'])==6,150000),('Анхны таван мал',sum(g['herd'].values())>=5,100000),('Таван хошуу мал',all(g['herd'].values()),150000),('Бүтээгдэхүүн борлуулах',g['sold']>=3,50000),('Шинэ нутагт аялах',len(g['visited'])>=2,50000),('Нэг жил амьдрах',(g.get('moves',0)>=4 if g.get('campaign') else g['day']>=4*DAYS_PER_SEASON),200000),('Нутгийн цуглуулга',total_owned(g)>=3,100000)]
def claim(g,i):
 name,ok,reward=missions(g)[i]
 if ok and name not in g['claimed']:
  g['claimed'].append(name);g['money']+=reward;g['xp']+=100;return True
 return False
def travel(g,p):
 if g.get('campaign') and (g['stage']<5 or g.get('migration')):return False
 if p not in PROVINCES or len(g['items'])<6 or p==g['place'] or g['money']<100000:return False
 g['money']-=100000;g['place']=p
 if p not in g['visited']:g['visited'].append(p)
 return True
