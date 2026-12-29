from src import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(1,3,figsize=(36,13))
for x,c in((0.5,'k'),(80,'C0'),(110,'C1'),(120,'C2'),(128,'C3'),(134,'C4')):
    for s in section(head,(CX+x,0,0),(1,0,0)):ax[0].plot(s[:,1],s[:,2],c=c,lw=1.3,marker='.',ms=4)
for z,c in((625,'k'),(655,'C0'),(690,'C1'),(715,'C2'),(760,'C3'),(800,'C4'),(822,'C5'),(832,'C6')):
    for s in section(head,(0,0,z),(0,0,1)):ax[1].plot(s[:,0]-CX,s[:,1],c=c,lw=1.3,marker='.',ms=4)
for y,c in((620,'k'),(635,'C0'),(645,'C1'),(653,'C2'),(660,'C3'),(680,'C4'),(700,'C5'),(712,'C6')):
    for s in section(head,(0,y,0),(0,1,0)):ax[2].plot(s[:,0]-CX,s[:,2],c=c,lw=1.3)
for a in ax:a.set_aspect('equal');a.grid();a.locator_params(nbins=20)
f.tight_layout();f.savefig('h1.png',dpi=60)
print('sym',__import__('itk')._cp(head,head.vertices*[-1,1,1]+[2*CX,0,0])[1].max(),head.bounds.mean(0));describe(S)
