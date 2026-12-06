"""Structured knowledge catalog for all 18 supported sports in Sportify AI."""

from __future__ import annotations

from typing import Any

FEATURED_QUESTIONS: list[dict[str, str]] = [
    {
        "text": "Who is the greatest cricket player?",
        "sport": "cricket",
        "language": "en",
    },
    {
        "text": "Explain football rules.",
        "sport": "football",
        "language": "en",
    },
    {
        "text": "Tell me about the Olympics.",
        "sport": "olympics",
        "language": "en",
    },
    {
        "text": "What is the history of kabaddi?",
        "sport": "kabaddi",
        "language": "en",
    },
    {
        "text": "Who has won the most Grand Slam titles?",
        "sport": "tennis",
        "language": "en",
    },
    {
        "text": "Explain Formula 1 racing.",
        "sport": "formula1",
        "language": "en",
    },
]

KANNADA_QUICK_QUESTIONS: list[dict[str, str]] = [
    {
        "text": "ಕ್ರಿಕೆಟ್ ಆಟದ ಪ್ರಮುಖ ನಿಯಮಗಳನ್ನು ವಿವರಿಸಿ.",
        "sport": "cricket",
        "language": "kn",
    },
    {
        "text": "ಕಬಡ್ಡಿ ಆಟದ ಇತಿಹಾಸ ಮತ್ತು ನಿಯಮಗಳೇನು?",
        "sport": "kabaddi",
        "language": "kn",
    },
    {
        "text": "ಒಲಿಂಪಿಕ್ಸ್ ಕ್ರೀಡಾಕೂಟದ ಮಹತ್ವವೇನು?",
        "sport": "olympics",
        "language": "kn",
    },
    {
        "text": "ಚೆಸ್‌ನಲ್ಲಿ ಗ್ರ್ಯಾಂಡ್‌ಮಾಸ್ಟರ್ ಆಗುವುದು ಹೇಗೆ?",
        "sport": "chess",
        "language": "kn",
    },
]


