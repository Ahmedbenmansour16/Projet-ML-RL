import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const root = "/Users/macbookair/Documents/Rl Ml";
const buildDir = path.join(root, ".pptx_build");
const outDir = path.join(root, "presentation_output");
await fs.mkdir(buildDir, { recursive: true });
await fs.mkdir(outDir, { recursive: true });

const W = 1280, H = 720;
const C = { bg:"#07162B", panel:"#122A50", panel2:"#102441", grid:"#173253", white:"#F5F7FB", muted:"#AAB8CD", cyan:"#20D4EF", purple:"#8B5CF6", green:"#54D68A", red:"#F87171" };
const FIG = path.join(root, "results", "figures");
const imageBytes = {};
for (const filename of ["01_mountaincar_snapshot.png", "01_random_baseline.png", "03_evaluation_comparison.png", "03_baseline_epsilon_decay.png", "03_baseline_cumulative_reward.png", "03_compare_discretization.png", "03_compare_learning_rate.png", "03_compare_discount_factor.png", "03_compare_epsilon_decay.png", "04_fair_comparison_alpha.png", "04_q_table_policy_heatmap.png"]) {
  const buf = await fs.readFile(path.join(FIG, filename));
  imageBytes[filename] = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);
}

const deck = Presentation.create({ slideSize: { width: W, height: H } });

