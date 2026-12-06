"""Illustrated regional shop catalog. Prices and availability are game-design choices."""
from game import PROVINCES, ITEMS
from wardrobe import CATALOG, outfit_asset, upgrade_wardrobe

# (asset ID, display name, fictional price, optional wearable outfit key)
REGIONAL_ITEMS = {
 'Архангай': [('wood_bowl','Модон аяга',35000),('felt_boots','Эсгий гутал',45000)],
 'Баян-Өлгий': [('dombra','Домбор',65000),('embroidered_carpet','Хатгамал хивс',55000),('teal','Казах дээл',75000,'teal')],
 'Баянхонгор': [('wool_goods','Ноосон эдлэл',35000),('felt_pouch','Эсгий сав',30000)],
 'Булган': [('airag','Айраг',20000),('sea_buckthorn','Чацаргана',20000)],
 'Говь-Алтай': [('altai','Алтайн уулын дурсгал',35000),('felt_pattern','Эсгий ширмэл',45000)],
 'Говьсүмбэр': [('script','Монгол бичгийн бүтээл',30000),('horse_decoration','Морин чимэглэл',35000)],
 'Дархан-Уул': [('leather_bag','Арьсан цүнх',50000),('steel_bowl','Ган эдлэл',45000),('felt_mat','Ширмэл олбог',40000)],
 'Дорноговь': [('danzan','Данзанравжаагийн бүтээлийн ном',35000),('gobi_boots','Монгол гутал',45000)],
 'Дорнод': [('jade','Буриад дээл',75000,'jade'),('uzemchin_hat','Үзэмчин малгай',45000),('buryat_boots','Буриад гутал',45000)],
 'Дундговь': [('morin_khuur','Морин хуур',65000),('airag_bowl','Айраг',20000)],
 'Завхан': [('otgontenger','Отгонтэнгэрийн дурсгал',35000),('wood_carving','Модон сийлбэр',45000),('felt_pouch','Эсгий сав',30000)],
 'Орхон': [('copper_bowl','Зэс аяга',45000),('copper_art','Зэс хөөмөл',55000)],
 'Өвөрхангай': [('painted_chest','Эрээн авдар',60000),('saddle','Морин эмээл',65000)],
 'Өмнөговь': [('dinosaur','Үлэг гүрвэлийн бяцхан баримал',40000),('camel_wool','Тэмээний ноосон эдлэл',45000)],
 'Сүхбаатар': [('silver_bowl','Мөнгөн аяга',65000),('silver_jewelry','Дарьганга гоёл',60000),('plum','Дарьганга дээл',75000,'plum')],
 'Сэлэнгэ': [('vegetables','Хүнсний ногоо',20000),('wheat','Улаан буудай',20000),('reed_basket','Зэгсэн сагс',35000)],
 'Төв': [('ruby','Халх дээл',75000,'ruby'),('mongol_boots','Монгол гутал',45000),('belt_ornament','Бүсний мөнгөн товруу',50000)],
 'Увс': [('sea_buckthorn','Чацаргана',20000),('violet','Дөрвөд дээл',75000,'violet'),('gold','Баяд дээл',75000,'gold')],
 'Ховд': [('watermelon','Тарвас',20000),('tovshuur','Товшуур',60000)],
 'Хөвсгөл': [('reindeer','Цаа бугын бяцхан баримал',35000),('lake','Хөвсгөл нуурын дурсгал',35000)],
 'Хэнтий': [('chinggis','Чингис хааны хөрөг',40000),('script_book','Монгол бичгийн судар',35000)],
}

def items_for(province):
 return [dict(id=f'{PROVINCES.index(province)}:{i}',province=province,asset=row[0],name=row[1],price=row[2],outfit=row[3] if len(row)>3 else None) for i,row in enumerate(REGIONAL_ITEMS[province])]

def all_items():
 return [item for province in PROVINCES for item in items_for(province)]

def art_for(g,item):
 return outfit_asset(g,item['outfit']) if item['outfit'] else 'collect_'+item['asset']

def owned(g,item):
 # Wardrobe ownership (including the free starting deel) is not a regional purchase.
 return item['id'] in g.get('regional_owned',[])

def total_owned(g):
 return sum(owned(g,item) for item in all_items())

def finish_province(g,province):
 g.setdefault('completed_collections',[])
 if province not in g['completed_collections'] and all(owned(g,item) for item in items_for(province)):
  g['completed_collections'].append(province);g['xp']+=25
  g['notice']=province+' · Цуглуулга бүрдлээ!'
  return True
 return False

def buy_collectible(g,item_id):
 upgrade_wardrobe(g)
 g.setdefault('regional_owned',[])
 item=next((item for item in items_for(g['place']) if item['id']==item_id),None)
 if not item or owned(g,item) or not g.get('ger_reward') or len(g['items'])!=len(ITEMS) or g['money']<item['price']:return False
 g['money']-=item['price'];g['regional_owned'].append(item_id)
 if item['outfit'] and item['outfit'] not in g['wardrobe']:g['wardrobe'].append(item['outfit'])
 g['notice']='';finish_province(g,g['place']);return True
