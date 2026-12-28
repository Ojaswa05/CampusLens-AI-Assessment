# Part C: 25 private universities ranked for AI-enabled campus fit
"Private" includes private deemed-to-be universities. Data gathered 28 December 2026.

| Feature | Points | Why | How scored |
|---|---|---|---|
| Academic strength | 50 | Teaching, research, graduate outcomes, outreach and perception | NIRF 2025 University score / best in pool x 50 |
| Engineering depth | 30 | Technical base needed to build and run AI systems | NIRF Engineering score / best in pool x 30 |
| Public AI infrastructure | 20 | Direct sign of AI readiness | 1 = dedicated GPU compute, 0.5 = announced AI lab or campus, 0 = none found |

## Sources
- NIRF scores, copied from a third-party table that labels them 2026. The university figures checked (Manipal, Amrita)
  match the official 2025 page: https://distanceeducationschool.com/blog/nirf-ranking-list-top-universities/
- Official: https://www.nirfindia.org/Rankings/2025/UniversityRanking.html
- SRM DGX A100: https://www.srmist.edu.in/lab/centre-for-ai/
- Thapar DGX data centre: https://gulfnews.com/business/corporate-news/thapar-institute-unveils-state-of-the-art-ai-data-center-with-nvidia-dgx-systems-1.1731930005528
- Amity DGX A100 and Chandigarh IndiaAI Data Lab: https://www.universityworldnews.com/post.php?story=2026061212120630
- BITS AI+ campus: https://educationmatters.in/2025/07/bits-pilani-charts-a-bold-new-vision-for-a-future-ready-digital-nation/

## Limitations
- AI evidence came from a few searches, not a check of every university. 0 means "not found", not "none".
- Engineering scores are not checked against the official page. Manipal uses Manipal Institute of Technology.
  A university with no score in the list used gets 0.
- The pool is limited to universities in the NIRF university top 100.
- Weights are a judgement. `score.py` prints the top five under three other weightings.

## Why these five are at the top
1. **SRM (96.6):** near the top on both academic and engineering scores, and its Centre for AI lists an NVIDIA DGX A100.
2. **Thapar (89.8):** lower academic score than several below it, but it has a dedicated NVIDIA DGX data centre.
3. **Amity, Noida (89.3):** solid on both scores, with NVIDIA DGX A100 systems in its AI centre.
4. **BITS Pilani (88.5):** best engineering score and second-best academic score; half AI points for an announced AI+ campus.
5. **Chandigarh University (81.3):** good scores, plus half AI points for an IndiaAI Data Lab with Intel.

The AI feature drives much of this. Without it (70/30/0), the top five are BITS, Amrita, SRM, VIT and Manipal.
Only SRM is in the top five under every weighting tested.

## Top 25
| Rank | University | Academic /50 | Engineering /30 | AI /20 | Total |
|---|---|---|---|---|---|
| 1 | SRM Institute of Science and Technology | 47.1 | 29.5 | 20 | 96.6 |
| 2 | Thapar Institute | 42.5 | 27.3 | 20 | 89.8 |
| 3 | Amity University, Noida | 43.1 | 26.2 | 20 | 89.3 |
| 4 | BITS Pilani | 48.5 | 30.0 | 10.0 | 88.5 |
| 5 | Chandigarh University | 44.2 | 27.1 | 10.0 | 81.3 |
| 6 | Amrita Vishwa Vidyapeetham | 48.4 | 28.0 | 0 | 76.4 |
| 7 | Vellore Institute of Technology | 46.7 | 29.2 | 0 | 75.9 |
| 8 | Siksha 'O' Anusandhan | 45.6 | 28.0 | 0 | 73.6 |
| 9 | Manipal Academy of Higher Education | 50.0 | 23.5 | 0 | 73.5 |
| 10 | Saveetha Institute (SIMATS) | 47.0 | 25.3 | 0 | 72.3 |
| 11 | KIIT | 45.4 | 26.3 | 0 | 71.7 |
| 12 | KL University (KLEF) | 42.5 | 26.4 | 0 | 68.9 |
| 13 | Kalasalingam Academy | 42.1 | 26.4 | 0 | 68.6 |
| 14 | Symbiosis International | 42.7 | 25.2 | 0 | 67.9 |
| 15 | SASTRA | 41.9 | 26.0 | 0 | 67.9 |
| 16 | Lovely Professional University | 41.7 | 25.1 | 0 | 66.8 |
| 17 | UPES | 39.3 | 25.5 | 0 | 64.8 |
| 18 | Graphic Era University | 38.9 | 24.7 | 0 | 63.7 |
| 19 | Manipal University Jaipur | 37.2 | 23.6 | 0 | 60.8 |
| 20 | Sathyabama Institute | 37.9 | 22.7 | 0 | 60.6 |
| 21 | Banasthali Vidyapith | 36.6 | 22.6 | 0 | 59.1 |
| 22 | Christ University | 36.8 | 21.9 | 0 | 58.7 |
| 23 | Jain University | 36.8 | 21.5 | 0 | 58.3 |
| 24 | Vignan's Foundation | 36.1 | 21.6 | 0 | 57.8 |
| 25 | Chitkara University | 35.6 | 21.2 | 0 | 56.8 |
