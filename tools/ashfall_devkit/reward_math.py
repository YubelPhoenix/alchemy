"""Read-only native spoils bounds; not a battle, route, or actual drop forecast."""
import re


def require(ok,message):
    if not ok: raise ValueError(message)


def integer(v,lo,hi,name):
    require(type(v) is int and lo<=v<=hi,f'{name}: expected integer {lo}..{hi}')
    return v


def pin_rules(text):
    # Decline unknown reward policies; the tests additionally compile the actual
    # native inline dice functions and compare minimum/maximum results.
    normalized=re.sub(r'\s+','',text)
    for key in ('for(rollIndex=0;rollIndex<(u8)(unit->level/10U)+1;rollIndex++)',
                'bonus+=((Random16()*6)>>16)+1;', 'bonus+=((Random16()*4)>>16)+1;',
                'minimumBonus=base*3/10;', 'if(bonus<minimumBonus)bonus=minimumBonus;',
                'returnbonus+base;', 'if(enemy->coins!=0)spoils->coins+=BattleEnemy_CalculateCoinReward(unit,&enemy->coins);',
                'if(enemy->experience!=0)spoils->experience+=BattleEnemy_CalculateExperienceReward(unit,&enemy->experience)*3;',
                'spoils->coins+=stage->coins;', 'spoils->experience+=stage->experience*3;',
                'dropShift-=2;', 'if(dropShift<0)dropShift=0;', '(0x20000>>dropShift)>(Battle_RandomFar()&0xffff)',
                'if(enemy->item==0||enemy->itemChance==0)return0;', 'if(GameFlag_GetFar(FLAG_MONSTER_BATTLE))return0;'):
        require(key in normalized,'unsupported native spoils policy: '+key)


def sarah_stages(text):
    match=re.search(r'\bgSarahStages\[4\]\s*=\s*\{(.*?)\};',text,re.S)
    require(match is not None,'missing Sarah reward stages')
    # Four positional rows: the first nine numeric fields through experience,
    # then eight abilities and a potion count. Require exact table shape.
    row=r'\{\s*((?:\d+\s*,\s*){9})\{([^{}]+)\}\s*,\s*(\d+)\s*\}'
    chunks=list(re.finditer(row,match[1]))
    require(len(chunks)==4 and not re.sub(r'[\s,]','',re.sub(row,'',match[1])), 'unsupported Sarah stage table')
    result=[]
    for i,m in enumerate(chunks):
        fields=[int(v.strip()) for v in m[1].split(',') if v.strip()]
        require(len(fields)==9 and len([v for v in m[2].split(',') if v.strip()])==8,'unsupported Sarah stage fields')
        result.append(dict(stage=i,level=integer(fields[0],0,255,'stage level'),coins=integer(fields[7],0,65535,'stage coins'),xp_each=3*integer(fields[8],0,65535,'stage XP')))
    return result


def bonus_bounds(base,level,sides):
    integer(base,0,65535,'reward');integer(level,0,255,'level')
    require(sides in (4,6),'unsupported reward die')
    if base==0:return [0,0] # the caller skips the bonus function for zero rewards
    rolls=level//10+1; floor=base*3//10
    return [base+max(rolls,floor),base+max(rolls*sides,floor)]


def drop_roll(item,chance,bonus=False):
    integer(chance,0,31,'drop shift')
    if not item or not chance:return {'numerator':0,'denominator':65536}
    shift=max(0,chance-(2 if bonus else 0))
    return {'numerator':min(65536,0x20000>>shift),'denominator':65536}


def profiles(enemies,sarah,stages):
    result=[]
    for e in enemies:
        if e['row']==sarah:
            result.append(dict(row=sarah,mode='explicit Sarah stage required',stages=stages,drop_roll={'numerator':0,'denominator':65536}))
            continue
        result.append(dict(row=e['row'],mode='ordinary enemy table',normal=dict(coins=e['coins'],xp_each=3*e['xp'],drop_roll=drop_roll(e['drop'],e['chance'])),
                           djinn_bonus=dict(coins=bonus_bounds(e['coins'],e['level'],6),xp_each=[3*v for v in bonus_bounds(e['xp'],e['level'],4)],drop_roll=drop_roll(e['drop'],e['chance'],True))))
    return result


def ordinary_reward(data,row,step):
    e=data['enemies'][row]
    if row==data['sarah']:
        require('sarah_stage' in step,'Sarah runtime reward override requires explicit sarah_stage')
        stage=integer(step['sarah_stage'],0,3,'Sarah stage')
        p=data['sarah_stages'][stage]
        return p['coins'],p['xp_each'],p['level']
    require('sarah_stage' not in step,'Sarah stage supplied for ordinary enemy')
    return e['coins'],3*e['xp'],e['level']
