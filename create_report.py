from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "report_output"; OUT.mkdir(exist_ok=True)
FIG = ROOT / "results" / "figures"; CSV = ROOT / "results" / "csv"
summary = pd.read_csv(CSV / "03_hyperparameter_evaluation_summary.csv")
runs = pd.read_csv(CSV / "03_sweep_all_runs_eval.csv")
baseline = pd.read_csv(CSV / "03_baseline_evaluation.csv")
fair = pd.read_csv(CSV / "04_fair_comparison_summary.csv")

doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(.75); sec.bottom_margin = Inches(.7)
sec.left_margin = Inches(.85); sec.right_margin = Inches(.85)
styles = doc.styles
styles["Normal"].font.name = "Times New Roman"; styles["Normal"].font.size = Pt(11)
styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
for name, size, color in [("Title",22,"12355B"),("Heading 1",16,"12355B"),("Heading 2",13,"167D9A")]:
    styles[name].font.name = "Times New Roman"; styles[name].font.size = Pt(size)
    styles[name].font.color.rgb = RGBColor.from_string(color)
    styles[name]._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill); tcPr.append(shd)

def set_cell_text(cell, text, bold=False, color=None):
    cell.text = ""; p = cell.paragraphs[0]; r = p.add_run(str(text))
    r.bold = bold; r.font.name = "Times New Roman"; r.font.size = Pt(9)
    if color: r.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

def table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = "Table Grid"
    for i, h in enumerate(headers):
        set_cell_text(t.rows[0].cells[i], h, True, "FFFFFF"); shade(t.rows[0].cells[i], "12355B")
    for ridx, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            set_cell_text(cells[i], val)
            if ridx % 2: shade(cells[i], "EAF2F8")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def add_figure(filename, caption, width=6.2):
    path = FIG / filename
    if not path.exists(): return
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(width))
    cp = doc.add_paragraph(caption); cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.runs[0].italic = True; cp.runs[0].font.size = Pt(9); cp.runs[0].font.color.rgb = RGBColor(80,80,80)

def add_body(text):
    p = doc.add_paragraph(text); p.paragraph_format.space_after = Pt(6); p.paragraph_format.line_spacing = 1.08
    return p

header = sec.header.paragraphs[0]; header.text = "MountainCar-v0 | Q-Learning tabulaire"; header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
header.runs[0].font.size = Pt(8); header.runs[0].font.color.rgb = RGBColor(100,100,100)
footer = sec.footer.paragraphs[0]; footer.text = "Rapport de projet — résultats générés à partir des notebooks"; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer.runs[0].font.size = Pt(8); footer.runs[0].font.color.rgb = RGBColor(100,100,100)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(70)
r = p.add_run("MODÉLISATION D’UN AGENT RL\nPOUR MOUNTAINCAR"); r.bold = True; r.font.size = Pt(25); r.font.color.rgb = RGBColor(18,53,91)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Q-Learning tabulaire et discrétisation de l’espace d’états"); r.font.size = Pt(15); r.font.color.rgb = RGBColor(22,125,154)
add_figure("01_mountaincar_snapshot.png", "Figure 1 — Aperçu de l’environnement MountainCar-v0.", 4.8)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("Rapport final\nProjet d’apprentissage par renforcement").font.size = Pt(12)
doc.add_page_break()

doc.add_heading("Résumé", level=1)
add_body("Ce rapport présente la conception et l’évaluation d’un agent d’apprentissage par renforcement pour MountainCar-v0. L’agent utilise un Q-Learning tabulaire : les observations continues de position et de vitesse sont discrétisées sur une grille, puis une Q-table associe une valeur à chaque paire état-action. L’évaluation de la baseline entraînée atteint %.1f %% de succès sur 50 épisodes, avec une récompense moyenne de %.2f. Les résultats restent bornés aux configurations, graines et budgets étudiés." % (baseline.success.mean()*100, baseline.total_reward.mean()))
table(["Élément","Valeur"], [["Environnement","MountainCar-v0"],["État observé","Position, vitesse"],["Actions","3 actions discrètes"],["Algorithme","Q-Learning tabulaire"],["Grille principale","20 × 20 états"],["Évaluation baseline","50 épisodes, ε = 0"]])

doc.add_heading("1. Introduction", level=1)
add_body("L’apprentissage par renforcement étudie la manière dont un agent apprend à agir dans un environnement en recevant des récompenses. Dans MountainCar, une voiture placée dans une vallée ne possède pas assez de puissance pour atteindre directement le sommet. Elle doit osciller entre les deux pentes afin d’accumuler suffisamment d’énergie.")
add_body("La stratégie utile n’est pas codée à la main. L’agent doit découvrir quand pousser à gauche, quand relâcher l’accélération et quand pousser à droite. Le projet vise à apprendre une politique qui atteint le drapeau avec le moins d’étapes possible et donc avec une récompense cumulée moins négative.")
add_body("Les objectifs sont de comprendre l’environnement, discrétiser l’espace d’états continu, implémenter le Q-Learning, comparer des hyperparamètres et évaluer la politique séparément de l’entraînement.")

