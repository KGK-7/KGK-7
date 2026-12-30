"""Draws every panel in assets/. Needs Pillow."""
import json, os, urllib.request
from datetime import date, timedelta
from html import escape
from PIL import Image, ImageOps

USER="KGK-7"; BG,PANEL,RED,PINK,CREAM,DIM="#0f070a","#121014","#ff3d57","#ff9aa8","#fff1ea","#9a94a0"
MONO="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
CSS="""svg{color:#ff3d57;animation:hue 30s linear infinite}@keyframes hue{0.00%,13.30%{color:#ff3d57}16.67%,29.97%{color:#ffd60a}33.33%,46.63%{color:#39e75f}50.00%,63.30%{color:#00d4ff}66.67%,79.97%{color:#b14cff}83.33%,96.63%{color:#ff2fb3}100%{color:#ff3d57}}
@keyframes in{from{opacity:0;transform:translateY(-14px)}}@keyframes blink{50%{opacity:.15}}
@keyframes run{to{transform:translateX(-1000px)}}@keyframes grow{from{transform:scaleY(0)}}@keyframes fill{from{transform:scaleX(0)}}
.i{animation:in .5s both}.b{animation:blink 1.6s infinite}.g{animation:grow 1s both;transform-box:fill-box;transform-origin:bottom}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.mv{display:none}}"""

def T(x,y,s,size=16,fill=CREAM,w=400,extra=""):
    return f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" font-weight="{w}" fill="{fill}" {extra}>{escape(str(s))}</text>'
def R(x,y,w,h,fill=RED,extra="",rx=2):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'
def delay(d,cls="i"): return f'class="{cls}" style="animation-delay:{d:.2f}s"'
def tint(svg):
    for old,op in [(RED,None),(PINK,.72),("#b3263a",.55),("#7a4a54",.4),("#3d252b",.22),("#35171e",.18)]:
        for a in ("fill","stroke"):
            svg=svg.replace(f'{a}="{old}"',f'{a}="currentColor"'+(f' {a}-opacity="{op}"' if op else ""))
    return svg

