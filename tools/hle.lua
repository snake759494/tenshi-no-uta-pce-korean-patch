-- 시스템 카드 호출 HLE (검증 전용)
M=emu.memType
iso=io.open(ISO,"rb"); logs={}
function log(s) print(s) end
function rb(a) return emu.read(0x2000+a,M.pceMemory) end
function wb(a,v) emu.write(0x2000+a,v&255,M.pceMemory) end
function wphys(bank,off,v)
  if bank>=0x68 and bank<0x80 then emu.write((bank-0x68)*0x2000+off,v,M.pceCardRam)
  elseif bank>=0x80 and bank<0x88 then emu.write((bank-0x80)*0x2000+off,v,M.pceCdromRam)
  elseif bank>=0xf8 and bank<0xfc then emu.write(off,v,M.pceWorkRam) end end
function rphys(bank,off)
  if bank>=0x68 and bank<0x80 then return emu.read((bank-0x68)*0x2000+off,M.pceCardRam)
  elseif bank>=0x80 and bank<0x88 then return emu.read((bank-0x80)*0x2000+off,M.pceCdromRam)
  elseif bank>=0xf8 and bank<0xfc then return emu.read(off,M.pceWorkRam) end return 0 end
function sect(n,cnt) iso:seek("set",n*2048); local s=iso:read(cnt*2048) or ""; return s..string.rep("\0",cnt*2048-#s) end
vecram={}
function setret(st,a,x,y,c)
  st["cpu.a"]=a; if x then st["cpu.x"]=x end; if y then st["cpu.y"]=y end
  local ps=st["cpu.ps"]; ps=ps&0x7c; if a==0 then ps=ps|2 end; if a>=128 then ps=ps|128 end; if c then ps=ps|1 end
  st["cpu.ps"]=ps; emu.setState({["cpu.a"]=st["cpu.a"],["cpu.x"]=st["cpu.x"],["cpu.y"]=st["cpu.y"],["cpu.ps"]=ps}) end
function put(dh,bl,bh,data,st)
  if dh==0 or dh==1 then local a=bl|bh<<8
    for i=1,#data do local p=(a+i-1)&0xffff; wphys(st["memoryManager.mpr["..(p>>13).."]"],p&0x1fff,data:byte(i)) end
  elseif dh>=2 and dh<=6 then for i=1,#data do local p=i-1; wphys(bl+(p>>13),p&0x1fff,data:byte(i)) end
  elseif dh>=0xfe then local a=(bl|bh<<8)*2; for i=1,#data do emu.write((a+i-1)&0xffff,data:byte(i),M.pceVideoRam) end
  else log("put dh? "..dh) end end
adplay=0; nread=0; jpg={}
H={}
H[0]=function(st) log("CD_BOOT!") emu.stop(9) end
H[3]=function(st)
  local n=rb(0xfc)<<16|rb(0xfd)<<8|rb(0xfe); local dh=rb(0xff); local len=rb(0xf8)|rb(0xf9)<<8
  local d
  if dh==0 or dh==0xfe then d=sect(n,(len+2047)//2048):sub(1,len) else len=rb(0xf8) d=sect(n,len) end
  if TRACE then log(string.format("CD_READ %d len %d dh %d dst %02x%02x f%d",n,len,dh,rb(0xfb),rb(0xfa),fr)) end
  put(dh,rb(0xfa),rb(0xfb),d,st); setret(st,0) end
H[5]=function(st) H[3](st); local a=rb(0xfa)|rb(0xfb)<<8; log(string.format("CD_EXEC -> %04x",a))
  wrom(0x1f80,a&255); wrom(0x1f81,a>>8) end
function wrom(o,v) emu.write(o,v,M.pcePrgRom) end
local function ok(st) setret(st,0) end
for _,i in ipairs{2,4,6,7,8,9,10,11,12,13,14,15,16,22} do H[i]=ok end
H[13]=ok
H[9]=function(st) setret(st,0) end
H[17]=function(st) -- AD_TRANS
  local n=rb(0xfc)<<16|rb(0xfd)<<8|rb(0xfe); local c=rb(0xf8); local a=rb(0xfa)|rb(0xfb)<<8; if rb(0xff)~=0 then a=adnext or 0 end
  if TRACE then log(string.format("AD_TRANS %d cnt %d -> %04x f%d",n,c,a,fr)) end
  local d=sect(n,c); for i=1,#d do emu.write((a+i-1)&0xffff,d:byte(i),M.pceAdpcmRam) end adnext=a+#d setret(st,0) end
H[18]=function(st) local s=rb(0xfc)|rb(0xfd)<<8; local len=rb(0xf8)|rb(0xf9)<<8; if len==0 then len=65536 end
  if TRACE then log(string.format("AD_READ %04x len %x dh %d bx %02x%02x f%d",s,len,rb(0xff),rb(0xfb),rb(0xfa),fr)) end
  local t={}; for i=0,len-1 do t[i+1]=string.char(emu.read((s+i)&0xffff,M.pceAdpcmRam)) end
  put(rb(0xff),rb(0xfa),rb(0xfb),table.concat(t),st) setret(st,0) end
H[19]=function(st) local a=rb(0xfc)|rb(0xfd)<<8; local len=rb(0xf8)|rb(0xf9)<<8; local b=rb(0xfa)|rb(0xfb)<<8
  for i=0,len-1 do local p=(b+i)&0xffff; emu.write((a+i)&0xffff,rphys(st["memoryManager.mpr["..(p>>13).."]"],p&0x1fff),M.pceAdpcmRam) end setret(st,0) end
H[20]=function(st) adplay=fr+30 setret(st,0) end
H[21]=function(st) adplay=fr+(CPLAYFR or 60) if TRACE then log("AD_CPLAY f"..fr) end setret(st,0) end
H[22]=function(st) adplay=0 setret(st,0) end
H[23]=function(st) if fr<adplay then setret(st,1,8) else setret(st,0,0) end end
-- BRAM
bram=bram or {}
H[24]=ok
H[25]=function(st) local n=BFREE or 0x700 emu.write(0x20fc,n&255,M.pceMemory) emu.write(0x20fd,n>>8,M.pceMemory) st['cpu.ps']=st['cpu.ps']&0xfb setret(st,0) end
local function key() local p=rb(0xfa)|rb(0xfb)<<8; local s={} for i=0,11 do s[#s+1]=string.format("%02x",emu.read((rb(0xf8)|rb(0xf9)<<8)+i,M.pceMemory)) end return table.concat(s) end
H[26]=function(st) local d=bram[key()]; if not d then setret(st,1) return end
  local a=rb(0xfa)|rb(0xfb)<<8; local n=rb(0xfc)|rb(0xfd)<<8; local o=rb(0xfe)|rb(0xff)<<8
  for i=0,n-1 do emu.write(a+i,d[o+i] or 0,M.pceMemory) end setret(st,0) end
H[27]=function(st) local k=key(); local d=bram[k] or {}; bram[k]=d
  local a=rb(0xfa)|rb(0xfb)<<8; local n=rb(0xfc)|rb(0xfd)<<8; local o=rb(0xfe)|rb(0xff)<<8
  for i=0,n-1 do d[o+i]=emu.read(a+i,M.pceMemory) end log("BM_WRITE "..k.." "..n) setret(st,0) end
H[28]=function(st) bram[key()]=nil setret(st,0) end
H[29]=function(st) setret(st,1) end
H[30]=function(st) setret(st,3,3,0) end
H[31]=function(st) local v=0x2200+st["cpu.a"]*2; emu.write(v,st["cpu.x"],M.pceMemory) emu.write(v+1,st["cpu.y"],M.pceMemory) setret(st,st["cpu.a"]) end
fontf=io.open(FONT,"rb"); fontd=fontf and fontf:read("a") or ""
getfnt={}
H[32]=function(st) -- EX_GETFNT: F8/F9 sjis, FA/FB dst, FF mode
  local c=rb(0xf8)|rb(0xf9)<<8; local m=rb(0xff); local a=rb(0xfa)|rb(0xfb)<<8
  local k=string.format("%04x/%d",c,m); if not getfnt[k] then getfnt[k]=st["cpu.pc"] if FTRACE then log("GETFNT "..k) end end
  local h,l=c>>8,c&255; local r=(h>=0xe0) and h-0xc1 or h-0x81; local q=l-0x40; if l>0x7f then q=q-1 end
  local o=((r*188+q)*2+m)*32 -- mode0:16x16, 1:12x12
  local w=m==1 and 24 or 32 for i=0,31 do emu.write((a+i)&0xffff,i<w and fontd:byte(o+i+1) or 0,M.pceMemory) end a=a+w emu.write(0x20fa,a&255,M.pceMemory) emu.write(0x20fb,a>>8,M.pceMemory) setret(st,0) end
H[33]=function(st) setret(st,0) end
H[74]=function(st) setret(st,0x68,3,nil,false) end
unk={}
fr=0
emu.addMemoryCallback(function(addr)
  local n=(addr-0xe800)//8; if (addr-0xe800)%8~=0 then return end
  local st=emu.getState(); local f=H[n]
  if ONCALL then ONCALL(n,st) end
  if f then f(st) else if not unk[n] then unk[n]=1 log(string.format("UNKNOWN BIOS e%03x f%d",n*3,fr)) end end
end,emu.callbackType.exec,0xe800,0xeaff)
emu.addMemoryCallback(function()
  local h=sect(1,1); local s=h:byte(1)<<16|h:byte(2)<<8|h:byte(3); local n=h:byte(4); local d=sect(s,n)
  local ld=h:byte(5)|h:byte(6)<<8; for i=1,#d do local p=ld+i-1; wphys(0x80+(p>>13)-2,p&0x1fff,d:byte(i)) end
  wrom(0x1f80,h:byte(7)); wrom(0x1f81,h:byte(8)); log("IPL boot sec "..s.." n "..n)
end,emu.callbackType.exec,0xf030,0xf030)
function shot(name) local f=io.open(OUT..name..".png","wb") f:write(emu.takeScreenshot()) f:close() end
pad={}; want=nil
emu.addEventCallback(function() emu.setInput(pad,0) end,emu.eventType.inputPolled)
emu.addEventCallback(function() fr=fr+1 if tick then tick() end end,emu.eventType.endFrame)
