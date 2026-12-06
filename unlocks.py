PAGES=['Миний гэр','Зах','Мал аж ахуй','Аялал','Даалгавар','Цуглуулга','Нүүдэл']
REQUIREMENTS={'Нүүдэл':'Одоогийн түвшний зорилгоо биелүүлэх' ,'Зах':'Гэрээ угсарч, бүрэн тохижуулах','Мал аж ахуй':'Захаас анхны малаа авах','Аялал':'Түвшин 5-д хүрэх','Цуглуулга':'Өөр аймагт аялах'}
def available(g):
    pages={'Миний гэр','Даалгавар'}
    if g.get('ger_reward'):pages.add('Нүүдэл')
    furnished=len(g['items'])==6 and g.get('ger_reward',False)
    if furnished or sum(g['herd'].values()) or g['sold']:pages.add('Зах')
    if sum(g['herd'].values()) or g['sold']:pages.add('Мал аж ахуй')
    if (g['sold'] and g.get('care_count',0)>0) or len(g['visited'])>1:pages.add('Аялал')
    if len(g['visited'])>1:pages.add('Цуглуулга')
    if g.get('campaign'):
        from campaign import move_ready
        if not (move_ready(g) or g.get('migration')):pages.discard('Нүүдэл')
        if g['stage']>=5:pages.add('Аялал')
        else:pages.discard('Аялал')
        if g['place']!=g['home']:pages.intersection_update({'Зах','Аялал','Даалгавар','Цуглуулга'})
    return pages

def reward_events(old,g):
    if not old:return []
    events=[]
    money=g['money']-old['money'];xp=g['xp']-old['xp']
    if money>0 or xp>0:
        events.append(' · '.join(([f'+₮{money:,}'] if money>0 else [])+([f'+{xp} XP'] if xp>0 else [])))
    for p in PAGES:
        if p in available(g) and p not in old['unlocked']:events.append(p+' нээгдлээ!')
    return events


def newly_unlocked(g, seen=None):
    """Announce each permanent unlock once, and each seasonal move once."""
    keys={p: (f'Нүүдэл:{g.get("stage",0)}' if p=='Нүүдэл' and g.get('campaign') else p) for p in available(g)}
    if seen is None:
        return [],set(keys.values())
    seen=set(seen)
    fresh=[p for p in PAGES if p in keys and keys[p] not in seen]
    return fresh,seen | set(keys.values())
