from game import *
import random
RECIPES={'Ааруул':(3,2),'Өрөм':(2,1),'Тараг':(1,1)}
ORDERS=[('Сумын дэлгүүр',{'Сүү':5,'Ааруул':2},150000),('Нутгийн айл',{'Ноос':3,'Тараг':2},170000),('Аялагчид',{'Өрөм':2,'Ааруул':3},230000),('Урлалын хоршоо',{'Ноолуур':3,'Ноос':2},220000)]
PRODUCTS={'Хонь':'Ноос','Ямаа':'Ноолуур','Адуу':'Сүү','Үхэр':'Сүү','Тэмээ':'Ноос'}
def upgrade(g):
 for k,v in {'stock':{p:0 for p in ['Сүү','Ноос','Ноолуур','Ааруул','Өрөм','Тараг']},'queue':[],'last_collect':-100,'orders_done':0,'order_index':0,'shagai_day':-1,'gender':'Эмэгтэй','notice':'','crafted':0,'finished_goods':{}}.items():g.setdefault(k,v)
 for p in ['Сүү','Ноос','Ноолуур','Ааруул','Өрөм','Тараг']:g['stock'].setdefault(p,0)
 return g
def tick(g,n=0):
 advance(g,n)
 for job in g['queue'][:]:
  if job['ready']<=g['day']:
   g.setdefault('finished_goods',{});p=job['item'];g['finished_goods'][p]=g['finished_goods'].get(p,0)+1;g['queue'].remove(job)
def purchase(g,item):
 if buy(g,item):
  tick(g,0);g['notice']='';return True
 return False

def animal_purchase_message(g,item):
 if item not in ANIMALS:return None
 before=g['money']
 if not purchase(g,item):return None
 return f'{item} +1 · −₮{before-g["money"]:,} · Нийт {g["herd"][item]} · Бүх мал {sum(g["herd"].values())}'
def harvest(g):
 from migration import harvest_interval
 if g.get('campaign'):
  if g['place']!=g['home'] or g.get('migration') or len(g.get('care_actions',[]))!=2 or not sum(g['herd'].values()) or g.get('harvested_species'):return False
  from migration import pasture
  bonus=int(pasture(g)>=75)
  for a,n in g['herd'].items():
   if n:g['stock'][PRODUCTS[a]]+=max(1,n//2)+bonus
  g['harvests']+=1;g['care_round']+=1;g['care_actions']=[];g['notice']='Бүтээгдэхүүн агуулахад орлоо.';return True
 if g.get('migration') or not sum(g['herd'].values()) or g['day']-g['last_collect']<harvest_interval(g):return False
 for a,n in g['herd'].items():
  if n and (season(g)!='Өвөл' or PRODUCTS[a]!='Сүү'):
   g['stock'][PRODUCTS[a]]+=max(1,n//2)
 g['last_collect']=g['day'];tick(g,0);g['notice']='Бүтээгдэхүүн агуулахад орлоо.';return True
def craft(g,p):
 cost,days=RECIPES[p]
 if g.get('campaign'):
  if g['place']!=g['home'] or g.get('migration') or g['stock']['Сүү']<cost:return False
  g['stock']['Сүү']-=cost;g['crafted']+=1;g['finished_goods'][p]=g['finished_goods'].get(p,0)+1;return True
 if g['stock']['Сүү']<cost or len(g['queue'])>=3:return False
 g['stock']['Сүү']-=cost;g['queue'].append({'item':p,'ready':g['day']+days});g['crafted']+=1;tick(g,0);g['notice']=p+' үйлдвэрлэж эхэллээ.';return True
def current_order(g):
 from regional import REGIONS
 name,items,_=ORDERS[g['order_index']%len(ORDERS)]
 if g.get('campaign') and g['order_index']==0:name,items='Сумын дэлгүүр',{'Сүү':2,'Тараг':1}
 featured=REGIONS[g['place']]['product']
 reward=sum(n*(28000 if p==featured else 18000) for p,n in items.items())
 return name,items,reward+reward//10
def deliver(g):
 name,items,reward=current_order(g)
 if g.get('campaign') and (g['place']!=g['home'] or g.get('migration')):return False
 if not all(g['stock'][p]>=n for p,n in items.items()):return False
 for p,n in items.items():g['stock'][p]-=n
 g['money']+=reward;g['xp']+=40;g['orders_done']+=1;g['sold']+=1;g['order_index']+=1;tick(g,0);g['notice']=name+' — захиалга хүргэлээ!';return True
def visit(g,p):
 if p in PROVINCES and travel(g,p):tick(g,0);g['notice']=p+' аймагт ирлээ.'
def souvenir(g):
 if g['place'] not in g['collection'] and g['place']!=g['home']:
  g['collection'].append(g['place']);g['money']+=50000;g['xp']+=25;tick(g,0);g['notice']='Нутгийн дурсгал нээгдлээ.'
def shagai(g):
 if g.get('campaign'):
  if g['shagai_stage']==g['stage']:return
  g['shagai_stage']=g['stage']
 elif g['day']==g['shagai_day']:return
 g['roll']=[random.choice(['Морь','Тэмээ','Хонь','Ямаа']) for _ in range(4)]
 if len(set(g['roll']))==4:g['money']+=80000;g['xp']+=30;g['notice']='Дөрвөн бэрх! ₮80,000'
 else:g['notice']='Дараагийн түвшинд дахин тоглоорой.' if g.get('campaign') else 'Дараагийн өдөр дахин тоглоорой.'
 tick(g,0);g['shagai_day']=g['day']


def collect_finished(g,p):
 ready=g.setdefault('finished_goods',{}).get(p,0)
 if not ready or p not in RECIPES:return False
 g['stock'][p]+=ready;g['finished_goods'][p]=0;return True


def harvest_species(g, animal):
    """One harvest per cared-for species; complete the cycle only after all are gathered."""
    if not g.get('campaign') or g['place']!=g['home'] or g.get('migration') or len(g.get('care_actions',[]))!=2:
        return False
    if not isinstance(animal,str) or animal not in PRODUCTS or not g['herd'].get(animal):return False
    done=g.setdefault('harvested_species',[])
    if animal in done:return False
    from migration import pasture
    g['stock'][PRODUCTS[animal]]+=max(1,g['herd'][animal]//2)+int(pasture(g)>=75)
    done.append(animal)
    if all(a in done for a,n in g['herd'].items() if n):
        g['harvests']+=1;g['care_round']+=1;g['care_actions']=[];g['harvested_species']=[]
    return True
