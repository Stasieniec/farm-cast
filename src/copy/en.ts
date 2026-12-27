// The English copy and contact details. The Polish version is in pl.ts.

const site = {
  title: 'farm-cast: harvest forecasts for mushroom growers and potato processors',
  description:
    'Forecasts of yield, size and timing for mushroom growers, packers and potato processors, scored against your harvest and your own estimate.',
  email: 'filip.pieniak@farm-cast.com',
  locations: 'Amsterdam and Warsaw',
  cta: 'Talk to the founders',
  credits: [
    'The growing bed, crates and potato field are 3D renders. The curve and the sizes on them are illustrations.',
    'Mushroom photo: M18K dataset (Apache-2.0), detections by our model.',
    'Fields: Copernicus Sentinel-2, orthophoto © GUGiK, parcels ARiMR, map © OpenStreetMap contributors, OpenMapTiles, OpenFreeMap.',
  ],
};

const nav = [
  { label: 'Mushrooms', href: '#mushrooms' },
  { label: 'Potatoes', href: '#potatoes' },
  { label: 'How we work', href: '#method' },
  { label: 'Team', href: '#team' },
];

const bed = {
  headline: 'We measure what food production has always guessed.',
  lede: 'Yield, size and timing, forecast before harvest. For mushroom growers, packers and potato processors.',
  casing: { title: 'Casing goes on', body: 'Nothing to count yet. A forecast here rests on your past crops.' },
  pins: { title: 'First pins', body: 'Picking is about a week away. Time to plan pickers and sales.' },
  flush: { title: 'First flush', body: 'Caps can double in size in a day. The closer to picking, the narrower the range.' },
  sized: { title: 'Caps, by\u00a0size', bins: ['Over 60 mm', '50 to 60 mm', '40 to 50 mm', 'Under 40 mm'] },
  chart: { now: 'today', pick: 'picking', label: 'Example of forecast kilos per day, with its range' },
  alt: 'A block of mushroom growing bed. Mycelium spreads through it, pins appear and grow into a full flush of white champignons.',
};

const proof = {
  title: 'That was a render. This is our detector.',
  body: 'Caps found and outlined by our model, in a photo from the public M18K dataset. It still misses some of the smallest.',
  alt: 'Photo of a mushroom bed from above, with a ring around each cap the model found',
};

const crates = {
  title: 'Kilos per size, per day',
  body: 'The numbers you plan pickers and orders with.',
  alt: 'Three black crates filling up with small, medium and large champignons',
};

const potatoes = {
  title: 'Potatoes hide better',
  body: 'A satellite only sees the leaves. Your test digs and past deliveries tell the rest. We are building a yield forecast per field from both. Dry matter is harder, so we test it on your past seasons first.',
  alt: 'A block of potato field, plants on top and tubers visible in the cut soil',
  aerial: { caption: 'Potato fields, coloured by canopy greenness. A demo on public data.', alt: 'Aerial view of farmland with potato fields outlined and coloured by satellite canopy greenness' },
  region: { caption: 'The same demo for a whole region', alt: 'Map of a region with every potato field marked' },
  other: 'Growing something else?',
  otherLink: 'Tell us about it',
};

const method = {
  heading: 'Every forecast is scored',
  lede: 'Against the harvest, and against the estimate your team already makes. We sign an NDA before you send any data.',
  steps: [
    { when: 'Before we start', title: 'Backtest', body: 'We forecast crops you have already harvested, using only what was known at the time.' },
    { when: 'First crops', title: 'Live', body: 'Forecasts on fixed dates, checked against the kilos that came in.' },
    { when: 'After that', title: 'Decisions', body: 'If the scores hold up: picking plans, lifting order, storage, sales.' },
  ],
};

const team = {
  heading: 'Two founders, both on every project',
  portrait: 'Portrait of',
  people: [
    { name: 'Filip Pieniak', title: 'CEO', bio: 'SGH Warsaw. Go-to-market and growth for B2B and e-commerce companies.', photo: 'filip', linkedin: 'https://www.linkedin.com/in/filip-pieniak' },
    { name: 'Stanisław Wasilewski', title: 'CTO', bio: 'AI research at Bynder, previously AI engineer at TasteRay. Finishing an MSc in AI at the University of Amsterdam.', photo: 'stas', linkedin: 'https://www.linkedin.com/in/stanislaw-wasilewski' },
  ],
};

const contact = {
  nav: 'Contact',
  heading: 'What do you still guess?',
  body: 'Two lines are enough. Filip or Stanisław will reply.',
  fields: { name: 'Name (optional)', company: 'Company or farm (optional)', email: 'Email', message: 'Your crop, its scale, and how you estimate it today' },
  privacy: 'We only use this to answer you.',
  send: 'Send',
  sending: 'Sending',
  sent: { title: 'Sent', body: 'Filip or Stanisław will reply to the address you gave.' },
  notSent: 'Not sent',
  back: 'Back to the site',
  alt: 'Close-up of a champignon in the bed',
  errors: {
    email: 'Check the email address, we need it to reply.',
    message: 'Write a line or two first.',
    long: 'This is too long. Shorten it a little.',
    failed: 'It did not send. Try again, or write to',
  },
};

const ui = { skip: 'Skip to content', home: 'farm-cast, back to top', menu: 'Main' };

export const en = { site, nav, bed, proof, crates, potatoes, method, team, contact, ui };
