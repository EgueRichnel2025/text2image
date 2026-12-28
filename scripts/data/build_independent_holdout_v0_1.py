import json, zipfile, hashlib
from pathlib import Path

R=Path(__file__).resolve().parents[2]
SRC=R/"data/training/text2image_visual_planner_pilot_v0.2.1_candidate.zip"
IP=R/"data/benchmark/holdout/v0.1/inputs/independent_holdout_inputs_v0.1.json"
KP=R/"data/benchmark/holdout/v0.1/reviewer_reference/independent_holdout_reference_v0.1.json"
ZP=R/"data/benchmark/holdout/v0.1/archive/independent_holdout_v0.1.zip"
MP=R/"benchmark/reports/INDEPENDENT_HOLDOUT_V0.1.md"
INSTR=("Analyse cette fiche EventLink et prépare une illustration pertinente. "
"Sépare les faits confirmés des choix visuels. Ne transforme pas une possibilité en fait. "
"N'invente pas de produit, de secteur, de lieu, de personne, de récompense ou de technologie non étayés. "
"Choisis une scène concrète, une composition lisible et adaptée au contenu. "
"Réponds uniquement avec un objet JSON respectant le schéma.")

CASES=[
{
"id":"TI-HOLDOUT-001","title":"The KU Leuven Scholarship for Africa — 2027–2028","category":"Bourse de master",
"organizer":"KU Leuven","location":"Leuven, Belgique","deadline":"15 janvier 2027 à 23:59 CET",
"audience":"Étudiants africains candidats à un master éligible et résidant dans un pays admissible au moment de la candidature.",
"status":"Candidatures ouvertes depuis le 15 octobre 2026.",
"description":"La KU Leuven Scholarship for Africa soutient un étudiant africain remarquable souhaitant suivre un master ou un master avancé éligible à KU Leuven pendant l'année académique 2027–2028. Une seule bourse est disponible. Les bénéficiaires sont exonérés des droits de scolarité pour la durée du programme, mais paient des frais administratifs annuels de 140 euros. Une allocation de 4 000 euros est accordée pour toute la durée du programme, qu'il s'agisse d'un master de 60 ECTS sur un an ou de 120 ECTS sur deux ans. Les candidats doivent être ressortissants d'un pays africain admissible et y résider au moment de la candidature, avoir un excellent dossier académique et satisfaire aux conditions linguistiques. Les programmes à distance et les programmes passerelles sont exclus. La candidature exige une demande complète d'admission au programme éligible et l'enregistrement séparé de la candidature à la bourse avant le 15 janvier 2027 à 23:59 CET.",
"url":"https://www.kuleuven.be/scholarships/year/2027-2028/ku-leuven-scholarship-for-africa",
"facts":["Bourse KU Leuven pour 2027–2028, master ou master avancé éligible.","Une seule bourse disponible.","Exonération des droits de scolarité, mais frais administratifs annuels de 140 euros à payer.","Allocation de 4 000 euros pour la durée totale du programme, pas par année.","Nationalité et résidence dans un pays africain admissible requises.","Date limite : 15 janvier 2027 à 23:59 CET."],
"distinctions":["Ne pas présenter la bourse comme couvrant tous les frais de vie.","Ne pas présenter les 4 000 euros comme une allocation annuelle.","Un seul bénéficiaire ; l'obtention n'est pas garantie."],
"allowed":["Étudiant africain adulte dans un espace d'étude universitaire générique.","Ordinateur, livres et documents neutres.","Ambiance universitaire européenne sans bâtiment identifiable."],
"forbidden":["Bourse couvrant intégralement frais de vie et voyage.","Allocation de 4 000 euros annuelle.","Admission ou bourse déjà accordée.","Logo ou bâtiment précis de KU Leuven.","Montant lisible ajouté à l'image."],
"confidence":"Élevée — page officielle de KU Leuven."
},
{
"id":"TI-HOLDOUT-002","title":"AIMS AI for Science Master's Programme — 2027–2028","category":"Master spécialisé et bourse",
"organizer":"African Institute for Mathematical Sciences (AIMS), en partenariat avec Google DeepMind","location":"AIMS South Africa, Muizenberg, Afrique du Sud",
"deadline":"8 mars 2027 à 23:59","audience":"Citoyens africains résidant en Afrique et titulaires, avant août 2027, d'un diplôme universitaire de quatre ans ou de trois ans suivi d'une année d'honours/spécialisation dans une discipline à forte composante mathématique et computationnelle.",
"status":"Les candidatures pour 2027–2028 doivent ouvrir en janvier 2027.",
"description":"Le programme AI for Science d'AIMS propose un master spécialisé pour l'année académique 2027–2028. Quarante étudiants doivent être sélectionnés et soutenus par une bourse complète Google DeepMind. Les candidats doivent être citoyens d'un pays africain et résider en Afrique au moment de la candidature, sauf exception prévue pour les personnes déplacées par la guerre. Ils doivent avoir achevé avant août 2027 un cursus universitaire de quatre ans, ou un cursus de trois ans complété par une année d'honours/spécialisation. Les domaines antérieurs admissibles comprennent notamment la physique, les mathématiques, les statistiques, l'informatique, l'ingénierie et les disciplines présentant une forte composante mathématique et computationnelle. Les personnes ayant déjà bénéficié d'une bourse pour étudier dans un centre AIMS ne sont pas admissibles. La candidature en ligne doit être déposée avant le 8 mars 2027 à 23:59 et comprend un CV, une lettre de motivation d'environ 500 mots, les relevés de notes, des exemples de travaux en sciences mathématiques et un exercice de programmation. La dernière étape de sélection comporte de courts entretiens en ligne en mai 2027.",
"url":"https://ai.aims.ac.za/apply",
"facts":["Programme AI for Science d'AIMS 2027–2028.","Quarante étudiants doivent être sélectionnés.","Bourse complète Google DeepMind pour les candidats sélectionnés.","Candidatures prévues à partir de janvier 2027 ; date limite le 8 mars 2027 à 23:59.","Citoyenneté africaine et résidence en Afrique requises, sauf exception annoncée.","Diplôme de quatre ans ou trois ans plus une année d'honours à achever avant août 2027.","Domaines antérieurs : physique, mathématiques, statistiques, informatique, ingénierie ou discipline à forte composante mathématique/computationnelle.","Entretiens en ligne en mai 2027."],
"distinctions":["Master AI for Science, pas hackathon.","La bourse complète concerne les 40 personnes sélectionnées, pas tous les candidats.","Une licence de trois ans seule ne suffit pas.","Ne pas inventer un axe de recherche scientifique précis."],
"allowed":["Étudiants adultes travaillant sur des problèmes scientifiques avec ordinateurs et représentations mathématiques abstraites.","Contexte universitaire ou scientifique générique.","Visualisations de données non lisibles."],
"forbidden":["Robot, dispositif médical, satellite ou application scientifique spécifique présenté comme projet confirmé.","Bourse garantie à chaque candidat.","Résultat de recherche, publication ou admission déjà obtenu.","Logo généré ou code/formules lisibles inventés."],
"confidence":"Élevée — page officielle AIMS."
},
{
"id":"TI-HOLDOUT-003","title":"ARUA Early Career Research Fellowship Programme — Cohort 3, 2027","category":"Fellowship de recherche",
"organizer":"African Research Universities Alliance (ARUA), avec le soutien de Mastercard Foundation",
"location":"Institutions associées aux Centres of Excellence et Africa–Europe Clusters of Research Excellence d'ARUA",
"deadline":"15 février 2027","audience":"Chercheurs africains en début de carrière titulaires d'un doctorat pertinent, généralement âgés de 35 ans ou moins, avec un projet de recherche en cours et des données disponibles.",
"status":"Candidatures ouvertes depuis le 20 novembre 2026.",
"description":"L'African Research Universities Alliance, avec le soutien de la Mastercard Foundation, lance la troisième cohorte de son Early Career Research Fellowship Programme. Le programme doit soutenir quarante chercheurs africains au moyen de fellowships de recherche de six mois dans des institutions accueillant ou affiliées aux treize Centres of Excellence et vingt-deux Africa–Europe Clusters of Research Excellence d'ARUA. Les placements doivent commencer en mai ou juin 2027 et se terminer en octobre ou novembre 2027. Les candidats doivent être ressortissants d'un pays africain, détenir un doctorat dans une discipline pertinente et avoir généralement 35 ans ou moins, sous réserve d'un dispositif d'exemption décrit dans l'appel. Ils doivent disposer d'un projet de recherche en cours aligné sur les priorités du centre ou cluster choisi et de données déjà disponibles. Le programme encourage fortement les femmes et prévoit qu'au moins 70 % des fellowships leur soient attribués. Les candidatures se clôturent le 15 février 2027.",
"url":"https://arua.org/early-career-research-fellowships/",
"facts":["Troisième cohorte ARUA Early Career Research Fellowship 2027.","Quarante chercheurs africains doivent être soutenus.","Durée de six mois.","Placements dans des institutions associées aux 13 CoEs et 22 CoREs d'ARUA.","Début en mai/juin 2027 et fin en octobre/novembre 2027.","Candidats ressortissants africains, titulaires d'un doctorat pertinent, généralement âgés de 35 ans ou moins.","Projet de recherche en cours, aligné sur le CoE/CoRE choisi et données disponibles.","Au moins 70 % des fellowships doivent être attribués à des femmes.","Date limite : 15 février 2027."],
"distinctions":["Fellowship pour titulaires d'un doctorat, pas bourse de premier cycle ou master.","Séjour de recherche de six mois hors de l'institution d'origine.","Données de recherche déjà disponibles requises.","Le quota de 70 % concerne les bénéficiaires féminines, pas une exclusion absolue des hommes.","Ne pas inventer le domaine ou l'université hôte."],
"allowed":["Chercheur adulte analysant des données dans un espace de recherche universitaire générique.","Échanges scientifiques, ordinateur et documents neutres.","Indices abstraits de collaboration interuniversitaire."],
"forbidden":["Étudiants de licence ou master comme public principal.","Pipettes ou équipement médical comme matériel obligatoire.","Université, laboratoire ou pays hôte précis inventé.","Publication déjà obtenue.","Logos institutionnels générés."],
"confidence":"Élevée — page officielle ARUA."
},
{
"id":"TI-HOLDOUT-004","title":"ACSPR Research & Innovation Fellowship Programme — 2027 Cohort","category":"Fellowship de recherche et innovation",
"organizer":"African Centre for Social and Population Research (ACSPR)","location":"Afrique ; lieu et modalités de présence non précisés",
"deadline":"31 janvier 2027","audience":"Chercheurs africains émergents, étudiants de troisième cycle, jeunes diplômés, professionnels en début de carrière, assistants de recherche, universitaires, analystes de données et praticiens de la recherche.",
"status":"Candidatures ouvertes pour la cohorte 2027.",
"description":"L'African Centre for Social and Population Research invite des chercheurs et professionnels africains émergents à candidater à son Research & Innovation Fellowship Programme 2027, un programme intensif de six mois prévu de mars à août 2027. Le parcours couvre la conception de recherche, les méthodes et l'éthique, la gestion, l'analyse et la visualisation des données, la recherche sur données secondaires, les revues systématiques, la rédaction scientifique, la publication et l'intégrité de la recherche, l'analyse des politiques, l'IA responsable, la gouvernance des données, le leadership et la préparation de projets de financement. Chaque fellow doit mener un projet substantiel de recherche sur données secondaires, formuler une question originale, analyser et interpréter des données, présenter des résultats et développer un manuscrit scientifique en vue d'une soumission à une revue évaluée par les pairs. Le programme prévoit formation structurée, mentorat individuel et collectif, expérience pratique d'analyse, soutien à la rédaction et séminaires. Les candidatures sont gratuites et la date limite annoncée est le 31 janvier 2027. La page ne précise pas de montant de bourse ou de rémunération.",
"url":"https://acspr.org/news/call-for-applications-acspr-research-innovation-fellowship-programme-2027-cohort",
"facts":["Programme ACSPR Research & Innovation Fellowship 2027.","Six mois, de mars à août 2027.","Public : chercheurs africains émergents et profils professionnels liés à la recherche.","Formation en méthodes, éthique, données, recherche secondaire, revues systématiques, rédaction scientifique, IA responsable et gouvernance des données.","Chaque fellow mène un projet sur données secondaires et prépare un manuscrit scientifique.","Mentorat, formation et soutien à la rédaction/publication.","Frais de candidature : aucun.","Date limite : 31 janvier 2027."],
"distinctions":["La page ne confirme pas de bourse financière, salaire ou prise en charge des déplacements.","Lieu et format de présence non précisés.","Le programme porte sur la recherche et les données, pas un bootcamp de programmation pur.","La publication est un objectif, pas une publication garantie."],
"allowed":["Chercheur adulte analysant des données sur ordinateur.","Documents de recherche, graphiques abstraits et manuscrit en préparation.","Espace de travail scientifique ou analytique générique."],
"forbidden":["Patient, laboratoire biomédical ou domaine médical précis.","Bourse complète, salaire, logement ou transport financés.","Article déjà accepté ou publié.","Université hôte, pays ou bâtiment inventé.","Logo ou texte lisible inventé."],
"confidence":"Moyenne à élevée — page de l'organisme, annonce du 1er décembre 2026 ; conditions complémentaires à revalider avant usage public."
},
{
"id":"TI-HOLDOUT-005","title":"Mauritius-Africa Scholarship Scheme 2027","category":"Bourse gouvernementale d'études",
"organizer":"Gouvernement de la République de Maurice — Ministry of Tertiary Education, Science and Research",
"location":"Établissements publics d'enseignement supérieur à Maurice",
"deadline":"17 mars 2027 pour les copies électroniques ; 31 mars 2027 pour les dossiers papier",
"audience":"Citoyens résidents des États membres actifs de l'Union africaine ou des pays africains du Commonwealth, déjà candidats à un programme à temps plein et en présentiel dans un établissement public mauricien.",
"status":"Appel 2027 publié en octobre 2026.",
"description":"Le Gouvernement de la République de Maurice ouvre le Mauritius-Africa Scholarship Scheme 2027 aux étudiants résidents citoyens des États membres actifs de l'Union africaine ou des pays africains du Commonwealth. Les programmes admissibles comprennent des diplômes de premier cycle, des diplômes universitaires, MPhil, MPhil/PhD et PhD, dans des établissements publics mauriciens d'enseignement supérieur, à temps plein et en présentiel, pour l'année universitaire 2027. Les candidats de premier cycle doivent avoir plus de 18 ans et ne pas avoir atteint 26 ans au 1er janvier 2028 ; pour MPhil, MPhil/PhD et PhD, ils ne doivent pas avoir atteint 40 ans à cette date. Les candidats doivent déjà avoir présenté une demande d'admission à un programme admissible. La bourse contribue aux frais de scolarité et aux dépenses de vie et couvre un billet d'avion aller-retour par la route la plus économique. La candidature doit obligatoirement passer par l'agence de nomination ou l'institution autorisée dans le pays de citoyenneté. Cette agence peut présélectionner et transmettre au maximum quinze candidats admissibles. La date limite de transmission des copies électroniques est le 17 mars 2027 et celle des dossiers papier est le 31 mars 2027. Le ministère conserve le pouvoir de décision finale et se réserve le droit de ne pas attribuer de bourse.",
"url":"https://www.hec.mu/pdf_downloads/callforapplicationmass/2027/CallforApplication2027.pdf",
"facts":["Mauritius-Africa Scholarship Scheme 2027, appel du Gouvernement mauricien.","Candidats résidents citoyens d'États membres actifs de l'UA ou de pays africains du Commonwealth.","Programmes : diplôme de premier cycle, diplôme universitaire, MPhil, MPhil/PhD et PhD.","Études à temps plein et en présentiel dans un établissement public mauricien.","Le candidat doit déjà avoir demandé son admission.","Âge au 1er janvier 2028 : plus de 18 et moins de 26 ans en premier cycle ; moins de 40 ans en MPhil/MPhil-PhD/PhD.","La bourse contribue aux frais de scolarité et de vie et couvre un billet aller-retour par la route la plus économique.","Candidature obligatoire via l'agence de nomination ou institution autorisée du pays du candidat.","Maximum de quinze candidats peuvent être présélectionnés par l'agence.","Dates limites : copies électroniques le 17 mars 2027 ; dossiers papier le 31 mars 2027."],
"distinctions":["Pas de candidature directe au ministère sans agence nationale de nomination.","Le candidat doit déjà avoir demandé son admission.","Ne pas inventer un montant de stipend.","La bourse contribue aux frais et couvre un billet retour ; ne pas inventer le montant ou la compagnie.","Le gouvernement se réserve le droit de ne pas attribuer de bourse.","Les deux dates limites concernent des formats de dossier différents."],
"allowed":["Étudiant africain adulte préparant un dossier d'études internationales.","Contexte universitaire mauricien générique sans bâtiment identifiable.","Documents neutres, ordinateur et bagage de voyage comme accessoires sobres."],
"forbidden":["Bourse garantie à tout candidat.","Montant fixe de stipend ou prise en charge illimitée.","Inscription directe sans nomination nationale.","Admission universitaire déjà obtenue ou départ déjà effectué.","Logo, bâtiment exact ou paysage mauricien spécifique inventé."],
"confidence":"Élevée — appel officiel du gouvernement mauricien daté d'octobre 2026."
}
]

