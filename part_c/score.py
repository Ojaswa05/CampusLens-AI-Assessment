"""Score private universities for AI-enabled campus fit. Run: python score.py"""
import csv
# name, NIRF university score, NIRF engineering score (0 = not in the list used), AI evidence (0, 0.5, 1)
D = [
("Manipal Academy of Higher Education",69.25,52.55,0),("BITS Pilani",67.24,67.02,.5),
("Amrita Vishwa Vidyapeetham",67.05,62.46,0),("SRM Institute of Science and Technology",65.26,65.83,1),
("Saveetha Institute (SIMATS)",65.04,56.55,0),("Vellore Institute of Technology",64.64,65.25,0),
("Siksha 'O' Anusandhan",63.14,62.58,0),("KIIT",62.87,58.79,0),("Chandigarh University",61.27,60.46,.5),
("JSS Academy of Higher Education",60.00,0,0),("Amity University, Noida",59.68,58.53,1),
("Symbiosis International",59.16,56.22,0),("Thapar Institute",58.87,60.97,1),
("KL University (KLEF)",58.87,58.95,0),("Kalasalingam Academy",58.37,59.03,0),
("SASTRA",58.06,58.02,0),("Lovely Professional University",57.77,55.99,0),
("Dr. D.Y. Patil Vidyapeeth, Pune",54.90,0,0),("UPES",54.42,56.99,0),("Jamia Hamdard",54.10,0,0),
("Graphic Era University",53.92,55.26,0),("Datta Meghe Institute",53.91,0,0),("NMIMS",52.54,0,0),
("Sathyabama Institute",52.52,50.64,0),("Shiv Nadar University",52.18,0,0),
("Manipal University Jaipur",51.57,52.69,0),("Bharati Vidyapeeth",51.37,0,0),
("Sri Ramachandra Institute",51.35,0,0),("Chettinad Academy",51.06,0,0),("Jain University",50.95,48.01,0),
("Christ University",50.92,49.03,0),("Banasthali Vidyapith",50.65,50.38,0),("Shoolini University",50.16,0,0),
("Vignan's Foundation",50.06,48.27,0),("Chitkara University",49.32,47.34,0),
]
MU, ME = max(d[1] for d in D), max(d[2] for d in D)

def rank(wu, we, wa):
    rows = [(n, wu*u/MU, we*e/ME, wa*a) for n, u, e, a in D]
    return sorted(((n, round(x,1), round(y,1), round(z,1), round(x+y+z,1)) for n,x,y,z in rows),
                  key=lambda r: -r[4])

top = rank(50, 30, 20)[:25]
with open("top25.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["rank","university","academic_50","engineering_30","ai_evidence_20","total_100"])
    w.writerows([i, *r] for i, r in enumerate(top, 1))
for i, r in enumerate(top, 1):
    print(i, *r, sep=" | ")
for weights in [(60,30,10),(40,30,30),(70,30,0)]:
    print(weights, [r[0] for r in rank(*weights)[:5]])
