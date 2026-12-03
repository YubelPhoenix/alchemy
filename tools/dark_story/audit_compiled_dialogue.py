#!/usr/bin/env python3
"""Host-only, bounded independent ROM Huffman reader. Not an ARM emulator.
Compares every decoded symbol (including control arguments and final zero) to
source-catalogue symbols. Optionally compares the preserved prior catalogue.
"""
import argparse, hashlib, json, re, struct, subprocess
from pathlib import Path

ROM_BASE = 0x08000000

def require(ok, message):
    if not ok:
        raise ValueError(message)

class Bits:
    def __init__(self, data):
        self.data = data
        self.pos = 0
    def read(self):
        require(self.pos < 8 * len(self.data), 'bitstream exhausted')
        v = self.data[self.pos // 8] >> (self.pos % 8) & 1
        self.pos += 1
        return v

class Archive:
    def __init__(self, rom, symbols, count, alphabet):
        self.rom = rom
        self.count, self.alphabet = count, alphabet
        self.models, self.contexts, self.banks = [symbols[n]-ROM_BASE for n in ('Text_MessageModels','Text_MessageContexts','Text_MessageBanks')]
        groups = (alphabet + 255)//256
        bank_count = (count+255)//256
        require(0 <= self.models < self.contexts < self.banks and self.banks+bank_count*8 <= len(rom), 'archive directories outside ROM or unordered')
        self.model_end = self.ptr(self.contexts+4)
        require(self.models < self.model_end <= self.contexts, 'model offset table outside model area')
        require(self.model_end+2*alphabet <= self.contexts, 'context offset table overlaps directory')
        self.trees = {}
        for g in range(groups):
            base = self.ptr(self.contexts+8*g)
            table = self.ptr(self.contexts+8*g+4)
            require(self.models <= base < self.model_end and table == self.model_end+g*512, 'invalid context group pointer')
            for k in range(g*256,min((g+1)*256,alphabet)):
                offset = self.u16(table+(k%256)*2)
                if offset == 0x8000:  # absent context marker in the encoder
                    continue
                p = base+offset
                require(self.models < p < self.model_end, f'context {k}: invalid tree pointer')
                self.trees[k] = self.tree(p, k)
        self.messages = []
        prev = self.contexts+groups*8
        for g in range(bank_count):
            start, lengths = self.ptr(self.banks+8*g), self.ptr(self.banks+8*g+4)
            end = self.ptr(self.banks+8*(g+1)) if g+1<bank_count else self.banks
            require(prev == start and start <= lengths <= end <= self.banks, f'bank {g}: noncontiguous or invalid pointers')
            cursor, p = start, lengths
            for _ in range(g*256,min((g+1)*256,count)):
                length=0
                while True:
                    require(p < end, f'bank {g}: truncated lengths')
                    b=rom[p];p+=1;length+=b
                    if b!=255: break
                require(cursor+length <= lengths, f'bank {g}: compressed payload overrun')
                self.messages.append((cursor,length));cursor+=length
            require(cursor==lengths, f'bank {g}: payload size mismatch')
            if g+1<bank_count:
                require(p==end, f'bank {g}: length-table size mismatch')
            else:
                require(0<=end-p<=3 and not any(rom[p:end]), 'invalid final directory padding')
            prev=end
        require(len(self.messages)==count, 'message count mismatch')
    def ptr(self,p):
        require(0<=p<=len(self.rom)-4,'pointer read outside ROM')
        return struct.unpack_from('<I',self.rom,p)[0]-ROM_BASE
    def u16(self,p):
        require(0<=p<=len(self.rom)-2,'halfword read outside ROM')
        return struct.unpack_from('<H',self.rom,p)[0]
    def tree(self,p,context):
        bits=Bits(self.rom[p:self.model_end]);rank=0;seen=set()
        def node(depth):
            nonlocal rank
            require(depth<=self.alphabet and bits.pos < 2*self.alphabet-1, f'context {context}: tree exceeds alphabet bound')
            if bits.read()==0:
                return (node(depth+1),node(depth+1))
            index=rank*3//2; pos=p-1-index
            require(pos-1>=self.models, f'context {context}: leaf outside model area')
            a,b=self.rom[pos],self.rom[pos-1]
            sym=(a<<4)|(b>>4) if rank%2==0 else b|((a&15)<<8)
            require(sym<self.alphabet and sym not in seen,f'context {context}: invalid/duplicate leaf {sym}')
            rank+=1;seen.add(sym)
            return sym
        return node(0)
    def decode(self,index,expected_length,is_null):
        p,n=self.messages[index];data=self.rom[p:p+n]
        if is_null:
            require(n==0,f'message {index}: null payload is not empty')
            return ()
        bits=Bits(data);result=[];prev=0
        # Zero can occur as a control argument; do not stop on arbitrary zero.
        # Decode the expected symbol count PLUS the archive terminator, then
        # require exact byte consumption and zero padding.
        for _ in range(expected_length+1):
            require(prev in self.trees,f'message {index}: missing context {prev}')
            node=self.trees[prev]
            while isinstance(node,tuple): node=node[bits.read()]
            result.append(node);prev=node
        require(result[-1]==0,f'message {index}: missing terminator')
        require((bits.pos+7)//8==n,f'message {index}: trailing bytes')
        while bits.pos<n*8:
            require(bits.read()==0,f'message {index}: nonzero padding')
        return tuple(result[:-1])

def symbols_from_elf(elf,nm):
    out=subprocess.check_output([nm,str(elf)],text=True)
    return {m[2]:int(m[1],16) for m in re.finditer(r'^([0-9a-fA-F]+)\s+\w\s+(\w+)$',out,re.M)}

def source_symbols(dump,po):
    lines=subprocess.check_output([str(dump),str(po)],text=True).splitlines()
    alphabet=int(lines[0].split('\t')[1]);rows={}
    for line in lines[1:]:
        id_,null,name,symbols=line.split('\t');i=int(id_)
        require(i not in rows, f'duplicate catalogue id {i}')
        rows[i]=(bool(int(null)),name,tuple(int(symbols[j:j+4],16) for j in range(0,len(symbols),4)))
    require(set(rows)==set(range(len(rows))), 'noncontiguous catalogue')
    return alphabet,rows

def audit(root,dump,nm):
    build=root/'out/tbs-en';rom=(build/'tbs-en.gba').read_bytes()
    syms=symbols_from_elf(build/'tbs-en.elf',nm)
    alphabet,rows=source_symbols(dump,root/'games/tbs/text/en.po')
    require(syms['MsgEnd']==len(rows),'compiled MsgEnd differs from source')
    arc=Archive(rom,syms,len(rows),alphabet)
    for i,(null,name,expected) in rows.items():
        if name!='message': require(syms.get(name)==i,f'{name}: linked message ID changed')
        actual=arc.decode(i,len(expected),null)
        require(actual==expected,f'{i} {name}: decoded ROM differs from source')
    stats={'romSHA256':hashlib.sha256(rom).hexdigest(),'count':len(rows),'null':sum(v[0] for v in rows.values()),'symbols':sum(len(v[2]) for v in rows.values()),'contexts':len(arc.trees),'banks':(len(rows)+255)//256,'modelAddress':hex(arc.models+ROM_BASE),'encodedPayloadBytes':sum(n for _,n in arc.messages),'scope':'host ROM decoding, not native ARM execution or rendering'}
    return stats,rows,arc

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path);p.add_argument('--baseline',type=Path);p.add_argument('--nm',default='arm-none-eabi-nm');p.add_argument('--dump',required=True,type=Path);p.add_argument('--report',type=Path);p.add_argument('--require-prior-unchanged',action='store_true');args=p.parse_args()
    require(not args.require_prior_unchanged or args.baseline is not None,'prior comparison requires --baseline')
    stats,rows,_=audit(args.root,args.dump,args.nm);report={'candidate':stats}
    if args.baseline:
        before,old,_=audit(args.baseline,args.dump,args.nm)
        changed=[{'id':i,'name':rows.get(i,(None,None))[1]} for i,v in old.items() if rows.get(i)!=v]
        appended=[{'id':i,'name':rows[i][1]} for i in sorted(set(rows)-set(old))]
        report.update(baseline=before,unchangedPriorMessages=len(old)-len(changed),changedPriorMessages=changed,appendedMessages=appended)
        require(not args.require_prior_unchanged or not changed, f'{len(changed)} previous message IDs or symbol streams changed')
    data=json.dumps(report,indent=2)+'\n';print(data,end='')
    if args.report: args.report.write_text(data)
if __name__=='__main__':main()
