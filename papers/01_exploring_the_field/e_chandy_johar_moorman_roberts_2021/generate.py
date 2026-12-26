"""
Synthetic raw data for:
    Chandy, R. K., Johar, G. V., Moorman, C., & Roberts, J. H. (2021), "Better Marketing for a Better
    World" (editorial), Journal of Marketing, 85(3), 1-9.

What the editorial analyses (paraphrased; the article's web page has no page numbers, so we point
to its headings, notes, Figure 1 and web appendices):
    - a February 2021 survey of the journal's Associate Editors and Advisory Board members:
      44 respondents, three 7-point questions (opening section); the export also holds two
      partial records and one preview run                          -> data/jm_board_survey.csv
    - a text analysis comparing the words in the manuscripts submitted to the special issue with
      a random sample of 184 UN reports on the Sustainable Development Goals and with a
      marketing-management textbook ("How can BMBW Topics Be Studied?", first assumption, notes
      2 and 3); word2vec vectors for the 250 most frequent words, a two-factor principal
      components solution and k-means clustering (Web Appendix 2). The special issue received 239
      submissions (opening section); how many of them were analysed is not stated, we use all.
      The register below has 240 submission rows: one withdrawn earlier version of a
      resubmitted manuscript is still listed.
                                                                   -> data/documents.csv,
                                                                      data/document_term_counts.csv,
                                                                      data/term_vectors.csv,
                                                                      data/term_coding.csv
    - Figure 1: a 2x2 framework (good for the firm x good for the world). The editorial does not
      code any documents with it; data/submission_coding.csv is an operationalisation extension.
Answer key (not part of any real delivery): data/answer_key_documents.csv.

The manuscripts are confidential and the UN reports and textbook are copyrighted, so no text is
shipped: the files are what an analyst holds after cleaning (term counts) and after training the
embedding (term vectors). All counts and vectors are synthetic.

Run from anywhere:
    python generate.py
It writes data/*.csv, data/codebook.csv and DATA_DICTIONARY.md next to this file.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _p in [HERE, *HERE.parents]:  # find the repo's common/ folder from any depth
    if (_p / "common" / "msdata.py").exists():
        sys.path.insert(0, str(_p / "common"))
        break

import numpy as np
import pandas as pd

import msdata as ms

TITLE = "Chandy, Johar, Moorman & Roberts (2021), Better Marketing for a Better World"
SEED = 20270211
PAPER_DIR, DATA_DIR = ms.paths(__file__)

# --------------------------------------------------------------------------- #
# 1. Design constants
# --------------------------------------------------------------------------- #
N_SUBMISSIONS = 239      # opening section: record number of submissions to the special issue
N_UN = 184               # text analysis: random sample of UN reports on the SDGs
N_CHAPTERS = 22          # assumed: the textbook is delivered chapter by chapter
EMB_DIM = 100            # Web Appendix 2: 100 latent dimensions
# Survey (opening section): 44 respondents; Q1 mean 6.34 with more than 60% at 7; over 80% at 4 or
# below on Q2 and Q3. Exact answer distributions below are assumed but reproduce those statistics.
Q1_COUNTS = {7: 27, 6: 9, 5: 5, 4: 2, 3: 1}
Q2_COUNTS = {1: 2, 2: 9, 3: 15, 4: 11, 5: 5, 6: 2}
Q3_COUNTS = {1: 1, 2: 7, 3: 16, 4: 12, 5: 6, 6: 2}

# Text DGP (assumed, calibrated so that the pipeline in README Section 3 gives Web Appendix 2's numbers)
CAL = {
    "L": 0.54,               # discourse tilt: submissions at -L, UN reports at +L
    "dtilt_scale": 0.6,      # how much a submission's topic moves its discourse tilt (SUB_TOPICS, 2nd value)
    "sd_bmbw": 0.08, "sd_un": 0.10,                 # within-corpus spread of the discourse tilt
    "topic_bmbw": 0.80, "sd_topic_bmbw": 0.15,      # submissions: topic tilt = scale x SUB_TOPICS + noise
    "topic_un": 1.00, "sd_topic_un": 0.90,          # UN reports: topic tilt = scale x SDG_TILT + noise
    "shift_textbook": 0.215, "sd_textbook": 0.10, "tb_last": 0.6,   # textbook offset; last two chapters
    "bnd_pos": 0.8,          # boundary documents sit at bnd_pos x L on the other corpus's side
    "eps": 0.35,             # document-term noise (log scale)
    "boost": 0.28,           # corpus-specific vocabulary boosts (multiplies BOOSTS)
    "emb_a": 2.0, "emb_b": 2.0, "emb_noise": 0.35,  # stand-in embedding: signal on 2 axes + noise
}
BOUNDARY = {"bmbw": 2, "un": 2}   # documents written in the other corpus's register (Web Appendix 2: four misfits)

# Vocabulary: lemma;surface forms (first = main form);class;a;b;base frequency
#   a = position on the marketing (-1) to development (+1) axis; b = people/health (-1) to
#   environment/economy (+1) axis. Classes follow the editorial's three-way comparison
#   (stakeholders, activities, outcomes; words sorted in Web Appendix 2 have its class) plus
#   topic, method, concept and general words.
VOCAB = """
consumer;consumer/consumers;stakeholder;-0.95;-0.2;9
customer;customer/customers;stakeholder;-0.95;0.1;8
firm;firm/firms;stakeholder;-0.9;0.2;7
business;business/businesses;stakeholder;-0.75;0.3;6
company;company/companies;stakeholder;-0.8;0.2;5
brand;brand/brands;activity;-0.95;0.1;5
retailer;retailer/retailers;stakeholder;-0.9;0.2;3
manager;manager/managers;stakeholder;-0.85;0.1;3
marketer;marketer/marketers;stakeholder;-0.95;0.0;3
shopper;shopper/shoppers;stakeholder;-0.9;0.0;1.5
seller;seller/sellers;stakeholder;-0.8;0.2;1.5
buyer;buyer/buyers;stakeholder;-0.8;0.1;1.5
employee;employee/employees;stakeholder;-0.5;0.0;2
competitor;competitor/competitors;stakeholder;-0.9;0.2;2
shareholder;shareholder/shareholders;stakeholder;-0.8;0.3;1
investor;investor/investors;stakeholder;-0.4;0.4;1
donor;donor/donors;stakeholder;-0.6;-0.5;2
government;government/governments;stakeholder;0.95;0.2;7
country;country/countries;stakeholder;0.9;0.3;8
woman;women/woman;stakeholder;0.9;-0.6;6
girl;girls/girl;stakeholder;0.9;-0.7;2.5
child;children/child;stakeholder;0.7;-0.7;4
youth;youth;stakeholder;0.9;-0.5;2
community;community/communities;stakeholder;0.8;-0.2;5
population;population/populations;stakeholder;0.8;0.0;4
citizen;citizens/citizen;stakeholder;0.8;-0.1;2
farmer;farmers/farmer;stakeholder;0.85;0.4;2
worker;workers/worker;stakeholder;0.7;0.2;2
migrant;migrants/migrant;stakeholder;0.95;-0.2;1.5
household;household/households;stakeholder;0.4;-0.1;3
institution;institutions/institution;stakeholder;0.8;0.3;3
partner;partners/partner;stakeholder;0.7;0.3;2.5
stakeholder;stakeholders/stakeholder;stakeholder;0.6;0.2;3
organization;organization/organisation;stakeholder;0.7;0.2;3
environment;environment;stakeholder;0.85;0.85;4
people;people;stakeholder;0.5;-0.4;4
ministry;ministry/ministries;stakeholder;0.95;0.3;1.5
decision;decision/decisions;activity;-0.9;0.0;6
control;control;activity;-0.85;0.0;5
price;price/prices;activity;-0.85;0.3;6
pricing;pricing;activity;-0.95;0.3;2
purchase;purchase/purchases;outcome;-0.9;0.1;4
choice;choice/choices;outcome;-0.9;-0.1;4
advertising;advertising;activity;-0.95;0.0;3
promotion;promotion/promotions;activity;-0.8;0.0;2
product;product/products;activity;-0.9;0.2;7
sell;selling/sell;activity;-0.8;0.2;2
buy;buying/buy;activity;-0.8;0.1;2
consumption;consumption;outcome;-0.4;0.3;4
spending;spending;activity;-0.6;0.2;2
offer;offer/offers;activity;-0.7;0.1;2
design;design;activity;-0.5;0.2;2
segment;segment/segments;activity;-0.95;0.1;1.5
channel;channel/channels;activity;-0.9;0.2;2
message;message/messages;activity;-0.8;-0.2;2.5
campaign;campaign/campaigns;activity;-0.6;-0.1;2
donation;donation/donations;activity;-0.6;-0.5;2.5
recommend;recommend;activity;-0.6;0.0;1
adopt;adoption/adopt;activity;-0.4;0.2;2
nudge;nudge/nudges;activity;-0.7;-0.3;1.5
label;label/labels;activity;-0.6;0.0;1.5
marketing;marketing;activity;-1.0;0.0;5
market;market/markets;activity;-0.5;0.3;8
enable;enabling/enable;activity;0.9;0.2;5
encourage;encourage;activity;0.85;0.0;5
guidance;guidance;activity;0.95;0.0;5
ensure;ensure;activity;0.9;0.1;5
promote;promote;activity;0.6;0.0;4
support;support;activity;0.6;0.0;6
strengthen;strengthen;activity;0.95;0.2;3
implement;implementation/implement;activity;0.9;0.2;5
policy;policy/policies;activity;0.85;0.2;8
framework;framework/frameworks;activity;0.6;0.2;4
monitor;monitoring/monitor;activity;0.9;0.2;3
assess;assessment/assess;activity;0.6;0.1;3
coordinate;coordination;activity;0.95;0.2;2
mobilize;mobilize/mobilise;activity;0.95;0.3;1.5
commitment;commitment/commitments;activity;0.85;0.1;2
cooperation;cooperation;activity;0.95;0.3;2.5
partnership;partnership/partnerships;activity;0.85;0.3;3
governance;governance;activity;0.95;0.3;3
action;action/actions;activity;0.7;0.1;5
plan;plan/plans;activity;0.6;0.2;3
agenda;agenda;activity;0.95;0.2;4
target;target/targets;activity;0.5;0.2;5
indicator;indicators/indicator;activity;0.9;0.2;4
programme;program/programme;activity;0.7;0.0;4
initiative;initiative/initiatives;activity;0.7;0.1;3
investment;investment/investments;activity;0.4;0.5;4
finance;financing/finance;outcome;0.6;0.5;3
regulation;regulation/regulations;activity;0.3;0.2;2
advocacy;advocacy;activity;0.9;-0.1;1.5
effect;effect/effects;outcome;-0.9;0.0;9
value;value/values;outcome;-0.8;0.1;6
result;results/result;outcome;-0.8;0.0;6
performance;performance;outcome;-0.7;0.3;4
profit;profit/profits;outcome;-0.85;0.4;3
revenue;revenue/revenues;outcome;-0.8;0.4;2
sales;sales;outcome;-0.9;0.2;4
satisfaction;satisfaction;outcome;-0.9;-0.1;2
loyalty;loyalty;outcome;-0.95;0.0;1.5
welfare;welfare;outcome;0.1;-0.2;3
wellbeing;well-being/wellbeing;outcome;0.0;-0.6;3
outcome;outcomes/outcome;outcome;-0.3;0.0;5
impact;impact/impacts;outcome;0.2;0.2;5
utility;utility;outcome;-0.8;0.1;1
intention;intention/intentions;outcome;-0.95;-0.2;2.5
attitude;attitude/attitudes;outcome;-0.9;-0.3;2
perception;perception/perceptions;outcome;-0.9;-0.2;2
behavior;behavior/behaviour;outcome;-0.6;-0.3;5
engagement;engagement;outcome;0.7;-0.1;5
education;education;outcome;0.85;-0.3;5
growth;growth;outcome;0.75;0.5;5
access;access;activity;0.8;0.1;5
inclusion;inclusion;outcome;0.9;-0.2;3
resilience;resilience;outcome;0.95;0.5;3
empowerment;empowerment;outcome;0.95;-0.5;2
capacity;capacity/capacities;outcome;0.9;0.3;4
development;development;outcome;0.85;0.3;4
progress;progress;outcome;0.9;0.2;4
equality;equality;outcome;0.95;-0.4;3
sustainability;sustainability;outcome;0.5;0.7;4
security;security;outcome;0.85;0.2;3
infrastructure;infrastructure;outcome;0.95;0.6;3
employment;employment;outcome;0.85;0.3;3
livelihood;livelihoods/livelihood;outcome;0.95;0.2;2
participation;participation;outcome;0.8;-0.2;2
protection;protection;outcome;0.8;0.1;3
rights;rights;outcome;0.9;-0.3;3
opportunity;opportunities/opportunity;outcome;0.3;0.2;3
health;health;topic;0.2;-0.85;7
disease;disease/diseases;topic;0.4;-0.8;3
obesity;obesity;topic;-0.3;-0.85;1.5
nutrition;nutrition;topic;0.5;-0.6;2.5
food;food;topic;0.2;-0.2;6
hunger;hunger;topic;0.8;-0.4;2
poverty;poverty;topic;0.6;-0.3;5
income;income;topic;0.2;0.2;4
inequality;inequality/inequalities;topic;0.6;-0.2;3
gender;gender;topic;0.8;-0.6;4
discrimination;discrimination;topic;-0.1;-0.6;2
privacy;privacy;topic;-0.7;-0.4;2
technology;technology/technologies;topic;0.3;0.5;4
digital;digital;topic;0.1;0.5;3
climate;climate;topic;0.7;0.95;5
carbon;carbon;topic;0.3;0.9;2.5
emission;emissions/emission;topic;0.6;0.9;3
energy;energy;topic;0.6;0.85;5
water;water;topic;0.75;0.6;5
waste;waste;topic;0.0;0.8;3
recycling;recycling;topic;-0.3;0.75;2
plastic;plastic/plastics;topic;0.1;0.75;1.5
green;green;topic;-0.2;0.7;2.5
charity;charity/charities;topic;-0.5;-0.5;2
prosocial;prosocial;topic;-0.85;-0.5;2
giving;giving;topic;-0.5;-0.4;1.5
volunteer;volunteering/volunteer;topic;-0.2;-0.5;1
credit;credit;topic;0.0;0.3;2
microfinance;microfinance;topic;0.3;0.2;1
financial;financial;topic;0.1;0.3;4
entrepreneur;entrepreneurs/entrepreneur;topic;0.2;0.3;2
agriculture;agriculture/agricultural;topic;0.85;0.5;3
urban;urban;topic;0.7;0.4;3
rural;rural;topic;0.7;0.1;3
city;cities/city;topic;0.6;0.4;3
transport;transport;topic;0.85;0.6;2
tourism;tourism;topic;0.5;0.5;1.5
ocean;oceans/ocean;topic;0.95;0.9;2
forest;forests/forest;topic;0.95;0.9;2
biodiversity;biodiversity;topic;0.95;0.9;2
sanitation;sanitation;topic;0.95;-0.2;2
vaccine;vaccines/vaccine;topic;0.4;-0.7;1.5
drug;drugs/drug;topic;-0.2;-0.7;1.5
alcohol;alcohol;topic;-0.2;-0.7;1
tobacco;tobacco;topic;0.1;-0.7;1
sustainable;sustainable;topic;0.7;0.6;6
social;social;topic;0.2;-0.3;7
economic;economic;topic;0.5;0.4;6
human;human;topic;0.4;-0.3;4
cost;cost/costs;topic;-0.3;0.3;4
resource;resources/resource;topic;0.4;0.4;5
pandemic;pandemic;topic;0.3;-0.4;2
study;study/studies;method;-0.9;0.0;10
experiment;experiment/experiments;method;-0.95;0.0;5
participant;participants/participant;method;-0.95;-0.2;6
sample;sample/samples;method;-0.8;0.0;4
model;model/models;method;-0.6;0.1;5
analysis;analysis/analyses;method;-0.4;0.0;5
hypothesis;hypothesis/hypotheses;method;-0.95;0.0;3
theory;theory/theories;method;-0.85;0.0;3
evidence;evidence;method;-0.4;0.0;4
research;research;method;-0.6;0.0;8
survey;survey/surveys;method;-0.5;0.0;3
measure;measure/measures;method;-0.6;0.0;4
variable;variables/variable;method;-0.9;0.1;3
regression;regression;method;-0.9;0.1;2
estimate;estimates/estimate;method;-0.7;0.1;3
condition;condition/conditions;method;-0.7;0.0;4
finding;findings/finding;method;-0.6;0.0;4
mechanism;mechanism/mechanisms;method;-0.6;0.0;2
literature;literature;method;-0.85;0.0;3
contribution;contribution/contributions;method;-0.6;0.0;2
implication;implications/implication;method;-0.7;0.0;3
data;data;method;-0.4;0.2;7
segmentation;segmentation;concept;-1.0;0.1;1.5
positioning;positioning;concept;-1.0;0.1;1.5
differentiation;differentiation;concept;-0.95;0.2;1.5
retailing;retailing;concept;-0.95;0.2;1.5
branding;branding;concept;-1.0;0.1;1.5
equity;equity;concept;-0.4;0.0;2
communication;communication/communications;concept;-0.6;-0.1;4
service;service/services;concept;-0.4;0.1;6
quality;quality;concept;-0.5;0.0;4
strategy;strategy/strategies;concept;-0.5;0.2;5
planning;planning;concept;-0.3;0.2;2
mix;mix;concept;-0.8;0.1;1.5
logistics;logistics;concept;-0.6;0.4;1.5
sponsorship;sponsorship;concept;-0.95;0.0;1
salesforce;salesforce;concept;-0.95;0.1;1.5
corporate;corporate;concept;-0.4;0.3;3
responsibility;responsibility;concept;0.2;0.0;2.5
ethics;ethics/ethical;concept;0.0;-0.1;2
united;united;boilerplate;1.0;0.2;4
nations;nations;boilerplate;1.0;0.2;4
sdg;sdgs/sdg;boilerplate;1.0;0.3;4
goal;goals/goal;boilerplate;0.8;0.2;6
global;global;boilerplate;0.7;0.3;6
national;national;boilerplate;0.85;0.2;5
regional;regional;boilerplate;0.85;0.3;4
international;international;boilerplate;0.8;0.3;4
report;report/reports;boilerplate;0.6;0.1;4
review;review;boilerplate;0.5;0.1;3
voluntary;voluntary;boilerplate;0.8;0.1;2
member;member/members;boilerplate;0.7;0.1;3
public;public;boilerplate;0.6;0.0;5
private;private;boilerplate;0.0;0.3;4
sector;sector/sectors;boilerplate;0.6;0.4;5
level;level/levels;boilerplate;0.1;0.1;5
local;local;boilerplate;0.6;0.0;5
system;system/systems;boilerplate;0.5;0.3;5
new;new;general;0.0;0.0;6
use;use;general;0.0;0.0;6
time;time;general;-0.2;0.0;5
increase;increase;general;0.0;0.1;5
change;change;general;0.2;0.2;5
information;information;general;-0.3;0.0;5
role;role;general;0.0;0.0;4
need;need/needs;general;0.3;0.0;5
group;group/groups;general;0.0;-0.1;5
process;process/processes;general;0.2;0.1;4
world;world;general;0.4;0.2;4
life;life;general;0.0;-0.4;3
work;work;general;0.1;0.0;4
year;years/year;general;0.2;0.0;6
high;high;general;0.0;0.0;4
important;important;general;0.0;0.0;4
key;key;general;0.3;0.0;3
"""
BRITISH = {"organisation", "mobilise", "programme", "behaviour"}  # spelling variants
# corpus-specific boosts by word class (log scale, multiplied by CAL["boost"])
BOOSTS = {
    "bmbw": {"method": 1.0, "boilerplate": -1.0},
    "un": {"method": -2.0, "concept": -1.5, "boilerplate": 1.0},
    "textbook": {"method": -1.0, "concept": 1.5, "boilerplate": -1.5},
}
SUB_TOPICS = {  # primary topic -> (topic tilt, discourse tilt); first four topics as in "An Invitation", rest assumed
    "Sustainability and climate": (1.0, 0.1), "Health and well-being": (-1.0, 0.0),
    "Economic and social empowerment": (-0.1, 0.35), "Prosocial behavior and giving": (-0.6, -0.1),
    "Consumer protection and privacy": (-0.3, -0.1), "Discrimination and inclusion": (-0.5, 0.15),
    "Education and financial literacy": (-0.3, 0.1), "Other": (0.0, 0.0),
}
SUB_TOPIC_P = [0.24, 0.20, 0.13, 0.13, 0.10, 0.07, 0.05, 0.08]
SDG_TILT = {1: -0.3, 2: -0.4, 3: -1.2, 4: -0.6, 5: -1.0, 6: 0.6, 7: 1.0, 8: 0.5, 9: 0.6, 10: -0.3,
            11: 0.6, 12: 0.8, 13: 1.2, 14: 1.3, 15: 1.3, 16: -0.1, 17: 0.2}


def parse_vocab() -> pd.DataFrame:
    rows = []
    for line in VOCAB.strip().splitlines():
        lemma, forms, cls, a, b, base = line.split(";")
        rows.append({"lemma": lemma, "forms": forms.split("/"), "word_class": cls,
                     "a": float(a), "b": float(b), "base": float(base)})
    return pd.DataFrame(rows)


COMMENT_CODES = {  # one code per assumption under "How can BMBW Topics Be Studied?"; shares assumed
    "comment_mapping": 0.25, "comment_value_laden": 0.20, "comment_rigor": 0.30,
    "comment_difficult_junior": 0.35, "comment_niche_journals": 0.45,
}


def survey(r: np.random.Generator) -> pd.DataFrame:
    n = sum(Q1_COUNTS.values())  # 44 complete responses
    z1 = r.normal(size=n)
    zg = -0.3 * z1 + np.sqrt(1 - 0.09) * r.normal(size=n)
    z2 = 0.8 * zg + 0.6 * r.normal(size=n)
    z3 = 0.8 * zg + 0.6 * r.normal(size=n)

    def assign(z, counts):
        vals = np.repeat(sorted(counts), [counts[k] for k in sorted(counts)])
        out = np.empty(n, dtype=int)
        out[np.argsort(z)] = vals
        return out

    q1, q2, q3 = assign(z1, Q1_COUNTS), assign(z2, Q2_COUNTS), assign(z3, Q3_COUNTS)
    role = np.array(["Associate Editor"] * 34 + ["Advisory Board"] * 10)[r.permutation(n)]
    comment = (r.random(n) < 0.35 + 0.08 * (q1 - 5) + 0.05 * (4 - q2)).astype(int)
    done = pd.DataFrame({"status": "complete", "role": role, "q1_importance": q1,
                         "q2_degree_addressed": q2, "q3_effectiveness": q3, "left_comment": comment})
    # two respondents stopped after the first question; one preview run by the survey administrator
    part = pd.DataFrame({"status": "partial", "role": ["Associate Editor", "Advisory Board"],
                         "q1_importance": [7, 6], "q2_degree_addressed": [np.nan, np.nan],
                         "q3_effectiveness": [np.nan, np.nan], "left_comment": [0, 0]})
    prev = pd.DataFrame({"status": "preview", "role": [None], "q1_importance": [4],
                         "q2_degree_addressed": [4], "q3_effectiveness": [4], "left_comment": [0]})
    df = pd.concat([done, part, prev], ignore_index=True)
    for c, p_ in COMMENT_CODES.items():
        df[c] = np.where(df["left_comment"] == 1, (r.random(len(df)) < p_).astype(int), 0)
    # timestamps: preview before launch; responses spread over February 2021 (assumed launch 8 Feb)
    t0 = pd.Timestamp("2021-02-08 09:00")
    mins = np.r_[r.gamma(1.2, 3.5 * 24 * 60, len(done) + len(part)), -3 * 24 * 60].clip(-1e9, 19 * 24 * 60)
    df["submitted_at"] = (t0 + pd.to_timedelta(np.round(mins), unit="m")).strftime("%Y-%m-%d %H:%M")
    df = df.sort_values("submitted_at", kind="stable").reset_index(drop=True)
    df.insert(0, "response_id", ms.ids("R", len(df), width=2))
    for c in ["q2_degree_addressed", "q3_effectiveness"]:
        df[c] = df[c].astype("Int64")
    cols = ["response_id", "submitted_at", "status", "role", "q1_importance", "q2_degree_addressed",
            "q3_effectiveness", "left_comment", *COMMENT_CODES]
    return df[cols]


def build(r: np.random.Generator, cal: dict | None = None) -> dict[str, pd.DataFrame]:
    P = dict(CAL)
    if cal:
        P.update(cal)
    voc = parse_vocab()
    V = len(voc)
    a, b = voc["a"].to_numpy(), voc["b"].to_numpy()
    cls = voc["word_class"].to_numpy()

    # ---- documents -----------------------------------------------------------------------------
    nb, nu, nt = N_SUBMISSIONS + 1, N_UN, N_CHAPTERS  # + 1 withdrawn earlier version
    corpus = np.array(["bmbw"] * nb + ["un"] * nu + ["textbook"] * nt)
    D = len(corpus)
    topic = r.choice(list(SUB_TOPICS), nb, p=SUB_TOPIC_P)
    method = r.choice(["Lab or online experiments", "Field experiment", "Survey", "Archival or secondary data",
                       "Analytical model", "Qualitative or mixed"], nb, p=[0.36, 0.12, 0.12, 0.24, 0.08, 0.08])
    region = r.choice(["United States or Canada", "Europe", "Emerging markets", "Multi-country", "Not specified"],
                      nb, p=[0.46, 0.14, 0.18, 0.10, 0.12])
    sdg = r.choice(np.arange(1, 19), nu, p=np.r_[np.full(17, 0.8 / 17), 0.2])  # 18 = several goals
    lam = np.empty(D)
    mu = np.empty(D)
    t_tilt = np.array([SUB_TOPICS[t][0] for t in topic])
    d_tilt = np.array([SUB_TOPICS[t][1] for t in topic])
    lam[:nb] = -P["L"] + P["dtilt_scale"] * d_tilt + r.normal(0, P["sd_bmbw"], nb)
    mu[:nb] = P["topic_bmbw"] * t_tilt + r.normal(0, P["sd_topic_bmbw"], nb)
    lam[nb:nb + nu] = P["L"] + r.normal(0, P["sd_un"], nu)
    mu[nb:nb + nu] = P["topic_un"] * np.array([SDG_TILT.get(g, 0.0) for g in sdg]) + r.normal(0, P["sd_topic_un"], nu)
    ch = np.arange(1, nt + 1)
    lam[nb + nu:] = -P["L"] + P["shift_textbook"] + P["tb_last"] * (ch >= nt - 1) + r.normal(0, P["sd_textbook"], nt)
    mu[nb + nu:] = r.normal(0, 0.15, nt)
    # boundary documents: two submissions written like policy reports (UN register), two UN reports
    # about consumer markets written in plain business language (no corpus-specific register)
    register = corpus.copy()
    bnd = np.zeros(D, dtype=int)
    bi = r.choice(np.flatnonzero(topic == "Economic and social empowerment"), BOUNDARY["bmbw"], replace=False)
    ui = nb + r.choice(np.flatnonzero(np.isin(sdg, [12, 8, 3])), BOUNDARY["un"], replace=False)
    lam[bi] = P["L"] * P["bnd_pos"] + r.normal(0, 0.05, len(bi))
    lam[ui] = -P["L"] * P["bnd_pos"] + r.normal(0, 0.05, len(ui))
    register[bi] = "un"
    register[ui] = "none"
    bnd[bi] = 1
    bnd[ui] = 1

    # ---- term probabilities and counts ----------------------------------------------------------
    boost = np.zeros((D, V))
    for c_, bd in BOOSTS.items():
        rows_ = register == c_
        for k_, v_ in bd.items():
            boost[np.ix_(rows_, cls == k_)] = P["boost"] * v_
    logp = (np.log(voc["base"].to_numpy())[None, :] + lam[:, None] * a[None, :] + mu[:, None] * b[None, :]
            + boost + r.normal(0, P["eps"], (D, V)))
    prob = np.exp(logp - logp.max(1, keepdims=True))
    prob /= prob.sum(1, keepdims=True)
    n_tok = np.r_[r.lognormal(np.log(3500), 0.30, nb), r.lognormal(np.log(2200), 0.85, nu),
                  r.lognormal(np.log(3000), 0.20, nt)].astype(int)
    n_tok = np.maximum(n_tok, 150)
    counts = np.vstack([r.multinomial(n_tok[d], prob[d]) for d in range(D)])
    # near-duplicate: one manuscript was withdrawn and resubmitted later under a new number;
    # the withdrawn earlier version (dup_w) stays in the submission-system export
    dup_w, dup_v = np.sort(r.choice(np.flatnonzero((corpus == "bmbw") & (bnd == 0)), 2, replace=False))
    n_tok[dup_w] = int(n_tok[dup_v] * 0.97)
    topic[dup_w], method[dup_w], region[dup_w] = topic[dup_v], method[dup_v], region[dup_v]
    lam[dup_w], mu[dup_w] = lam[dup_v], mu[dup_v]

    # split lemma counts into surface forms (plural/singular share varies by document;
    # British spellings are common in UN reports, rare in submissions, absent in the textbook)
    brit = {"bmbw": 0.12, "un": 0.80, "textbook": 0.0}
    rec = []
    for j, row in voc.iterrows():
        forms = row["forms"]
        cj = counts[:, j]
        if len(forms) == 1:
            rec.append((forms[0], j, cj))
            continue
        if forms[1] in BRITISH or forms[0] in BRITISH:
            p_b = np.array([brit[c_] for c_ in corpus])
            p_first = 1 - p_b if forms[1] in BRITISH else p_b
        else:
            p_first = r.beta(6, 4, D)
        c1 = r.binomial(cj, p_first)
        rec.append((forms[0], j, c1))
        rec.append((forms[1], j, cj - c1))
    terms = [t for t, _, _ in rec]
    lemma_of = np.array([j for _, j, _ in rec])
    tc = np.column_stack([c for _, _, c in rec])  # D x n_forms
    tc[dup_w] = r.multinomial(n_tok[dup_w], tc[dup_v] / tc[dup_v].sum())  # same wording, lightly edited

    doc_ids = np.array(ms.ids("S", nb, width=3) + ms.ids("U", nu, width=3) + ms.ids("T", nt, width=2))
    order = r.permutation(len(terms))  # deliver terms in no particular order
    di, ti = np.nonzero(tc[:, order])
    term_counts = pd.DataFrame({"doc_id": doc_ids[di], "term": np.array(terms)[order][ti],
                                "count": tc[:, order][di, ti]})
    term_counts = term_counts.sort_values(["doc_id", "term"]).reset_index(drop=True)

    # ---- embedding (stand-in for the trained word2vec model) ------------------------------------
    Q, _ = np.linalg.qr(r.normal(size=(EMB_DIM, EMB_DIM)))
    lem_vec = (P["emb_a"] * a[:, None] * Q[:, 0][None, :] + P["emb_b"] * b[:, None] * Q[:, 1][None, :]
               + r.normal(0, P["emb_noise"], (V, EMB_DIM)))
    form_vec = lem_vec[lemma_of] + r.normal(0, 0.10, (len(terms), EMB_DIM))
    vec = pd.DataFrame({
        "term": np.repeat(terms, EMB_DIM), "dim": np.tile(np.arange(1, EMB_DIM + 1), len(terms)),
        "value": form_vec.ravel(),
    }).sort_values(["term", "dim"]).reset_index(drop=True)
    coding = pd.DataFrame({"term": terms, "word_class": cls[lemma_of]}).sort_values("term").reset_index(drop=True)
    # "branding" is drawn as a textbook concept above, but the article counts it among the activities
    coding.loc[coding["term"] == "branding", "word_class"] = "activity"

    # ---- document metadata ------------------------------------------------------------------------
    n_clean = (n_tok / r.uniform(0.40, 0.50, D)).astype(int)  # the 390 retained forms cover 40-50% of tokens
    pages = np.where(corpus == "un", np.clip(np.round(n_clean / r.uniform(150, 220, D)), 2, 400), np.nan)
    docs = pd.DataFrame({
        "doc_id": doc_ids,
        "corpus": np.select([corpus == "bmbw", corpus == "un"], ["BMBW submission", "UN SDG report"], "Textbook chapter"),
        "submission_status": np.r_[np.where(np.arange(nb) == dup_w, "withdrawn", "submitted"), np.full(nu + nt, None)],
        "primary_topic": np.r_[topic, np.full(nu + nt, None)],
        "primary_method": np.r_[method, np.full(nu + nt, None)],
        "context_region": np.r_[region, np.full(nu + nt, None)],
        "sdg_goal": pd.array(np.r_[np.full(nb, -1), np.where(sdg == 18, -1, sdg), np.full(nt, -1)], dtype="Int64"),
        "publication_year": pd.array(np.r_[np.full(nb, -1), r.integers(2016, 2021, nu), np.full(nt, 2011)], dtype="Int64"),
        "chapter_number": pd.array(np.r_[np.full(nb + nu, -1), ch], dtype="Int64"),
        "pages": pd.array(pages, dtype="Int64"),
        "n_tokens_clean": n_clean,
    })
    for c_ in ["sdg_goal", "publication_year", "chapter_number"]:
        docs.loc[docs[c_] == -1, c_] = pd.NA
    docs["sdg_scope"] = np.r_[np.full(nb, None), np.where(sdg == 18, "several goals", "single goal"), np.full(nt, None)]

    # ---- Figure 1 coding of submissions (operationalisation extension) --------------------------
    cell_p = {"Win-Win": 0.50, "Lose-Win": 0.22, "Win-Lose": 0.18, "Lose-Lose": 0.10}
    true_cell = r.choice(list(cell_p), nb, p=list(cell_p.values())).astype(object)
    true_cell[dup_w] = None  # the withdrawn version is not coded
    firm_true = np.isin(true_cell, ["Win-Win", "Win-Lose"])
    soc_true = np.isin(true_cell, ["Win-Win", "Lose-Win"])
    crow = []
    for coder in ["A", "B"]:
        for i in range(nb):
            if i == dup_w:
                continue
            out = []
            for tv in (firm_true[i], soc_true[i]):
                u = r.random()
                out.append(("good" if tv else "bad") if u < 0.90 else (("bad" if tv else "good") if u < 0.96 else "unclear"))
            crow.append({"doc_id": doc_ids[i], "coder": coder, "firm_outcome": out[0], "world_outcome": out[1]})
    sub_coding = pd.DataFrame(crow).sort_values(["doc_id", "coder"]).reset_index(drop=True)

    key = pd.DataFrame({
        "doc_id": doc_ids, "discourse_tilt": lam, "topic_tilt": mu, "boundary_document": bnd,
        "resubmitted_as": np.where(np.arange(D) == dup_w, doc_ids[dup_v], None),
        "true_figure1_cell": np.r_[true_cell, np.full(nu + nt, None)],
    })
    return {
        "jm_board_survey.csv": survey(r),
        "documents.csv": docs,
        "document_term_counts.csv": term_counts,
        "term_vectors.csv": vec,
        "term_coding.csv": coding,
        "submission_coding.csv": sub_coding,
        "answer_key_documents.csv": key,
    }


CODEBOOK = {
    "jm_board_survey.csv": {
        "description": "One row per response record in the export of the February 2021 survey of the journal's "
                       "Associate Editors and Advisory Board members (complete, partial and preview records).",
        "mimics": "Online survey platform export (question wording paraphrased; open-ended answers coded by a "
                  "research assistant, text not shipped)",
        "unit": "response record",
        "key": ["response_id"],
        "columns": {
            "response_id": "Synthetic response identifier (in order of submission)",
            "submitted_at": ("Time the record was submitted", "YYYY-MM-DD HH:MM"),
            "status": {"desc": "Record status in the export", "values": "complete / partial (stopped after the first question) / preview (administrator's test run)"},
            "role": {"desc": "Board role (missing for the preview run)", "values": "Associate Editor / Advisory Board"},
            "q1_importance": {"desc": "Importance of better-world research for the marketing discipline (wording paraphrased)", "values": "1-7 (higher = more important; anchors assumed)"},
            "q2_degree_addressed": {"desc": "Extent to which marketing research has covered better-world topics so far (wording paraphrased)", "values": "1-7 (higher = more; anchors assumed)"},
            "q3_effectiveness": {"desc": "How well marketing research has dealt with better-world topics so far (wording paraphrased)", "values": "1-7 (higher = better; anchors assumed)"},
            "left_comment": {"desc": "Respondent wrote an open-ended comment", "values": "0/1"},
            "comment_mapping": {"desc": "Comment: better-world topics do not fit marketing's usual concepts", "values": "0/1"},
            "comment_value_laden": {"desc": "Comment: such work is driven by values more than by science", "values": "0/1"},
            "comment_rigor": {"desc": "Comment: such work is seen as less rigorous", "values": "0/1"},
            "comment_difficult_junior": {"desc": "Comment: such work is hard to do, above all early in a career", "values": "0/1"},
            "comment_niche_journals": {"desc": "Comment: such work is placed only in specialised journals", "values": "0/1"},
        },
    },
    "documents.csv": {
        "description": "One row per document in the text analysis: special-issue submissions, sampled UN reports on "
                       "the Sustainable Development Goals, and textbook chapters.",
        "mimics": "Document register kept by the analyst (submission system export, UN publication list, textbook)",
        "unit": "document",
        "key": ["doc_id"],
        "columns": {
            "doc_id": "Synthetic document identifier (S = submission, U = UN report, T = textbook chapter)",
            "corpus": {"desc": "Corpus", "values": "BMBW submission / UN SDG report / Textbook chapter"},
            "submission_status": {"desc": "Status in the submission system (submissions only)", "values": "submitted / withdrawn"},
            "primary_topic": "Submission's primary topic (submissions only; assumed categories)",
            "primary_method": "Submission's primary method (submissions only; assumed categories)",
            "context_region": "Where the submission's data come from (submissions only)",
            "sdg_goal": ("Sustainable Development Goal addressed; missing for submissions, textbook and multi-goal reports", "1-17"),
            "sdg_scope": {"desc": "Whether a UN report addresses one goal or several", "values": "single goal / several goals"},
            "publication_year": "Publication year (UN reports, textbook)",
            "chapter_number": "Textbook chapter number",
            "pages": ("Length of the UN report", "pages"),
            "n_tokens_clean": ("Tokens after cleaning (stop words removed), all words, not only the terms in document_term_counts.csv", "tokens"),
        },
    },
    "document_term_counts.csv": {
        "description": "One row per document and term with a non-zero count, after cleaning. Terms are surface "
                       "forms: singular/plural and British/American spellings are not merged.",
        "mimics": "Document-term matrix exported from the text-cleaning step (long format)",
        "unit": "document-term",
        "key": ["doc_id", "term"],
        "columns": {
            "doc_id": "Document identifier (links documents.csv)",
            "term": "Cleaned word (surface form)",
            "count": ("Number of occurrences in the document", "count"),
        },
    },
    "term_vectors.csv": {
        "description": "One row per term and embedding dimension: the 100-dimensional word vectors of the trained "
                       "word2vec model (long format; pivot to a terms x 100 matrix).",
        "mimics": "Word-embedding model output (word2vec, 100 dimensions), stand-in for the unshareable text",
        "unit": "term-dimension",
        "key": ["term", "dim"],
        "columns": {
            "term": "Cleaned word (surface form; links document_term_counts.csv)",
            "dim": ("Embedding dimension", "1-100"),
            "value": "Coordinate of the term on the dimension",
        },
    },
    "term_coding.csv": {
        "description": "One row per term: the analyst's coding of words into the classes used to compare corpora.",
        "mimics": "Research assistant's coding sheet (assumed: Web Appendix 2 prints only the top five words per class and source)",
        "unit": "term",
        "key": ["term"],
        "columns": {
            "term": "Cleaned word (surface form)",
            "word_class": {"desc": "Word class", "values": "stakeholder / activity / outcome / topic / method / concept / boilerplate / general"},
        },
    },
    "submission_coding.csv": {
        "description": "OPERATIONALISATION EXTENSION (not in the editorial): two coders place each submission in "
                       "the editorial's Figure 1 (good for the firm x good for the world).",
        "mimics": "Double-coded content-analysis sheet",
        "unit": "submission-coder",
        "key": ["doc_id", "coder"],
        "columns": {
            "doc_id": "Submission identifier (links documents.csv)",
            "coder": {"desc": "Coder", "values": "A / B"},
            "firm_outcome": {"desc": "Long-run outcome of the studied marketing action for the firm", "values": "good / bad / unclear"},
            "world_outcome": {"desc": "Long-run outcome of the studied marketing action for the world", "values": "good / bad / unclear"},
        },
    },
    "answer_key_documents.csv": {
        "description": "ANSWER KEY (not raw data): latent positions used to generate each document's words.",
        "mimics": "Not a real source: the known data-generating process",
        "unit": "document",
        "key": ["doc_id"],
        "columns": {
            "doc_id": "Document identifier",
            "discourse_tilt": "Latent position from marketing (negative) to development (positive) language",
            "topic_tilt": "Latent position from people/health (negative) to environment/economy (positive) topics",
            "boundary_document": {"desc": "Written in the other corpus's register on purpose", "values": "0/1"},
            "resubmitted_as": "For the withdrawn earlier version: the manuscript it was resubmitted as",
            "true_figure1_cell": {"desc": "True Figure 1 cell (submissions only; the firm's side comes first)", "values": "Win-Win / Win-Lose / Lose-Win / Lose-Lose"},
        },
    },
}


def main() -> None:
    r = ms.rng(SEED)
    for name, df in build(r).items():
        ms.save_csv(df, DATA_DIR, name, decimals=4)
    ms.write_documentation(
        PAPER_DIR, DATA_DIR, CODEBOOK, TITLE,
        purpose="mimic the *structure* of the raw data"
                " behind the editorial's two small analyses (a board survey and a text analysis)",
    )


if __name__ == "__main__":
    main()
