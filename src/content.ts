// Every piece of copy and contact detail on the site lives here.

export const site = {
  title: 'farm-cast: yield, size and timing forecasts for mushroom growers and farms',
  description:
    'Forecasts of yield, size and timing for mushroom growers, food processors and large farms, from cameras, satellites and your own records.',
  email: 'filip.pieniak@farm-cast.com',
  locations: 'Amsterdam and Warsaw',
  cta: 'Talk to the founders',
  credits: [
    'The growing bed, crates and potato field are 3D renders. The curve and the sizes on them are illustrations.',
    'Mushroom photo: M18K dataset (Apache-2.0), detections by our model.',
    'Fields: Copernicus Sentinel-2, orthophoto © GUGiK, parcels ARiMR, map © OpenStreetMap contributors, OpenMapTiles, OpenFreeMap.',
  ],
};

export const nav = [
  { label: 'Mushrooms', href: '#mushrooms' },
  { label: 'Potatoes', href: '#potatoes' },
  { label: 'How we work', href: '#method' },
  { label: 'Team', href: '#team' },
];

export const bed = {
  headline: 'We measure what food production has always guessed.',
  lede: 'Forecasts of yield, size and timing for mushroom growers, processors and large farms.',
  casing: { title: 'Casing goes on', body: 'Mycelium grows up into it from the compost.' },
  pins: { title: 'First pins', body: 'A forecast made here leaves time to plan pickers and sales.' },
  flush: { title: 'First flush', body: 'Picking starts 15 to 21 days after casing. The range narrows as the caps grow.' },
  sized: { title: 'Every\u00a0cap, sized' },
  chart: { now: 'today', pick: 'picking', label: 'Forecast kilos per day, with its range' },
};

export const proof = {
  title: 'That was a render. This is our detector.',
  body: 'Caps found and outlined by our model, in a photo from a public research dataset.',
  alt: 'Photo of a mushroom bed from above, with a ring drawn around each cap the model found',
};

export const crates = {
  title: 'Kilos per size, per day',
  body: 'It decides how many pickers to call and what you can promise buyers.',
  alt: 'Three black crates filling up with small, medium and large champignons',
};

export const potatoes = {
  title: 'Potatoes hide better',
  body: 'We follow each field from satellite through the season, and forecast yield and dry matter weeks before lifting.',
  alt: 'A block of potato field, plants on top and tubers visible in the cut soil',
  aerial: { caption: 'Potato fields, coloured by canopy greenness', alt: 'Aerial view of farmland with potato fields outlined and coloured by satellite canopy greenness' },
  region: { caption: 'Every potato field in one region', alt: 'Map of a region with every potato field marked' },
  other: 'Compost batches, grading on the line, other contract crops:',
  otherLink: 'ask about yours',
};

export const method = {
  heading: 'Every forecast is scored',
  lede: 'Against the estimate your team already makes. Under NDA.',
  steps: [
    { when: 'Before we start', title: 'Backtest', body: 'On your past seasons or cycles.' },
    { when: 'First season', title: 'Live', body: 'Forecasts on fixed dates, scored against what came in.' },
    { when: 'After that', title: 'Decisions', body: 'Picking plans, lifting order, storage, sales.' },
  ],
};

export const team = {
  heading: 'Two founders, both on every project',
  people: [
    { name: 'Filip Pieniak', title: 'CEO', bio: 'SGH Warsaw. Go-to-market and growth for B2B and e-commerce companies.', photo: 'filip', linkedin: 'https://www.linkedin.com/in/filip-pieniak' },
    { name: 'Stanisław Wasilewski', title: 'CTO', bio: 'AI researcher at Bynder, previously AI engineer at TasteRay. MSc AI, University of Amsterdam.', photo: 'stas', linkedin: 'https://www.linkedin.com/in/stanislaw-wasilewski' },
  ],
};

export const contact = {
  heading: 'What do you still guess?',
  body: 'Tell us the crop, the scale and what you measure.',
  fields: { name: 'Name', company: 'Company or farm', email: 'Email', message: 'Message' },
  send: 'Send',
  sending: 'Sending',
  sent: { title: 'Sent', body: 'We will reply to the email address you gave.' },
  notSent: 'Not sent',
  back: 'Back to the site',
  errors: {
    email: 'This email address looks incomplete.',
    message: 'Write a line or two first.',
    long: 'This is too long. Shorten it a little.',
    failed: 'It did not send. Try again, or write to',
  },
};
