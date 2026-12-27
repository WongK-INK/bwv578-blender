"""Storyboard for BWV 578, a room with no visible player. 30 fps, one-based Blender frames."""
from music import FPS,TOTAL,DURATION,time
frame=lambda s:1+round(s*FPS)
M=lambda bar,beat=1:time(16*(bar-1)+4*(beat-1))
# Each cut is chosen for an entry, answer or cadence. An incoming blend is 
# a symmetric cosine dissolve, its radius measured in frames.
# second, setup, lens ratio, incoming overlap radius, label
PLAN=[
(0.,'Solo',1.027,0,'独奏主题'),
(M(6),'Answer',1.023,0,'第二声部'),
(M(9),'Reeds',1.022,9,'银管与管口'),
(M(11,3),'Tenor',1.024,0,'低声部进入'),
(M(15),'Leaf',1.019,9,'鎏金卷叶'),
(M(17,3)-.10,'Manuels',1.029,0,'脚键应答'),
(M(19,3),'Pipes',1.019,9,'银管仰拍'),
(M(20,3),'Nave',1.017,0,'中殿全景'),
(M(24),'Fugue',1.028,12,'琴台复调'),
(M(28),'Room',1.026,0,'持续低音'),
(M(32),'Tribune',1.022,11,'教堂穹顶'),
(M(35),'Voice',1.023,0,'两层手键'),
(M(39),'Aisle',1.020,9,'柱廊'),
(M(41),'Trill',1.027,0,'双声颤音'),
(M(45,3),'Chorus',1.021,10,'管列与冠饰'),
(M(48),'Lower',1.026,0,'低音转调'),
(M(51),'Console',1.025,0,'全琴台'),
(M(55),'Light',1.017,9,'长明灯'),
(M(58),'Invert',1.026,0,'声部交接'),
(M(61),'Crown',1.025,9,'拱顶与中央塔'),
(M(63,3),'Ritorno',1.028,0,'主题再现'),
(M(66),'Cadence',1.023,0,'终止式'),
(M(68)+1.44,'Nave',1.017,15,'尾声 · 中殿'),
]
# eye, optical axis target, initial lens mm, f-stop, focus offset metres
POSE={
'Solo':((.244,-.467,1.25),(.032,.05,.868),57.5,5.8,-.009),
'Answer':((-.323,-.682,1.315),(.056,.003,.836),45.6,7.1,-.009),
'Tenor':((.067,-.762,1.515),(.009,.003,.842),52.,7.4,-.03),
'Manuels':((.349,-.666,1.388),(.067,.014,.854),47.5,6.4,-.006),
'Fugue':((-.397,-.769,1.314),(-.045,-.003,.84),44.5,7.,-.009),
'Room':((.0,-1.486,1.232),(.0,-.045,.946),36.4,8.,-.046),
'Voice':((.426,-.585,1.295),(.004,-.006,.838),45.5,6.7,-.009),
'Trill':((-.211,-.68,1.467),(.025,.002,.837),51.8,7.3,-.02),
'Lower':((.197,-.804,1.357),(-.018,-.008,.851),43.,6.4,-.01),
'Console':((.96,-2.545,1.295),(.01,-.092,.562),32.2,8.,-.003),
'Invert':((-.488,-.814,1.439),(-.065,-.02,.828),41.5,7.6,.004),
'Ritorno':((.39,-.739,1.378),(.043,.003,.852),47.,6.4,-.018),
'Cadence':((.032,-.695,1.485),(.032,.01,.844),50.,7.5,-.014),
# Original V2 set. World X=50 is the centre of the organ loft.
'Pipes':((46.22,-10.12,5.78),(50.12,-1.44,10.755),32.5,0,0),
'Nave':((50,-17.34,2.25),(50,-1.76,9.01),25.8,0,0),
'Reeds':((51.564,-6.37,7.137),(50.286,-1.845,8.060),48.5,4.2,-.087),
'Leaf':((46.26,-5.65,10.02),(48.46,-1.65,12.053),55.,3.8,-.12),
'Tribune':((50.,-11.47,8.24),(50.,-3.5,12.613),26.9,0,0),
'Aisle':((45.39,-14.61,2.96),(50.84,-1.885,9.44),31.,0,0),
'Chorus':((55.34,-8.53,9.811),(50.059,-1.563,11.98),35.8,0,0),
'Light':((55.55,-14.3,5.51),(50.71,-1.76,8.36),49.,3.3,-8.6),
'Crown':((50.,-8.45,7.98),(50.,-1.655,11.92),38.,0,0),
}
def storyboard():
    table=[]
    for j,(t,name,zoom,rad,title) in enumerate(PLAN):
        cut=frame(t)
        nxt=PLAN[j+1] if j+1<len(PLAN) else (DURATION,None,1,0,None)
        stop=frame(nxt[0])-1
        eye,at,lens,iris,focus=POSE[name]
        table.append(dict(i=j+1,short=name,title=title,start=cut,end=stop,seconds=round(t,5),
                          eye=eye,at=at,lens=lens,iris=iris,offset=focus,ratio=zoom,blend=rad,
                          first=max(1,cut-rad),last=min(TOTAL,stop+nxt[3]),keys=eye[0]<20))
    return table
if __name__=='__main__':
    from pathlib import Path
    import json
    shots=storyboard()
    for s in shots:print(s['i'],s['short'],s['title'],s['seconds'],s['start'],s['end'],s['first'],s['last'])
    assert shots[0]['first']==1 and shots[-1]['last']==TOTAL
    print('Manual frames:',sum(s['last']-s['first']+1 for s in shots if s['keys']))
    Path(__file__).with_name('shots.json').write_text(json.dumps(shots,indent=1,ensure_ascii=False),encoding='utf8')
