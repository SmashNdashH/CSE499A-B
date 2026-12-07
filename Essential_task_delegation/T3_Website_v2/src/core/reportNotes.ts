// What is known to be wrong in the six reports of the offline proof run (11 Nov). The list follows
// the report system's own README ("Practice run 5", "Quality problems"); the proof run's reports
// are the same as that run's, word for word. One entry is not in that README, the hall as a
// "temporary command center": the run's call log (llm_calls.jsonl) shows the phrase first in the
// model's own answer and in none of its inputs. Each entry was checked against the report text.
// `npm run selfcheck` fails if a phrase is no longer in any report.
export const REPORTS = [
  ['Expert_team_report.txt', 'Expert team'],
  ['Alerts_team_report_for_social_media.txt', 'Alerts team'],
  ['Emergency_team_report.txt', 'Emergency team'],
  ['Emergency_service_human_resource_allocation.txt', 'Resource allocation'],
  ['Public_community_report.txt', 'Public community'],
  ['Reconstruction_plan.txt', 'Reconstruction plan'],
] as const;

const MAP_READING = 'A wrong reading of the map, repeated across reports: the same run grades four streets G4 or G5, with heavy damage or collapse.';
const OWN_NUMBERS = 'These staff, team and vehicle numbers are the model\'s own plan. No input gives them.';

/** Wrong words, marked wherever they occur in a report. */
export const KNOWN_ERRORS = [
  { phrase: '123456789', note: 'The model made this hotline number up. No contact detail was in its inputs, and the report system\'s own rule is to write "not available offline" for contact details.' },
  { phrase: 'temporary command center', note: 'The model made up the hall\'s role as a command centre. No input says so.' },
  { phrase: 'No high-risk zones were detected', note: MAP_READING },
  { phrase: 'no high-risk zones were identified', note: MAP_READING },
  { phrase: 'no dangerous zones', note: MAP_READING },
  { phrase: 'no additional medical points are required', note: MAP_READING },
  { phrase: 'The hurricane in Picture5.png', note: 'The disaster was an earthquake. The model calls this photo a hurricane.' },
  { phrase: 'water inundation', note: 'Given as a reason for the grade; it comes from the photo the model called a hurricane.' },
  { phrase: 'the collapsed bridge on South Central Asaichi Street', note: 'No input places the bridge on this street.' },
  { phrase: 'In South Central Asaichi Street, deploy', note: 'A mix-up: this sentence sends the medical staff to South Central Asaichi Street and, in the same breath, to unaffected areas like the hall.' },
  { phrase: '10 medical professionals', note: OWN_NUMBERS },
  { phrase: '3 Light, 2 Medium, and 1 Heavy', note: OWN_NUMBERS },
  { phrase: '10 vehicles', note: OWN_NUMBERS },
  { phrase: '[EMS98-rc-grade-5]', note: 'A real guideline passage, but one the model was never shown: no search of the run returned it.' },
];

const SAME_TWICE = 'The Introduction and the Current Situation say almost the same thing.';
const CITES_NONE = 'This report was given guideline passages and cites none of them.';

/** Known problems with no single wrong phrase to mark: something left out, a whole section, or the run's labelled map. */
export const REPORT_NOTES: Record<string, string[]> = {
  'Expert_team_report.txt': [
    'The concrete bridge of Picture3.png has no line under "Disaster grade of each location" and no label on the map. Only its description gives it a grade (G5).',
    'This report\'s grades were also drawn as labels on a map, which this site doesn\'t show. Only the hall\'s and Hama Street\'s labels are in the right place; the labels of the other streets are not on their streets.',
  ],
  'Emergency_team_report.txt': ['This report was given guideline passages. It mentions the Sphere Handbook and INSARAG by title, but cites no passage.'],
  'Emergency_service_human_resource_allocation.txt': [SAME_TWICE, CITES_NONE],
  'Public_community_report.txt': [SAME_TWICE, CITES_NONE],
  'Reconstruction_plan.txt': [
    'Not an error in the text: the appendix names the guideline passages this report used. They are real, and each came from this report\'s own searches, but they are written without square brackets, so the run\'s own check doesn\'t count them as citations.',
  ],
};

