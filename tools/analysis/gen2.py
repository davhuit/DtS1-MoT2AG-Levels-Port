import json,math,sys
exec(open('/tmp/ed/emu.py').read())
L=json.load(open('/mnt/user-data/uploads/AG_Tools/MoT_vers_AG/_vieux/projecty2.json'))
def inv(q):   # q = qz*qx*qy -> angles en degres
    x,y,z,w=q; n=math.sqrt(x*x+y*y+z*z+w*w); x,y,z,w=x/n,y/n,z/n,w/n
    r01=2*(x*y-z*w); r11=1-2*(x*x+z*z); r21=2*(y*z+x*w); r20=2*(x*z-y*w); r22=1-2*(x*x+y*y); r00=1-2*(y*y+z*z); r10=2*(x*y+z*w)
    s=max(-1,min(1,r21)); ax=math.asin(s)
    if abs(s)<.99999: return ax,math.atan2(-r20,r22),math.atan2(-r01,r11)
    return ax,0.0,math.atan2(r10,r00)
worst=0; rows=[]; doors=0
for r in L:
    i,name,fl=r[:3]; p=r[3:6]; s=r[6:9]; q=r[9:13]; n=math.sqrt(sum(a*a for a in q)); q=[a/n for a in q]
    a=[round(math.degrees(v),3)+0.0 for v in inv(q)]; e=euler(*map(math.radians,a)); err=1-abs(sum(u*v for u,v in zip(q,e))); 
    if err>1e-5: print('ECART',name,q,a,e)
    worst=max(worst,err); k=name.lower().split('\\')[-1]; open_=0
    if 'doors\\' in name.lower() and fl&0x400000:    # porte ouverte : tournee de 90 degres autour de son bord
        yaw=math.radians(a[1]); h=6.0; u=lambda t:(math.cos(t),-math.sin(t)); u0=u(yaw); u1=u(yaw+math.pi/2)
        if abs(a[0])+abs(a[2])<.5: p=[p[0]-h*u0[0]+h*u1[0],p[1],p[2]-h*u0[1]+h*u1[1]]; a=[a[0],a[1]+90,a[2]]; doors+=1
    rows.append((name,p,a,s)); FIX.append((name,r[3:6],p0,fl)) if 0 else None
print(len(rows),'pire ecart',worst,'portes ouvertes',doors)
o='''-- Decor de la mission Project Y de Moment of Truth, reconstruit dans l'editeur d'Alekhine's Gun (1260 objets).
-- A lancer dans un niveau VIDE. Les portes sont posees ouvertes, pour pouvoir se promener.
-- Si un repere Player Spawn est deja pose, il est place au depart de la mission.
local objets = {
'''
f=lambda v:('%.4f'%v).rstrip('0').rstrip('.') if '.' in '%.4f'%v else '%d'%v
g=lambda v:(lambda t:t if '.' in t else t+'.0')(f(v)) .replace('-0.0','0.0') if abs(v)<.00005 else (lambda t:t if '.' in t else t+'.0')(f(v))
for name,p,a,s in rows:
    o+='{"%s",%s'%(name.replace('\\','\\\\'),','.join(g(v) for v in p+a))
    if any(abs(x-1)>1e-3 for x in s): o+=','+','.join(g(v) for v in s)
    o+='},\n'
o+='''};

if table.getn(find("brush")) > 5 then
   print("PROJECTY: ce niveau n'est pas vide, je ne touche a rien. Fais File > New d'abord.");
else
   local total = table.getn(objets);
   local n = 0;
   local rates = 0;
   for i = 1, total do
      local o = objets[i];
      local b = create("brush", o[1], o[2], o[3], o[4]);
      if b == nil then
         rates = rates + 1;
         print("PROJECTY: refuse " .. o[1]);
      else
         b.rot = { x = o[5], y = o[6], z = o[7] };
         if o[8] != nil then
            b.scale = { x = o[8], y = o[9], z = o[10] };
         end
         n = n + 1;
      end
      if math.mod(i, 100) == 0 then print("PROJECTY: " .. tostring(i) .. " / " .. tostring(total)); end
   end

   local t = find("tagpoint");
   if table.getn(t) == 1 then
      t[1].pos = { x = -138.8, y = -6.09, z = -560.56 };
      print("PROJECTY: depart du joueur en place");
   else
      print("PROJECTY: pose un Player Spawn (bouton TagPoints), puis lance projecty_depart.lua");
   end
   print("PROJECTY: termine, " .. tostring(n) .. " objets poses, " .. tostring(rates) .. " refuses");
end
'''
open('/mnt/user-data/outputs/projecty_decor.lua','w',newline='\r\n').write(o); print(len(o)); print(o[330:700]); print([l for l in o.split('\n') if 'guard_glass' in l][:2])
