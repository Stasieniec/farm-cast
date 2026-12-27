// The Polish site. Written in Polish on its own, so it says the same things as en.ts in different sentences.
import type { Copy } from './index';

export const pl: Copy = {
  site: {
    title: 'farm-cast: prognozy zbiorów dla pieczarkarni i zakładów przetwórstwa ziemniaka',
    description:
      'Prognozy zbiorów pieczarek i ziemniaków: ile, jakiej wielkości i kiedy. Każdą porównujemy z tym, co faktycznie zebrano.',
    email: 'filip.pieniak@farm-cast.com',
    locations: 'Amsterdam i Warszawa',
    cta: 'Porozmawiajmy',
    credits: [
      'Uprawa pieczarek, skrzynki i pole ziemniaków to wizualizacje 3D. Dane na wykresie i średnice są przykładowe.',
      'Zdjęcie pieczarek: zbiór danych M18K (Apache-2.0), pieczarki wykrył nasz model.',
      'Pola: Copernicus Sentinel-2, ortofotomapa © GUGiK, działki ARiMR, mapa © autorzy OpenStreetMap, OpenMapTiles, OpenFreeMap.',
    ],
  },
  nav: [
    { label: 'Pieczarki', href: '#mushrooms' },
    { label: 'Ziemniaki', href: '#potatoes' },
    { label: 'Jak pracujemy', href: '#method' },
    { label: 'Zespół', href: '#team' },
  ],
  bed: {
    headline: 'Liczymy to, co zwykle szacuje się na oko.',
    lede: 'Prognozy zbiorów: ile, jakiej wielkości i kiedy. Dla pieczarkarni, pakowni i zakładów przetwórstwa ziemniaka.',
    casing: { title: 'Po nałożeniu okrywy', body: 'Nie ma jeszcze czego liczyć. Prognoza opiera się na danych z Państwa poprzednich cykli.' },
    pins: { title: 'Pierwsze zawiązki', body: 'Do zbioru został mniej więcej tydzień. Jest czas, żeby zaplanować ludzi i sprzedaż.' },
    flush: { title: 'Pierwszy rzut rośnie', body: 'Pieczarka potrafi podwoić wagę w ciągu doby. Im bliżej zbioru, tym węższy przedział prognozy.' },
    sized: { title: 'Pieczarki według średnicy', bins: ['Powyżej 60 mm', '50–60 mm', '40–50 mm', 'Poniżej 40 mm'] },
    chart: { now: 'dziś', pick: 'zbiór', label: 'Przykładowa prognoza: ile kilogramów każdego dnia, z przedziałem niepewności' },
    alt: 'Blok podłoża z okrywą. Przerasta go grzybnia, pojawiają się zawiązki, a potem cały rzut białych pieczarek.',
  },
  proof: {
    title: 'A to już prawdziwe zdjęcie',
    body: 'Pieczarki znalazł i obrysował nasz model. Części najmniejszych jeszcze nie wykrywa. Zdjęcie pochodzi z publicznej bazy M18K.',
    alt: 'Półka z pieczarkami widziana z góry, z obrysem wokół każdej pieczarki znalezionej przez model',
  },
  crates: {
    title: 'Ile kilogramów, jaka średnica, którego dnia',
    body: 'Mając takie liczby, łatwiej zaplanować zbiór i zamówienia.',
    alt: 'Trzy czarne skrzynki, do których wpadają małe, średnie i duże pieczarki',
  },
  potatoes: {
    title: 'Ziemniaki trudniej podejrzeć',
    body: 'Satelita widzi tylko nać. O reszcie mówią próby bulw z pola i dane z poprzednich dostaw. Na ich podstawie pracujemy nad prognozą plonu dla każdego pola. Sucha masa to bardziej złożona sprawa, dlatego jej prognozy najpierw sprawdzamy na danych z Państwa poprzednich sezonów.',
    alt: 'Wycinek pola ziemniaków: na górze rośliny, w przekroju gleby widać bulwy',
    aerial: { caption: 'Pola ziemniaków. Kolor pokazuje, jak zielony jest łan. Demo na danych publicznych.', alt: 'Zdjęcie lotnicze z zaznaczonymi polami ziemniaków, pokolorowanymi według tego, jak zielony jest łan na zdjęciach satelitarnych' },
    region: { caption: 'To samo demo dla całego regionu', alt: 'Mapa regionu z zaznaczonymi wszystkimi polami ziemniaków' },
    other: 'Inna uprawa?',
    otherLink: 'Też chętnie porozmawiamy',
  },
  method: {
    heading: 'Każdą prognozę sprawdzamy po zbiorze',
    lede: 'Porównujemy ją z tym, co zebrano, i z szacunkami Państwa zespołu. Zanim dostaniemy dane, podpisujemy umowę o poufności.',
    steps: [
      { when: 'Na początek', title: 'Test na minionych zbiorach', body: 'Prognozujemy zbiory, które mają Państwo już za sobą, i korzystamy tylko z tego, co było wiadomo przed nimi.' },
      { when: 'Pierwsze zbiory', title: 'Bieżące prognozy', body: 'Podajemy je w ustalonych terminach, a po zbiorze zestawiamy z faktyczną wagą plonu.' },
      { when: 'Później', title: 'Planowanie', body: 'Jeśli prognozy się sprawdzą, pomogą zaplanować zbiór, kolejność kopania, przechowywanie i sprzedaż.' },
    ],
  },
  team: {
    heading: 'Jest nas dwóch i obaj pracujemy przy każdym projekcie',
    portrait: 'Portret:',
    people: [
      { name: 'Filip Pieniak', title: 'CEO', bio: 'SGH. Rozwój firm B2B i sklepów internetowych, wprowadzanie produktów na rynek.', photo: 'filip', linkedin: 'https://www.linkedin.com/in/filip-pieniak' },
      { name: 'Stanisław Wasilewski', title: 'CTO', bio: 'Prowadzi badania nad AI w firmie Bynder, wcześniej był inżynierem AI w TasteRay. Kończy studia magisterskie ze sztucznej inteligencji na Uniwersytecie Amsterdamskim.', photo: 'stas', linkedin: 'https://www.linkedin.com/in/stanislaw-wasilewski' },
    ],
  },
  contact: {
    nav: 'Kontakt',
    heading: 'Co u Państwa wciąż szacuje się na oko?',
    body: 'Wystarczą dwa zdania. Odpisze Filip albo Stanisław.',
    fields: { name: 'Imię i nazwisko (opcjonalnie)', company: 'Firma lub gospodarstwo (opcjonalnie)', email: 'E-mail', message: 'Jaka to uprawa, jak duża i jak dziś szacują Państwo zbiory?' },
    privacy: 'Danych użyjemy tylko po to, żeby odpisać.',
    send: 'Wyślij',
    sending: 'Wysyłanie',
    sent: { title: 'Wysłane', body: 'Odpiszemy na podany adres.' },
    notSent: 'Nie wysłano',
    back: 'Wróć na stronę',
    alt: 'Zbliżenie na pieczarkę rosnącą na półce',
    errors: {
      email: 'Proszę sprawdzić adres e-mail, bo na niego odpiszemy.',
      message: 'Proszę napisać choć jedno zdanie.',
      long: 'Wiadomość jest za długa. Proszę ją trochę skrócić.',
      failed: 'Nie udało się wysłać wiadomości. Proszę spróbować jeszcze raz albo napisać na',
    },
  },
  ui: { skip: 'Przejdź do treści', home: 'farm-cast, początek strony', menu: 'Menu' },
};
