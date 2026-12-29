from PIL import Image
a=Image.open('asm.png');h=Image.open('ht.png').convert('RGB');s=Image.open('t_seal.png').convert('RGB')
c=a.convert('RGB').crop((180,1230,480,1700)).resize((900,1410));print(s.size)
s=s.crop((0,s.size[1]//4,s.size[0],s.size[1]//2));s=s.resize((1900,int(s.size[1]*1900/s.size[0])))
W=Image.new('RGB',(2000,1410+s.size[1]));W.paste(c,(0,0));h=h.resize((1000,int(h.size[1]*1000/h.size[0])));W.paste(h,(950,0));W.paste(s,(0,1410));W.save('cc.png')