// Our own reports of 20 Nov (run 4): wrong words, checked on 7 Dec against the facts the reports were
// written from, the photos, the damage map (public/reports/c4/*/c4_map.png) and our 7B's two photo
// descriptions in the run's llm_calls.jsonl. Every number in them passed the number check, so these are
// all wording. `npm run selfcheck` fails if a phrase is no longer in one of its pair's reports.
const FLOOD = 'The disaster was an earthquake, and the after-photo shows no water. Our 7B described the photo as a flood, and the reports carried that on.';
const NO_ROADS = 'The damage map grades buildings only, so the facts say nothing about roads or open ground. This repeats our 7B\'s description of the before-photo.';
const PER_AREA = 'The 32 destroyed and 11 damaged buildings are counts for the whole photo. The facts give no count per area, and the damage map shows destroyed buildings all over the photo, only about one in five of them in the north-west.';
const AS_DONE = 'Nothing has been set up or started. The system only suggests where help could go; the model wrote the plan as if it had already happened.';
const CONTACT = 'There is no hotline or website. No input gave contact details.';
const SAFE = 'Being far from mapped damage doesn\'t make a place safe. The safe areas are suggestions, to be checked on the ground before use.';

/** Wrong words in our own reports, per test pair (the folder name under public/reports/c4/). */
export const OUR_ERRORS: Record<string, { phrase: string; note: string }[]> = {
  turkey_earthquake4_post_327: [
    { phrase: 'with no visible impacts on the road network or open-space ground', note: NO_ROADS },
    { phrase: 'Roads appear inundated, with visible water accumulation disrupting their surface', note: FLOOD },
    { phrase: 'Open-space ground shows signs of flooding as well, with water pooling in areas that were previously dry', note: FLOOD },
    { phrase: 'inundation of roads and open-space ground', note: FLOOD },
    { phrase: 'inundation of roads observed in the post-earthquake photo', note: FLOOD },
    { phrase: 'clearing inundated roads', note: FLOOD },
    { phrase: 'waterlogged zones', note: FLOOD },
    { phrase: 'pumps to address waterlogging', note: FLOOD },
    { phrase: 'in the north-west of the photo', note: PER_AREA },
    { phrase: 'in the west and north-east of the photo', note: PER_AREA },
    { phrase: 'Emergency shelters were established in safe areas, and medical points were set up in the south-east', note: AS_DONE },
    { phrase: 'Debris removal and safety assessments are underway', note: AS_DONE },
    { phrase: 'Emergency responders are working to clear debris and stabilize partially collapsed structures in these zones', note: AS_DONE },
    { phrase: 'temporary shelters and medical facilities have been established in safe areas to the south-east', note: AS_DONE },
    { phrase: 'Our teams are actively working', note: AS_DONE },
    { phrase: 'Temporary shelters and medical facilities are in place', note: AS_DONE },
    { phrase: 'stay indoors', note: 'No input gives this advice. After an earthquake, staying inside a damaged building can be unsafe.' },
    { phrase: 'please contact our emergency hotline or visit our website for updates', note: CONTACT },
    { phrase: 'These areas show visible signs of structural compromise, such as cracks and partial collapses', note: 'No input describes cracks, and cracks can\'t be seen at this photo\'s resolution. The map gives one grade per building, nothing more.' },
    { phrase: 'ensuring safety for displaced populations', note: SAFE },
    { phrase: 'ensuring safety for medical staff and patients', note: SAFE },
    { phrase: 'ensuring safety for emergency responders', note: SAFE },
  ],
  santa_rosa_wildfire_00000155_post_disaster: [
    { phrase: 'The pre-disaster photo shows significant damage to the built environment, with numerous buildings destroyed and debris scattered throughout the area', note: 'The before-photo was taken before the fire, so it can\'t show burned buildings. Our 7B described it as already burned.' },
    { phrase: 'evident from reduced spectral reflectance consistent with burning', note: 'Part of the same description of the before-photo as already burned.' },
    { phrase: 'with no visible vegetation or open-space ground remaining', note: 'The after-photo shows many green trees and an unburned neighbourhood in the west. This repeats our 7B\'s description of the photo, not the facts.' },
    { phrase: 'no vegetation is visible due to the fire\'s impact', note: 'The after-photo shows many green trees and an unburned neighbourhood in the west. This repeats our 7B\'s description of the photo, not the facts.' },
    { phrase: 'no intact hospitals or medical facilities are present in the affected area', note: 'No input says what any building is used for. The map grades buildings; it can\'t tell a hospital from a house.' },
    { phrase: 'no medical points are available for setting up in the current scenario', note: 'No input says what any building is used for. The map grades buildings; it can\'t tell a hospital from a house.' },
    { phrase: 'ensuring they are safe from the wildfire\'s impact', note: SAFE },
    { phrase: 'the 3 damaged structures', note: 'On this photo the counts are patches of pixels on the map, not counted buildings: touching buildings can merge into one patch.' },
    { phrase: 'the three damaged buildings', note: 'On this photo the counts are patches of pixels on the map, not counted buildings: touching buildings can merge into one patch.' },
    { phrase: 'please contact the local disaster relief hotline or visit our website for updates', note: CONTACT },
  ],
};
