import json
W=json.load(open('words.json'));k=lambda s:''.join(c for c in s.lower() if c.isalnum());at=lambda w,n=1:[q['start'] for q in W if k(q['text'])==w][n-1]
s=[at('one',3),at('two'),at('three'),at('four'),at('five',2)];f=[at('it',2),at('it',3),at('it',5),at('a',6),at('your')]
five,part,end,fol,com=at('these')-.1,at('part'),at('skills',2)-.25,at('follow')-.1,at('comment')-.1
fx=[[0,'hit',.9,0]]+[[i*.5,'slash',.45,(-1)**i*.4] for i in range(1,5)]+[[at('thousand'),'coin' if 0 else 'ding',.8,0],[at('minute'),'land',.6,0],[five-.15,'whoosh',.7,0]]
fx+=[[five+.25+i*.1,'pop',.55,-.6+i*.3] for i in range(5)]+[[at('build')+i*.07,'key',.45,.1*(i%5-2)] for i in range(14)]+[[part-.3,'suck',.8,0],[part,'hit',1.1,0]]
for i in range(5):
    fx+=[[s[i]-.12,'zip',.6,-.3],[s[i]+.1,'land',.7,0],[f[i]-.22,'send',.5,.3],[f[i]-.1,'whoosh',.7,0]]+[[s[i]+.25+j*.08,'key',.35,.2*(j%3-1)] for j in range(int((f[i]-s[i]-.5)/.08))]
fx+=[[at('dark'),'boom',.6,0],[at('apart'),'glass',.5,.2],[at('apart')-.35,'slash',.4,-.3],[at('back')+.1,'suck',.5,0],[at('together')+.15,'land',.9,0],[at('opens')-.05,'boom',.6,-.3],[at('inside'),'sparkle',.4,.2],[at('cartoon'),'pop',.5,.3],[at('ripped'),'slash',1,-.2],[at('ripped')+.12,'zip',.9,.3],[at('page'),'land',.6,0]]
fx+=[[end+.05,'whoosh',.6,0],[end+.35,'land',.6,0],[at('free'),'ding',.8,0],[at('cost'),'tick',.9,0],[at('clients'),'tick',.9,0],[at('tool'),'land',.5,0],[fol,'whoosh',.6,.3],[at('part',2)-.08,'pop',.9,0],[com,'zip',.6,0]]+[[at('skills',3)-.1+i*.075,'key',.7,.1] for i in range(6)]+[[at('and',3),'send',.7,.3],[at('send'),'ding',.7,-.1]]+[[at('send')+.12+i*.07,'tick',.5,-.4+i*.2] for i in range(5)]
B=60/124*4;D=38.9
json.dump({"duration":D,"bpm":124,"offset":round(part-4*B,4),"music_db":-11,"sfx_db":-10,"parts":[[-2,five,"full"],[five,part,"intro"],[part,s[4],"full"],[s[4],f[4],"intro"],[f[4],end,"full"],[end,fol,"break"],[fol,D,"lift"]],"drops":[part,f[4],fol],"stop":[[part-.3,part-.005]],"sfx":[[round(max(0,a),3),b,c,d] for a,b,c,d in sorted(fx)]},open('cues.json','w'))
