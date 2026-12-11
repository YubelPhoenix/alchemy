"""Pass332 source regression: equipment and the delivered-warning callback."""
import unittest,re
from test_pass295_continuity import section,run_c,SC

class Pass332(unittest.TestCase):
 def test_courier_equipment(self):
  root=SC.parents[1]
  self.assertIn('ITEM_COURIER_BOOTS = 0x105',(root/'include/item_ids.h').read_text())
  body=(root/'src/game/item_table.c').read_text().split('// Courier Boots:')[1].split('// Adept Ring')[0]
  for token in ('.type = ITEM_TYPE_BOOTS','.secondaryBonus = 3','EQUIP_EFFECT_ADD_AGILITY, .amount = 10','EQUIP_EFFECT_ADD_JUPITER_RESIST, .amount = 10','.price = 1800'):
   self.assertIn(token,body)
  text=(root/'text/en.po').read_text()
  self.assertIn('msgid "00647"\nmsgstr "{article_class:5}Courier Boots"',text)
  self.assertIn('msgid "00378"\nmsgstr "Boots: Agility and Wind Resistance"',text)
  self.assertIn('import.PartyInventory_Add, 1',(SC/'import/gondowan_cave.s').read_text())
 def test_delivered_warning(self):
  code=section('lalivero.c','  if (GameFlag_Get(FLAG_WEYARD_ASH_WARNING_DELIVERED)) {','  // Giving aid is independent')
  run_c('''#include <assert.h>
enum {FLAG_WEYARD_ASH_WARNING_DELIVERED,MsgWeyardAshWarningLaliveroIsaac,MsgWeyardAshWarningLaliveroReply,ACTOR_PARTY_LEADER,ACTOR_LALIVERO_ASH_JENNA};
static int delivered, count, msg;
static int GameFlag_Get(int f){assert(f==FLAG_WEYARD_ASH_WARNING_DELIVERED);return delivered;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageThenWait(int a,int v,int t){assert(!v&&t==20);assert((count==0&&a==ACTOR_PARTY_LEADER&&msg==MsgWeyardAshWarningLaliveroIsaac)||(count==1&&a==ACTOR_LALIVERO_ASH_JENNA&&msg==MsgWeyardAshWarningLaliveroReply));count++;}
static void callback(void){
'''+code+'''}
int main(void){callback();assert(count==0);delivered=1;callback();assert(count==2);return 0;}''')
if __name__=='__main__':unittest.main()