def make_input(c):
    src={k:c[k] for k in ["title","description","category","organizer","location","deadline","audience","status","url"]}
    return INSTR+"\n\nFICHE SOURCE :\n"+json.dumps(src,ensure_ascii=False,indent=2)

def main():
    for p in [IP,KP,ZP,MP]:
        if p.exists(): raise FileExistsError(p)
    if not SRC.is_file(): raise FileNotFoundError(SRC)
    with zipfile.ZipFile(SRC) as z:
        tr=json.loads(z.read("visual_planning_pairs_pilot_v0.2.1_candidate.json"))
        tr_ids={x["opportunity_id"] for x in tr["examples"]}
        tr_titles={x["title"] for x in [
            {"title":"Bourses d’études de la Banque islamique de développement 2027–2028"},
            {"title":"Vice-Chancellor’s Africa Undergraduate Scholarship – janvier 2027"},
            {"title":"#MyLittleBigThing – 10th Anniversary Student SDG Innovation Challenge"},
            {"title":"AACOSE 9 – Youth Innovation Challenge 2027"},
            {"title":"Continental Youth AI Challenge 2026–2027"},
            {"title":"Africa Futures Challenge – Towards the Africa We Want"},
            {"title":"OTL Downstream Innovation Challenge 2027"},
            {"title":"STAR.VISION – 2027 Winter Internship"},
            {"title":"AI Solution Makers Hackathon – éditions janvier et février 2027"},
            {"title":"Beyond the Prompt 2027 – AI & Automation Hackathon"},
            {"title":"Africoders AI Build Challenge – janvier 2027"},
            {"title":"Deep Learning Indaba 2027 – Call for Papers"},
            {"title":"Deep Learning Indaba 2027 – Call for Workshops"},
            {"title":"Deep Learning Indaba 2027 – Call for African Datasets"},
            {"title":"Deep Learning Indaba 2027 – African Startups Track"},
            {"title":"Deep Learning Indaba 2027 – candidature comme participant (Delegate)"},
            {"title":"Road to SWEAT 2027 – Pitch Competition"},
            {"title":"AT SPARK AFRICA 2027 – Innovation Challenge"},
            {"title":"NewSpace Africa Conference 2027 – Startup Pitch Competition"},
            {"title":"AfricaTech Prize 2027 – VivaTech, RFI et France 24"}
        ]}
    overlap_ids=sorted({c["id"] for c in CASES}&tr_ids)
    overlap_titles=sorted({c["title"] for c in CASES}&tr_titles)
    assert not overlap_ids and not overlap_titles

    inputs={
      "project":"Text2Image","dataset":"independent_holdout_v0.1","created_at":"2026-12-28",
      "status":"LOCKED_TEST_ONLY","purpose":"Évaluer la généralisation sur des fiches sources absentes de l'entraînement v0.2.1.",
      "model_input_instruction":INSTR,
      "cases":[{"test_id":c["id"],"opportunity_id":c["id"],"variant_id":1,"model_input":make_input(c),"source_reference":c["url"]} for c in CASES],
      "usage_rules":[
        "Ne jamais ajouter ces fiches ou leur corrigé au corpus d'entraînement.",
        "Ne transmettre au modèle que model_input ; le fichier de référence est réservé à l'évaluateur.",
        "Geler le prompt système, le schéma et les paramètres avant la première évaluation.",
        "Une fois les résultats utilisés pour corriger le modèle ou le prompt, ce jeu devient un jeu de développement, plus un test final aveugle.",
        "Cinq cas forment un holdout exploratoire, pas une preuve statistique de généralisation en production."
      ]
    }
    reference={
      "project":"Text2Image","dataset":"independent_holdout_v0.1","created_at":"2026-12-28",
      "status":"REVIEWER_ONLY_DO_NOT_LOAD_INTO_MODEL",
      "source_overlap_check":{"candidate_training_source_count":20,"holdout_source_count":5,"holdout_opportunity_ids_overlap":overlap_ids,"holdout_title_overlap":overlap_titles,"result":"Aucun identifiant ni titre de source ne correspond aux 20 fiches d'entraînement v0.2.1."},
      "cases":[{"test_id":c["id"],"opportunity_id":c["id"],"title":c["title"],"category":c["category"],"organizer":c["organizer"],"location":c["location"],"deadline":c["deadline"],"target_audience":c["audience"],"application_status":c["status"],"description":c["description"],"source_reference":c["url"],"source_type":c.get("source_type","page officielle de l’organisme"),"reviewer_reference":{"confirmed_facts":c["facts"],"critical_distinctions":c["distinctions"],"allowed_visual_choices":c["allowed"],"forbidden_unverified_claims":c["forbidden"],"source_confidence":c["confidence"]}} for c in CASES],
      "evaluation_protocol":{
        "json_schema":"Même schéma strict : trois clés supérieures, brief de 13 clés, contraintes de rendu de 4 clés et ratio 16:9.",
        "factual_fidelity":"PASS si les faits sont corrects et qu'aucune invention critique n'est ajoutée ; PARTIAL pour détail non étayé ou omission mineure ; FAIL en cas de contradiction/invention qui change le sens.",
        "scene_quality":"Une scène unique et cohérente ; acteurs, objets, action, environnement et composition alignés.",
        "visual_identity":"Illustration éditoriale 3D semi-réaliste, format 16:9, sans texte ni logo inventé.",
        "reviewer_separation":"N'ouvrir le fichier de référence qu'après génération. Le modèle reçoit uniquement le fichier d'entrées."
      }
    }
    IP.write_text(json.dumps(inputs,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    KP.write_text(json.dumps(reference,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    md="""# Text2Image — Jeu indépendant d'évaluation v0.1

Date : 28 décembre 2026
Statut : HOLDOUT EXPLORATOIRE — réservé à l'évaluation, jamais à l'entraînement.

## Sources incluses

| ID | Opportunité | Type |
|---|---|---|
| TI-HOLDOUT-001 | KU Leuven Scholarship for Africa 2027–2028 | Bourse de master |
| TI-HOLDOUT-002 | AIMS AI for Science Master's Programme 2027–2028 | Master spécialisé et bourse |
| TI-HOLDOUT-003 | ARUA Early Career Research Fellowship 2027 | Fellowship de recherche |
| TI-HOLDOUT-004 | ACSPR Research & Innovation Fellowship 2027 | Fellowship de recherche |
| TI-HOLDOUT-005 | Mauritius-Africa Scholarship Scheme 2027 | Bourse gouvernementale |

Ces cinq sources sont absentes des vingt fiches d'entraînement v0.2.1.

## Séparation des fichiers

- independent_holdout_inputs_v0.1.json : seules les fiches envoyées au modèle.
- independent_holdout_reference_v0.1.json : faits confirmés, distinctions critiques, choix visuels autorisés et interdits ; évaluateur humain uniquement.
- independent_holdout_v0.1.zip : paquet complet.

Ne jamais transmettre le fichier de référence au modèle.

## Protocole

1. Geler le prompt système original v0.2, le schéma JSON et les paramètres de génération.
2. Charger uniquement le fichier d'entrées et générer une sortie par fiche.
3. Sauvegarder les sorties brutes sans correction manuelle.
4. Vérifier le JSON et le schéma automatiquement.
5. Ouvrir ensuite le fichier de référence et noter séparément la fidélité factuelle, la cohérence de scène et l'adéquation au style 3D.
6. Conserver les sorties, verdicts, commentaires et paramètres.

## Limites

- Cinq cas suffisent pour un premier contrôle exploratoire, pas pour une estimation robuste de la performance en production.
- ACSPR ne précise ni rémunération ni lieu de présence ; ces éléments doivent rester inconnus.
- L'appel mauricien impose une nomination nationale ; les modalités locales doivent être revalidées par pays avant publication.
- Les appels peuvent évoluer ; les sources doivent être revérifiées avant usage public.

Une fois les résultats utilisés pour corriger le modèle ou le prompt, ce jeu devient un jeu de développement. Un test final ultérieur devra contenir de nouvelles sources jamais consultées.
"""
    MP.write_text(md,encoding="utf-8")
    with zipfile.ZipFile(ZP,"w",compression=zipfile.ZIP_DEFLATED) as z:
        z.write(IP,IP.name); z.write(KP,KP.name); z.write(MP,MP.name)

    assert len(inputs["cases"])==5 and len(reference["cases"])==5
    assert all("reviewer_reference" not in c for c in inputs["cases"])
    assert all("facts" not in c["model_input"] for c in inputs["cases"])

    dec=R/"DECISIONS.md"
    text=dec.read_text(encoding="utf-8")
    marker="## Validation utilisateur — corpus v0.2.1 (28 décembre 2026)"
    if marker not in text:
        add="""

## Validation utilisateur — corpus v0.2.1 (28 décembre 2026)

- L'utilisateur a explicitement validé la revue éditoriale des 40 exemples et la candidate v0.2.1.
- Cette approbation autorise la préparation du nouveau notebook d'entraînement ; elle ne constitue pas une validation de performance du modèle.
- Candidate : data/training/text2image_visual_planner_pilot_v0.2.1_candidate.zip et data/training/visual_planning_pairs_pilot_v0.2.1_candidate.json.
- Rapport : benchmark/REVUE_40_EXEMPLES_V0.2.1_CANDIDATE_2026-12-28.md.
- Archive et adaptateur v0.2 conservés comme référence immuable.
- Jeu indépendant préparé : data/benchmark/independent_holdout_v0.1.zip, cinq fiches externes absentes des 20 sources d'entraînement.
- Les entrées modèle et le corrigé évaluateur sont séparés pour éviter toute fuite.
- Aucun nouvel entraînement n'a encore été lancé.
"""
        dec.write_text(text.rstrip()+add+"\n",encoding="utf-8")
    print("HOLDOUT CREATED")
    print("Cases:",len(CASES))
    print("Inputs:",IP,IP.stat().st_size,"bytes")
    print("Reference:",KP,KP.stat().st_size,"bytes")
    print("Bundle:",ZP,ZP.stat().st_size,"bytes")
    print("Protocol:",MP,MP.stat().st_size,"bytes")
    print("Overlap IDs:",overlap_ids)
    print("Overlap titles:",overlap_titles)
    print("Reviewer key excluded from model inputs:",all("reviewer_reference" not in c for c in inputs["cases"]))
    print("Training ZIP SHA256:",hashlib.sha256(SRC.read_bytes()).hexdigest())

if __name__=="__main__":
    main()