function shape(slide, geometry, left, top, width, height, fill="none", lineFill="none", radius=0) {
  const s = slide.shapes.add({
    geometry,
    position: { left, top, width, height },
    fill,
    line: { style: "solid", fill: lineFill, width: lineFill === "none" ? 0 : 1 },
  });
  if (radius) s.borderRadius = radius;
  return s;
}
function text(slide, value, left, top, width, height, size=18, color=C.white, bold=false, align="left", italic=false) {
  const s = slide.shapes.add({
    name: "text",
    geometry: "textbox",
    position: { left, top, width, height },
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  s.text = value;
  s.text.insets = 0;
  s.text.style = { typeface: "Arial", fontSize: size + "pt", color, bold, italic, alignment: align, verticalAlignment: "middle", wrap: "square" };
  return s;
}
function line(slide, x1, y1, x2, y2, color=C.grid, width=1) {
  return shape(slide, "line", x1, y1, x2-x1, y2-y1, "none", color);
}
function grid(slide) {
  slide.background.fill = C.bg;
  for (let x=0; x<=W; x+=100) line(slide,x,0,x,H,C.grid,1);
  for (let y=0; y<=H; y+=90) line(slide,0,y,W,y,C.grid,1);
}
function footer(slide, n) {
  text(slide, "Soutenance · MountainCar-v0 · Q-Learning tabulaire", 74, 681, 560, 20, 9, C.muted);
  text(slide, String(n).padStart(2,"0") + " / 14", 1150, 681, 60, 20, 9, C.muted, false, "right");
}
function title(slide, kicker, headline, subtitle="") {
  text(slide, kicker.toUpperCase(), 74, 36, 440, 22, 11, C.cyan, true);
  text(slide, headline, 74, 70, 1130, 58, 27, C.white, true);
  if (subtitle) text(slide, subtitle, 74, 132, 1130, 30, 14, C.muted);
}
function card(slide, left, top, width, height, heading, body, accent=C.cyan) {
  shape(slide, "rect", left, top, width, height, C.panel, "none", 14);
  text(slide, heading, left+22, top+18, width-44, 24, 13, accent, true);
  text(slide, body, left+22, top+52, width-44, height-66, 14, C.white);
}
function image(slide, filename, left, top, width, height, alt) {
  slide.images.add({ blob: imageBytes[filename], contentType: "image/png", alt, fit: "contain", position: { left, top, width, height } });
}
function source(slide, s) { text(slide, "Source : " + s, 74, 650, 1120, 16, 8, C.muted, false, "left", true); }

// 1 Cover
{
  const s = deck.slides.add(); grid(s);
  text(s, "SOUTENANCE ORALE · APPRENTISSAGE PAR RENFORCEMENT", 74, 54, 1000, 25, 12, C.cyan, true);
  text(s, "Modélisation d’un agent\npour MountainCar", 74, 116, 820, 150, 38, C.white, true);
  text(s, "Q-Learning tabulaire et discrétisation de l’espace d’états", 76, 300, 820, 35, 18, C.cyan);
  shape(s, "rect", 74, 548, 1130, 82, C.panel, "none", 12);
  text(s, "Projet de groupe", 98, 563, 180, 20, 10, C.muted, true);
  text(s, "Mouhamed Dhia Mouha  ·  Ahmed Benmansour  ·  Khaled Mouhamed", 98, 589, 850, 22, 15, C.white);
  image(s, "01_mountaincar_snapshot.png", 885, 115, 300, 220, "MountainCar environment");
}

// 2 Agenda
{
  const s = deck.slides.add(); grid(s); title(s, "01 · PLAN", "Une progression du problème vers les résultats");
  const items = [["01","Problème et objectifs"],["02","Article scientifique"],["03","Environnement"],["04","Méthodologie"],["05","Implémentation"],["06","Expériences et résultats"],["07","Discussion et conclusion"]];
  items.forEach((it,i)=> {
    const x = 88 + (i%2)*560, y = 205 + Math.floor(i/2)*92;
    shape(s,"rect",x,y,500,66,C.panel,"none",12);
    text(s,it[0],x+20,y+16,45,30,19,i===5?C.purple:C.cyan,true);
    text(s,it[1],x+82,y+18,385,26,16,C.white,true);
  });
  footer(s,1);
}

// 3 Problem
{
  const s = deck.slides.add(); grid(s); title(s, "02 · PROBLÉMATIQUE ET OBJECTIFS", "La voiture doit apprendre à accumuler de l’élan");
  card(s,74,210,540,260,"Problème","Le moteur seul ne suffit pas pour atteindre le sommet.\n\nLa voiture doit osciller entre les deux versants afin d’accumuler de l’énergie.",C.cyan);
  card(s,650,210,540,260,"Objectifs","Apprendre cette stratégie sans règle codée à la main.\n\nAtteindre le drapeau en limitant le nombre d’étapes et la pénalité cumulée.",C.purple);
  shape(s,"rect",74,520,1116,62,C.panel2,"none",10);
  text(s,"Récompense : −1 par étape · limite : 200 étapes par épisode",100,538,1050,24,16,C.white,true,"center");
  footer(s,2);
}

// 4 Environment
{
  const s = deck.slides.add(); grid(s); title(s, "03 · ENVIRONNEMENT", "Position et vitesse en entrée, trois actions en sortie");
  image(s,"01_mountaincar_snapshot.png",74,205,500,350,"MountainCar-v0");
  card(s,630,190,560,105,"État observé","Position et vitesse continues : position ∈ [−1,2 ; 0,6], vitesse ∈ [−0,07 ; 0,07].",C.cyan);
  card(s,630,315,560,95,"Actions","0 : gauche    1 : ne rien faire    2 : droite",C.purple);
  card(s,630,430,560,95,"Fin d’épisode","But atteint ou limite de 200 étapes. L’évaluation distingue terminal et truncated.",C.green);
  source(s,"sortie de get_env_metadata et capture réelle de MountainCar-v0");
  footer(s,3);
}

// 5 Article
{
  const s = deck.slides.add(); grid(s); title(s, "04 · RÉFÉRENCE SCIENTIFIQUE", "L’article fournit le cadre, pas une reproduction exacte");
  card(s,74,210,520,260,"Référence","Chavali et al. (2022)\n\nModelling a Reinforcement Learning Agent for Mountain Car Problem Using Q-Learning With Tabular Discretization\n\nIEEE MysuruCon · DOI 10.1109/MysuruCon55714.2022.9972352",C.cyan);
  card(s,650,210,540,120,"Ce que nous reprenons","MountainCar-v0, Q-Learning tabulaire et discrétisation de l’espace d’états.",C.green);
  card(s,650,360,540,120,"Ce que nous ajoutons","Évaluation séparée, plusieurs seeds et distinction entre terminaison et troncature.",C.purple);
  footer(s,4);
}

// 6 Method
{
  const s = deck.slides.add(); grid(s); title(s, "05 · MÉTHODOLOGIE", "Q-Learning : apprendre la valeur de chaque action");
  const steps=[["Observer","état s"],["Choisir","action ε-greedy"],["Recevoir","récompense r et état s′"],["Mettre à jour","Q(s,a)"]];
  steps.forEach((it,i)=>{const x=74+i*292; shape(s,"rect",x,215,240,68,C.panel,"none",12); text(s,it[0],x+20,227,200,20,14,C.white,true,"center"); text(s,it[1],x+20,252,200,18,11,C.muted,false,"center"); if(i<3){line(s,x+240,249,x+282,249,C.cyan,2);}});
  shape(s,"rect",74,335,1116,82,C.panel2,"none",12);
  text(s,"Q(s,a) ← Q(s,a) + α [ r + γ maxₐ′ Q(s′,a′) − Q(s,a) ]",100,360,1060,30,20,C.white,true,"center");
  card(s,74,460,340,110,"α · apprentissage","Poids donné à la nouvelle information.\nValeurs : 0,1 et 0,2.",C.cyan);
  card(s,454,460,340,110,"γ · futur","Importance des récompenses futures.\nValeurs : 0,90 à 0,995.",C.purple);
  card(s,834,460,356,110,"ε · exploration","Action aléatoire, puis décroissance.\nValeurs : 0,990 à 0,999.",C.green);
  footer(s,5);
}

// 7 Discretization
{
  const s = deck.slides.add(); grid(s); title(s, "06 · DISCRÉTISATION", "400 états discrets donnent 1 200 valeurs Q");
  shape(s,"rect",90,205,420,320,C.panel,"none",12);
  for(let i=0;i<=10;i++){line(s,120+i*34,240,120+i*34,520,C.cyan,0.7); line(s,120,240+i*28,460,240+i*28,C.cyan,0.7);}
  text(s,"Vitesse : 20 intervalles",128,215,320,22,12,C.muted,true,"center");
  text(s,"Position : 20 intervalles",128,530,320,22,12,C.muted,true,"center");
  text(s,"20 × 20 × 3",620,255,450,70,42,C.cyan,true);
  text(s,"400 états × 3 actions",624,340,430,28,17,C.muted);
  text(s,"1 200",620,405,300,70,42,C.purple,true);
  text(s,"valeurs Q à estimer",624,486,400,28,17,C.muted);
  footer(s,6);
}

// 8 Implementation
{
  const s = deck.slides.add(); grid(s); title(s, "07 · IMPLÉMENTATION", "Une architecture modulaire, vérifiable et reproductible");
  const mods=[["environment.py","Gymnasium + baseline"],["discretization.py","Observation → indices"],["q_learning.py","Q-table + mise à jour"],["training.py","Boucle d’entraînement"],["evaluation.py","ε = 0, table figée"],["experiments.py","Sweep + confirmation"],["visualization.py","Figures et heatmaps"]];
  mods.forEach((m,i)=>{const x=74+(i%4)*292,y=200+Math.floor(i/4)*120; card(s,x,y,250,86,m[0],m[1],i<4?C.cyan:C.purple);});
  shape(s,"rect",74,500,1116,70,C.panel2,"none",12);
  text(s,"Contrôle réel : imports fonctionnels · Q-table (20, 20, 3) · captures et CSV générés par les notebooks",98,521,1070,28,15,C.white,true,"center");
  footer(s,7);
}

// 9 Protocol
{
  const s = deck.slides.add(); grid(s); title(s, "08 · PROTOCOLE EXPÉRIMENTAL", "Baseline, sweep et confirmation utilisent une évaluation séparée");
  card(s,74,210,340,245,"Baseline aléatoire","50 épisodes\n−200 en moyenne\n0 % de succès\n\nPoint de départ.",C.cyan);
  card(s,470,210,340,245,"Sweep","13 configurations\n65 runs\n5 seeds\n5 000 épisodes par run",C.purple);
  card(s,866,210,324,245,"Confirmation","α = 0,1 vs 0,2\n10 000 épisodes\n5 seeds\n50 épisodes d’évaluation",C.green);
  shape(s,"rect",74,510,1116,60,C.panel2,"none",10);
  text(s,"Évaluation : ε = 0 · Q-table figée · aucune mise à jour",98,529,1070,22,16,C.white,true,"center");
  source(s,"CSV du projet, seeds 42, 101, 202, 303, 404");
  footer(s,8);
}

// 10 Baseline
{
  const s = deck.slides.add(); grid(s); title(s, "09 · RÉSULTAT DE BASE", "L’agent appris réduit la pénalité et atteint le but");
  shape(s,"rect",74,195,500,150,C.panel,"none",12);
  text(s,"−200",100,220,170,56,38,C.purple,true); text(s,"Politique aléatoire\n0 % de succès · 200 étapes",280,225,250,52,14,C.white);
  shape(s,"rect",74,375,500,150,C.panel,"none",12);
  text(s,"−136,28",100,400,190,56,33,C.cyan,true); text(s,"Q-Learning · α = 0,1\n100 % de succès · 136,28 étapes",310,405,235,52,14,C.white);
  image(s,"03_evaluation_comparison.png",630,195,560,330,"Random versus Q-learning evaluation");
  source(s,"50 épisodes d’évaluation, ε = 0");
  footer(s,9);
}

// 11 Hyperparameters
{
  const s = deck.slides.add(); grid(s); title(s, "10 · COMPARAISON DES HYPERPARAMÈTRES", "La grille 20 × 20 est le meilleur compromis du sweep");
  card(s,74,190,520,160,"Discrétisation","10×10 : 65,2 %\n20×20 : 95,2 %\n30×30 : 76,8 %\n40×40 : 23,6 %",C.cyan);
  card(s,650,190,520,160,"Taux d’apprentissage α","α = 0,1 : 95,2 %\nα = 0,2 : 56,4 %\n\nLe résultat dépend du budget et des seeds.",C.purple);
  card(s,74,390,520,160,"Facteur d’actualisation γ","0,90 : 83,2 %\n0,95 : 72,4 %\n0,99 : 95,2 %\n0,995 : 93,2 %",C.green);
  card(s,650,390,520,160,"Décroissance de ε","0,990 : 91,2 %\n0,995 : 95,2 %\n0,999 : 99,6 %\n\nConfigurations testées seulement.",C.cyan);
  source(s,"Moyennes d’évaluation sur 50 épisodes par run");
  footer(s,10);
}

// 12 Confirmation
{
  const s = deck.slides.add(); grid(s); title(s, "11 · CONFIRMATION CONTRÔLÉE", "À 10 000 épisodes, α = 0,1 garde un léger avantage de récompense");
  image(s,"04_fair_comparison_alpha.png",74,205,520,300,"Alpha confirmation chart");
  shape(s,"rect",650,205,540,300,C.panel,"none",12);
  text(s,"Indicateur",678,230,180,22,13,C.cyan,true); text(s,"α = 0,1",910,230,110,22,13,C.cyan,true,"right"); text(s,"α = 0,2",1060,230,110,22,13,C.cyan,true,"right");
  line(s,675,260,1160,260,C.grid,1);
  const rows=[["Récompense moyenne","−146,332","−149,412"],["Succès moyen","100 %","100 %"],["Épisodes entraînement","10 000","10 000"],["Seeds","5","5"]];
  rows.forEach((r,i)=>{const y=280+i*48;text(s,r[0],678,y,210,22,13,C.white);text(s,r[1],900,y,120,22,13,C.white,false,"right");text(s,r[2],1050,y,120,22,13,C.white,false,"right");});
  shape(s,"rect",74,550,1116,52,C.panel2,"none",10);
  text(s,"Conclusion : les deux configurations réussissent, mais α = 0,1 utilise moins d’étapes en moyenne.",96,565,1070,22,15,C.white,true,"center");
  source(s,"Confirmation contrôlée : 5 seeds × 50 épisodes d’évaluation");
  footer(s,11);
}

// 13 Discussion
{
  const s = deck.slides.add(); grid(s); title(s, "12 · DISCUSSION", "Les conclusions dépendent du budget d’entraînement");
  card(s,74,205,520,300,"Faits observés","La grille 20 × 20 domine dans le sweep présent.\n\nε_decay = 0,999 atteint 99,6 % de succès moyen.\n\nÀ 10 000 épisodes, α = 0,1 et α = 0,2 réussissent tous les épisodes évalués.",C.cyan);
  card(s,650,205,540,300,"Interprétation prudente","Un budget plus long peut modifier le classement des hyperparamètres.\n\nLes résultats ne prouvent pas une optimalité universelle.\n\nDavantage de seeds et des intervalles de confiance renforceraient la conclusion.",C.purple);
  shape(s,"rect",74,550,1116,52,C.panel2,"none",10);
  text(s,"Une seule variable varie à la fois : les interactions entre paramètres restent non mesurées.",96,565,1070,22,15,C.white,true,"center");
  footer(s,12);
}

// 14 Limits
{
  const s = deck.slides.add(); grid(s); title(s, "13 · LIMITES ET PERSPECTIVES", "La table tabulaire atteint ses limites quand l’état grandit");
  image(s,"04_q_table_policy_heatmap.png",74,190,520,330,"Learned policy heatmap");
  card(s,650,190,540,100,"Discrétisation uniforme","Précision limitée lorsque la fonction de valeur varie vite.",C.cyan);
  card(s,650,315,540,100,"Malédiction de la dimension","Le nombre de cellules augmente rapidement avec chaque dimension.",C.purple);
  card(s,650,440,540,100,"Pistes","Tile Coding · approximation de fonction · DQN",C.green);
  source(s,"Heatmap de politique générée à partir de la Q-table apprise");
  footer(s,13);
}

// 15 Conclusion
{
  const s = deck.slides.add(); grid(s); title(s, "14 · CONCLUSION", "Un agent efficace dans les configurations testées");
  shape(s,"rect",74,190,710,330,C.panel,"none",14);
  text(s,"1",100,220,40,34,24,C.cyan,true); text(s,"La discrétisation 20 × 20 offre un bon compromis.",150,225,590,28,16,C.white);
  text(s,"2",100,300,40,34,24,C.purple,true); text(s,"L’évaluation séparée atteint 100 % de succès sur 50 épisodes pour la baseline actuelle.",150,305,590,54,16,C.white);
  text(s,"3",100,410,40,34,24,C.green,true); text(s,"Les limites motivent Tile Coding, l’approximation de fonction et le DQN.",150,415,590,54,16,C.white);
  shape(s,"rect",830,190,360,330,C.panel2,"none",14);
  text(s,"Références",860,225,280,28,15,C.cyan,true);
  text(s,"Chavali et al. (2022)\nIEEE MysuruCon\nDOI 10.1109/MysuruCon55714.2022.9972352\n\nGymnasium\nMountainCar-v0\n\ngymnasium.farama.org",860,275,290,190,13,C.white);
  source(s,"Résultats et figures du projet, version actuelle des CSV");
  footer(s,14);
}

for (const [i, slide] of deck.slides.items.entries()) {
  const png = await deck.export({ slide, format: "png", scale: 1 });
  await fs.writeFile(path.join(buildDir, "slide-" + String(i+1).padStart(2,"0") + ".png"), new Uint8Array(await png.arrayBuffer()));
}
const pptx = await PresentationFile.exportPptx(deck);
const draft = path.join(buildDir, "MountainCar_Soutenance_Amelioree_draft.pptx");
await pptx.save(draft);
console.log(draft);