def save(name,w,h,body):
    body=R(0,0,w,h,RED,'fill-opacity=".07"',16)+body
    os.makedirs("assets",exist_ok=True)
    open(f"assets/{name}.svg","w").write(tint(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><style>{CSS}</style>{R(0,0,w,h,PANEL,rx=16)}{body}</svg>'))

FONT=dict(zip("GOKULARISHN",[[14,17,16,23,17,17,14],[14,17,17,17,17,17,14],[17,18,20,24,20,18,17],[17,17,17,17,17,17,14],
 [16,16,16,16,16,16,31],[14,17,17,31,17,17,17],[30,17,17,30,20,18,17],[31,4,4,4,4,4,31],[15,16,16,14,1,1,30],[17,17,17,31,17,17,17],[17,25,21,19,17,17,17]]))

def hero():
    src="avatar.jpg" if os.path.exists("avatar.jpg") else "portrait.png"
    im=ImageOps.autocontrast(Image.open(src).convert("L")).resize((50,50))
    b=""
    for y in range(50):
        row=""
        for x in range(50):
            v=im.getpixel((x,y))/255
            if v>.12: row+=f'<circle cx="{33+x*6}" cy="{15+y*6}" r="{.5+v*2.5:.1f}" fill="{CREAM if v>.78 else PINK if v>.55 else RED}"/>'
        b+=f'<g {delay(y*.03)}>{row}</g>'
    b+=f'<rect class="mv" x="30" y="12" width="300" height="3" fill="{CREAM}" opacity=".5"><animate attributeName="y" values="12;312;12" dur="6s" repeatCount="indefinite"/></rect>'
    for line,(word,top) in enumerate([("GOKULA",40),("KRISHNAN",138)]):
        for i,ch in enumerate(word):
            px="".join(R(362+(i*6+c)*12.6,top+r*12,11,10.5,RED if line==0 else CREAM) for r,bits in enumerate(FONT[ch]) for c in range(5) if bits>>(4-c)&1)
            b+=f'<g {delay(line*.5+i*.09)}>{px}</g>'
    b+=T(362,260,"Full stack developer: Python, Java, SQL, NoSQL",19,CREAM,700)+T(362,288,"Dindigul, Tamil Nadu",15,DIM)+R(560,275,10,15,RED,'class="b"')
    tick="JAVASCRIPT ✦ PYTHON ✦ TYPESCRIPT ✦ HTML ✦ CSS ✦ JAVA ✦ PHP ✦ KOTLIN ✦ "
    run="".join(T(x,349,tick,17,BG,800,'textLength="1000" lengthAdjust="spacingAndGlyphs"') for x in (0,1000))
    b+=R(0,324,1000,38,RED,rx=0)+f'<g style="animation:run 18s linear infinite">{run}</g>'
    save("hero",1000,362,b)

def log():
    b=T(30,40,"git log --graph",20,CREAM,800)+R(43,66,3,205,RED,'class="g"')
    for i,(h,msg) in enumerate([("0e747b4","(HEAD -> main) working on Excel-Tracker-Ingestion"),("f30c8af","worked on Transaction-Tracker"),
        ("864ab43","worked on college-major-project"),("6aaa547","solving LeetCode and writing it down"),("485e0ae","init: developer from Dindigul")]):
        y=76+i*48
        b+=f'<g {delay(.3+i*.35)}><circle cx="44" cy="{y}" r="8" fill="{BG if i==0 else RED}" stroke="{RED}" stroke-width="3"/>'+T(72,y+5,h,15,DIM)+T(150,y+5,msg,16,CREAM,700)+"</g>"
    save("log",1000,296,b)

def api(path,payload=None):
    req=urllib.request.Request("https://api.github.com/"+path,data=json.dumps(payload).encode() if payload else None,
        headers={"Authorization":"Bearer "+os.environ["GITHUB_TOKEN"],"User-Agent":USER})
    return json.load(urllib.request.urlopen(req,timeout=30))

def stats():
    total,nrepo,stars,days=85,42,3,{}
    if os.getenv("GITHUB_TOKEN"):
        q='{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'%USER
        cal=api("graphql",{"query":q})["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        days={d["date"]:d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]}
        repos=api(f"users/{USER}/repos?per_page=100")
        total,nrepo,stars=cal["totalContributions"],len(repos),sum(r["stargazers_count"] for r in repos)
    b=T(30,40,"stats",20,CREAM,800)+T(540,40,"languages",20,CREAM,800)
    for i,(n,label,blocks) in enumerate([(total,"contributions",12),(nrepo,"repos",8),(stars,"stars",3)]):
        x=40+i*150
        for k in range(blocks): b+=R(x,235-k*13,80,10,RED,delay(i*.2+k*.07))
        b+=T(x+40,235-blocks*13,n,26,CREAM,800,'text-anchor="middle"')+T(x+40,270,label,14,DIM,400,'text-anchor="middle"')
    langs=[("JavaScript",56,RED),("Python",18,CREAM),("TypeScript",10,PINK),("HTML",8,"#b3263a"),("CSS",6,"#7a4a54"),("Other",2,"#3d252b")]
    cells=[c for _,n,c in langs for _ in range(n)]
    for k,c in enumerate(cells): b+=R(540+(k%10)*22,60+(k//10)*22,18,18,c,delay(k*.012))
    for i,(n,p,c) in enumerate(langs): b+=R(780,66+i*34,14,14,c)+T(804,78+i*34,f"{n} {p}%",15)
    save("stats",1000,295,b)
    today=date.today(); start=today-timedelta(days=(today.weekday()+1)%7+52*7)
    b=T(30,40,"contribution streak",20,CREAM,800)+T(970,40,f"{total} in the last year",16,PINK,700,'text-anchor="end"')
    for w in range(53):
        col=""
        for d in range(7):
            day=start+timedelta(w*7+d)
            if day<=today:
                c=days.get(day.isoformat(),0)
                col+=R(32+w*17.7,62+d*17.7,14,14,CREAM if c>5 else PINK if c>2 else RED if c else "#35171e")
        b+=f'<g {delay(w*.025)}>{col}</g>'
    b+=f'<rect class="mv b" x="30" y="58" width="18" height="128" fill="none" stroke="{CREAM}" stroke-width="2"><animate attributeName="x" from="30" to="951" dur="8s" repeatCount="indefinite"/></rect>'
    if not days: b+=T(30,212,"Run the workflow once to fill in your daily activity.",14,DIM)
    save("streak",1000,228,b)

def cards():
    for i,(f,name,lines,lang) in enumerate([("leetcode","LeetCode solutions",["Beginner-friendly, optimised","solutions, added regularly."],"Python"),
        ("visualizer","DS visualizer",["Data structures you can see,","built with Streamlit."],"Python"),
        ("fastapi","FastAPI CRUD API",["User management with SQLite","and Pydantic validation."],"Python"),
        ("resume","Resume Skill Matcher",["Mini ATS: upload a resume,","extract skills with NLP."],"JavaScript")]):
        b=T(24,44,name,24,RED,800)+"".join(T(24,84+k*26,l,18) for k,l in enumerate(lines))+T(24,160,"● "+lang,15,PINK)
        b+="".join(R(384+k*18,146,13,13,RED,f'class="b" style="animation-delay:{(k+i)*.2:.1f}s"') for k in range(5))
        save(f,490,182,b)

def push():
    b=T(30,42,"$ git push origin main",20,CREAM,800)+T(30,72,"Writing objects: 100%, done.",15,DIM)
    b+="".join(R(30+k*23.6,90,19,18,RED,delay(k*.08)) for k in range(40))+T(970,72,"Let's build something.",17,PINK,700,'text-anchor="end"')
    save("push",1000,130,b)

hero(); log(); stats(); cards(); push()
