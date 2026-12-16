import re,sys,json,subprocess,pathlib,csv
sys.path[:0]=['tools','tools/dark_story'];from dark_story_rewrite import decode_msgstr,validate,load_replacements,CONTROL_RE
p=pathlib.Path('games/tbs/text/en.po'); source=p.read_text()
def blocks(t):return {int(m[2]):(m[1],b) for b in re.split(r'\n\s*\n',t) if (m:=re.search(r'^msgctxt "([^\n]+)"\nmsgid "(\d{5})"$',b,re.M))}
cur=blocks(source)
# Contextual selection, no mass replacement. Explicit wording for each message;
# preserve page boundaries, control codes, facts, names, and intentional emphasis.
changes={
 5040:r"I can hear you. Please.\nI can't move.{end_wait}",
 5521:r"You came back for me.\nThank you. I thought I'd\nhave to go alone.{end_wait}",
 5720:r"{actor_name:4} is coming with\nyou, then?{page_break}Tell her to visit us\nwhen she can. I'll have\na hot meal waiting.{end_wait}",
 5768:r"If I can keep my mind\nclear, I may yet find\na way to break this curse.{page_break}I can't feel my hands.\nHow can I heal anyone\nlike this?{end_wait}",
 5907:r"Soup, then salad...\nThe dressing! I can't\nafford another mistake.{end_wait}",
 6045:r"I want to master Ki.\nOne day I could teach\nthe younger monks.{page_break}I wonder if they'll\nlisten to me.{end_wait}",
 6059:r"Then I can't help you.\nYou should turn back\nwhile you still can.{end_wait}",
 6097:r"We can't leave everything\nto strangers.{page_break}We need to learn\nto help ourselves.{end_wait}",
 6157:r"Master Hammet should\ncome for our silk soon.\nWe can't afford delays.{end_wait}",
 6269:r"He wasn't standing\nat the line.{page_break}I can't judge\nwhat I saw.{end_wait}",
 6359:r"First the mud, then the\nfloorboards. I've got\na week's work ahead!{end_wait}",
 6392:r"If you can fight,\nplease help us.{page_break}Our people can't\nface those beasts\non their own.{end_wait}",
 6598:r"The desert may have\nslowed them down. But\nwe can't count on it.{end_wait}",
 6612:r"{actor_name:1}! Thank goodness.\nWe can't shift\nthe boulder.{page_break}Can any of you\nhelp us?{end_wait}",
 6718:r"Feizhi warned us that\nLamakan had changed.{page_break}What else has she seen\nthat she can't tell us?{end_wait}",
 6724:r"The whole village flooded?\nMonsters caused it?{page_break}I can't make sense\nof any of this.{end_wait}",
 6735:r"Lamakan is burning.\nOur silk can't reach\nthe merchants.{page_break}If the road stays shut,\nwe'll have nothing\nfor the winter.{end_wait}",
 6737:r"The caravans can't\nreach us while boulders\nblock the road.{end_wait}",
 6779:r"Hammet built this town\non trade, not fear.{page_break}What good is a full cart\nif hungry people can't\nafford what's in it?{end_wait}",
 7464:r"If we turn them away,\nwe lose every fare.\nWe can't afford that.{end_wait}",
 7469:r"I can't spare another\nman. The rowers must\nstay at their oars, Kaja.{end_wait}",
 7603:r"Not yet. Someone must\nprotect the oarsmen.{page_break}If they can't row,\nwe can't sail.{end_wait}",
 8203:r"No... I can't go on.\nMy stomach is killing me!{end_wait}",
 9198:r"The road's blocked.\nNo ship will take us.\nWe can't get home.{end_wait}",
 9671:r"My father can't turn\naway anyone in need.{page_break}He gives too much of\nhimself, but I love him\nfor it.{end_wait}",
 9673:r"I can't watch someone\nin trouble and do\nnothing.{page_break}My father says that\ninstinct is both a gift\nand a burden.{end_wait}",
 9680:r"A village this small\ncan't support many\nshops.{end_wait}",
 9706:r"I can't believe these\nsoldiers survived such\nterrible wounds.{page_break}They must have been\nstrong before the storm\nfound them.{end_wait}",
 9753:r"Death storms... There was\na warning about them.\nI used to know it.{page_break}Something about eyes...\nNo, I can't remember.{end_wait}",
 9762:r"We entered the desert\nto help build Babi's\nlighthouse.{page_break}The storm drove us back.\nWe can't reach the\nworksite now.{end_wait}",
 9769:r"Even if we can't reach\nthe lighthouse, the work\nwill continue without us.{end_wait}",
 9779:r"No sign of {actor_name:7}.\nWe can't leave her\nto whatever took her.{end_wait}",
 9956:r"Where is everyone else?\nWhy aren't they helping?{page_break}I can't leave my shop.\nI'd go after\n{actor_name:7} if I could.{end_wait}",
 9965:r"I keep thinking about\n{actor_name:7}. I can't\nfocus on my work.{end_wait}",
 9966:r"I know worrying won't\nhelp her. But I can't\nstop thinking about it.{end_wait}",
 9971:r"The rooms are clean.\nThe sheets are changed.\nEverything's in order.{page_break}And yet I can't focus.\nMy thoughts keep drifting\nto the girl.{end_wait}",
 9985:r"None of them carried\na torch.{page_break}The fire appeared from\nnowhere. I still can't\nexplain it.{end_wait}",
 10429:r"Where is {actor_name:7} now?\nI can't stop worrying\nabout her.{end_wait}",
 10452:r"I can't bear to think\nwhat would happen if\nLalivero were swept away.{end_wait}",
 10470:r"Faran believes {actor_name:7}\nis alive because of her\npower.{page_break}I can't rest until\nI see her with my\nown eyes.{end_wait}",
 11384:r"Aja, the men leave\nfor Gondowan\nas soon as they can.{page_break}We can't feed them\nall on the road.{end_wait}",
 11413:r"The grain arrived.\nAja has taken my seal\nand gone.{page_break}I'm staying here with the\nwounded. I can't send\neven one man after her.{end_wait}",
 11416:r"I hope she keeps her\nword. I can't undo\nwhat I gave her.{end_wait}",
 11808:r"A man offered me a list.\nHe swore my sketch\nmatched a passenger.{page_break}I nearly paid him.\nI won't fall for it again.{end_wait}",
 11809:r"Ask the sailor with the\ngreen bandana. Would he\nknow if it's real?{end_wait}",
 11845:r"Not that I know of. I\ncan't tell you where it\ncame from.{end_wait}",
 11859:r"I can't sell to you, miss.\nWord's spread about the\nmedicine you took.{page_break}People here have lost\nenough already.{end_wait}",
 11868:r"After the flood, I can't\nrisk losing any more.\nBut what if she's right?{end_wait}",
 11870:r"A woman in Suhalla helped\nwith the wounded there.\nShe may have spare cloth.{page_break}Someone burned our stores.\nWe can't leave the men.{end_wait}",
 11878:r"My neighbors still resent\nwhat Tolbi did to Sheba.\nI can't blame them.{page_break}But a wounded man is\nstill a wounded man.{end_wait}",
 11955:r"A letter from a noble\nhouse? We can't seize\nsomeone for that.{end_wait}",
 11997:r"I kept a record of the\nfood taken by the men\nat the fortress.{page_break}They left the sacks in\nour own storeroom.\nI can't touch them.{end_wait}",
 12004:r"I can't release goods\non your word alone.\nShow me what was taken.{end_wait}",
 12056:r"We can fill the road packs\nor keep the wool here for\npeople who can't travel.{page_break}There isn't enough for\nboth. I hate having to\nchoose who stays warm.{end_wait}",
 12061:r"The wool stays at the\nhearth. We have room for\nthose who can't walk.{end_wait}",
 12064:r"The wool is staying here.\nI'll bring anyone who\ncan't walk to the hearth.{end_wait}",
 12068:r"Then I'll note that she\ngave me the name Mia.\nI can't prove it was hers.{end_wait}",
 12071:r"Xian sent us food!\nTell them we're grateful.\nNo giver was named.{end_wait}",
 12104:r"We can't assume the\nnext post knows either.\nWe'll warn them ourselves.{end_wait}",
 12159:r"Send word if you hear\nanything of the girl.\nWe can't waste time.{end_wait}",
 12186:r"We've seen enough.\nLet's follow the trail\ntoward Kalay.{end_wait}",
 12204:r"Strangers attacked the\nlighthouse. We can't\nassume it was Felix.{end_wait}",
 12216:r"The stock is counted.\nI can't change the list.\nAsk the people outside.{end_wait}",
 12220:r"They bring me new lists.\nThe old ones are burned.\nI can't ask why.{end_wait}",
 12224:r"Three men are blocking\nthe bridge. We can't\nreach Bilibin this way.{end_wait}",
 12393:r"These deliveries were\nentered here as received.\nBut the carts never came.{page_break}Someone signed for them\nanyway. I can't tell you\nwhere the people went.{end_wait}",
 12438:r"There. Save it for when\nyou can't afford a fight.{end_wait}",
 12504:r"I can't open the beds\nuntil we have water.\nAsk the cook next door.{end_wait}",
 12512:r"I hid when that ape came.\nMy ankle gave way.\nI can't walk very far.{end_wait}",
 12519:r"Someone is still hurt\nby the western stump.\nWe can't leave him.{end_wait}",
 12558:r"The monsters are still\nnear the fence. I can't\nrun past them.{end_wait}",
 12605:r"We can't spare anyone\nto follow her. We'll\nwatch for her here.{end_wait}",
 12613:r"The crates are counted\nbefore they reach us.\nWe can't open them.{end_wait}",
 12625:r"Good. Send no soldier\nalone. We can't afford\nto lose anyone else.{end_wait}",
 12634:r"We need the silk money.\nBut Altin needs food now.{page_break}The receipt records the\nname she gave us. We\ncan't vouch for it.{end_wait}",
 12642:r"The infirmary has medicine\nfrom you now.{page_break}The kitchen still needs\nwater. We can't cook\nwithout it.{end_wait}",
 12777:r"The knots are still\ngood. I can't bring\nmyself to cut them loose.{end_wait}",
 12850:r"This room looks like\nVale, but there's no\none inside.{end_wait}",
 12870:r"I'll warn the drivers.\nThey can travel together\nif the road is unsafe.{end_wait}",
 12871:r"I'll warn each driver\nbefore they set out.\nWe can't lose more food.{end_wait}",
 12872:r"I'll help load the carts.\nIf we count together,\nno sack can go unnoticed.{page_break}The drivers can tell us\nwhere a load went missing\nwhen they come back.{end_wait}",
 12876:r"Thanks. Tell them\nI'm still here.{end_wait}",
 12894:r"Then no names.\nI'll start with the\npeople of Lalivero.{end_wait}",
 12896:r"Thieves! They were\nwaiting for this cargo.{page_break}Stay close. Guard if\nyou're wounded.\nBreak their formation.{end_wait}",
 12899:r"I'm glad you saved them.\nI'll file a copy.{page_break}I can't say who changed\nthe route. Take yours to\nthe docks, too.{end_wait}",
 12905:r"Understood. We'll check\nwhat's actually\nin each crate.{end_wait}",
 12907:r"I'm glad they've got food.\nBut don't let them\nthank me for your work.{end_wait}",
 12902:r"A strap. No sign of Jenna.\nShe knew I'd look.{page_break}I can't let her decide\nwhere we go next.{end_wait}",
 13265:r"The ward door is open,\nbut I can't walk very far.\nMy leg is still bad.{end_wait}",
 13308:r"I can't blame you.\nThe royal patrol\nlistens to every word.{end_wait}",
 13382:r"I can't trust a stranger\nwith the last copy.{page_break}Speak to the guard\nat the entrance.{end_wait}",
 13491:r"I can't help you until\nthe gate guard lets you\nthrough.{end_wait}",
 13530:r"That's their home.\nYou can't turn them\naway for your army.{end_wait}",
 13620:r"I'd look for Mia.\nYou can't take her place.{end_wait}",
}
protected={int(x['id']) for x in json.load(open('tools/dark_story/heart_canon_pass14.json'))['messages'].values()}
rows=[]; op=pathlib.Path('tools/dark_story/effective_catalogue.json');overrides=json.loads(op.read_text());repls=load_replacements()
for i,new in changes.items():
 ctx,b=cur[i];before=decode_msgstr(b)
 if i in protected:print('PROTECTED',i);continue
 assert CONTROL_RE.findall(before)==CONTROL_RE.findall(new),(i,CONTROL_RE.findall(before),CONTROL_RE.findall(new))
 try:validate(f'{i:05d}',before,new)
 except SystemExit as e: print('SKIP',i,e);continue
 assert before!=new
 nb=re.sub(r'^msgstr "[^\n]*"(?:\n"[^\n]*")*',lambda m:'msgstr "'+new+'"',b,count=1,flags=re.M)
 assert source.count(b)==1;source=source.replace(b,nb,1)
 key=f'{i:05d}';key=key if key in repls else next((k for k,(c,_) in repls.items() if k.startswith('N') and c==ctx),None)
 if key:
  c,desired=repls[key];assert c==ctx
  if new==desired:overrides['overrides'].pop(key,None)
  else:
   validate(key,desired,new);overrides['overrides'][key]={'context':ctx,'tsv':desired,'effective':new}
 rows.append({'id':i,'context':ctx,'issues':'N2,N3,N8','kind':'spoken cadence','before':before,'after':new,'before_block':b,'after_block':nb})
p.write_text(source);op.write_text(json.dumps(overrides,indent=2,ensure_ascii=False)+'\n');pathlib.Path('docs/round380-evidence/dialogue-diff.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n');print('changes',len(rows))
