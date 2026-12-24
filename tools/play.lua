function inexec(f) local id,done id=emu.addMemoryCallback(function() if done then return end done=true f() emu.removeMemoryCallback(id,emu.callbackType.exec,0,0xffff) end,emu.callbackType.exec,0,0xffff) end
-- SEQ="wait30 run i*5 up20 shot:name save:name"  LOAD="name"
steps={} for w in SEQ:gmatch("%S+") do steps[#steps+1]=w end
si=0 left=0 loaded=(LOAD==nil) STD="../../work/st/" curk=nil hold=0
function nextstep()
  while true do si=si+1 local w=steps[si]
    if not w then emu.stop(0) left=1e9 return end
    local k,v=w:match("^(%a+):(.+)$")
    if k=="shot" then shot(v)
    elseif k=="save" then local f=io.open(STD..v,"wb") f:close() inexec(function() local f=io.open(STD..v,"wb") f:write(emu.createSavestate()) f:close() end) curk=nil left=2 return
    elseif k=="mem" then local f=io.open(STD..v,"wb") for _,m in ipairs{M.pceWorkRam,M.pceCdromRam,M.pceCardRam,M.pceVideoRam,M.pceAdpcmRam} do local t={} for i=0,emu.getMemorySize(m)-1 do t[#t+1]=string.char(emu.read(i,m)) end f:write(table.concat(t)) end f:close()
    elseif k=="dump" then for x in v:gmatch("[^,]+") do local a,n=x:match("(%x+)/?(%d*)") a=tonumber(a,16) n=tonumber(n) or 1 local t={} for i=0,n-1 do t[#t+1]=string.format("%02x",pr(a+i)) end print(x,table.concat(t," ")) end
    elseif k=="lua" then load((v:gsub("/"," ")))()
    else local key,n,h=w:match("^(%a+)(%d*)x?(%d*)$") n=tonumber(n) or 1
      if key=="wait" then curk=nil left=n else -- key press n times (4 on,12 off) ; keyNx1 = hold N frames
        if h~="" then curk=key hold=1e9 left=n else curk=key rep=n left=n*16 hold=0 end end
      return end end end
function refresh() -- 상태 저장의 커널/글꼴을 현재 빌드로 갱신
  if NOREF then return end
  local o=io.open("../../work/base.iso","rb") o:seek("set",20480) local a=o:read(65536) o:close() local b=sect(10,32)
  for i=1,65536 do local v=b:byte(i) if v~=a:byte(i) then wphys(0x80+((i-1)>>13),(i-1)&0x1fff,v) end end
  local f=sect(7110,12) for _,r in ipairs{{0x4617,84*18},{0x5cac,47*18}} do for i=0,r[2]-1 do wphys(0x7f,(r[1]+i)&0x1fff,f:byte(r[1]+i+1)) end end
end
function tick2()
  if not loaded then loaded=true inexec(function() local f=io.open(STD..LOAD,"rb") emu.loadSavestate(f:read("a")) f:close() refresh() if ONLOAD then ONLOAD() end end) left=3 return end
  if left<=0 then nextstep() end
  left=left-1
  pad={} if curk then if hold>0 or left%16>=11 then pad[curk]=true end end
end
emu.addEventCallback(function() tick2() end,emu.eventType.startFrame)
-- 치트: GO=구역번호 [GX GY], 불러온 뒤 주 루프($4FF7)에서 구역 이동
function pw(a,v) emu.write(a,v&255,M.pceMemory) end
function pr(a) return emu.read(a,M.pceMemory) end
function warp(a,x,y)
  local id id=emu.addMemoryCallback(function()
    local st=emu.getState() if st["memoryManager.mpr[2]"]~=0x80 then return end
    emu.removeMemoryCallback(id,emu.callbackType.exec,0x5053,0x5053)
    local r=AREA[a] for i=0,23 do local v=tonumber(r[1]:sub(i*2+1,i*2+2),16) pw(0x3ef7+i,v) pw(0x6580+i,v) end
    pw(0x3ef4,x or r[2]) pw(0x3ef5,y or r[3]) pw(0x3ef6,2) pw(0x3ffc,1)
    for i,v in ipairs{0xa9,0x83,0x53,0x20,0xa9,0x84,0x53,0x40,0x4c,0xf6,0x62} do pw(0x213f+i,v) end emu.setState({["cpu.pc"]=0x2140})
  end,emu.callbackType.exec,0x5053,0x5053)
end
-- script(구역,"hex"): 구역 이동 직후 시작 이벤트 대신 임의 스크립트 실행
function script(a,h,x,y)
  local id id=emu.addMemoryCallback(function()
    emu.removeMemoryCallback(id,emu.callbackType.exec,0x9e39,0x9e39)
    local n=0 for v in h:gmatch("%x%x") do wphys(0x7b,0x1f00+n,tonumber(v,16)) n=n+1 end
    pw(0x203f,0) pw(0x2040,0xdf)
  end,emu.callbackType.exec,0x9e39,0x9e39)
  pw(0x3f2f,0) warp(a,x,y)
end