doc.add_heading("2. Revue de littérature", level=1)
add_body("Le projet s’appuie principalement sur Chavali et al. (2022), qui étudient un agent Q-Learning pour Mountain Car avec discrétisation tabulaire. L’article fournit le cadre de référence : même environnement, même famille d’algorithme et conversion d’un état continu en indices discrets.")
add_body("Il ne s’agit pas d’une reproduction numérique exacte : les graines, versions logicielles et détails expérimentaux de l’article original ne sont pas tous disponibles. Le projet propose une validation indépendante avec plusieurs graines, une évaluation séparée et une distinction entre terminaison naturelle et troncature temporelle.")
add_body("Les travaux connexes motivent les perspectives : SARSA et Expected SARSA, Tile Coding, fonctions d’approximation et Deep Q-Networks pour traiter des espaces d’états plus grands.")

doc.add_heading("3. Description de l’environnement", level=1)
add_body("MountainCar-v0 est un environnement de contrôle classique de Gymnasium. L’observation est un vecteur continu à deux dimensions : position et vitesse. Les trois actions sont pousser à gauche, ne rien faire et pousser à droite. La récompense vaut −1 par étape jusqu’à la fin de l’épisode.")
table(["Propriété","Spécification"], [["Espace d’observation","Box(2,) continu"],["Position","[-1,2 ; 0,6]"],["Vitesse","[-0,07 ; 0,07]"],["Espace d’action","Discrete(3)"],["Récompense","−1 par étape"],["Limite","200 étapes par épisode"],["Succès","Épisode terminé après atteinte du but"]])
add_figure("01_random_baseline.png", "Figure 2 — Comportement de la politique aléatoire utilisée comme référence.", 6.1)

doc.add_heading("4. Méthodologie", level=1)
doc.add_heading("4.1 Discrétisation de l’état", level=2)
add_body("Le Q-Learning tabulaire nécessite un nombre fini d’états. Chaque dimension est découpée en intervalles réguliers. Une grille 20 × 20 produit 400 cellules représentant les couples position-vitesse. Avec trois actions, la Q-table contient 1 200 valeurs.")
doc.add_heading("4.2 Mise à jour Q-Learning", level=2)
add_body("L’agent utilise une politique ε-greedy. Avec la probabilité ε, il explore une action aléatoire ; sinon, il choisit l’action de plus grande valeur Q. La mise à jour utilisée est :")
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Q(s,a) ← Q(s,a) + α [ r + γ maxₐ′ Q(s′,a′) − Q(s,a) ]"); r.bold = True; r.font.size = Pt(13)
add_body("Pour un état terminal, la valeur future n’est pas ajoutée. Pour une troncature par limite de temps, l’implémentation conserve le bootstrap sur l’état suivant, conformément à la distinction Gymnasium entre terminal et truncated.")
add_figure("04_q_table_policy_heatmap.png", "Figure 3 — Politique gloutonne argmax Q(s,a) après apprentissage.", 5.9)

doc.add_heading("5. Implémentation", level=1)
add_body("L’implémentation est organisée en modules Python. environment encapsule Gymnasium et la baseline aléatoire. discretization convertit l’observation en indices. q_learning contient la Q-table et la mise à jour. training et evaluation gèrent les interactions avec l’environnement. experiments lance les sweeps et produit les CSV et figures.")
table(["Composant","Responsabilité"], [["environment.py","Création de MountainCar-v0 et baseline"],["discretization.py","Observation continue vers indices discrets"],["q_learning.py","Q-table, politique ε-greedy, mise à jour"],["training.py","Entraînement épisode par épisode"],["evaluation.py","Évaluation sans exploration"],["experiments.py","Sweep, comparaison et résultats"],["visualization.py","Courbes et heatmaps"]])
add_body("Les outils utilisés sont Python, NumPy, Pandas, Matplotlib et Gymnasium. Les notebooks sont exécutés dans l’ordre exploration, implémentation, expériences et analyse.")
add_figure("03_baseline_epsilon_decay.png", "Figure 4 — Décroissance de ε pendant l’entraînement.", 5.9)

doc.add_heading("6. Expériences", level=1)
add_body("La baseline aléatoire mesure le point de départ. L’agent appris utilise α = 0,1, γ = 0,99, ε initial = 1, ε minimal = 0,01 et une décroissance de 0,995. L’évaluation utilise ε = 0 et une Q-table figée.")
add_body("Les résultats actuellement disponibles contiennent 13 configurations et 65 exécutions, chacune évaluée sur 50 épisodes. Les familles étudiées sont la discrétisation, α, γ et la décroissance de ε. Une comparaison contrôlée à 10 000 épisodes oppose aussi α = 0,1 et α = 0,2 sur cinq graines.")
table(["Famille","Valeurs testées"], [["Discrétisation","10×10, 20×20, 30×30, 40×40"],["α","0,1 ; 0,2"],["γ","0,90 ; 0,95 ; 0,99 ; 0,995"],["Décroissance ε","0,990 ; 0,995 ; 0,999"],["Évaluation","50 épisodes, ε = 0"]])
add_figure("03_baseline_cumulative_reward.png", "Figure 5 — Récompense cumulée par épisode pendant l’entraînement.", 6.1)

