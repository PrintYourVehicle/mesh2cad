from PIL import Image
ims=[]
for n in('window_crank_left','door_lock_button_left','door_lock_plate_left','door_lock_housing_left','door_card_screws_left','door_trim_right'):
    i=Image.open(f'/root/work/parts/doors/{n}/sheet.png').convert('RGB');i.thumbnail((900,900));ims.append(i)
W=Image.new('RGB',(2700,1800),'white')
for k,i in enumerate(ims):W.paste(i,(k%3*900,k//3*900))
W.save('/root/work/build/doors/mont.png')
