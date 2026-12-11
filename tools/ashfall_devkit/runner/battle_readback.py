"""Read-only battle checkpoint for controlled native input QA.
Offsets pinned by battle_work.h, battle_unit.h, save_block.h, scene_tables.h.
No game memory writes or auto-selection of player commands. Refuses stale data
outside the live battle sequence. A checkpoint is not a victory assertion.
"""
import struct
UNIT_SIZE=0x14c
BATTLE_SCENE=0x1fe

def _ptr(g, address):
    return struct.unpack('<I',g.read(address,4))[0]

def _ewram(address, length):
    return 0x02000000 <= address and address+length <= 0x02040000

def _ids(raw, low, high):
    result=[]
    for value in struct.unpack('<7h',raw):
        if value==0xff: return result
        # BATTLE_UNIT_REMOVED (battle_party.h) marks a vacated formation slot.
        # It is neither a live unit nor the end of the list.
        if value==0xfe: continue
        if not low<=value<=high or value in result:
            raise ValueError(f'Invalid live battle unit list: {value}')
        result.append(value)
    raise ValueError('Battle unit list lacks sentinel')

def _unit(g,address,unit_id):
    if not _ewram(address,UNIT_SIZE):raise ValueError('Battle unit outside EWRAM')
    b=g.read(address,UNIT_SIZE)
    maxhp,maxpp,hp,pp,atk,defense,agi=struct.unpack_from('<hhhhHHH',b,0x34)
    # TBS uses Unit.id at 0x128. The trailing 0x14a halfword is unused
    # in TBS (a TLA field), so it cannot identify the actual enemy.
    # Unit.inventory (0xd8) uses the packed item ID/quantity encoding in item.h.
    inventory = {}
    for value in struct.unpack_from('<15H', b, 0xd8):
        item = value & 0x1ff
        if item:
            inventory[str(item)] = inventory.get(str(item), 0) + (value >> 11) + 1
    return dict(inventory=inventory,unit=unit_id,level=b[0xf],hp=hp,hp_max=maxhp,pp=pp,pp_max=maxpp,attack=atk,defense=defense,agility=agi,
                enemy_id=b[0x128] if unit_id>=0x80 else None)

def read_battle_snapshot(g,symbols):
    g.halt()
    try:
        sb=symbols['gSaveBlock']; scene=struct.unpack('<H',g.read(sb+448,2))[0]
        if scene!=BATTLE_SCENE:return dict(active=False,scene=scene)
        work=_ptr(g,symbols['gBattleWork']);enemies=_ptr(g,symbols['gEnemyUnits'])
        if not _ewram(work,0x82c) or not _ewram(enemies,6*UNIT_SIZE):
            return dict(active=False,scene=scene,reason='battle heap not initialized')
        party=_ids(g.read(work+0x58,14),0,7);enemy_ids=_ids(g.read(work+0x66,14),0x80,0x85)
        return dict(active=True,scene=scene,formation=struct.unpack('<i',g.read(work,4))[0],
                    playback_phase=struct.unpack('<i',g.read(work+0x800,4))[0],
                    party=[_unit(g,sb+0x2c0+i*UNIT_SIZE,i) for i in party],
                    enemies=[_unit(g,enemies+(i-0x80)*UNIT_SIZE,i) for i in enemy_ids])
    finally:g.resume()
