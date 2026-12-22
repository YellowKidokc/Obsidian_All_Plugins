// SPEC.MIND_MAP_ONTOLOGY, docs/mind-map-ontology @ 04b397b
export const paperSlots = [
  ['API_01_CLAIMS','Reasoning claims, premises and conclusions','depends_on presupposes'],
  ['API_02_DEFINITIONS','Language terms, definitions, etymology, Greek and Hebrew','defines qualifies'],
  ['API_03_PROOFS','Mathematical proofs and derivations','derived_from'],
  ['API_04_EVIDENCE','Evidence and distinct observations','supports independently_confirms'],
  ['API_05_ADVERSARY','Apologetics objections and counterexamples','challenges contradicts'],
  ['API_06_ORBITS','Historical and Scripture people, places, things and events','belongs_to fulfills'],
  ['API_07_BRIDGES','Cross-domain connections only','corresponds_to'],
  ['API_08_AXIOMS','Foundational commitments','presupposes derived_from'],
  ['API_09_FORMAL_SCOPE','Review boundaries and what is not claimed','qualifies'],
  ['API_10_REVIEW','Review corrections and failures','revises replaces'],
  ['API_11_FORMAL','Academic citations and intellectual lineage','cites'],
  ['API_12_PLAIN','Everyday explanations for every object without repeating the term. Include personal stories','illustrates'],
  ['API_13_MEQ','Assign order and Law where provided. Connect to the Ten Laws only with evidence','corresponds_to'],
  ['API_14_CONSILIENCE','Independent convergence within the paper. No new objects','independently_confirms']
];
export const seriesSlots = [
  ['SAPI_IDENTITY','Propose same-object merges across papers retaining a single permanent ID'],
  ['SAPI_CROSSLINK','Link papers using depends_on, supports and corresponds_to'],
  ['SAPI_CONTRADICTION','Find undeclared contradictions between papers'],
  ['SAPI_DEPENDENCY','Trace consequences if each premise fails'],
  ['SAPI_CONSILIENCE','Test independence of convergent evidence across papers and truth orders'],
  ['SAPI_WORLDVIEW','Compare rival explanations against identical objects and identify unique predictions'],
  ['SAPI_QUESTIONS','Map every question to answers or mark unanswered']
];
export const operations=['derivation','investigation','convergence','inversion','uniqueness'];
