// One entry per format. `film` is our sample, `files` the skill folder. Add `make` once its Flowith template is live.
const GH = 'https://github.com/flowith-ai/viral-shorts-kit/tree/main/skills/';
const REL = 'https://github.com/flowith-ai/viral-shorts-kit/releases/latest/download/';
const FORMATS = [
  { n: '01', kind: '100% code', name: 'Map facts', accent: '#3FD2FF',
    how: 'A satellite globe, borders and labels that pop in, word-by-word captions. Public-domain NASA imagery and Natural Earth data.',
    proof: '1.1B', proofText: 'views on 120 Shorts · @GeoGlobeTales, public YouTube data, Dec 14 2026',
    poster: 'media/map-facts.jpg', loop: 'media/map-facts.mp4', film: REL + 'map-facts-en.mp4', files: GH + 'map-facts' },
  { n: '02', kind: 'Blender', name: '3D “why” stories', accent: '#FF9F43',
    how: 'Cartoon characters in a detailed 3D set explain one everyday “why”. Scripted, animated and rendered in Blender by an agent.',
    proof: '29.3M', proofText: 'subscribers · Zack D. Films, the category leader (vidIQ, Oct 21 2026)',
    poster: 'media/3d-story.jpg', loop: 'media/3d-story.mp4', film: REL + '3d-story-en.mp4', files: GH + '3d-story' },
  { n: '03', kind: 'Image + 15 s video model', name: '2D history stories', accent: '#FFD43B',
    how: 'A true story about one person from history, in flat 2D illustration, with yellow word-by-word captions.',
    proof: '13.5M', proofText: 'views in 4 weeks from 21 uploads · @zelvastudio, public YouTube data, Dec 14 2026',
    poster: 'media/history-story.jpg', loop: 'media/history-story.mp4', film: REL + 'history-story-en.mp4', files: GH + 'history-story' },
  { n: '04', kind: 'Image + 15 s video model', name: 'AI fruit drama', accent: '#FF5C7A',
    how: 'Fruit-headed characters in soft 3D, one episode, one twist. Talking clips from a 15-second video model, edit in code.',
    proof: '~300M', proofText: 'views in about 20 episodes · Fruit Love Island on TikTok, press reports, Mar 2026',
    poster: 'media/fruit-drama.jpg', loop: 'media/fruit-drama.mp4', film: REL + 'fruit-drama-en.mp4', files: GH + 'fruit-drama' },
  { n: '05', kind: '100% code · $0 AI fees', name: 'Ball escape', accent: '#B6FF3B',
    how: 'Balls bounce inside spinning rings and break out. Fixed-step physics, and the hits play a melody.',
    proof: '$0', proofText: 'in AI generation fees: code only, renders on a CPU',
    poster: 'media/ball-escape.jpg', pos: '50% 15%', loop: 'media/ball-escape.mp4', film: REL + 'ball-escape-en.mp4', files: GH + 'ball-escape' },
];
