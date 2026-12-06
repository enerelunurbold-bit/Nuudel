from game import PROVINCES
from gameplay import tick
from regional import REGIONS

# Fictional shop stock, not a claim about exclusive regional traditions.
SPECIAL={'Баян-Өлгий':('Хатгамалтай эдлэл','chest'), 'Увс':('Хээтэй хивс','rug'), 'Ховд':('Урлалын авдар','chest'), 'Сүхбаатар':('Гоёлын авдар','chest'), 'Өмнөговь':('Ноосон хивс','rug')}

def catalog(province):
    name,asset=SPECIAL.get(province,('Нутгийн дурсгалын авдар','chest'))
    return {'name':name,'asset':asset,'price':90000}

def upgrade_market(g):
    g.setdefault('local_purchases',[])
    g.setdefault('local_deliveries',0)
    return g

def buy_local(g):
    upgrade_market(g)
    p=g['place']; item=catalog(p)
    if p in g['local_purchases'] or g['money']<item['price'] or len(g['items'])<6:return False
    g['money']-=item['price'];g['local_purchases'].append(p);tick(g,0)
    g['notice']=''
    return True

def sell_local(g,product):
    upgrade_market(g)
    if g.get('campaign') and g['place']!=g['home']:return False
    if product not in g['stock'] or g['stock'][product]<1:return False
    price=28000 if REGIONS[g['place']]['product']==product else 18000
    g['stock'][product]-=1;g['money']+=price;g['sold']+=1;g['local_deliveries']+=1;tick(g,0)
    g['notice']=product+' борлууллаа.'
    return True
