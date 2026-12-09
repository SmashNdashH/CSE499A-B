// Words the pages share.

/** The system's name, chosen 8 Dec (also the paper's title and the installed app's name): change it here only. */
export const SITE_NAME = 'Aftermap';
export const SENTENCE ='From one satellite photo taken before a disaster and one taken after, this system maps which buildings are intact, damaged or destroyed, counts them, and marks where to search first, with no internet.';
export const DECISION_LINE = 'A model\'s estimate, to be checked by people on the ground.';
/** The About page's team cards, in Abrar's order, with each GitHub account (its picture is saved in
 *  public/icons/team/, so no request leaves the site). Abdullah Al Noman has no card there (Abrar, 9 Dec). */
export const TEAM_PROFILES = [
  { name: 'Abrar Mohammed Tanzim Alam', github: 'SmashNdashH', role: 'Team lead' },
  { name: 'Ridita Afrin Riya', github: 'Ri-dita', role: 'Research engineer' },
  { name: 'Aryan Sami', github: 'Aryan-Sami', role: 'Research engineer' },
  { name: 'Tamanna Akter Mou', github: 'Tonumou', role: 'Research engineer' },
] as const;
/** The footer's team line: all five names. */
export const TEAM = [...TEAM_PROFILES.map((p) => p.name), 'Abdullah Al Noman'];
export const COURSE = 'North South University, CSE499B, Section 13, Group 5';