SPORTS_CATALOG: list[dict[str, Any]] = [
    {
        "id": "cricket",
        "name": "Cricket",
        "kannada_name": "ಕ್ರಿಕೆಟ್",
        "group": "Team Sports",
        "accent": "#00d4ff",
        "tagline": "Bat-and-ball strategy across Tests, ODIs, and T20s.",
        "governing_body": "International Cricket Council (ICC)",
        "origin": "16th-century England; modern global powerhouse across South Asia, Oceania, UK, and beyond",
        "live_supported": True,
        "overview": (
            "Played between two teams of 11 players on an oval field with a 22-yard pitch, "
            "cricket spans five-day Test matches, 50-over ODIs, and high-octane 20-over T20s."
        ),
        "rules_summary": [
            "Each innings consists of overs (6 legal deliveries per over) bowled at the striker.",
            "Teams score runs by running between the wickets or hitting boundaries (4 runs) and sixes (6 runs).",
            "A team's innings ends when 10 wickets fall, overs are exhausted, or the batting side declares in Test cricket.",
            "Key formats: Test (unlimited overs up to 5 days), ODI (50 overs per side), T20 (20 overs per side).",
        ],
        "famous_players": [
            {"name": "Sir Donald Bradman", "country": "Australia", "highlight": "99.94 Test batting average — highest in cricket history"},
            {"name": "Sachin Tendulkar", "country": "India", "highlight": "100 international centuries and 34,357 international runs"},
            {"name": "Virat Kohli", "country": "India", "highlight": "50+ ODI centuries and modern chase-master across formats"},
            {"name": "Muttiah Muralitharan", "country": "Sri Lanka", "highlight": "800 Test wickets and 534 ODI wickets"},
            {"name": "Ellyse Perry", "country": "Australia", "highlight": "Multi-World Cup winner and premier women's all-rounder"},
        ],
        "world_records": [
            "Highest Test batting average: 99.94 by Sir Donald Bradman.",
            "Most international runs & centuries: Sachin Tendulkar (34,357 runs, 100 centuries).",
            "Most Test & international wickets: Muttiah Muralitharan (1,347 international wickets).",
            "Highest Test individual score: 400* by Brian Lara vs England (2004).",
        ],
        "major_tournaments": [
            "ICC Men's & Women's Cricket World Cup (ODI)",
            "ICC T20 World Cup",
            "ICC World Test Championship",
            "Indian Premier League (IPL) & Women's Premier League (WPL)",
            "The Ashes (Australia vs England)",
        ],
        "top_countries": ["India", "Australia", "England", "South Africa", "New Zealand", "Pakistan", "Sri Lanka", "West Indies"],
        "suggested_questions": [
            "Who is the greatest cricket player?",
            "Explain the Duckworth-Lewis-Stern (DLS) method in cricket.",
            "Compare Test, ODI, and T20 cricket strategies.",
            "ಕ್ರಿಕೆಟ್‌ನಲ್ಲಿ ಎಲ್‌ಬಿಡಬ್ಲ್ಯೂ (LBW) ನಿಯಮವನ್ನು ವಿವರಿಸಿ.",
        ],
    },
    {
        "id": "football",
        "name": "Football",
        "kannada_name": "ಫುಟ್‌ಬಾಲ್",
        "group": "Team Sports",
        "accent": "#00f59b",
        "tagline": "The world's most popular sport — 90 minutes of nonstop tactical flow.",
        "governing_body": "FIFA (Fédération Internationale de Football Association)",
        "origin": "Modern laws codified in England in 1863; roots across ancient ball games worldwide",
        "live_supported": True,
        "overview": (
            "Association football (soccer) pits two teams of 11 players against each other over two 45-minute halves, "
            "controlling and passing the ball primarily with their feet to score in the opponent's goal."
        ),
        "rules_summary": [
            "Two 45-minute halves plus stoppage time; 11 players per side including one goalkeeper.",
            "Outfield players cannot deliberately handle the ball with hands or arms.",
            "Offside applies when an attacking player is nearer the opponent's goal line than both the ball and second-last opponent when played.",
            "Fouls result in direct/indirect free kicks, penalties inside the box, yellow cards (caution), or red cards (ejection).",
        ],
        "famous_players": [
            {"name": "Pelé", "country": "Brazil", "highlight": "Only player to win three FIFA World Cups (1958, 1962, 1970)"},
            {"name": "Diego Maradona", "country": "Argentina", "highlight": "Led Argentina to 1986 World Cup glory"},
            {"name": "Lionel Messi", "country": "Argentina", "highlight": "8 Ballon d'Or awards and 2022 FIFA World Cup champion"},
            {"name": "Cristiano Ronaldo", "country": "Portugal", "highlight": "All-time men's top international and UEFA Champions League scorer"},
            {"name": "Marta", "country": "Brazil", "highlight": "Six-time FIFA World Player of the Year"},
        ],
        "world_records": [
            "Most FIFA World Cup titles: Brazil (5 championships).",
            "Most Ballon d'Or trophies: Lionel Messi (8).",
            "Most goals in a single FIFA World Cup tournament: Just Fontaine (13 goals in 1958).",
            "Most UEFA Champions League titles: Real Madrid (15 titles).",
        ],
        "major_tournaments": [
            "FIFA World Cup & FIFA Women's World Cup",
            "UEFA Champions League",
            "English Premier League, La Liga, Serie A, Bundesliga",
            "UEFA Euro & Copa América",
        ],
        "top_countries": ["Brazil", "Argentina", "France", "Germany", "Spain", "Italy", "England", "Portugal"],
        "suggested_questions": [
            "Explain football rules.",
            "How does the offside rule work with VAR?",
            "Compare Lionel Messi and Cristiano Ronaldo's careers.",
            "ಫುಟ್‌ಬಾಲ್ ಆಟದಲ್ಲಿ ಆಫ್‌ಸೈಡ್ ನಿಯಮ ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ?",
        ],
    },
    {
        "id": "basketball",
        "name": "Basketball",
        "kannada_name": "ಬ್ಯಾಸ್ಕೆಟ್‌ಬಾಲ್",
        "group": "Team Sports",
        "accent": "#38bdf8",
        "tagline": "Fast-paced court artistry, verticality, and shot-clock precision.",
        "governing_body": "FIBA & National Basketball Association (NBA)",
        "origin": "Invented by Dr. James Naismith in Springfield, Massachusetts in 1891",
        "live_supported": True,
        "overview": (
            "Two teams of five players compete to shoot a ball through an elevated 10-foot hoop while defending their own basket, "
            "blending explosive athleticism with tactical spacing."
        ),
        "rules_summary": [
            "NBA games have four 12-minute quarters (FIBA uses four 10-minute quarters) with a 24-second shot clock.",
            "Field goals count for 2 points inside the arc, 3 points beyond the three-point line, and 1 point per free throw.",
            "Players must dribble while moving with the ball; double-dribble and traveling are turnovers.",
            "Six personal fouls in the NBA (five in FIBA) result in fouling out of the game.",
        ],
        "famous_players": [
            {"name": "Michael Jordan", "country": "USA", "highlight": "6 NBA championships, 6 Finals MVPs, 5 regular-season MVPs"},
            {"name": "LeBron James", "country": "USA", "highlight": "NBA all-time leading scorer and 4-time NBA champion"},
            {"name": "Kobe Bryant", "country": "USA", "highlight": "5 NBA titles, 81-point game, 2 Olympic golds"},
            {"name": "Stephen Curry", "country": "USA", "highlight": "NBA all-time 3-point leader who revolutionized modern spacing"},
            {"name": "Diana Taurasi", "country": "USA", "highlight": "WNBA all-time leading scorer and 6 Olympic gold medals"},
        ],
        "world_records": [
            "Highest-scoring individual NBA game: 100 points by Wilt Chamberlain (1962).",
            "Most NBA championships by a franchise: Boston Celtics (18 titles).",
            "Most NBA regular-season wins in a season: 73–9 by Golden State Warriors (2015–16).",
        ],
        "major_tournaments": [
            "NBA & WNBA Playoffs / Finals",
            "FIBA Basketball World Cup",
            "Olympic Basketball Tournament",
            "EuroLeague & NCAA March Madness",
        ],
        "top_countries": ["United States", "Spain", "France", "Serbia", "Australia", "Canada", "Germany", "Lithuania"],
        "suggested_questions": [
            "What are the main differences between NBA and FIBA basketball rules?",
            "Why did Stephen Curry change modern basketball tactics?",
            "Show me current NBA scores or explain pick-and-roll offense.",
            "ಬ್ಯಾಸ್ಕೆಟ್‌ಬಾಲ್ ಆಟದಲ್ಲಿ ಪಾಯಿಂಟ್‌ಗಳ ಲೆಕ್ಕಾಚಾರ ಹೇಗೆ ನಡೆಯುತ್ತದೆ?",
        ],
    },
    {
        "id": "volleyball",
        "name": "Volleyball",
        "kannada_name": "ವಾಲಿಬಾಲ್",
        "group": "Racquet & Net",
        "accent": "#22d3ee",
        "tagline": "Explosive spikes, reflex digs, and seamless three-touch teamwork.",
        "governing_body": "FIVB (Fédération Internationale de Volleyball)",
        "origin": "Created by William G. Morgan in Holyoke, Massachusetts in 1895",
        "live_supported": True,
        "overview": (
            "Indoor volleyball features two teams of six separated by a high net, rallying the ball with up to three touches per side "
            "before sending it cleanly into the opponent's court."
        ),
        "rules_summary": [
            "Matches are best of five sets; the first four sets play to 25 points (win by 2), and a fifth deciding set plays to 15.",
            "Rally scoring awards a point on every rally regardless of who served.",
            "Teams are allowed up to three hits (bump/pass, set, spike) before returning the ball; blocks do not count as a hit.",
            "Players rotate clockwise each time they win the serve back from the opponent.",
        ],
        "famous_players": [
            {"name": "Karch Kiraly", "country": "USA", "highlight": "Only player to win Olympic gold in both indoor and beach volleyball"},
            {"name": "Giba", "country": "Brazil", "highlight": "Olympic gold medalist and multiple FIVB World Championship winner"},
            {"name": "Zhu Ting", "country": "China", "highlight": "2016 Olympic MVP and world-class outside hitter"},
            {"name": "Sergey Tetyukhin", "country": "Russia", "highlight": "Four-time Olympic medalist including 2012 London gold"},
        ],
        "world_records": [
            "Fastest recorded volleyball spike exceeds 130+ km/h in international competition.",
            "Brazil and Italy lead modern men's FIVB Nations & World Championships, while China, USA, and Serbia excel in women's play.",
        ],
        "major_tournaments": [
            "Olympic Indoor & Beach Volleyball",
            "FIVB Volleyball World Championship",
            "Volleyball Nations League (VNL)",
            "CEV Champions League",
        ],
        "top_countries": ["Brazil", "Italy", "Poland", "USA", "France", "China", "Serbia", "Japan"],
        "suggested_questions": [
            "Explain volleyball player positions including the Libero role.",
            "How does rotation work in indoor volleyball?",
            "Compare indoor volleyball and beach volleyball rules.",
            "ವಾಲಿಬಾಲ್‌ನಲ್ಲಿ ಲಿಬೆರೊ (Libero) ಆಟಗಾರನ ಪಾತ್ರವೇನು?",
        ],
    },
    {
        "id": "kabaddi",
        "name": "Kabaddi",
        "kannada_name": "ಕಬಡ್ಡಿ",
        "group": "Team Sports",
        "accent": "#10b981",
        "tagline": "Ancient South Asian breath-control raid sport blending agility and strength.",
        "governing_body": "International Kabaddi Federation (IKF) & AKFI",
        "origin": "Ancient India; standardized for modern competition in Maharashtra in the early 20th century",
        "live_supported": True,
        "overview": (
            "Kabaddi is a thrilling contact team sport where a single 'raider' crosses into the opponent's half chanting 'kabaddi' "
            "in one breath to tag defenders and return safely within 30 seconds while defenders attempt to tackle and hold them."
        ),
        "rules_summary": [
            "Standard Pro/International indoor format fields 7 active players per team across two 20-minute halves.",
            "Raiders must chant 'kabaddi-kabaddi' continuously without taking a new breath while on the opponent's side.",
            "Every defender tagged by a returning raider is out (1 point each); an 'All-Out' awards 2 bonus points.",
            "Bonus line points, Super Tackle (2 points when 3 or fewer defenders tackle a raider), and Do-or-Die raids add high drama.",
        ],
        "famous_players": [
            {"name": "Pardeep Narwal", "country": "India", "highlight": "Dubki specialist and all-time Pro Kabaddi League raid points leader"},
            {"name": "Anup Kumar", "country": "India", "highlight": "2016 Kabaddi World Cup-winning captain known as 'Captain Cool'"},
            {"name": "Ajay Thakur", "country": "India", "highlight": "Asian Games & World Cup star raider"},
            {"name": "Fazel Atrachali", "country": "Iran", "highlight": "All-time PKL tackle points powerhouse defender"},
            {"name": "Pawan Sehrawat", "country": "India", "highlight": "High-flying raider and Asian Games gold-winning skipper"},
        ],
        "world_records": [
            "India has won the majority of Kabaddi World Cups and Asian Games men's & women's kabaddi titles.",
            "Pardeep Narwal holds the highest cumulative raid points in Pro Kabaddi League history (1,600+ points).",
        ],
        "major_tournaments": [
            "Pro Kabaddi League (PKL)",
            "Asian Games Kabaddi",
            "Kabaddi World Cup",
            "Senior National Kabaddi Championship",
        ],
        "top_countries": ["India", "Iran", "South Korea", "Pakistan", "Bangladesh", "Japan", "Kenya"],
        "suggested_questions": [
            "What is the history of kabaddi?",
            "Explain Super Tackle, Bonus Line, and Do-or-Die raids in Kabaddi.",
            "How did the Pro Kabaddi League transform the sport?",
            "ಕಬಡ್ಡಿ ಆಟದ ಇತಿಹಾಸ ಮತ್ತು ಪ್ರಮುಖ ನಿಯಮಗಳನ್ನು ತಿಳಿಸಿ.",
        ],
    },
    {
        "id": "badminton",
        "name": "Badminton",
        "kannada_name": "ಬ್ಯಾಡ್ಮಿಂಟನ್",
        "group": "Racquet & Net",
        "accent": "#06b6d4",
        "tagline": "World's fastest racquet sport — deceptive drops and 400+ km/h smashes.",
        "governing_body": "Badminton World Federation (BWF)",
        "origin": "Evolved from battledore and shuttlecock and 'Poona' in 19th-century India & England",
        "live_supported": True,
        "overview": (
            "Played in singles and doubles formats over a 1.55m net, badminton demands lightning footwork, wrist deception, "
            "and relentless stamina as players rally a feathered shuttlecock."
        ),
        "rules_summary": [
            "Matches are best of 3 games to 21 rally points (win by 2, capped at 30).",
            "Serves must be struck below the server's waist height (1.15m service fault height rule) diagonally.",
            "Singles uses narrower sidelines and full back boundaries; doubles uses wider sidelines.",
            "A player may not touch the net with racquet or body during live play.",
        ],
        "famous_players": [
            {"name": "Lin Dan", "country": "China", "highlight": "Two-time Olympic gold medalist and five-time World Champion ('Super Dan')"},
            {"name": "Lee Chong Wei", "country": "Malaysia", "highlight": "Spent 349 weeks ranked World No. 1 and won 3 Olympic silvers"},
            {"name": "P. V. Sindhu", "country": "India", "highlight": "2019 World Champion and two-time Olympic medalist (silver & bronze)"},
            {"name": "Viktor Axelsen", "country": "Denmark", "highlight": "Back-to-back Olympic men's singles gold medalist (2020, 2024)"},
            {"name": "Prakash Padukone", "country": "India", "highlight": "First Indian All England Open champion (1980) from Karnataka"},
        ],
        "world_records": [
            "Fastest recorded badminton smash in competition/testing exceeds 500 km/h (Satwiksairaj Rankireddy Guinness record 565 km/h).",
            "Lin Dan achieved the 'Super Grand Slam' winning all 9 major international titles.",
        ],
        "major_tournaments": [
            "Olympic Badminton",
            "BWF World Championships",
            "All England Open",
            "Thomas Cup (Men) & Uber Cup (Women)",
            "BWF World Tour Super 1000 events",
        ],
        "top_countries": ["China", "Indonesia", "India", "Denmark", "Japan", "South Korea", "Malaysia", "Chinese Taipei"],
        "suggested_questions": [
            "Explain badminton scoring and service fault rules.",
            "Who are India's greatest badminton champions?",
            "Why is a feathered shuttlecock shaped the way it is?",
            "ಬ್ಯಾಡ್ಮಿಂಟನ್ ಸಿಂಗಲ್ಸ್ ಮತ್ತು ಡಬಲ್ಸ್ ಕೋರ್ಟ್ ವ್ಯತ್ಯಾಸವೇನು?",
        ],
    },
    {
        "id": "tennis",
        "name": "Tennis",
        "kannada_name": "ಟೆನಿಸ್",
        "group": "Racquet & Net",
        "accent": "#00f59b",
        "tagline": "Grass, clay, and hard-court duels forged across four Grand Slams.",
        "governing_body": "ITF, ATP (Men), WTA (Women)",
        "origin": "Modern lawn tennis codified in England in the 1870s",
        "live_supported": True,
        "overview": (
            "An individual and doubles racquet sport contested across clay, grass, and hard courts, "
            "where point-by-point mental toughness decides sets and five-set Grand Slam epics."
        ),
        "rules_summary": [
            "Points progress 0 (Love), 15, 30, 40, and Game (Deuce at 40–40 requires two consecutive points: Advantage + Game).",
            "A set is typically first to 6 games by a 2-game margin, or decided by a 7-point tiebreak at 6–6.",
            "Men's Grand Slam singles matches are best of 5 sets; women's and most tour events are best of 3 sets.",
            "Servers get two attempts per point; touching the baseline before impact is a foot fault.",
        ],
        "famous_players": [
            {"name": "Novak Djokovic", "country": "Serbia", "highlight": "24 Grand Slam men's singles titles & most weeks at World No. 1"},
            {"name": "Rafael Nadal", "country": "Spain", "highlight": "22 Grand Slams including a record 14 French Open titles"},
            {"name": "Roger Federer", "country": "Switzerland", "highlight": "20 Grand Slams including 8 Wimbledon singles titles"},
            {"name": "Serena Williams", "country": "USA", "highlight": "23 Open Era Grand Slam singles titles & 14 doubles Slams"},
            {"name": "Steffi Graf", "country": "Germany", "highlight": "22 Grand Slam singles titles & 1988 Golden Slam"},
        ],
        "world_records": [
            "All-time Grand Slam singles record (overall): Margaret Court (24) and Novak Djokovic (24).",
            "Longest professional tennis match: John Isner vs Nicolas Mahut (11 hours 5 minutes at Wimbledon 2010).",
            "Most titles at a single Grand Slam: Rafael Nadal (14 Roland-Garros titles).",
        ],
        "major_tournaments": [
            "Australian Open (Hard)",
            "French Open / Roland-Garros (Clay)",
            "Wimbledon (Grass)",
            "US Open (Hard)",
            "ATP Finals, WTA Finals, Davis Cup & Billie Jean King Cup",
        ],
        "top_countries": ["USA", "Spain", "Serbia", "Switzerland", "Italy", "Russia", "Australia", "France"],
        "suggested_questions": [
            "Who has won the most Grand Slam titles?",
            "How do clay, grass, and hard courts affect tennis strategy?",
            "Explain tennis scoring (15-30-40-Deuce) and tiebreaks.",
            "ಟೆನಿಸ್‌ನ ನಾಲ್ಕು ಗ್ರ್ಯಾಂಡ್ ಸ್ಲಾಮ್ ಪಂದ್ಯಾವಳಿಗಳು ಯಾವುವು?",
        ],
    },
    {
        "id": "hockey",
        "name": "Hockey",
        "kannada_name": "ಹಾಕಿ",
        "group": "Team Sports",
        "accent": "#38bdf8",
        "tagline": "Blistering stick skills across Olympic field hockey and ice hockey rinks.",
        "governing_body": "FIH (Field Hockey) & IIHF / NHL (Ice Hockey)",
        "origin": "Field hockey traces to ancient stick-and-ball games; modern rules codified in 19th-century UK & Canada (ice)",
        "live_supported": True,
        "overview": (
            "Covers both Olympic Field Hockey—played on watered artificial turf with curved sticks—and Ice Hockey—played on ice rinks "
            "with skates and a vulcanized puck."
        ),
        "rules_summary": [
            "Field Hockey: 11 players per side, four 15-minute quarters; goals can only be scored from inside the shooting circle (D).",
            "Field Hockey penalty corners reward attacking teams for defensive fouls inside the circle.",
            "Ice Hockey: 6 players on ice per side (including goalie), three 20-minute periods, offsides and icing rules.",
            "In field hockey, players may only strike the ball with the flat side of the stick.",
        ],
        "famous_players": [
            {"name": "Major Dhyan Chand", "country": "India", "highlight": "'The Wizard' — led India to 3 Olympic field hockey golds (1928, 1932, 1936)"},
            {"name": "Wayne Gretzky", "country": "Canada", "highlight": "'The Great One' — NHL all-time leading point & goal-contribution icon"},
            {"name": "Balbir Singh Sr.", "country": "India", "highlight": "Three-time Olympic gold medalist; 5 goals in 1952 Olympic final"},
            {"name": "Luciana Aymar", "country": "Argentina", "highlight": "8-time FIH Player of the Year"},
        ],
        "world_records": [
            "India holds the most men's Olympic field hockey gold medals (8 golds).",
            "Netherlands leads women's Olympic field hockey golds and modern FIH World Cups.",
            "Wayne Gretzky holds 61 official NHL records including 2,857 career points.",
        ],
        "major_tournaments": [
            "Olympic Field Hockey & Ice Hockey",
            "FIH Hockey World Cup & FIH Pro League",
            "NHL Stanley Cup",
            "IIHF World Championship",
        ],
        "top_countries": ["India", "Netherlands", "Australia", "Belgium", "Germany", "Argentina", "Canada", "USA"],
        "suggested_questions": [
            "Explain field hockey penalty corner rules and shooting circle rules.",
            "Why is Major Dhyan Chand called the Wizard of Hockey?",
            "What is the difference between Field Hockey and Ice Hockey?",
            "ಭಾರತೀಯ ಹಾಕಿ ಮತ್ತು ಮೇಜರ್ ಧ್ಯಾನ್ ಚಂದ್ ಅವರ ಸಾಧನೆಗಳ ಬಗ್ಗೆ ತಿಳಿಸಿ.",
        ],
    },
    {
        "id": "athletics",
        "name": "Athletics",
        "kannada_name": "ಅಥ್ಲೆಟಿಕ್ಸ್",
        "group": "Aquatic & Track",
        "accent": "#00d4ff",
        "tagline": "Citius, Altius, Fortius — sprints, marathons, jumps, and throws.",
        "governing_body": "World Athletics",
        "origin": "Ancient Greek Olympic Games (776 BCE); modern athletics codified in the 19th century",
        "live_supported": True,
        "overview": (
            "Track and field, road running, and racewalking form the foundation of the Olympic Games, testing raw human speed, "
            "endurance, vertical leap, and throwing power."
        ),
        "rules_summary": [
            "Track events range from 100m sprints and hurdles to 5,000m, 10,000m, and the 42.195 km marathon.",
            "False starts in sprint races generally trigger immediate disqualification.",
            "Field jumping events (long, triple, high, pole vault) measure distance or height with foul lines/bars.",
            "Throwing events (javelin, discus, shot put, hammer) require staying inside the sector and throwing circle/runway.",
        ],
        "famous_players": [
            {"name": "Usain Bolt", "country": "Jamaica", "highlight": "100m (9.58s) and 200m (19.19s) world record holder, 8 Olympic golds"},
            {"name": "Neeraj Chopra", "country": "India", "highlight": "First Indian Olympic track-and-field gold medalist (Tokyo 2020 javelin) & World Champion"},
            {"name": "Eliud Kipchoge", "country": "Kenya", "highlight": "Two-time Olympic marathon champion and sub-2-hour project pioneer"},
            {"name": "Allyson Felix", "country": "USA", "highlight": "Most decorated track-and-field Olympian in US history (11 medals)"},
            {"name": "Armand 'Mondo' Duplantis", "country": "Sweden", "highlight": "Multiple-time world record breaker in pole vault (6.26m+)"},
        ],
        "world_records": [
            "Men's 100m: 9.58s — Usain Bolt (2009 Berlin).",
            "Women's 100m: 10.49s — Florence Griffith-Joyner (1988).",
            "Men's Marathon: 2:00:35 — Kelvin Kiptum (Chicago 2023).",
            "Men's Long Jump: 8.95m — Mike Powell (1991 Tokyo).",
        ],
        "major_tournaments": [
            "Olympic Track & Field",
            "World Athletics Championships",
            "Diamond League",
            "World Marathon Majors (Boston, London, Berlin, Tokyo, Chicago, NYC)",
        ],
        "top_countries": ["USA", "Jamaica", "Kenya", "Ethiopia", "Great Britain", "Sweden", "India", "Norway"],
        "suggested_questions": [
            "How did Usain Bolt set the 9.58s 100m world record?",
            "Explain the rules and scoring of the Decathlon and Heptathlon.",
            "What makes javelin aerodynamics so unique?",
            "ಒಲಿಂಪಿಕ್ಸ್‌ನಲ್ಲಿ ನೀರಜ್ ಚೋಪ್ರಾ ಅವರ ಸಾಧನೆಯ ಬಗ್ಗೆ ತಿಳಿಸಿ.",
        ],
    },
    {
        "id": "formula1",
        "name": "Formula 1",
        "kannada_name": "ಫಾರ್ಮುಲಾ 1",
        "group": "Racing & Mind",
        "accent": "#00f59b",
        "tagline": "Pinnacle of motorsport engineering, aerodynamics, and split-second pit strategy.",
        "governing_body": "FIA (Fédération Internationale de l'Automobile)",
        "origin": "FIA Formula One World Championship launched at Silverstone in 1950",
        "live_supported": True,
        "overview": (
            "Twenty-plus Grand Prix weekends a year pit teams and drivers against street and permanent circuits in hybrid open-wheel cars "
            "capable of pulling 5G+ cornering forces."
        ),
        "rules_summary": [
            "Qualifying (Q1, Q2, Q3) sets the Sunday Grand Prix starting grid; Sprint weekends include an extra Sprint race.",
            "Dry races generally require drivers to use at least two different dry-weather Pirelli tire compounds.",
            "Points go to the top 10 finishers (25-18-15-12-10-8-6-4-2-1).",
            "DRS (Drag Reduction System) or active aero aids overtaking within 1 second at designated detection zones.",
        ],
        "famous_players": [
            {"name": "Michael Schumacher", "country": "Germany", "highlight": "7-time F1 World Champion and Ferrari dynasty architect"},
            {"name": "Lewis Hamilton", "country": "UK", "highlight": "7-time World Champion; all-time leader in Grand Prix wins and pole positions"},
            {"name": "Ayrton Senna", "country": "Brazil", "highlight": "3-time World Champion revered for wet-weather mastery and qualifying speed"},
            {"name": "Max Verstappen", "country": "Netherlands", "highlight": "4-time World Champion (2021–2024) with single-season win records"},
        ],
        "world_records": [
            "Most Drivers' Championships: Michael Schumacher & Lewis Hamilton (7 each).",
            "Most F1 Grand Prix wins: Lewis Hamilton (105+ wins).",
            "Fastest F1 pit stop: Under 1.80 seconds (McLaren, Qatar 2023).",
        ],
        "major_tournaments": [
            "FIA Formula 1 Drivers' & Constructors' World Championship",
            "Monaco Grand Prix, Silverstone, Monza, Suzuka, Spa-Francorchamps",
        ],
        "top_countries": ["United Kingdom", "Germany", "Italy", "Netherlands", "Spain", "France", "Finland", "Brazil"],
        "suggested_questions": [
            "Explain Formula 1 racing.",
            "Show me the current Formula 1 standings and next race schedule.",
            "How do undercuts, overcuts, and tire compounds win F1 races?",
            "ಫಾರ್ಮುಲಾ 1 ರೇಸಿಂಗ್ ನಿಯಮಗಳು ಮತ್ತು ಪಿಟ್ ಸ್ಟಾಪ್ ಮಹತ್ವವನ್ನು ವಿವರಿಸಿ.",
        ],
    },
    {
        "id": "chess",
        "name": "Chess",
        "kannada_name": "ಚೆಸ್",
        "group": "Racing & Mind",
        "accent": "#22d3ee",
        "tagline": "Infinite tactical depth, opening theory, and grandmaster clock battles.",
        "governing_body": "FIDE (International Chess Federation)",
        "origin": "Evolved from 6th-century Indian Chaturanga through Persian Shatranj into modern chess in Europe",
        "live_supported": True,
        "overview": (
            "A two-player strategy board game on 64 squares combining deep calculation, positional intuition, "
            "endgame precision, and time-trouble composure across Classical, Rapid, and Blitz controls."
        ),
        "rules_summary": [
            "Each player commands 16 pieces (King, Queen, 2 Rooks, 2 Bishops, 2 Knights, 8 Pawns) aiming to checkmate the opponent's King.",
            "Special moves include castling, pawn promotion, and en passant captures.",
            "Draws happen via stalemate, threefold repetition, 50-move rule, insufficient material, or mutual agreement.",
            "Elo ratings and FIDE norms govern titles like FM, IM, and Grandmaster (GM).",
        ],
        "famous_players": [
            {"name": "Viswanathan Anand", "country": "India", "highlight": "5-time World Chess Champion who ignited India's chess boom"},
            {"name": "Garry Kasparov", "country": "Russia", "highlight": "World Champion (1985–2000) and legendary attacking tactician"},
            {"name": "Magnus Carlsen", "country": "Norway", "highlight": "5-time Classical World Champion & highest peak Elo rating (2882)"},
            {"name": "D. Gukesh (Gukesh Dommaraju)", "country": "India", "highlight": "Youngest undisputed World Chess Champion in history (2024, age 18)"},
            {"name": "Judit Polgár", "country": "Hungary", "highlight": "Strongest female chess player in history; peak world top-10"},
        ],
        "world_records": [
            "Highest official FIDE rating ever: 2882 by Magnus Carlsen (May 2014).",
            "Youngest Classical World Chess Champion: D. Gukesh at age 18 (December 2024).",
            "India achieved double gold in the 2024 Budapest Chess Olympiad (Open & Women's).",
        ],
        "major_tournaments": [
            "FIDE World Chess Championship",
            "FIDE Candidates Tournament",
            "FIDE Chess Olympiad",
            "Tata Steel Chess (Wijk aan Zee) & Norway Chess",
        ],
        "top_countries": ["India", "USA", "Norway", "China", "Uzbekistan", "Russia", "Germany", "Netherlands"],
        "suggested_questions": [
            "How did D. Gukesh become the youngest World Chess Champion?",
            "Explain castling, en passant, and stalemate in chess.",
            "Who are the top-rated chess players right now?",
            "ಚೆಸ್ ಆಟದ ಮೂಲಭೂತ ನಿಯಮಗಳು ಮತ್ತು ಚೆಕ್‌ಮೇಟ್ ತಂತ್ರಗಳನ್ನು ತಿಳಿಸಿ.",
        ],
    },
    {
        "id": "baseball",
        "name": "Baseball",
        "kannada_name": "ಬೇಸ್‌ಬಾಲ್",
        "group": "Team Sports",
        "accent": "#00d4ff",
        "tagline": "Nine innings of pitcher-vs-batter chess, home runs, and diamond tactics.",
        "governing_body": "WBSC (World Baseball Softball Confederation) & MLB",
        "origin": "19th-century North America; modern rules organized by Alexander Cartwright in 1845",
        "live_supported": True,
        "overview": (
            "Two teams of nine take turns batting and fielding across nine innings on a diamond field, "
            "with the offense advancing around four bases to score runs."
        ),
        "rules_summary": [
            "Each half-inning ends after 3 outs; a full game runs 9 innings (extra innings if tied).",
            "Batters face strikes (3 strikes = strikeout) and balls (4 balls = walk to first base).",
            "Outs occur via strikeouts, flyouts, force outs, or tagging runners off base.",
            "Modern MLB uses a pitch clock, larger bases, and universal designated hitter (DH).",
        ],
        "famous_players": [
            {"name": "Babe Ruth", "country": "USA", "highlight": "Transformed baseball with 714 career home runs and two-way brilliance"},
            {"name": "Jackie Robinson", "country": "USA", "highlight": "Broke MLB's color barrier in 1947 and Hall of Fame icon"},
            {"name": "Shohei Ohtani", "country": "Japan", "highlight": "Generational two-way superstar; first 50-home-run / 50-stolen-base season (2024)"},
            {"name": "Ichiro Suzuki", "country": "Japan", "highlight": "3,089 MLB hits and 10 straight Gold Gloves"},
        ],
        "world_records": [
            "Most MLB career home runs: Barry Bonds (762).",
            "Most World Series championships: New York Yankees (27 titles).",
            "First 50/50 season in MLB history: Shohei Ohtani (2024).",
        ],
        "major_tournaments": [
            "MLB World Series",
            "World Baseball Classic (WBC)",
            "Nippon Professional Baseball (NPB) Japan Series",
            "WBSC Premier12",
        ],
        "top_countries": ["USA", "Japan", "Dominican Republic", "South Korea", "Venezuela", "Cuba", "Mexico"],
        "suggested_questions": [
            "Explain baseball innings, balls, strikes, and OPS statistics.",
            "Why is Shohei Ohtani considered historically unique?",
            "Show me recent MLB scores and standings.",
            "ಬೇಸ್‌ಬಾಲ್ ಆಟದಲ್ಲಿ ಹೋಮ್ ರನ್ ಮತ್ತು ಇನ್ನಿಂಗ್ಸ್ ನಿಯಮಗಳೇನು?",
        ],
    },
    {
        "id": "rugby",
        "name": "Rugby",
        "kannada_name": "ರಗ್ಬಿ",
        "group": "Team Sports",
        "accent": "#10b981",
        "tagline": "Unforgiving physicality, backward passes, scrums, and lineouts.",
        "governing_body": "World Rugby",
        "origin": "Rugby School, England (1823 tradition); Rugby Football Union formed in 1871",
        "live_supported": True,
        "overview": (
            "Played across Rugby Union (15s), Rugby League (13s), and Olympic Rugby Sevens (7s), teams advance an oval ball "
            "downfield through running, tackling, and kicking—without forward passes."
        ),
        "rules_summary": [
            "Passes must travel laterally or backward; knocking the ball forward results in a scrum.",
            "Rugby Union scoring: Try (5 pts), Conversion (2 pts), Penalty Goal (3 pts), Drop Goal (3 pts).",
            "Matches last two 40-minute halves (7-minute halves in Rugby Sevens).",
            "Tackled players must release the ball immediately, triggering rucks and contests for possession.",
        ],
        "famous_players": [
            {"name": "Jonah Lomu", "country": "New Zealand", "highlight": "Global superstar winger who redefined power rugby"},
            {"name": "Richie McCaw", "country": "New Zealand", "highlight": "Captained All Blacks to back-to-back Rugby World Cups (2011, 2015)"},
            {"name": "Dan Carter", "country": "New Zealand", "highlight": "All-time leading international Rugby Union points scorer (1,598)"},
            {"name": "Siya Kolisi", "country": "South Africa", "highlight": "Captained the Springboks to back-to-back World Cups (2019, 2023)"},
        ],
        "world_records": [
            "Most Men's Rugby World Cup titles: South Africa (4 titles).",
            "Most Women's Rugby World Cup titles: New Zealand Black Ferns (6 titles).",
            "Most international test points: Dan Carter (1,598 points).",
        ],
        "major_tournaments": [
            "Rugby World Cup (Men's & Women's)",
            "Six Nations Championship",
            "The Rugby Championship",
            "Olympic Rugby Sevens & HSBC SVNS",
        ],
        "top_countries": ["South Africa", "New Zealand", "Ireland", "France", "England", "Australia", "Fiji"],
        "suggested_questions": [
            "What is the difference between Rugby Union, Rugby League, and Rugby Sevens?",
            "How are tries, conversions, scrums, and lineouts scored and played?",
            "Why are New Zealand and South Africa so dominant in Rugby?",
            "ರಗ್ಬಿ ಆಟದಲ್ಲಿ ಸ್ಕೋರಿಂಗ್ ಮತ್ತು ಸ್ಕ್ರಮ್ (Scrum) ನಿಯಮಗಳೇನು?",
        ],
    },
    {
        "id": "wrestling",
        "name": "Wrestling",
        "kannada_name": "ಕುಸ್ತಿ",
        "group": "Combat & Strength",
        "accent": "#38bdf8",
        "tagline": "Ancient grappling mastery across Freestyle, Greco-Roman, and traditional Kushti.",
        "governing_body": "United World Wrestling (UWW)",
        "origin": "One of humanity's oldest combat sports; featured in Ancient Greek Olympics (708 BCE) & Indian Kushti",
        "live_supported": True,
        "overview": (
            "Amateur wrestling challenges athletes to control and pin their opponent's shoulders to the mat or outscore them "
            "using takedowns, exposures, and throws without strikes."
        ),
        "rules_summary": [
            "Olympic wrestling features Men's Freestyle, Women's Freestyle, and Men's Greco-Roman (no attacks below the waist).",
            "Bouts consist of two 3-minute periods with a 30-second break.",
            "Victory comes via fall (pin), technical superiority (10-point lead in Freestyle / 8-point in Greco-Roman), or points.",
            "Points (1, 2, 4, or 5) are awarded based on takedown control and amplitude of throws.",
        ],
        "famous_players": [
            {"name": "Aleksandr Karelin", "country": "Russia", "highlight": "3 Olympic Greco-Roman golds and 13-year unbeaten streak"},
            {"name": "Mijaín López", "country": "Cuba", "highlight": "First Olympian in any sport to win 5 consecutive individual golds in the same event (2008–2024)"},
            {"name": "Kaori Icho", "country": "Japan", "highlight": "Four consecutive Olympic women's wrestling gold medals"},
            {"name": "Sushil Kumar & Sakshi Malik & Aman Sehrawat", "country": "India", "highlight": "Olympic medalists showcasing India's rich Kushti & mat wrestling pedigree"},
        ],
        "world_records": [
            "Mijaín López won 5 straight Olympic Greco-Roman 130kg/120kg gold medals (2008, 2012, 2016, 2020, 2024).",
            "Japan dominates modern women's Olympic freestyle wrestling medal tallies.",
        ],
        "major_tournaments": [
            "Olympic Wrestling",
            "UWW World Wrestling Championships",
            "Asian, European & Pan-American Wrestling Championships",
            "NCAA Division I Wrestling Championships",
        ],
        "top_countries": ["USA", "Japan", "Iran", "Russia", "Cuba", "Turkey", "India", "Georgia"],
        "suggested_questions": [
            "What is the difference between Freestyle and Greco-Roman wrestling?",
            "How does Olympic wrestling scoring and pin victory work?",
            "Tell me about India's Olympic wrestling heritage and Mijaín López's record.",
            "ಕುಸ್ತಿ (Wrestling) ಆಟದ ಫ್ರೀಸ್ಟೈಲ್ ಮತ್ತು ಗ್ರೀಕೋ-ರೋಮನ್ ವ್ಯತ್ಯಾಸವೇನು?",
        ],
    },
    {
        "id": "boxing",
        "name": "Boxing",
        "kannada_name": "ಬಾಕ್ಸಿಂಗ್",
        "group": "Combat & Strength",
        "accent": "#00d4ff",
        "tagline": "The Sweet Science — footwork, defense, combinations, and championship rounds.",
        "governing_body": "World Boxing / IBA (Amateur); WBA, WBC, IBF, WBO (Pro)",
        "origin": "Ancient Olympia; Marquess of Queensberry Rules (1867) established gloved rounds",
        "live_supported": True,
        "overview": (
            "Two fighters square off inside a roped ring using padded gloves across timed rounds, combining tactical defense, "
            "ring generalship, jabs, hooks, and power punches."
        ),
        "rules_summary": [
            "Pro championship bouts last up to 12 three-minute rounds; Olympic amateur bouts use three 3-minute rounds.",
            "Scored via the 10-Point Must System (round winner gets 10, opponent gets 9 or less for knockdowns).",
            "A knockout (KO) occurs if a fighter cannot beat the referee's 10-count; TKO stops an unsafe mismatch.",
            "Weight classes span Strawweight/Minimumweight up to Heavyweight.",
        ],
        "famous_players": [
            {"name": "Muhammad Ali", "country": "USA", "highlight": "3-time heavyweight champion, Olympic gold medalist, cultural icon"},
            {"name": "Mike Tyson", "country": "USA", "highlight": "Youngest undisputed world heavyweight champion (age 20)"},
            {"name": "Floyd Mayweather Jr.", "country": "USA", "highlight": "50–0 unbeaten pro record across five weight classes"},
            {"name": "Manny Pacquiao", "country": "Philippines", "highlight": "Only eight-division world champion in boxing history"},
            {"name": "Mary Kom", "country": "India", "highlight": "Six-time AIBA Women's World Champion and 2012 Olympic bronze medalist"},
        ],
        "world_records": [
            "Most weight divisions with world titles: Manny Pacquiao (8 divisions).",
            "Youngest heavyweight world champion: Mike Tyson (20 years, 4 months).",
            "Oleksandr Usyk & Terence Crawford & Naoya Inoue have achieved multi-belt undisputed championship status in the four-belt era.",
        ],
        "major_tournaments": [
            "Olympic Boxing",
            "World Boxing Championships",
            "Undisputed World Title Bouts (WBA/WBC/IBF/WBO)",
        ],
        "top_countries": ["USA", "Cuba", "UK", "Mexico", "Kazakhstan", "Uzbekistan", "Philippines", "India"],
        "suggested_questions": [
            "How does the 10-point must scoring system work in boxing?",
            "Who are the greatest pound-for-pound boxers of all time?",
            "Explain the differences between Olympic amateur boxing and pro boxing.",
            "ಬಾಕ್ಸಿಂಗ್ ಪಂದ್ಯದಲ್ಲಿ ನಾಕೌಟ್ (KO) ಮತ್ತು ಅಂಕಗಳ ಲೆಕ್ಕಾಚಾರ ಹೇಗೆ?",
        ],
    },
    {
        "id": "swimming",
        "name": "Swimming",
        "kannada_name": "ಈಜು (ಸ್ವಿಮ್ಮಿಂಗ್)",
        "group": "Aquatic & Track",
        "accent": "#22d3ee",
        "tagline": "Hydrodynamic speed across Butterfly, Backstroke, Breaststroke, and Freestyle.",
        "governing_body": "World Aquatics (formerly FINA)",
        "origin": "Competitive racing began in early 19th-century England; inaugural modern Olympics (1896)",
        "live_supported": True,
        "overview": (
            "Competitive pool and open-water swimming challenges athletes across 50m to 1,500m distances and 10km marathons, "
            "where starts, underwater dolphin kicks, and flip turns shave hundredths of a second."
        ),
        "rules_summary": [
            "Standard Olympic pools measure 50m (long course) with 8 competition lanes (10 total).",
            "Four official strokes: Freestyle (front crawl), Backstroke, Breaststroke, and Butterfly, plus Individual Medley (IM).",
            "False starts result in immediate disqualification; touchpads record splits to 0.01 seconds.",
            "Swimmers may stay submerged for up to 15 meters off the start and each turn (except breaststroke pullout rules).",
        ],
        "famous_players": [
            {"name": "Michael Phelps", "country": "USA", "highlight": "28 Olympic medals including 23 gold medals (8 golds in Beijing 2008)"},
            {"name": "Katie Ledecky", "country": "USA", "highlight": "9 Olympic gold medals and dominant distance freestyle record holder"},
            {"name": "Léon Marchand", "country": "France", "highlight": "Four individual swimming golds at the 2024 Paris Olympics"},
            {"name": "Ian Thorpe", "country": "Australia", "highlight": "5-time Olympic gold medalist and 400m/200m pioneer"},
        ],
        "world_records": [
            "Most Olympic gold medals ever: Michael Phelps (23 golds, 28 total medals).",
            "Men's 100m Freestyle (LC): 46.40s — Pan Zhanle (Paris 2024).",
            "Women's 800m & 1500m Freestyle records: Katie Ledecky.",
        ],
        "major_tournaments": [
            "Olympic Swimming & Open Water",
            "World Aquatics Championships",
            "Pan Pacific & European Aquatics Championships",
        ],
        "top_countries": ["USA", "Australia", "France", "China", "Great Britain", "Canada", "Hungary", "Japan"],
        "suggested_questions": [
            "What is the exact stroke order in Individual Medley vs Medley Relay?",
            "Why are Michael Phelps' 23 Olympic golds so legendary?",
            "Explain the 15-meter underwater rule and flip turn technique.",
            "ಈಜು ಸ್ಪರ್ಧೆಯ ನಾಲ್ಕು ಪ್ರಮುಖ ಶೈಲಿಗಳು ಯಾವುವು?",
        ],
    },
    {
        "id": "olympics",
        "name": "Olympics",
        "kannada_name": "ಒಲಿಂಪಿಕ್ಸ್",
        "group": "Global & Digital",
        "accent": "#00f59b",
        "tagline": "The world's grandest multisport stage uniting 200+ nations every two years.",
        "governing_body": "International Olympic Committee (IOC)",
        "origin": "Ancient Olympia (~776 BCE); revived by Pierre de Coubertin in Athens 1896",
        "live_supported": True,
        "overview": (
            "Alternating between Summer and Winter editions every two years, the Olympic and Paralympic Games celebrate human excellence "
            "across dozens of sports and hundreds of medal events."
        ),
        "rules_summary": [
            "Summer and Winter Olympic Games each occur on a 4-year cycle, staggered by 2 years.",
            "Athletes represent National Olympic Committees (NOCs) meeting Olympic Charter eligibility and qualification standards.",
            "Medals awarded: Gold (1st), Silver (2nd), Bronze (3rd) — two bronzes in combat sports like boxing, judo, and wrestling.",
            "Hosted across iconic cities (e.g., Tokyo 2020, Paris 2024, Milano Cortina 2026, Los Angeles 2028, Brisbane 2032).",
        ],
        "famous_players": [
            {"name": "Michael Phelps", "country": "USA", "highlight": "All-time most decorated Olympian (28 medals, 23 gold)"},
            {"name": "Larisa Latynina", "country": "USSR", "highlight": "18 Olympic gymnastics medals (9 gold)"},
            {"name": "Simone Biles", "country": "USA", "highlight": "11 Olympic gymnastics medals including 7 golds"},
            {"name": "Abhinav Bindra", "country": "India", "highlight": "India's first individual Olympic gold medalist (2008 10m Air Rifle)"},
            {"name": "Neeraj Chopra", "country": "India", "highlight": "Tokyo 2020 javelin gold & Paris 2024 silver"},
        ],
        "world_records": [
            "Most Olympic medals by an athlete: Michael Phelps (28).",
            "Most Olympic Games participated in: Ian Millar (Canada, 10 Olympics in equestrian).",
            "Upcoming Summer Games: Los Angeles 2028 (featuring Cricket T20 return!) and Brisbane 2032.",
        ],
        "major_tournaments": [
            "Summer Olympic Games & Summer Paralympic Games",
            "Winter Olympic Games & Winter Paralympic Games",
            "Youth Olympic Games",
        ],
        "top_countries": ["USA", "China", "Great Britain", "France", "Australia", "Japan", "Germany", "India"],
        "suggested_questions": [
            "Tell me about the Olympics.",
            "What sports are added for the LA 2028 Summer Olympics?",
            "Tell me about India's all-time Olympic medal highlights.",
            "ಒಲಿಂಪಿಕ್ಸ್ ಕ್ರೀಡಾಕೂಟದ ಇತಿಹಾಸ ಮತ್ತು ಐದು ಉಂಗುರಗಳ ಅರ್ಥವೇನು?",
        ],
    },
    {
        "id": "esports",
        "name": "Esports",
        "kannada_name": "ಇ-ಸ್ಪೋರ್ಟ್ಸ್",
        "group": "Global & Digital",
        "accent": "#00d4ff",
        "tagline": "High-APM competitive gaming arenas across MOBA, FPS, Battle Royale, and Sim Racing.",
        "governing_body": "IESF, ESL, Riot Games, Valve, Krafton & Publisher Leagues",
        "origin": "1970s–1990s arcade/LAN tournaments (Quake, StarCraft); exploded globally in the 2010s",
        "live_supported": True,
        "overview": (
            "Professional competitive video gaming fills stadiums worldwide with structured leagues, franchise rosters, "
            "coaches, analysts, and multi-million-dollar championships across titles like League of Legends, CS2, Dota 2, Valorant, and BGMI/PUBG Mobile."
        ),
        "rules_summary": [
            "Tournaments use Best-of-1, Best-of-3, or Best-of-5 series with Swiss, Round-Robin, or Double-Elimination brackets.",
            "Formats vary by genre: 5v5 tactical shooters (CS2, Valorant), 5v5 MOBAs (League of Legends, Dota 2), Battle Royale points + placements.",
            "Strict anti-cheat integrity, standardized LAN hardware, and roster lock windows apply.",
            "Esports debuted as a medal event at the 2022 Asian Games in Hangzhou.",
        ],
        "famous_players": [
            {"name": "Lee 'Faker' Sang-hyeok", "country": "South Korea", "highlight": "5-time League of Legends World Champion ('The Unkillable Demon King')"},
            {"name": "Oleksandr 's1mple' Kostyliev", "country": "Ukraine", "highlight": "Legendary Counter-Strike AWPer and Major MVP"},
            {"name": "Johan 'N0tail' Sundstein", "country": "Denmark", "highlight": "Two-time Dota 2 The International champion with OG"},
            {"name": "Tyson 'TenZ' Ngo", "country": "Canada", "highlight": "Iconic Valorant Champions Tour star and Masters champion"},
        ],
        "world_records": [
            "Faker is the only player to win 5 League of Legends World Championships.",
            "Dota 2's The International 10 (2021) featured a record-breaking $40M+ esports prize pool.",
        ],
        "major_tournaments": [
            "League of Legends World Championship (Worlds)",
            "Dota 2 The International (TI)",
            "Counter-Strike 2 Majors & ESL Pro League",
            "Valorant Champions Tour (VCT)",
            "Esports World Cup & Asian Games Esports",
        ],
        "top_countries": ["South Korea", "China", "USA", "Denmark", "Sweden", "Brazil", "India", "Philippines"],
        "suggested_questions": [
            "Why is Faker considered the greatest esports player of all time?",
            "Explain the rules and economy system of Valorant or Counter-Strike 2.",
            "How big is esports in India and the Asian Games?",
            "ಇ-ಸ್ಪೋರ್ಟ್ಸ್ (Esports) ಎಂದರೇನು ಮತ್ತು ಪ್ರಮುಖ ಪಂದ್ಯಾವಳಿಗಳು ಯಾವುವು?",
        ],
    },
]

SPORTS_BY_ID: dict[str, dict[str, Any]] = {sport["id"]: sport for sport in SPORTS_CATALOG}


def get_sport_summary_list() -> list[dict[str, Any]]:
    """Return lightweight metadata list for sidebar and homepage grids."""
    return [
        {
            "id": s["id"],
            "name": s["name"],
            "kannada_name": s["kannada_name"],
            "group": s["group"],
            "accent": s["accent"],
            "tagline": s["tagline"],
            "governing_body": s["governing_body"],
            "live_supported": s["live_supported"],
            "suggested_questions": s["suggested_questions"],
        }
        for s in SPORTS_CATALOG
    ]
