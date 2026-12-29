from src import *
import pickle
sh,c=pickle.load(open('seat2.pkl','rb'))
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    f,ax=plt.subplots(1,2,figsize=(26,13))
    for q,col in((sh,'C0'),(c,'C1')):
        X,T,*_=limit(q,3);S_=trimesh.Trimesh(X,T,process=False)
        for a,(o,n,u,w) in zip(ax,(((CX+30,0,0),(1,0,0),1,2),((0,395,350),(0,.55,.835),0,2))):
            for s in section(S_,o,n):a.plot(s[:,u],s[:,w],c=col,lw=1)
    for a in ax:a.set_aspect('equal')
    f.tight_layout();f.savefig('s3.png',dpi=70)
    save(sh,'seats',target=seat,mirror_copy=True,material='leather',views=('front34','rear34','left','top'),notes='Closed solid: bolsters, back and base in one skin, with a pocket under the pleated insert (meets it on the same seam line, max gap 0.25 mm; pocket floor clears the pad except for a hidden overlap of under 2 mm at the two front corners). Base edges are rounded ~10 mm where the game mesh has a faceted fold; underside closed flat (open in the game mesh); the inner side wall missing in the game mesh is the mirror of the outer one. The three fine cross seams on each bolster are left out so that the bolster is one smooth surface. surface_to_mesh is large only on the hidden pocket and underside.')
    save(c,'seats',target=P,mirror_copy=True,material='leather2',views=('front34','rear34','left','top'),notes='Closed pad, 20 pleats + front and top roll. One pleat = two rows of quads between creased valleys, valleys at the exact places of the game mesh grooves. Pleats are deliberately fuller (about 4.5 mm) than the flat game strips with thin grooves, which gives most of the deviation. surface_to_mesh is large only on the hidden underside.')
