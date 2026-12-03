import re, json, subprocess, sys
from pocketsphinx import Decoder
PRON={"grok":"G R AA K","bit":"B IH T","claude":"K L AO D","fable":"F EY B AH L","tbd":"T IY B IY D IY","tester":"T EH S T ER","chiptune":"CH IH P T UW N"}
def norm(s):
    t=s.lower().replace("10","ten").replace("5.2","five point two").replace("200","two hundred").replace("12","twelve").replace("3","three").replace("8","eight")
    return re.findall(r"[a-z']+",t)
def align(src,a,b,text,tag):
    raw=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",src,"-ac","1","-ar","16000","-af","highpass=f=120,lowpass=f=6000","-f","s16le","-"],capture_output=True,check=True).stdout
    d=Decoder(samprate=16000)
    ws=norm(text)
    for w in set(ws):
        if d.lookup_word(w) is None:
            if w in PRON: d.add_word(w,PRON[w],True)
            else: print("OOV",w,file=sys.stderr)
    d.set_align_text(" ".join(ws))
    d.start_utt(); d.process_raw(raw,full_utt=True); d.end_utt()
    out=[(s.word,round(a+s.start_frame/100,2),round(a+(s.end_frame+1)/100,2)) for s in d.seg() if s.word not in('<s>','</s>','<sil>','(NULL)','[NOISE]')]
    print(tag,len(out),len(ws))
    json.dump(out,open(f"/home/claude/work/cc/{tag}.json","w"))
    return out
if __name__=="__main__":
    B="/home/claude/ai-learning-2026/content/videos/2026-11-21-claude-boss-fight-longform.mp4"
    G="/home/claude/ai-learning-2026/content/videos/2026-11-14-grok-vs-fable.mp4"
    jobs={
     "bossA":(B,0,17.5,"This boss fight was made entirely with code. No game engine, no video editor. Claude Code wrote every frame and every sound. And then, it marked its own homework. And its first attempt scored a three out of ten. Here's how it got to eight. I'm Amit"),
     "bossB":(B,143,166,"Round one, beat sync, eight. Everything else, six or seven. And the hook? Three, because the first two seconds were a black screen, and on shorts, that's exactly when people swipe away. So, I added my own notes as a viewer. Open on the most exciting moment. Make bit bigger. And stop the boss card covering him."),
     "bossC":(B,176,190,"TBD becomes ten megabytes per second. The hook went from three to eight. Every score, eight or more. So, the loop stopped after two rounds out of four."),
     "grokA":(G,58,79,"No help from me. I just started a stopwatch. Grok first, nine minutes from pressing send to a finished game. Its tester found four problems on the first pass, a broken mobile joystick, a timer that kept running on the win screen, a library warning, and Bit showing up as a tiny dark blob. And the coder fixed all of them. Second round came back clean."),
     "grokB":(G,77,128,"Second round came back clean. On paper, that's impressive. And it does play. You move, you zap, bugs pop, the levels get harder. But look closer. The floor is a plain grid. Bit is basically a pink box with a face. And when you zap a bug, the green tick is supposed to pop up, and it looks more like a T. On a phone, the camera cuts off the sides so bugs appear late. It works. It's just a prototype. Then I opened the code. Grok left a hidden test panel in the finished game. From the browser console, you can clear a level instantly, set your lives, speed up time. That's almost certainly how its tester played through all three levels. It's not evil, it's a shortcut, but it means tested didn't mean what I thought. Claude Fable"),
    }
    for k,(s,a,b,t) in jobs.items(): align(s,a,b,t,k)