doc.add_heading("7. Résultats et discussion", level=1)
add_body("La baseline entraînée obtient une récompense moyenne de %.2f avec un écart-type de %.2f et un taux de succès de %.1f %% sur les 50 épisodes. La politique aléatoire reste à −200 lorsque la limite de 200 étapes est atteinte sans succès." % (baseline.total_reward.mean(), baseline.total_reward.std(), baseline.success.mean()*100))
top = summary.sort_values("success_rate_pct", ascending=False).head(6)
table(["Configuration","Récompense moyenne","Succès"], [[row.label, "%.2f" % row.mean_reward, "%.1f %%" % row.success_rate_pct] for row in top.itertuples()])
add_figure("03_compare_discretization.png", "Figure 6 — Influence de la résolution de la grille.", 6.1)
add_figure("03_compare_learning_rate.png", "Figure 7 — Influence du taux d’apprentissage α.", 6.1)
add_figure("03_compare_discount_factor.png", "Figure 8 — Influence du facteur d’actualisation γ.", 6.1)
add_figure("03_compare_epsilon_decay.png", "Figure 9 — Influence de la décroissance de ε.", 6.1)
add_body("Dans le sweep disponible, la grille 20 × 20 atteint 95,2 % de succès moyen, contre 65,2 % pour 10 × 10 et 23,6 % pour 40 × 40. La grille fine demande davantage d’échantillons. La configuration γ = 0,995 atteint 93,2 % de succès et ε_decay = 0,999 atteint 99,6 % dans ce sweep, mais ces résultats restent limités aux budgets et graines testés.")
a01 = fair.loc[fair.alpha==0.1, 'mean_reward'].iloc[0]; a02 = fair.loc[fair.alpha==0.2, 'mean_reward'].iloc[0]
add_body("La confirmation à 10 000 épisodes donne 100 %% de succès moyen pour les deux valeurs de α. La récompense moyenne est %.3f pour α = 0,1 et %.3f pour α = 0,2 ; la récompense et le nombre moyen d’étapes favorisent donc α = 0,1 dans cette confirmation." % (a01, a02))
add_figure("04_fair_comparison_alpha.png", "Figure 10 — Comparaison contrôlée de α sur 10 000 épisodes.", 5.8)
add_figure("03_evaluation_comparison.png", "Figure 11 — Comparaison de la politique aléatoire et de l’agent appris.", 5.8)

doc.add_heading("8. Conclusion", level=1)
add_body("Le projet montre qu’un Q-Learning tabulaire peut apprendre une politique efficace dans MountainCar-v0 lorsque l’espace continu est discrétisé correctement. La grille 20 × 20 offre un compromis pratique entre précision et nombre de cellules. L’évaluation séparée confirme que l’agent atteint le but de manière fiable dans les configurations testées.")
add_body("Les limites sont la perte de précision liée à la discrétisation uniforme, la croissance de la table avec la dimension de l’état, la variance entre graines et l’absence d’étude systématique des interactions entre hyperparamètres. Les résultats ne démontrent pas une optimalité universelle.")
add_body("Les améliorations possibles sont Tile Coding, les fonctions d’approximation, SARSA ou Expected SARSA, ainsi qu’un DQN avec réseau cible et experience replay. Une étude future devrait augmenter le nombre de graines et rapporter des intervalles de confiance.")

doc.add_heading("9. Références", level=1)
refs = [
"Chavali, S., Kandavalli, S., Sugash, S. and Amudha, J. (2022). Modelling a Reinforcement Learning Agent for Mountain Car Problem Using Q-Learning With Tabular Discretization. IEEE MysuruCon. DOI: 10.1109/MysuruCon55714.2022.9972352.",
"Gymnasium documentation. MountainCar-v0. https://gymnasium.farama.org/environments/classic_control/mountain_car/",
"Watkins, C. J. C. H. and Dayan, P. (1992). Q-learning. Machine Learning, 8, 279–292.",
"Sutton, R. S. and Barto, A. G. (2018). Reinforcement Learning: An Introduction, 2nd edition. MIT Press.",
"Résultats expérimentaux du projet : fichiers CSV et figures générés dans results/csv et results/figures."
]
for ref in refs: doc.add_paragraph(ref, style="List Number")
doc.add_heading("Annexe — reproductibilité", level=1)
add_body("Depuis la racine du projet, installer les dépendances dans le même interpréteur que Jupyter, puis exécuter les notebooks 01, 02, 03 et 04. Le notebook 03 génère les résultats du sweep et le notebook 04 génère ou charge les résultats de confirmation.")
path = OUT / "Rapport_MountainCar_Q_Learning.docx"; doc.save(path); print(path)

