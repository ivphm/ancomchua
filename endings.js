// Five cards, by how the night was spent. None of them is a win and none is a punishment.
// The scene after them is identical for everyone.
const ENDINGS = {
  edge: { vi: 'Chưa vào nhà', en: 'Not yet inside',
    line: 'You got there and waited at the edge of what you had got to.' },
  khach: { vi: 'Khách', en: 'A guest',
    line: 'You greeted everybody and stayed with nobody. Which is what a guest does, correctly.' },
  bep: { vi: 'Bếp', en: 'The kitchen',
    line: 'You do not know the Vietnamese for what you were doing in there. You were doing it anyway.' },
  imlang: { vi: 'Im lặng', en: 'The silence',
    line: 'He said almost nothing and you stayed. Nothing needed translating, so nothing was lost.' },
  du: { vi: 'Đủ', en: 'Enough',
    line: 'You did not get round everybody. You got three of them properly. Tomorrow you will not be sure that was the right trade.' }
};
function pickEnding(m) {
  if (m.spoke < 4) return 'edge';
  if (m.stayed >= 3) return 'du';
  if (m.stayedWith.me) return 'bep';
  if (m.stayedWith.ong) return 'imlang';
  if (m.stayed >= 1) return 'du';
  return 'khach';
}
