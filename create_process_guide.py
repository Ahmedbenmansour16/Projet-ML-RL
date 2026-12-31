from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path("/Users/macbookair/Documents/Rl Ml")
out = root / "report_output" / "mountaincar_process_guide.png"
fig = root / "results" / "figures"

W, H = 1800, 2500
bg = "#07162B"; panel = "#122A50"; panel2 = "#102441"; grid = "#173253"
white = "#F5F7FB"; muted = "#AAB8CD"; cyan = "#20D4EF"; purple = "#8B5CF6"; green = "#54D68A"; orange = "#F59E0B"

img = Image.new("RGB", (W, H), bg)
d = ImageDraw.Draw(img)
font_dir = "/System/Library/Fonts/Supplemental"
regular = f"{font_dir}/Arial.ttf"
bold = f"{font_dir}/Arial Bold.ttf"
try:
    F_TITLE = ImageFont.truetype(bold, 48); F_SUB = ImageFont.truetype(regular, 25)
    F_HEAD = ImageFont.truetype(bold, 31); F_BODY = ImageFont.truetype(regular, 24)
    F_SMALL = ImageFont.truetype(regular, 20); F_NUM = ImageFont.truetype(bold, 40)
except:
    F_TITLE = F_SUB = F_HEAD = F_BODY = F_SMALL = F_NUM = ImageFont.load_default()

for x in range(0, W, 100): d.line((x,0,x,H), fill=grid, width=1)
for y in range(0, H, 100): d.line((0,y,W,y), fill=grid, width=1)

def text(x,y,s,font=F_BODY,fill=white,anchor=None):
    d.text((x,y), s, font=font, fill=fill, anchor=anchor)

def wrap(s, width):
    words=s.split(); lines=[]; cur=""
    for w in words:
        test=(cur+" "+w).strip()
        if d.textlength(test,font=F_BODY)<=width: cur=test
        else:
            lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines

def box(x,y,w,h,num,title,body,accent=cyan,right_pad=130):
    d.rounded_rectangle((x,y,x+w,y+h), radius=18, fill=panel)
    d.ellipse((x+20,y+20,x+78,y+78), fill=accent)
    text(x+49,y+49,str(num),F_NUM,bg,"mm")
    text(x+100,y+24,title,F_HEAD,accent)
    yy=y+78
    for line in wrap(body,w-right_pad):
        text(x+100,yy,line,F_BODY,white); yy+=34

def arrow(x,y1,y2,color=cyan):
    d.line((x,y1,x,y2-18), fill=color, width=5)
    d.polygon([(x,y2),(x-11,y2-20),(x+11,y2-20)], fill=color)

text(80,55,"How the MountainCar Q-Learning project works",F_TITLE,white)
text(82,120,"A step-by-step visual guide to the code, experiments and conclusions",F_SUB,cyan)

# step 1
box(80,190,1640,230,1,"Create the environment","Gymnasium gives the agent a continuous observation: position and velocity. It can choose 3 actions: push left, coast, or push right. The reward is −1 for every step, with a 200-step episode limit.",cyan,430)
env_path=fig/"01_mountaincar_snapshot.png"
if env_path.exists():
    im=Image.open(env_path).convert("RGB"); im.thumbnail((250,150)); img.paste(im,(1400,230))
arrow(900,420,470)

# step 2
box(80,470,1640,220,2,"Discretize the continuous state","The Q-table needs a finite state space. We split position into 20 bins and velocity into 20 bins. A continuous observation becomes a discrete state such as (8, 10).",purple,450)
d.rounded_rectangle((1210,520,1635,650), radius=10, fill=panel2, outline=purple, width=2)
for i in range(11):
    d.line((1230+i*37,540,1230+i*37,630), fill=purple, width=1)
    d.line((1230,540+i*9,1600,540+i*9), fill=purple, width=1)
text(1230,625,"20 × 20 = 400 states",F_SMALL,white)
arrow(900,690,740,purple)

# step 3
box(80,740,1640,220,3,"Initialize the Q-learning agent","The table has shape (20, 20, 3), so it stores 1,200 Q-values. We start with α = 0.1, γ = 0.99 and ε = 1.0. At the beginning, the agent explores almost every action.",green,450)
d.rounded_rectangle((1230,790,1605,895), radius=12, fill=panel2)
text(1250,815,"Q-table",F_HEAD,green); text(1250,862,"20 × 20 × 3 = 1,200",F_BODY,white)
arrow(900,960,1010,green)

# step 4
box(80,1010,1640,275,4,"Run one training episode","1. Reset the environment.  2. Convert the observation to a discrete state.  3. Choose an ε-greedy action.  4. Apply it and receive reward r and next state s′.  5. Update Q(s,a).  6. Repeat until terminated or truncated.  7. Decay ε.",cyan)
# loop visual
for x,label in [(180,"reset"),(480,"choose"),(780,"step"),(1080,"update"),(1380,"decay")]:
    d.rounded_rectangle((x,1190,x+170,1245), radius=10, fill=panel2)
    text(x+85,1217,label,F_SMALL,white,"mm")
    if x<1380:
        d.line((x+170,1217,x+210,1217), fill=cyan, width=3)
arrow(900,1285,1335,cyan)

# step 5 formula
box(80,1335,1640,285,5,"Update the Q-value","The new estimate moves toward the observed reward plus the best future value. For a true terminal state, future value is not bootstrapped. A time-limit truncation is treated separately.",purple)
d.rounded_rectangle((180,1460,1620,1545), radius=12, fill=panel2)
text(900,1502,"Q(s,a) ← Q(s,a) + α [ r + γ max Q(s′,a′) − Q(s,a) ]",F_HEAD,white,"mm")
text(900,1580,"terminal: target = r   |   truncated: keep the future-value term",F_SMALL,muted,"mm")
arrow(900,1620,1670,purple)

# step 6 experiment
box(80,1670,1640,250,6,"Compare configurations fairly","We first measure a random baseline. Then we run a controlled sweep: 13 configurations × 5 seeds, with 5,000 training episodes per run. Finally, we confirm α = 0.1 versus α = 0.2 over 10,000 episodes.",orange,460)
d.rounded_rectangle((1210,1740,1600,1875), radius=10, fill=panel2)
text(1240,1765,"13 × 5 = 65 runs",F_HEAD,orange)
text(1240,1818,"+ confirmation",F_BODY,white)
arrow(900,1920,1970,orange)

# step 7 evaluation
box(80,1970,1640,260,7,"Evaluate without exploration","After training, set ε = 0 and freeze the Q-table. Run 50 evaluation episodes per model. We measure reward, number of steps, success rate and maximum position.",green,460)
comp=fig/"04_fair_comparison_alpha.png"
if comp.exists():
    im=Image.open(comp).convert("RGB"); im.thumbnail((330,170)); img.paste(im,(1310,2015))
arrow(900,2230,2280,green)

# step 8
box(80,2280,1640,160,8,"Read the result and its limits","Current project files: the baseline reaches 100% success on 50 evaluation episodes; the 20 × 20 grid reaches 95.2% in the current sweep. These conclusions apply to the tested budget, seeds and environment.",cyan)
text(80,2470,"Next improvements: more seeds, confidence intervals, Tile Coding, function approximation or DQN.",F_SUB,muted)
img.save(out)
print(out)

