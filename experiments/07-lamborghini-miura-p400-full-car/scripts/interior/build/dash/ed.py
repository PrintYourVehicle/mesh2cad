s=open('panel.py').read()
s=s.replace("U=lambda e:rrect(x0+e,x1-e,z0+e,z1-e,max(R-e,1.5)","U=lambda e:rrect(x0+e,x1-e,z0+e*FB,z1-e,max(R-e,1.5)")
s=s.replace("[[x,fy(x,z)-d,z] for x,z in U(e)]","[[x,fy(x,z)-d*(1+(FB-1)*lo(z)),z] for x,z in U(e)]").replace("rows=[]\n    for e,d","rows=[];lo=lambda z:float(np.clip((z0+R+8-z)/(R+4),0,1))\n    for e,d")
s=s.replace("(fy(x,z)-rolls[-1][1])","(fy(x,z)-rolls[-1][1]*(1+(FB-1)*lo(z)))").replace("PASS=False\n","PASS=False;FB=1.6\n",1)
open('panel.py','w').write(s)
s=open('sx.py').read();s=s[:s.index("for a in(")].replace("(sol,Cx,pas)","(sol,Cx,pas,fb)").replace("pn.LV[327.5]=","pn.FB=fb;pn.LV[327.5]=")+"for a in((3,730,0,1.6),(3,730,1,1.6),(2,730,0,1.6),(2,730,1,1.6),(2,730,0,2.2),(2,730,1,2.2)):run(*a)\n"
open('sx.py','w').write(s)
